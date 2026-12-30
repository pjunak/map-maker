"""Fates and precedence of authored entries (ADR-0172, LW-R5): the fate of every entry in
every century it acts in, the claims that make two entries contradict, and what a build
prints and its pages say."""

from collections import Counter
from pathlib import Path
from typing import Any, cast

import numpy as np
import pytest
from history_ground import synthetic_ground
from test_history_authored import (
    AUTHORED,
    BASE,
    DIVIDED,
    HELD,
    PREACHED,
    UNION,
    WAR,
    build,
    scenario,
)

from map_maker.history.adapters.build_files import FATES, read_build, read_century
from map_maker.history.adapters.fates_pages import fate_anchor, fate_line, fates_text
from map_maker.history.adapters.player_export import fixed_phrases, normalized
from map_maker.history.adapters.record_files import RecordFileError, encode_fates, read_fates
from map_maker.history.adapters.scenario_files import encode_scenario
from map_maker.history.application.build import check_scenario, continue_from, run
from map_maker.history.application.fates import fates_of, summary
from map_maker.history.application.pages import write_build_pages
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.fates import (
    By,
    Code,
    EntryFate,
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
from map_maker.history.domain.overrides import Decision
from map_maker.history.domain.record import EventKind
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
                               ledger=ledger, reaching=())
    century.against(century.overrides_before, ("REVOLT",), Point(0.0, 0.0), A, None, entry,
                    f"the rising of {A}")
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
                               {}, ledger=ledger, reaching=())
    century.kingdoms = cast(Any, type("K", (), {"index": {A: 0, B: 1, C: 2}}))
    century.union_clients = ()  # as claim_relations writes it, with no union of clients
    effect = entry.event.effects[0]
    century.resolved[entry.event.id] = Resolved(entry, {"a": A, "b": B}, ((effect, A, B),))
    century.applied.add((entry.event.id, 0))  # pinned: the relation forced the snapshot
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


def test_every_entry_has_a_fate_in_every_century_it_acts_in(extra: Path) -> None:
    doc = scenario(EXTRA)
    found = fates_by(extra)
    for year, rows in found.items():
        events = {f"/events/{e.number}" for e in authored.entries(doc) if e.reaches(year)}
        touched = {f"/overrides/{n}" for n, o in enumerate(overrides_of(doc))
                   if fates.override_touches(o, year)}
        assert set(rows) == events | touched, year
        for at, fate in rows.items():
            if at.startswith("/overrides/"):
                assert fate.fit is None, (year, at)
    lines = summary(extra)
    assert lines[0].startswith(f"Fates of {len(doc.events) + 3} entries over 5 centuries")
    counts = [int(part.split()[-1]) for part in lines[1].replace(";", ",").split(",")]
    assert sum(counts) == len(doc.events) + 3
    noted = Counter(n.code.value for f in fates_of(read_build(extra))
                    if f.fate is Fate.HONOURED for r in f.rows for n in r.notes)
    said = [line for line in lines if line.startswith("  notes on honoured entries")]
    assert said == (["  notes on honoured entries: " + ", ".join(
        f"{code} {count}" for code, count in sorted(noted.items()))] if noted else [])


def test_what_the_extra_entries_made(extra: Path) -> None:
    found = fates_by(extra)
    for year in (400, 500):  # an instant whose strength's own years reach the next century
        short = found[year]["/events/6"]
        assert (short.fate, short.notes, short.share) == (Fate.HONOURED, (), 0.0)
    assert found[400]["/events/7"].fate is Fate.NOT_REACHED
    drawn = found[300]["/events/9"]  # an instant of 270: its rows start in 270 where they can
    assert drawn.fate is Fate.IN_PART
    assert {n.code for n in drawn.notes} == {Code.OUTCOME_SET, Code.CAUSED_LATE}
    rows = {e.id: e for e in read_century(read_build(extra), 300).events}
    for note in (n for n in drawn.notes if n.code is Code.CAUSED_LATE):
        late = rows[cast(Identity, note.where)]
        assert note.when == late.start and late.start.year > 270
        assert Identity.parse("event-the-drawn-rising") in late.caused_by
    rose = [e for e in read_century(read_build(extra), 300).events
            if Identity.parse("event-the-drawn-rising") in e.caused_by]
    assert rose and not any(p.role == "kingdom" for e in rose for p in e.who)  # put down
    union = [found[y]["/events/0"] for y in (300, 400, 500)]
    assert all(u.fit is not None and u.fit.text.startswith("Without it the rules")
               for u in union)
    clients = found[500]["/events/10"]
    assert clients.fit is not None and "the unifier's or its clients" in clients.fit.text
    held = found[400]["/events/8"]  # clients rose in the circle where REVOLT is set to 0
    against = [n for n in found[400]["/overrides/1"].notes if n.code is Code.AGAINST_SETTING]
    # An instant of 350: a client's leaving waits for the end of its war of 386.
    [late] = held.notes
    left = next(e for e in read_century(read_build(extra), 400).events if e.id == late.where)
    assert held.fate is Fate.IN_PART and late.code is Code.CAUSED_LATE and against
    assert left.kind is EventKind.LEFT_OVERLORD and late.when == left.start
    assert left.start.year == 386
    assert all(n.by is not None and n.by.entry.at == "/events/8" for n in against)
    assert found[400]["/overrides/1"].fate is Fate.IN_PART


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
    part = tmp_path / "part"  # a part writes no fates.md, so its fate lines link nowhere
    write_build_pages(extra, planet=planet, output=part, only=["event-the-unification"])
    union = (part / "event" / "the-unification.md").read_text(encoding="utf-8")
    assert "\nFate: honoured" in union and "fates.md" not in union
    assert not (part / "fates.md").exists()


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


# -- the review's findings (each would have failed before its fix) ----------------------------


PRE = PREACHED[:2]


def century_of(doc: dict[str, Any], year: int) -> tuple[authored.Century, fates.Ledger]:
    """The authored entries of the century ``year`` of ``doc`` with their ledger."""
    made = scenario(doc)
    acting = tuple(e for e in authored.entries(made) if e.active(year))
    ledger = fates.Ledger.of(made, year, acting)
    assert ledger is not None
    century = authored.Century(made, year, acting,
                               Overrides(made, year, RADIUS_KM, {}, ledger.decisions), {},
                               ledger=ledger, reaching=())
    return century, ledger


def kingdoms_of(*ids: Identity) -> Any:
    """What the century's kingdoms are to the methods that only look them up."""
    count = len(ids)
    arrays = type("Arrays", (), {"kingdoms": ids, "node_kingdom": np.arange(count)})
    return type("Kingdoms", (), {"index": {k: y for y, k in enumerate(ids)}, "arrays": arrays,
                                 "hearts": np.arange(count), "creed": (None,) * count})


def lasting(name: str, year: int, years: int, effects: list[dict[str, Any]], **more: Any
            ) -> dict[str, Any]:
    return event(name, year, effects, lasts={"years": years}, **more)


def rows_by_at(ledger: fates.Ledger) -> dict[str, FateRow]:
    return {r.entry.at: r for r in ledger.rows()}


def test_of_two_bands_whose_years_do_not_meet_the_later_holds_and_the_earlier_says_so() -> None:
    other = Identity.parse("town-0000000000ac")
    doc = BASE | {"events": [
        event("early", 410, [{"lever": "size_band", "target": str(TOWN), "least": 1000,
                              "most": 2000}], who={}),
        lasting("late", 450, 60, [{"lever": "size_band", "target": str(TOWN), "least": 5000,
                                   "most": 8000}], who={})]}
    check_scenario(scenario(doc))  # their years do not meet: no contradiction
    century, ledger = century_of(doc, 500)
    band = century.bands((TOWN, other))
    assert band is not None
    assert band[0].tolist() == [5000.0, 0.0] and band[1].tolist() == [8000.0, np.inf]
    century.settle_bands((TOWN, other), np.array([2000.0, 50.0]))
    found = rows_by_at(ledger)
    early = next(n for n in found["/events/0"].notes if n.code is Code.GAVE_WAY)
    assert early.by is not None and early.by.entry.at == "/events/1"
    late = found["/events/1"]
    assert late.fate is Fate.IN_PART and late.notes[0].code is Code.NOT_HELD


def test_the_later_court_sets_the_creed_whatever_the_order_of_the_list() -> None:
    dawn, dusk = Identity.parse("faith-the-dawn"), Identity.parse("faith-the-dusk")
    doc = BASE | {"faiths": [*BASE["faiths"], DUSK], "events": [
        lasting("late", 450, 60, [], kind="court_converted", who={"court": A, "faith": dusk}),
        event("early", 410, [], kind="court_converted", who={"court": A, "faith": dawn})]}
    check_scenario(scenario(doc))
    century, ledger = century_of(doc, 500)
    century.kingdoms = kingdoms_of(A)
    late, early = century.active
    century.resolved.update({e.event.id: Resolved(e, {"court": A, "faith": f}, ())
                             for e, f in ((late, dusk), (early, dawn))})
    creed, by = century.creeds(np.array([0]), np.zeros((1, 3)), (dawn, dusk), 0.3)
    assert creed.tolist() == [2] and by[0] is late
    assert {n.code for n in rows_by_at(ledger)["/events/1"].notes} == {Code.GAVE_WAY}


def test_only_the_relation_that_holds_is_pinned_and_the_other_says_so() -> None:
    doc = BASE | {"events": [lasting("late", 450, 60, [relation("a", "client", "b")]),
                             event("early", 410, [relation("a", "client", "c")])]}
    check_scenario(scenario(doc))
    century, ledger = century_of(doc, 500)
    century.kingdoms = kingdoms_of(A, B, C)
    century.overrides = century.overrides_before  # as resolve writes it, with no scope found
    late, early = century.active
    century.resolved.update({
        late.event.id: Resolved(late, {}, ((late.event.effects[0], A, B),)),
        early.event.id: Resolved(early, {}, ((early.event.effects[0], A, C),))})
    lon = lat = np.zeros(3)
    century.claim_relations(np.zeros((3, 3)), lon, lat)
    pins = century.relation_pins({})
    assert [(p.a, p.b, p.what) for p in pins] == [(1, 0, relations.Forcing.CLIENT)]
    note = rows_by_at(ledger)["/events/1"].notes[0]
    assert note.code is Code.GAVE_WAY and note.part == 0


def test_a_rising_that_gives_way_says_so() -> None:
    doc = BASE | {"events": [
        event("early", 410, [], kind="client_rose", who={"client": A},
              outcome={"winner": "client"}),
        event("late", 450, [], kind="client_rose", who={"client": A}, strength="never")]}
    check_scenario(scenario(doc))
    century, ledger = century_of(doc, 500)
    early, late = century.active
    for entry, value in ((early, "must rise, the client wins"), (late, "never rises")):
        century.claims.add(("rising", "client", A), value, entry, f"the rising of {A}", "")
    assert century.gives_way(("rising", "client", A), early, None, f"the rising of {A}")
    assert not century.gives_way(("rising", "client", A), late, None, f"the rising of {A}")
    note = rows_by_at(ledger)["/events/0"].notes[0]
    assert note.code is Code.GAVE_WAY and "never rises" in note.text


def test_a_rising_put_down_stays_the_client_its_overlord_claim_names() -> None:
    x, z = B, C
    doc = BASE | {"events": [event("rising", 450, [], kind="client_rose", who={"client": A})]}
    century, _ = century_of(doc, 500)
    century.kingdoms = kingdoms_of(A, x, z)
    [entry] = century.active
    other = authored.entries(scenario(BASE | {"events": [
        lasting("union", 410, 90, [relation("a", "client", "c")])]}))[0]
    century.claims.add(("overlord", A), str(z), other, f"the overlord of {A}", "")
    century.clients.append(authored.Rising(0, False, entry))
    risen = cast(Any, [type("R", (), {"client": 0, "client_before": 0, "crown": 1})])
    pins = century.outcome_pins(risen, np.array([1]), np.array([0, 1, 2]), (), {})
    assert [(p.a, p.b, p.what) for p in pins] == [(2, 0, relations.Forcing.CLIENT)]


@pytest.mark.parametrize("order", [(0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1),
                                   (2, 1, 0)])
def test_claims_are_held_against_every_other_whatever_their_order(
        order: tuple[int, int, int]) -> None:
    made = scenario(BASE | {"events": [
        lasting("a", 401, 19, [relation("a", "free")]),
        lasting("b", 460, 40, [relation("a", "free")]),
        lasting("c", 410, 90, [relation("a", "free")])]})
    entries = authored.entries(made)
    values = ("none", str(B), str(B))
    claims = authored.Claims()
    with pytest.raises(AuthoredError, match=r"event-a.*event-c|event-c.*event-a"):
        for n in order:
            claims.add(("overlord", A), values[n], entries[n], f"the overlord of {A}", "")


def test_a_province_rising_acts_only_on_provinces_of_a_union_and_has_no_fit_without() -> None:
    doc = BASE | {"events": [{"id": "event-the-rising", "kind": "province_rose",
                              "start": {"year": 450}, "where": {"lon": 0.0, "lat": 0.0,
                                                                "km": 500}}]}
    for into, kept, fate in (([0, 1, 2, 3], [0, 1, 2, 3], Fate.NOT_REACHED),
                             ([0, 0, 1, 2], [0, 2, 3], Fate.HONOURED)):
        century, ledger = century_of(doc, 500)
        [entry] = century.active
        century.province_risers.append((entry, [1]))
        century.check_provinces((), np.array(into), np.array(kept))
        century.settle()
        [found] = ledger.rows()
        assert found.fate is fate
        assert found.fit is None  # it acts through a rule that weighs it: no fit of 1


def test_an_override_read_only_where_an_event_forced_it_is_in_part() -> None:
    doc = scenario(BASE | {"overrides": OVERRIDES[:2]})
    ledger = fates.Ledger.of(doc, 300, ())
    assert ledger is not None
    ledger.decisions.record("REVOLT", Decision(0.5, 0, ()), Point(60.0, 0.0))
    note = Note(Code.AGAINST_SETTING, "REVOLT", "an event forced a rising there")
    ledger.decisions.note_against(1, "REVOLT", note)
    found = rows_by_at(ledger)["/overrides/1"]
    assert found.fate is Fate.IN_PART and found.notes == (note,)


def test_a_belief_of_the_century_that_a_later_one_overwrites_says_so() -> None:
    dawn, dusk = Identity.parse("faith-the-dawn"), Identity.parse("faith-the-dusk")
    doc = BASE | {"faiths": [*BASE["faiths"], DUSK], "events": [
        event("early", 410, [{"lever": "belief", "target": str(A), "faith": str(dawn)}],
              who={}),
        event("late", 450, [{"lever": "belief", "target": str(A), "faith": str(dusk)}],
              who={})]}
    check_scenario(scenario(doc))  # beliefs on two dates do not contradict
    century, ledger = century_of(doc, 500)
    century.kingdoms = kingdoms_of(A, B)
    early, late = century.active
    century.resolved.update({e.event.id: Resolved(e, {}, ((e.event.effects[0], A, None),))
                             for e in (early, late)})
    out = century.belief(np.zeros(3, dtype=np.int16), np.array([0, 0, 1]), np.zeros((3, 3)),
                         (dawn, dusk))
    assert out.tolist() == [2, 2, 0]
    assert rows_by_at(ledger)["/events/0"].notes[0].code is Code.GAVE_WAY


def test_the_fate_line_and_the_leak_check_of_an_export() -> None:
    honoured = row(Fate.HONOURED)
    nothing = row(Fate.NOT_REACHED, century=400)
    found = EntryFate(ref(), (honoured, nothing), Fate.HONOURED, 1.0)
    line = fate_line(found, "../")
    assert line is not None and "honoured in 1 of 2 centuries; in the others" in line
    assert fate_line(found, "../", linked=False) == line.replace(
        "[Fate](../fates.md#events-0)", "Fate")
    allowed = fixed_phrases()
    assert normalized("what became of each entry") not in allowed  # no fate in an export


def test_a_continued_build_finds_the_rows_its_parent_wrote_for_each_entry(
        ground: Ground, tmp_path: Path) -> None:
    famine = AUTHORED["events"][-1] | {"start": {"year": 150}, "lasts": {"years": 300}}
    held = {"set": {"REVOLT": 0.5}, "from": 100}
    parent_doc = BASE | {"overrides": [held], "events": [famine]}
    parent = scenario(parent_doc)
    built = run(ground, parent, step.Step(World.of(ground, parent)), 100, 300,
                resolved=encode_scenario(parent), seed=parent.seed,
                destination=tmp_path / "parent.history")
    early = famine | {"id": "event-the-early-rains", "start": {"year": 120},
                      "lasts": {"years": 10}}
    child = scenario(BASE | {"overrides": [{"set": {"RISE": 0.2}, "from": 100}, held],
                             "events": [early, famine]})
    continued = continue_from(built, 200, ground, child, step.Step(World.of(ground, child)),
                              400, resolved=encode_scenario(child), seed=child.seed,
                              destination=tmp_path / "child.history")
    by_id = {str(f.entry.id): f for f in fates_of(read_build(continued))}
    kept = by_id["event-the-famine"]
    assert kept.entry.at == "/events/1" and [r.century for r in kept.rows] == [200, 300, 400]
    assert by_id["event-the-early-rains"].reason == "taken"
    the_held = next(f for f in fates_of(read_build(continued)) if f.entry.at == "/overrides/1")
    assert [r.century for r in the_held.rows] == [100, 200, 300, 400]
    assert any("taken from the parent build 1" in line for line in summary(continued))


CENTURY_CONTRADICTIONS: list[tuple[str, int, list[dict[str, Any]]]] = [
    ("the overlord of", 400, [
        event("one", 310, [relation("a", "free")], who={}) | {"who": [
            {"role": "a", "select": {"holds": {"lon": WAR[1][0], "lat": WAR[1][1]}}}]},
        event("two", 310, [relation("a", "client", "b")], who={}) | {"who": [
            {"role": "a", "select": {"holds": {"lon": WAR[1][0], "lat": WAR[1][1]}}},
            {"role": "b", "select": {"holds": {"lon": WAR[0][0], "lat": WAR[0][1]}}}]}]),
    ("stand", 400, [
        event("one", 310, [relation("a", "hostile", "b")], who={}) | {"who": [
            {"role": "a", "select": {"holds": {"lon": WAR[1][0], "lat": WAR[1][1]}}},
            {"role": "b", "select": {"holds": {"lon": WAR[0][0], "lat": WAR[0][1]}}}]},
        event("two", 310, [relation("a", "allied", "b")], who={}) | {"who": [
            {"role": "a", "select": {"holds": {"lon": WAR[1][0], "lat": WAR[1][1]}}},
            {"role": "b", "select": {"holds": {"lon": WAR[0][0], "lat": WAR[0][1]}}}]}]),
    ("the overlord of", 400, [  # the first lies inside the century (LW-R8)
        event("one", 320, [relation("a", "client", "b")], who={}, lasts={"years": 20}) | {"who": [
            {"role": "a", "select": {"holds": {"lon": WAR[1][0], "lat": WAR[1][1]}}},
            {"role": "b", "select": {"holds": {"lon": WAR[0][0], "lat": WAR[0][1]}}}]},
        event("two", 330, [relation("a", "free")], who={}, lasts={"years": 100}) | {"who": [
            {"role": "a", "select": {"holds": {"lon": WAR[1][0], "lat": WAR[1][1]}}}]}]),
    ("the realm of", 300, [
        {"id": "event-one", "kind": "union", "start": {"year": 260}, "lasts": {"years": 200},
         "where": {"lon": UNION[0], "lat": UNION[1], "km": UNION[2]}},
        {"id": "event-two", "kind": "province_rose", "start": {"year": 270},
         "where": {"lon": UNION[0], "lat": UNION[1], "km": UNION[2]},
         "outcome": {"winner": "province"}}]),
    ("the creed of", 300, [
        {"id": f"event-{name}", "kind": "court_converted", "start": {"year": 245},
         "who": [{"role": "court", "select": {"holds": {"lon": PRE[0], "lat": PRE[1]}}},
                 {"role": "faith", "id": faith}]}
        for name, faith in (("one", "faith-the-dawn"), ("two", "faith-the-dusk"))]),
    ("the faiths", 300, [
        {"id": f"event-{name}", "kind": "custom", "start": {"year": 245},
         "who": [{"role": "court", "select": {"holds": {"lon": PRE[0], "lat": PRE[1]}}}],
         "effects": [{"lever": "belief", "target": {"role": "court"}, "faith": faith}]}
        for name, faith in (("one", "faith-the-dawn"), ("two", "faith-the-dusk"))]),
]


@pytest.mark.parametrize(("words", "year", "events"), CENTURY_CONTRADICTIONS)
def test_every_row_of_the_claims_table_stops_the_century_that_shows_it(
        ground: Ground, tmp_path: Path, words: str, year: int, events: list[dict[str, Any]]
) -> None:
    """Named by selectors, the two entries meet only in the century; a town's size band
    names its town by identity, so the document always shows it."""
    doc = BASE | {"faiths": [*BASE["faiths"], DUSK], "events": events}
    check_scenario(scenario(doc))
    with pytest.raises(AuthoredError,
                       match=rf"event-one.*event-two.* contradict in the century of {year}.*"
                             rf"{words}"):
        build(ground, doc, tmp_path / "apart.history", last=year)


# -- the second review ------------------------------------------------------------------------


@pytest.mark.parametrize("named", [True, False])
def test_a_province_that_rises_and_wins_is_honoured_and_its_union_gives_way(
        ground: Ground, tmp_path: Path, named: bool) -> None:
    """Through the merge itself: a union of 260 to 360 and a province set to break away in
    380 meet in the century to 400 without their years meeting. The province rises and
    wins (the merge takes it out of the union), so the rising acted; the union, whose
    realm the later rising decided, says it gave way and does not call the province
    missed."""
    province = (81.09, -13.11)
    rising: dict[str, Any] = {"id": "event-the-breaking", "kind": "province_rose",
                              "start": {"year": 380}, "outcome": {"winner": "province"}}
    if named:
        rising["who"] = [{"role": "province",
                          "select": {"holds": {"lon": province[0], "lat": province[1]}}}]
    else:
        rising["where"] = {"lon": province[0], "lat": province[1], "km": 150}
    doc = BASE | {"events": [
        {"id": "event-the-unification", "kind": "union", "start": {"year": 260},
         "lasts": {"years": 100}, "where": {"lon": UNION[0], "lat": UNION[1], "km": UNION[2]}},
        rising]}
    path = build(ground, doc, tmp_path / "breaking.history", last=400)
    century = read_century(read_build(path), 400)
    broke = [e for e in century.events if e.kind.value == "province_rose"
             and Identity.parse("event-the-breaking") in e.caused_by]
    assert broke and all(any(p.role == "kingdom" for p in e.who) for e in broke)  # it won
    found = {f.entry.at: f for f in century.fates}
    assert found["/events/1"].fate is Fate.HONOURED
    union = found["/events/0"]
    gave = [n for n in union.notes if n.code is Code.GAVE_WAY]
    assert gave and all(n.by is not None and n.by.entry.at == "/events/1" for n in gave)
    assert not [n for n in union.notes if n.code is Code.MISSED]


def test_an_entry_the_scenario_no_longer_holds_has_an_anchor_of_its_own() -> None:
    current = EntryFate(ref("/events/0"), (row(Fate.HONOURED),), Fate.HONOURED, 1.0)
    gone_ref = EntryRef("scenario", "/events/0", Identity.parse("event-the-old-war"), "custom")
    gone = EntryFate(gone_ref, (row(Fate.HONOURED),), Fate.HONOURED, 1.0, "gone")
    text = fates_text((current, gone), frozenset(), "{kind}/{key}.md")
    assert "\n## events-0\n" in text and "\n## gone-event-the-old-war\n" in text
    assert fate_anchor(current) != fate_anchor(gone)
