"""Fates and precedence of authored entries (ADR-0172, LW-R5): the fate of every entry in
every century it acts in, the claims that make two entries contradict, and what a build
prints and its pages say."""

from pathlib import Path
from typing import Any, cast

import numpy as np
import pytest
from history_ground import synthetic_ground
from test_history_authored import AUTHORED, BASE, DIVIDED, HELD, UNION, WAR, build, scenario

from map_maker.history.adapters.build_files import FATES, read_build, read_century
from map_maker.history.adapters.record_files import RecordFileError, encode_fates, read_fates
from map_maker.history.adapters.scenario_files import encode_scenario
from map_maker.history.application.build import check_scenario, run
from map_maker.history.application.fates import fates_of, summary
from map_maker.history.application.pages import write_build_pages
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.fates import (
    By,
    Code,
    EntryRef,
    Fate,
    FateRow,
    FitNote,
    Note,
    Rank,
    fold_centuries,
    fold_parts,
    part_fate,
)
from map_maker.history.domain.ground import Ground
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.selectors import Point
from map_maker.history.pipeline import authored, fates, relations, step
from map_maker.history.pipeline.authored import AuthoredError, Overrides, Resolved
from map_maker.history.pipeline.knowledge import KnowledgePlanet, landmasses
from map_maker.history.pipeline.world import World, overrides_of

RADIUS_KM = 6000.0
A = Identity.parse("kingdom-0000000000ab")
B = Identity.parse("kingdom-0000000000ac")
C = Identity.parse("kingdom-0000000000ad")
TOWN = Identity.parse("town-0000000000ab")
DUSK = {"id": "faith-the-dusk", "founded": 150, "place": {"lon": -60.0, "lat": 5.0}}


# -- the domain -----------------------------------------------------------------------------------


def ref(at: str = "/events/0") -> EntryRef:
    return EntryRef("scenario", at, Identity.parse("event-a"), "custom")


def row(fate: Fate, share: float = 1.0, score: float | None = 1.0, century: int = 300
        ) -> FateRow:
    return FateRow(ref(), Rank.SCENARIO, None, century, share, fate,
                   None if score is None else FitNote("words", score))


def test_a_part_and_a_century_fold_their_fates() -> None:
    noted = Note(Code.MISSED, None, "a kingdom left out")
    assert part_fate(()) is Fate.HONOURED
    assert part_fate([noted]) is Fate.IN_PART
    assert part_fate([Note(Code.FOUND_NOTHING, None, "none")]) is Fate.NOT_REACHED
    assert part_fate([Note(Code.OUTCOME_SET, None, "set")]) is Fate.HONOURED
    assert part_fate([noted], Fate.OVERRIDDEN) is Fate.OVERRIDDEN
    assert fold_parts([]) is Fate.HONOURED
    assert fold_parts([Fate.OVERRIDDEN, Fate.OVERRIDDEN]) is Fate.OVERRIDDEN
    assert fold_parts([Fate.HONOURED, Fate.NOT_REACHED]) is Fate.IN_PART


def test_an_entry_folds_its_centuries_and_weighs_its_fit_by_share() -> None:
    assert fold_centuries([row(Fate.HONOURED), row(Fate.NOT_REACHED)]) == (Fate.HONOURED, 1.0)
    assert fold_centuries([row(Fate.NOT_REACHED, score=None)] * 2) == (Fate.NOT_REACHED, None)
    assert fold_centuries([row(Fate.OVERRIDDEN)] * 2)[0] is Fate.OVERRIDDEN
    fate, fit = fold_centuries([row(Fate.HONOURED, 0.25, 0.0),
                                row(Fate.IN_PART, 0.75, 1.0)])
    assert (fate, fit) == (Fate.IN_PART, 0.75)
    assert fold_centuries([row(Fate.HONOURED, 0.0, 0.4)]) == (Fate.HONOURED, 0.4)  # an instant


def test_a_fates_file_round_trips_and_must_be_canonical(tmp_path: Path) -> None:
    rows = [
        FateRow(EntryRef("scenario", "/overrides/0", None, "override"), Rank.SCENARIO, None,
                300, 0.51, Fate.IN_PART, None,
                (Note(Code.NARROWER_SCOPE, "REVOLT", "a circle gave it",
                      By(EntryRef("scenario", "/overrides/1", None, "override"),
                         Rank.SCENARIO), Point(10.5, -3.25),
                      StandardDate(300, None, Precision.CENTURY)),)),
        FateRow(ref("/events/3"), Rank.SCENARIO, None, 300, 0.0, Fate.HONOURED,
                FitNote("It would have happened.", 0.8),
                (Note(Code.HARM_WITHOUT_RULE, 0, "no floods yet", where=TOWN),)),
    ]
    path = tmp_path / FATES
    path.write_bytes(encode_fates(reversed(rows)))
    assert read_fates(path) == tuple(sorted(rows, key=lambda r: r.entry.key))
    lines = path.read_bytes().splitlines()
    path.write_bytes(b"\n".join(reversed(lines)) + b"\n")
    with pytest.raises(RecordFileError, match="canonical"):
        read_fates(path)
    with pytest.raises(ValueError, match="twice"):
        encode_fates([rows[0], rows[0]])


# -- claims by the document ----------------------------------------------------------------------


def relation(target: str, relation: str, other: str | None = None) -> dict[str, Any]:
    effect: dict[str, Any] = {"lever": "relation", "target": {"role": target},
                              "relation": relation}
    if other is not None:
        effect["with"] = other
    return effect


def event(name: str, year: int, effects: list[dict[str, Any]], *, kind: str = "custom",
          who: dict[str, Identity] | None = None, **more: Any) -> dict[str, Any]:
    found = {"a": A, "b": B, "c": C} if who is None else who
    return {"id": f"event-{name}", "kind": kind, "start": {"year": year},
            "who": [{"role": role, "id": str(identity)} for role, identity in found.items()],
            "effects": effects, **more}


CONTRADICTING: list[tuple[str, list[dict[str, Any]]]] = [
    ("the overlord of", [event("one", 300, [relation("a", "client", "b")]),
                         event("two", 300, [relation("a", "client", "c")])]),
    ("the overlord of", [event("one", 300, [relation("a", "free")]),
                         event("two", 300, [relation("a", "client", "b")])]),
    ("stand", [event("one", 300, [relation("a", "hostile", "b")]),
               event("two", 300, [relation("a", "allied", "b")])]),
    ("stand", [event("one", 300, [relation("a", "client", "b")]),
               event("two", 300, [relation("b", "hostile", "a")])]),
    ("the creed of", [event("one", 300, [], kind="court_converted",
                            who={"court": A, "faith": Identity.parse("faith-the-dawn")}),
                      event("two", 300, [], kind="court_converted",
                            who={"court": A, "faith": Identity.parse("faith-the-dusk")})]),
    ("the overlord of", [event("one", 300, [], kind="client_rose", who={"client": A},
                               outcome={"winner": "client"}),
                         event("two", 300, [relation("a", "client", "b")])]),
    ("the rising of", [event("one", 300, [], kind="client_rose", who={"client": A}),
                       event("two", 300, [], kind="client_rose", who={"client": A},
                             strength="never")]),
    ("the faith of", [
        event("one", 320, [{"lever": "belief", "target": str(A), "faith": "faith-the-dawn"}],
              who={}),
        event("two", 320, [{"lever": "belief", "target": str(A), "faith": "faith-the-dusk"}],
              who={})]),
    ("the size of", [
        event("one", 300, [{"lever": "size_band", "target": str(TOWN), "least": 9000,
                            "most": 9500}], who={}, lasts={"years": 10}),
        event("two", 300, [{"lever": "size_band", "target": str(TOWN), "least": 10000,
                            "most": 20000}], who={}, lasts={"years": 10})]),
]


@pytest.mark.parametrize(("words", "events"), CONTRADICTING)
def test_two_entries_that_set_one_named_thing_apart_are_refused_by_the_document(
        words: str, events: list[dict[str, Any]]) -> None:
    doc = BASE | {"faiths": [*BASE["faiths"], DUSK], "events": events}
    with pytest.raises(AuthoredError, match=rf"event-one.*event-two.* contradict.*{words}"):
        check_scenario(scenario(doc))


def test_a_province_named_by_its_place_cannot_be_set_both_ways() -> None:
    def rising(name: str, winner: str) -> dict[str, Any]:
        return {"id": f"event-{name}", "kind": "province_rose", "start": {"year": 300},
                "who": [{"role": "province", "select": {"holds": {"lon": 10.0, "lat": 5.0}}}],
                "outcome": {"winner": winner}}

    doc = BASE | {"events": [rising("one", "province"), rising("two", "crown")]}
    with pytest.raises(AuthoredError, match=r"contradict.*the province holding"):
        check_scenario(scenario(doc))


def test_entries_that_agree_or_meet_in_no_century_pass() -> None:
    agreeing = [
        [event("one", 300, [relation("a", "client", "b")]),
         event("two", 300, [relation("a", "client", "b")])],
        [event("one", 300, [], kind="client_rose", who={"client": A},
               outcome={"winner": "overlord"}),
         event("two", 300, [relation("a", "client", "b")])],
        [event("one", 300, [relation("a", "client", "b")]),
         event("two", 500, [relation("a", "client", "c")])],
        [event("one", 310, [relation("a", "client", "b")], lasts={"years": 30}),
         event("two", 360, [relation("a", "client", "c")], lasts={"years": 30})],
    ]
    for events in agreeing:
        check_scenario(scenario(BASE | {"events": events}))


def test_beliefs_of_areas_that_meet_are_refused_before_the_build() -> None:
    ground = synthetic_ground()

    def preaching(name: str, faith: str, lon: float) -> dict[str, Any]:
        place = {"lon": lon, "lat": 0.0, "km": 900}
        return {"id": f"event-{name}", "kind": "custom", "start": {"year": 320},
                "where": place, "effects": [{"lever": "belief", "faith": faith,
                                             "target": place}]}

    faiths = [*BASE["faiths"], DUSK]
    meeting = scenario(BASE | {"faiths": faiths, "events": [
        preaching("one", "faith-the-dawn", 0.0), preaching("two", "faith-the-dusk", 10.0)]})
    with pytest.raises(AuthoredError, match=r"event-one.*event-two.* contradict"):
        authored.check_areas(meeting, ground.mesh.xyz, RADIUS_KM)
    apart = scenario(BASE | {"faiths": faiths, "events": [
        preaching("one", "faith-the-dawn", 0.0), preaching("two", "faith-the-dusk", 120.0)]})
    authored.check_areas(apart, ground.mesh.xyz, RADIUS_KM)


# -- the fates of overrides -----------------------------------------------------------------------


OVERRIDES: list[dict[str, Any]] = [
    {"set": {"REVOLT": 0.5}},
    {"set": {"REVOLT": 0.0}, "scope": {"circle": {"lon": 0.0, "lat": 0.0, "km": 500}}},
    {"set": {"REVOLT": 0.2}},
    {"set": {"REVOLT": 0.1}, "scope": {"circle": {"lon": 100.0, "lat": 0.0, "km": 10}}},
    {"set": {"WAR_MARCH": 2.0}},
    {"set": {"WAR_MARCH": 3.0}},
    {"set": {"WAR_LAND": 0.4}, "from": 250},
    {"set": {"WAR_LAND": 0.5}, "until": 250},
]


def test_overrides_are_told_who_gave_a_setting_where_it_was_read() -> None:
    doc = scenario(BASE | {"overrides": OVERRIDES})
    ledger = fates.Ledger.of(doc, 300, ())
    assert ledger is not None
    local = Overrides(doc, 300, RADIUS_KM, {}, ledger.decisions).local(
        ("REVOLT",), [Point(0.0, 0.0), Point(60.0, 0.0)], [None, None], [None, None])
    assert local is not None and [local.number("REVOLT", k, 9.0) for k in (0, 1)] == [0.0, 0.2]
    found = {r.entry.at: r for r in ledger.rows()}
    assert set(found) == {f"/overrides/{n}" for n in range(8)}
    assert found["/overrides/0"].fate is Fate.OVERRIDDEN
    assert {n.code for n in found["/overrides/0"].notes} == {Code.NARROWER_SCOPE,
                                                            Code.LATER_ENTRY}
    assert found["/overrides/1"].fate is Fate.HONOURED
    assert found["/overrides/2"].fate is Fate.IN_PART
    lost = [n for n in found["/overrides/2"].notes if n.code is Code.NARROWER_SCOPE]
    assert lost and lost[0].by is not None and lost[0].by.entry.at == "/overrides/1"
    assert lost[0].where == Point(0.0, 0.0)
    assert found["/overrides/3"].fate is Fate.NOT_REACHED
    assert found["/overrides/4"].fate is Fate.OVERRIDDEN  # a later world-wide override
    assert found["/overrides/5"].fate is Fate.HONOURED
    assert found["/overrides/6"].fate is Fate.IN_PART  # set from 201, its years from 250
    assert "201 to 249" in found["/overrides/6"].notes[0].text
    assert found["/overrides/6"].share == 0.51
    unset = found["/overrides/7"]  # holds 201 to 249, not on the century's last year
    assert unset.fate is Fate.IN_PART and "left unset" in unset.notes[0].text
    assert fates.Ledger.of(scenario(BASE), 300, ()) is None


def test_an_event_that_forces_what_a_setting_governs_is_named_by_the_override() -> None:
    doc = scenario(BASE | {"overrides": OVERRIDES[:2], "events": [
        {"id": "event-a-rising", "kind": "client_rose", "start": {"year": 250},
         "who": [{"role": "client", "id": str(A)}], "outcome": {"winner": "client"}}]})
    entry = authored.entries(doc)[0]
    ledger = fates.Ledger.of(doc, 300, (entry,))
    assert ledger is not None
    century = authored.Century(doc, 300, (entry,), Overrides(doc, 300, RADIUS_KM, {},
                                                             ledger.decisions), {},
                               ledger=ledger)
    century.against(("REVOLT",), Point(0.0, 0.0), A, None, entry, f"the rising of {A}")
    found = {r.entry.at: r for r in ledger.rows()}
    note = next(n for n in found["/overrides/1"].notes if n.code is Code.AGAINST_SETTING)
    assert note.by is not None and note.by.entry.id == Identity.parse("event-a-rising")
    assert note.where == A and found["/overrides/1"].fate is Fate.IN_PART


def test_a_relation_the_rules_could_not_set_is_not_held() -> None:
    doc = scenario(BASE | {"events": [event("one", 250, [relation("a", "allied", "b")])]})
    entry = authored.entries(doc)[0]
    ledger = fates.Ledger.of(doc, 300, (entry,))
    assert ledger is not None
    century = authored.Century(doc, 300, (entry,), Overrides(doc, 300, RADIUS_KM, {}),
                               {}, ledger=ledger)
    century.kingdoms = cast(Any, type("K", (), {"index": {A: 0, B: 1, C: 2}}))
    effect = entry.event.effects[0]
    century.resolved = {entry.event.id: Resolved(entry, {"a": A, "b": B}, ((effect, A, B),))}
    one_bloc = cast(relations.Standing, type("S", (), {
        "lord": np.array([2, 2, -1]), "crown": np.array([2, 2, 2]),
        "code": np.zeros((3, 3), dtype=np.int8)}))
    century.settle_relations(one_bloc)
    [found] = ledger.rows()
    assert found.fate is Fate.IN_PART
    assert found.notes[0].code is Code.NOT_HELD and "only between two crowns" in found.notes[0].text


# -- a build ----------------------------------------------------------------------------------


EXTRA: dict[str, Any] = AUTHORED | {"events": [
    *AUTHORED["events"],
    {"id": "event-the-short-strength", "kind": "custom", "start": {"year": 330},
     "who": [{"role": "attacker", "select": {"holds": {"lon": WAR[1][0], "lat": WAR[1][1]}}}],
     "effects": [{"lever": "strength", "target": {"role": "attacker"}, "factor": 1.1,
                  "years": 120}]},
    {"id": "event-the-empty-rising", "kind": "client_rose", "start": {"year": 350},
     "where": {"lon": 0.123, "lat": 0.456, "km": 1}, "outcome": {"winner": "overlord"}},
    {"id": "event-the-held-rising", "kind": "client_rose", "start": {"year": 350},
     "where": {"lon": HELD[0], "lat": HELD[1], "km": HELD[2]}, "outcome": {"winner": "client"}},
    {"id": "event-the-drawn-rising", "kind": "province_rose", "start": {"year": 270},
     "where": {"lon": UNION[0], "lat": UNION[1], "km": UNION[2]}},
    {"id": "event-the-clients-union", "kind": "union", "start": {"year": 410},
     "lasts": {"years": 100}, "where": {"lon": DIVIDED[0], "lat": DIVIDED[1], "km": DIVIDED[2]},
     "outcome": {"merge": False}},
]}


@pytest.fixture(scope="module")
def ground() -> Ground:
    return synthetic_ground()


@pytest.fixture(scope="module")
def extra(ground: Ground, tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The build of ``EXTRA`` to 500 with its resolved scenario written, as a build's: the
    fates name entries by their place in it."""
    made = scenario(EXTRA)
    check_scenario(made)
    return run(ground, made, step.Step(World.of(ground, made)), 100, 500,
               resolved=encode_scenario(made), seed=made.seed,
               destination=tmp_path_factory.mktemp("fates") / "extra.history")


def fates_by(path: Path) -> dict[int, dict[str, FateRow]]:
    built = read_build(path)
    return {r.year: {f.entry.at: f for f in read_century(built, r.year).fates}
            for r in built.centuries}


def test_every_entry_has_a_fate_in_every_century_its_years_touch(extra: Path) -> None:
    doc = scenario(EXTRA)
    found = fates_by(extra)
    for year, rows in found.items():
        events = {f"/events/{e.number}" for e in authored.entries(doc) if e.active(year)}
        touched = {f"/overrides/{n}" for n, o in enumerate(overrides_of(doc))
                   if fates.override_touches(o, year)}
        assert set(rows) == events | touched, year
        for at, fate in rows.items():
            assert (fate.fit is None) == at.startswith("/overrides/"), (year, at)
    lines = summary(extra)
    assert lines[0].startswith(f"Fates of {len(doc.events) + 3} entries over 5 centuries")
    counts = [int(part.split()[-1]) for part in lines[1].replace(";", ",").split(",")]
    assert sum(counts) == len(doc.events) + 3


def test_what_the_extra_entries_made(extra: Path) -> None:
    found = fates_by(extra)
    short = found[400]["/events/6"]  # an instant whose strength outlasts its century
    assert {n.code for n in short.notes} == {Code.WHOLE_CENTURY, Code.CUT_SHORT}
    assert short.fate is Fate.IN_PART and "401 to 449" in next(
        n.text for n in short.notes if n.code is Code.CUT_SHORT)
    assert found[400]["/events/7"].fate is Fate.NOT_REACHED
    drawn = found[300]["/events/9"]
    assert drawn.fate is Fate.HONOURED
    assert {n.code for n in drawn.notes} == {Code.OUTCOME_SET}
    union = [found[y]["/events/0"] for y in (300, 400, 500)]
    assert all(u.fit is not None and u.fit.text.startswith("Without it the rules")
               for u in union)
    clients = found[500]["/events/10"]
    assert clients.fit is not None and "the unifier's or its clients" in clients.fit.text
    held = found[400]["/events/8"]
    against = [n for n in found[400]["/overrides/1"].notes if n.code is Code.AGAINST_SETTING]
    assert held.fate is Fate.NOT_REACHED or against


def test_the_fates_files_are_canonical_and_read_back(extra: Path) -> None:
    built = read_build(extra)
    for record in built.centuries:
        path = extra / record.folder / FATES
        assert encode_fates(read_century(built, record.year).fates) == path.read_bytes()


def test_pages_say_each_authored_events_fate(ground: Ground, extra: Path,
                                             tmp_path: Path) -> None:
    land = np.ones(len(ground.mesh.xyz), dtype=bool)
    planet = KnowledgePlanet(RADIUS_KM, ground.mesh.xyz, land,
                             landmasses(ground.mesh.triangles, land))
    out = tmp_path / "pages"
    write_build_pages(extra, planet=planet, output=out)
    fated = fates_of(read_build(extra))
    text = (out / "fates.md").read_text(encoding="utf-8")
    for found in fated:
        assert f"## {found.entry.at.strip('/').replace('/', '-')}" in text
    assert "[Fates of the scenario's entries](fates.md)" in (out / "index.md").read_text(
        encoding="utf-8")
    union = (out / "event" / "the-unification.md").read_text(encoding="utf-8")
    assert "[Fate](../fates.md#events-0):" in union


def test_two_risings_set_apart_on_one_kingdom_stop_the_build_in_their_century(
        ground: Ground, tmp_path: Path) -> None:
    area = {"lon": HELD[0], "lat": HELD[1], "km": HELD[2]}
    doc = AUTHORED | {"events": [
        *AUTHORED["events"],
        {"id": "event-one", "kind": "client_rose", "start": {"year": 350}, "where": area},
        {"id": "event-two", "kind": "client_rose", "start": {"year": 350}, "where": area,
         "strength": "never"}]}
    check_scenario(scenario(doc))  # the document names no kingdom: the century shows it
    with pytest.raises(AuthoredError, match=r"event-one.*event-two.* contradict in the century "
                                            r"of 400: they set the rising of kingdom-"):
        build(ground, doc, tmp_path / "apart.history", last=400)
