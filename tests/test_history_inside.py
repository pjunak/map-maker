"""Entries that start inside a century (LW-R6) on the small synthetic world: each lever by
the table of the scenario document, with a start and an end inside a century, its
snapshot, its rows' dates and its fate asserted together; a century stepped alone from the
snapshot before gives the build's century."""

from pathlib import Path
from typing import Any

import pytest
from history_ground import synthetic_ground
from test_history_authored import BASE, WAR, scenario

from map_maker.history.adapters.build_files import read_build, read_century
from map_maker.history.adapters.scenario_files import encode_scenario
from map_maker.history.application.build import check_scenario, continue_from, run
from map_maker.history.domain.dates import date_of
from map_maker.history.domain.fates import Code, Fate, FateRow
from map_maker.history.domain.ground import Ground
from map_maker.history.domain.ids import Identity, generated_of, key_number
from map_maker.history.domain.record import EventKind, Lever, Predicate
from map_maker.history.domain.scenario import HARMS
from map_maker.history.pipeline import authored, levers, step, towns
from map_maker.history.pipeline.world import World

ATTACKER = {"role": "a", "select": {"holds": {"lon": WAR[1][0], "lat": WAR[1][1]}}}
DEFENDER = {"role": "b", "select": {"holds": {"lon": WAR[0][0], "lat": WAR[0][1]}}}


@pytest.fixture(scope="module")
def ground() -> Ground:
    return synthetic_ground()


def built(ground: Ground, doc: dict[str, Any], destination: Path, last: int) -> Path:
    """A build of ``doc`` from 100 to ``last`` with its resolved scenario, as a build's:
    the fates name entries by their place in it."""
    made = scenario(doc)
    check_scenario(made)
    return run(ground, made, step.Step(World.of(ground, made)), 100, last,
               resolved=encode_scenario(made), seed=made.seed, destination=destination)


def fates(path: Path, year: int) -> dict[str, FateRow]:
    return {str(f.entry.id): f for f in read_century(read_build(path), year).fates}


# -- the timing of an entry -------------------------------------------------------------------


def entry(start: dict[str, int], lasts: int | None = None, **more: Any) -> authored.Entry:
    doc = BASE | {"events": [{"id": "event-one", "kind": "custom", "start": start,
                              **({} if lasts is None else {"lasts": {"years": lasts}}),
                              "effects": [{"lever": "strength", "factor": 1.5,
                                           "target": "kingdom-0000000000ab", **more}]}]}
    return authored.entries(scenario(doc))[0]


def test_an_entry_sets_the_snapshots_of_the_last_days_it_holds() -> None:
    held = entry({"year": 230}, 160)  # from 230 until 390
    assert [y for y in (200, 300, 400, 500) if held.active(y)] == [300, 400]
    assert [y for y in (200, 300, 400, 500) if held.forces(y)] == [300]
    assert [y for y in (200, 300, 400, 500) if held.ends_in(y)] == [400]
    assert not any(held.inside(y) for y in (300, 400)) and held.latest() == 389
    inside = entry({"year": 420}, 40)  # from 420 until 460: no century's last day
    assert not any(inside.forces(y) for y in (400, 500, 600))
    assert [y for y in (400, 500, 600) if inside.ends_in(y)] == [500]
    assert inside.inside(500) and inside.latest() == 459
    last_day = entry({"year": 400, "day": 360}, 1)  # holds the last day of 400
    assert last_day.forces(400) and not last_day.inside(400)
    assert not last_day.forces(500) and last_day.ends_in(500) and not last_day.inside(500)
    instant = entry({"year": 360})
    assert [y for y in (300, 400, 500) if instant.forces(y)] == [400]
    assert not instant.inside(400) and instant.latest() == 360
    assert instant.share(400) == 0.0 and inside.share(500) == 0.4
    one_day = entry({"year": 400, "day": 360})
    assert (one_day.start, one_day.end) == (400 * 360 + 359, 401 * 360)
    assert one_day.forces(400) and not one_day.active(500) and one_day.latest() == 400


def test_a_strength_reaches_every_century_its_own_years_touch() -> None:
    longer = entry({"year": 330}, 20, years=100)  # the event 330 to 350, its strength to 430
    assert [y for y in (300, 400, 500, 600) if longer.active(y)] == [400]
    assert [y for y in (300, 400, 500, 600) if longer.reaches(y)] == [400, 500]
    instant = entry({"year": 360}, None, years=60)
    assert [y for y in (300, 400, 500, 600) if instant.reaches(y)] == [400, 500]
    plain = entry({"year": 330}, 20)
    assert [y for y in (300, 400, 500, 600) if plain.reaches(y)] == [400]


# -- strength by share ------------------------------------------------------------------------


STRONG = BASE | {"events": [
    {"id": "event-the-short-campaign", "kind": "custom", "start": {"year": 330},
     "lasts": {"years": 20}, "who": [ATTACKER],
     "effects": [{"lever": "strength", "target": {"role": "a"}, "factor": 1.5, "years": 100}]},
    {"id": "event-the-blessing", "kind": "custom", "start": {"year": 360}, "who": [DEFENDER],
     "effects": [{"lever": "strength", "target": {"role": "b"}, "factor": 0.5, "years": 60}]},
]}


@pytest.fixture(scope="module")
def strong(ground: Ground, tmp_path_factory: pytest.TempPathFactory
           ) -> tuple[Path, dict[int, list[tuple[Identity, float]]]]:
    """The build of ``STRONG`` to 500, with the factors the century's strengths were given,
    by century and kingdom."""
    seen: dict[int, list[tuple[Identity, float]]] = {}
    real = authored.Century.strengths
    real_levers = levers.strengths

    def strengths(self: authored.Century, on: int | None = None) -> Any:
        if on is not None:  # those of one day, for a rising
            return real(self, on)
        got: list[tuple[Identity, float]] = []
        assert self.kingdoms is not None
        ids = list(self.kingdoms.index)

        def record(count: int, factors: list[tuple[int, float]]) -> Any:
            got.extend((ids[k], f) for k, f in factors)
            return real_levers(count, factors)

        with pytest.MonkeyPatch.context() as inner:
            inner.setattr(levers, "strengths", record)
            out = real(self)
        seen[self.year] = sorted(got, key=lambda kf: kf[1])
        return out

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(authored.Century, "strengths", strengths)
        path = built(ground, STRONG, tmp_path_factory.mktemp("inside") / "strong.history", 500)
    return path, seen


def test_a_strength_counts_by_the_share_of_each_century_its_years_cover(
        strong: tuple[Path, dict[int, list[tuple[Identity, float]]]]) -> None:
    path, seen = strong
    assert seen[300] == []
    # The century of 400 is the years 301 to 400. 330 to 430 at 1.5 covers 71 years of it
    # and 29 of 500's; 360 to 420 at 0.5 covers 41 and 19.
    assert [f for _, f in seen[400]] == pytest.approx([0.795, 1.355])
    assert [f for _, f in seen[500]] == pytest.approx([0.905, 1.145])
    assert seen[400][0][0] == seen[500][0][0] and seen[400][1][0] == seen[500][1][0]
    rows = {str(e.id): e for e in read_century(read_build(path), 400).events}
    assert rows["event-the-short-campaign"].start.year == 330
    assert rows["event-the-blessing"].start.year == 360
    for year, shares in ((400, (0.2, 0.0)), (500, (0.0, 0.0))):
        found = fates(path, year)
        for name, share in zip(("event-the-short-campaign", "event-the-blessing"), shares,
                               strict=True):
            fate = found[name]
            assert (fate.fate, fate.notes, fate.share) == (Fate.HONOURED, (), share), (year, name)
            assert fate.fit is not None and fate.fit.score == 1.0
    assert "event-the-short-campaign" not in fates(path, 300)


# -- the dating stage's bounds ----------------------------------------------------------------


def test_a_row_an_entry_caused_starts_in_its_years_unless_another_cause_ends_later() -> None:
    from test_history_dating import (
        GROUND,
        NORTH,
        SEED,
        SETTINGS,
        SOUTH,
        Y,
        dated_events,
        draft,
        event,
    )

    from map_maker.history.domain import placement
    from map_maker.history.pipeline import dating, relations
    from map_maker.history.pipeline.dating import Rows, Undated
    from map_maker.terrain.domain.seeds import stage_seed

    seed = stage_seed(SEED, relations.STAGE)
    freed, broken = event("freed", EventKind.LEFT_OVERLORD), event("bond-broken",
                                                                    EventKind.BECAME_CLIENT)
    cause = event("long-siege", EventKind.UNREST)
    late = event("late-row", EventKind.LEFT_OVERLORD, causes=(cause,))
    war = event("rising-war", EventKind.CONQUEST, ((NORTH, "attacker"), (SOUTH, "defender")))
    alone = {e.id: placement.place(e.id, Y, seed).year for e in (freed, broken)}
    assert alone == {freed.id: 578, broken.id: 516}  # placed by the hash alone
    rows = {relations.STAGE: Rows(events=(freed, broken, cause, late, war))}
    plain = Undated(Y, SEED, rows, (draft(war),), {}, {}, {cause.id: 550}, GROUND, SETTINGS)
    bounded = Undated(Y, SEED, rows, (draft(war),), {}, {}, {cause.id: 550}, GROUND, SETTINGS,
                      latest={freed.id: 530, late.id: 530, war.id: 520},
                      earliest={broken.id: 560})
    before, after = dated_events(dating.date(plain)), dated_events(dating.date(bounded))
    assert before[freed.id].start.year == 578 and 501 <= after[freed.id].start.year <= 530
    assert before[broken.id].start.year == 516 and after[broken.id].start.year >= 560
    # Its other cause ends in 550: that wins, and the entry's fate says so (caused_late).
    assert after[late.id].start.year >= 550
    assert before[war.id].start.year > 520 >= after[war.id].start.year
    plan = dating.date(bounded).plans[war.id]
    assert plan.start <= 521 * SETTINGS.days_per_year - 1


# -- a century stepped alone ------------------------------------------------------------------


def greatest_town(path: Path, year: int) -> Identity:
    """The town of the most people in the snapshot of ``year``."""
    snapshot = read_century(read_build(path), year).snapshot
    keys = snapshot[towns.IDENTITY].tolist()
    return generated_of("town", int(keys[int(snapshot[towns.SIZE].argmax())]))


def test_a_century_stepped_alone_from_the_snapshot_before_is_the_builds(
        ground: Ground, tmp_path: Path) -> None:
    """A ward and a strength whose years cut the century of 400: the century stepped alone
    from the snapshot of 300 makes the same files as the build that ran through."""
    base = built(ground, BASE, tmp_path / "base.history", 300)
    town = str(greatest_town(base, 300))
    doc = BASE | {"deities": [{"id": "deity-the-quiet-lady"}], "events": [
        {"id": "event-the-cut-ward", "kind": "custom", "start": {"year": 350},
         "lasts": {"years": 1000}, "cause": {"kind": "divine", "by": "deity-the-quiet-lady"},
         "effects": [{"lever": "protect", "target": town, "harms": list(HARMS[:7])},
                     {"lever": "size_band", "target": town, "least": 1, "most": 5000}]},
        {"id": "event-the-cut-strength", "kind": "custom", "start": {"year": 330},
         "lasts": {"years": 40}, "who": [ATTACKER],
         "effects": [{"lever": "strength", "target": {"role": "a"}, "factor": 2.0}]}]}
    whole = built(ground, doc, tmp_path / "whole.history", 400)
    made = scenario(doc)
    alone = continue_from(whole, 300, ground, made, step.Step(World.of(ground, made)), 400,
                          resolved=encode_scenario(made), seed=made.seed,
                          destination=tmp_path / "alone.history")
    folder = Path("centuries") / "0400"
    names = sorted(p.name for p in (whole / folder).iterdir())
    assert names == sorted(p.name for p in (alone / folder).iterdir())
    for name in names:
        assert (whole / folder / name).read_bytes() == (alone / folder / name).read_bytes(), name
    found = fates(whole, 400)
    assert found["event-the-cut-ward"].share == 0.51
    assert found["event-the-cut-strength"].share == 0.4


# -- wards against troubles -------------------------------------------------------------------

# Found on the synthetic world's build of BASE: the pestilences of 217 and 266 reach the
# market area of the greatest town of 200; the droughts of 347 (98 years) and 454 (142
# years) reach the market area of a town of the south. The tests assert these premises.
PEST_TOWN = "town-em189w269m6n"
DRY_TOWN = "town-j8qkfpw8sezj"


def ward(name: str, town: str, start: int, years: int, harms: list[str]) -> dict[str, Any]:
    return {"id": f"event-{name}", "kind": "custom", "start": {"year": start},
            "lasts": {"years": years}, "cause": {"kind": "divine", "by": "deity-the-quiet-lady"},
            "effects": [{"lever": "protect", "target": town, "harms": harms}]}


@pytest.fixture(scope="module")
def warded(ground: Ground, tmp_path_factory: pytest.TempPathFactory
           ) -> tuple[Path, dict[int, Any]]:
    """Wards whose years cut centuries, built to 600, with what the people step met in
    each century: the troubles as they were and as the wards left them, what was turned
    away, and the market areas."""
    from map_maker.history.pipeline import wards

    met: dict[int, Any] = {}
    real = wards.spare_troubles

    def spare(troubles: Any, found: Any, areas: Any, year: int) -> Any:
        out = real(troubles, found, areas, year)
        met[year] = ({t.id: t for t in troubles}, out[0], out[1],
                     {town: set(area.nodes.tolist()) for town, area in areas.items()})
        return out

    doc = BASE | {"deities": [{"id": "deity-the-quiet-lady"}], "events": [
        ward("the-late-ward", PEST_TOWN, 240, 1000, ["pestilence"]),
        ward("the-dry-ward", DRY_TOWN, 348, 107, ["drought"])]}
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(wards, "spare_troubles", spare)
        path = built(ground, doc, tmp_path_factory.mktemp("inside") / "warded.history", 600)
    return path, met


def trouble_of(path: Path, year: int, kind: EventKind, start: int) -> Any:
    return next(e for e in read_century(read_build(path), year).events
                if e.kind is kind and e.start.year == start)


def test_a_ward_turns_away_a_pestilence_that_starts_in_its_years_and_no_earlier(
        warded: tuple[Path, dict[int, Any]]) -> None:
    path, met = warded
    town = Identity.parse(PEST_TOWN)
    early = trouble_of(path, 300, EventKind.PESTILENCE, 217)
    late = trouble_of(path, 300, EventKind.PESTILENCE, 266)
    given, kept, turned, areas = met[300]
    area = areas[town]
    left = {t.id: area & set(t.nodes.tolist()) for t in kept if not t.lean}
    for row in (early, late):  # both reach the town's market area
        assert area & set(given[row.id].nodes.tolist()), row.start
    # Before the ward's start in 240 the pestilence kills there and names the town ...
    assert left[early.id]
    assert any(f.lever is Lever.PEOPLE and f.target == town for f in early.effects)
    # ... after it, it is turned away.
    assert not left[late.id]
    assert not any(f.target == town for f in late.effects)
    assert [(t.town, t.cause) for t in turned] == [(town, late.id)]
    rows = read_century(read_build(path), 300).events
    spared = [e for e in rows if e.kind is EventKind.SPARED and e.who[0].id == town]
    assert [e.caused_by for e in spared] == [(late.id, Identity.parse("event-the-late-ward"))]
    assert spared[0].start == late.start
    fate = fates(path, 300)["event-the-late-ward"]
    assert (fate.fate, fate.notes, fate.share) == (Fate.HONOURED, (), 0.61)
    assert fate.fit is not None and fate.fit.score == 0.5  # one harm turned away


def test_a_ward_takes_its_days_out_of_every_drought_of_its_town(
        warded: tuple[Path, dict[int, Any]]) -> None:
    path, met = warded
    town, the_ward = Identity.parse(DRY_TOWN), Identity.parse("event-the-dry-ward")
    under = trouble_of(path, 400, EventKind.DROUGHT, 347)  # lifts by 475: under way at 348
    inside = trouble_of(path, 500, EventKind.DROUGHT, 454)  # acts until 626, past 455
    first, after = 348 * 360, 455 * 360  # the ward's days
    started = inside.start.year * 360 + inside.start.day - 1
    assert first < started < after
    turned_of = {under.id: ((first, after),), inside.id: ((started, after),)}
    for year, ids in ((400, (under.id,)), (500, (under.id, inside.id))):
        given, kept, turned, areas = met[year]
        assert {t.cause: (t.town, t.by, t.at) for t in turned} == {
            cause: (town, (the_ward,), date_of(turned_of[cause][0][0], 360)) for cause in ids}
        for cause in ids:
            parts = {t.turned: set(t.nodes.tolist()) for t in kept if t.id == cause}
            reached = areas[town] & set(given[cause].nodes.tolist())
            assert reached and parts == {turned_of[cause]: reached,
                                         (): set(given[cause].nodes.tolist()) - reached}
        fate = fates(path, year)["event-the-dry-ward"]
        assert (fate.fate, fate.notes) == (Fate.HONOURED, ()), year
        assert fate.fit is not None and fate.fit.score == {400: 0.5, 500: 0.3333}[year]
    # Each has one row, on the first day the ward held; after its years the ward acts no
    # more, and the drought of 454 is whole again.
    dated = {400: [((under.id, the_ward), 348, 1)],
             500: [((inside.id, the_ward), inside.start.year, inside.start.day)], 600: []}
    for year, rows in dated.items():
        assert [(e.caused_by, e.start.year, e.start.day)
                for e in read_century(read_build(path), year).events
                if e.kind is EventKind.SPARED and e.who[0].id == town] == rows, year
    assert "event-the-dry-ward" not in fates(path, 600)
    assert town not in met[600][3]


# -- states held for some years: a relation, a court, a band ----------------------------------

BIG, SMALL = "town-em189w269m6n", "town-5cgab258wnnt"  # the two greatest towns of 200
STATES = BASE | {"overrides": [
    # Clients about the attacker's heart rise in the century of 400 (its last year, 400,
    # lies in the override's years).
    {"set": {"REVOLT": 1.0, "REVOLT_KM": [0, 1]}, "from": 301, "until": 401,
     "scope": {"circle": {"lon": WAR[1][0], "lat": WAR[1][1], "km": 300}}}],
    "events": [
    {"id": "event-the-bond", "kind": "custom", "start": {"year": 230}, "lasts": {"years": 160},
     "who": [ATTACKER, DEFENDER],
     "effects": [{"lever": "relation", "target": {"role": "a"}, "relation": "client",
                  "with": "b"}]},
    {"id": "event-the-quarrel", "kind": "custom", "start": {"year": 420},
     "lasts": {"years": 40}, "who": [ATTACKER, DEFENDER],
     "effects": [{"lever": "relation", "target": {"role": "a"}, "relation": "hostile",
                  "with": "b"}]},
    {"id": "event-the-court-turns", "kind": "court_converted", "start": {"year": 245},
     "lasts": {"years": 145},
     "who": [{"role": "court", "select": {"holds": {"lon": -77.0, "lat": -5.64}}},
             {"role": "faith", "id": "faith-the-dawn"}]},
    {"id": "event-the-brief-turn", "kind": "court_converted", "start": {"year": 420},
     "lasts": {"years": 40},
     "who": [{"role": "court", "select": {"holds": {"lon": WAR[0][0], "lat": WAR[0][1]}}},
             {"role": "faith", "id": "faith-the-dawn"}]},
    {"id": "event-the-band", "kind": "custom", "start": {"year": 230}, "lasts": {"years": 160},
     "effects": [{"lever": "size_band", "target": BIG, "least": 1, "most": 2000}]},
    {"id": "event-the-brief-band", "kind": "custom", "start": {"year": 420},
     "lasts": {"years": 40},
     "effects": [{"lever": "size_band", "target": SMALL, "least": 1, "most": 2000}]},
    {"id": "event-the-rising", "kind": "client_rose", "start": {"year": 320},
     "lasts": {"years": 20}, "where": {"lon": -86.02, "lat": -14.04, "km": 600},
     "outcome": {"winner": "client"}},
]}


@pytest.fixture(scope="module")
def states(ground: Ground, tmp_path_factory: pytest.TempPathFactory
           ) -> tuple[Path, dict[int, Any]]:
    """The build of ``STATES`` to 500, with the bands each century applied."""
    banded: dict[int, Any] = {}
    real = authored.Century.bands

    def bands(self: authored.Century, town_ids: Any) -> Any:
        out = real(self, town_ids)
        banded[self.year] = None if out is None else {
            str(t): (float(out[0][n]), float(out[1][n])) for n, t in enumerate(town_ids)
            if out[0][n] > 0 or out[1][n] < float("inf")}
        return out

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(authored.Century, "bands", bands)
        path = built(ground, STATES, tmp_path_factory.mktemp("inside") / "states.history", 500)
    return path, banded


def kingdom_table(path: Path, year: int) -> tuple[list[Identity], Any]:
    columns = read_century(read_build(path), year).snapshot.tables["kingdom"].columns
    ids = [generated_of("kingdom", int(k)) for k in columns["identity"].tolist()]
    return ids, columns


def size_of(path: Path, year: int, town: str) -> float:
    snapshot = read_century(read_build(path), year).snapshot
    keys = snapshot[towns.IDENTITY].tolist()
    return float(snapshot[towns.SIZE][keys.index(key_number(Identity.parse(town)))])


def test_a_relation_holds_on_the_last_days_of_its_years_and_the_rules_change_it_after(
        states: tuple[Path, dict[int, Any]]) -> None:
    path, _ = states
    a, b = Identity.parse("kingdom-kj9z8e2cjnw6"), Identity.parse("kingdom-gc0nj4ska8gx")
    bond = Identity.parse("event-the-bond")
    ids, columns = kingdom_table(path, 300)  # forced on the last day of 300
    assert ids[int(columns["lord"][ids.index(a)])] == b
    made = [e for e in read_century(read_build(path), 300).events
            if e.kind is EventKind.BECAME_CLIENT and bond in e.caused_by]
    assert [(e.who[0].id, e.who[1].id) for e in made] == [(a, b)]
    assert 230 <= made[0].start.year <= 300
    # In 400 its years end in 390, before the century's last day: the rules decide, the
    # client rises, and its leaving starts no earlier than the bond's end.
    rows = {e.id: e for e in read_century(read_build(path), 400).events}
    [left] = [e for e in rows.values() if e.kind is EventKind.LEFT_OVERLORD
              and {p.id for p in e.who} == {a, b}]
    [rising] = [rows[c] for c in left.caused_by]
    assert rising.kind is EventKind.CLIENT_ROSE and rising.start.year == 386
    assert left.start.year == 390  # its war ended in 386: the bond's end decided
    ids, columns = kingdom_table(path, 400)
    assert int(columns["lord"][ids.index(a)]) == -1
    for year, share in ((300, 0.71), (400, 0.89)):
        fate = fates(path, year)["event-the-bond"]
        assert (fate.fate, fate.notes, fate.share) == (Fate.HONOURED, (), share), year


def test_a_relation_court_and_band_inside_one_century_leave_its_snapshot(
        ground: Ground, tmp_path: Path, states: tuple[Path, dict[int, Any]]) -> None:
    """The quarrel, the brief turn and the brief band of 420 to 460: the snapshot of 500 is
    the one the scenario makes without them."""
    path, banded = states
    b = Identity.parse("kingdom-gc0nj4ska8gx")
    brief = {"event-the-quarrel", "event-the-brief-turn", "event-the-brief-band"}
    without = built(ground, STATES | {"events": [e for e in STATES["events"]
                                                 if e["id"] not in brief]},
                    tmp_path / "without.history", 500)
    folder = Path("centuries") / "0500"
    for name in ("state.npz", "roads.npz"):
        assert (path / folder / name).read_bytes() == (without / folder / name).read_bytes(), name
    ids, columns = kingdom_table(path, 500)
    assert int(columns["creed"][ids.index(b)]) == 0  # its court holds the old ways again
    assert banded[500] is None and size_of(path, 500, SMALL) > 2000.0
    creeds = [(f.op.value, str(f.o), f.at.year) for f in read_century(read_build(path), 500).facts
              if f.s == b and f.p is Predicate.CREED]
    assert creeds == [("set", "faith-the-dawn", 420), ("end", "faith-the-dawn", 460)]
    for name in sorted(brief):
        fate = fates(path, 500)[name]
        assert fate.share == 0.4, name
        if name == "event-the-brief-band":
            [note] = fate.notes
            assert fate.fate is Fate.NOT_REACHED and note.code is Code.FOUND_NOTHING
            assert "run to 459" in note.text
        else:
            assert (fate.fate, fate.notes) == (Fate.HONOURED, ()), name


def test_a_band_holds_the_snapshots_of_the_last_days_it_holds(
        states: tuple[Path, dict[int, Any]]) -> None:
    path, banded = states
    assert banded[300] is not None and banded[300][BIG] == (1.0, 2000.0)
    assert size_of(path, 300, BIG) <= 2000.0
    assert banded[400] is None  # its years end in 390: no band in 400
    assert size_of(path, 400, BIG) > 2000.0
    for year, share in ((300, 0.71), (400, 0.89)):
        fate = fates(path, year)["event-the-band"]
        assert (fate.fate, fate.notes, fate.share) == (Fate.HONOURED, (), share), year


def test_only_the_band_that_sets_the_snapshot_says_it_held_the_size(
        ground: Ground, tmp_path: Path) -> None:
    """The band of 230 to 390 ends in the century of 400; one from 395 holds its last day
    and sets the snapshot: only that one held the town's size."""
    first = {"id": "event-the-band", "kind": "custom", "start": {"year": 230},
             "lasts": {"years": 160},
             "effects": [{"lever": "size_band", "target": BIG, "least": 1, "most": 2000}]}
    second = {"id": "event-the-later-band", "kind": "custom", "start": {"year": 395},
              "lasts": {"years": 100},
              "effects": [{"lever": "size_band", "target": BIG, "least": 1, "most": 1000}]}
    alone = built(ground, BASE | {"events": [first]}, tmp_path / "alone.history", 400)
    both = built(ground, BASE | {"events": [first, second]}, tmp_path / "both.history", 400)
    assert size_of(alone, 400, BIG) > 1000.0  # without the second band
    assert size_of(both, 400, BIG) == 1000.0
    quiet = "The rules brought no listed harm on its town this century."
    for path in (alone, both):
        fit = fates(path, 400)["event-the-band"].fit
        assert fit is not None and fit.text == quiet, path.name
    fit = fates(both, 400)["event-the-later-band"].fit
    assert fit is not None and fit.text.startswith(f"{quiet} Its band held the town's size: ")


def test_the_rows_a_rising_causes_are_dated_in_its_years(
        states: tuple[Path, dict[int, Any]]) -> None:
    path, _ = states
    rising = Identity.parse("event-the-rising")
    rows = [e for e in read_century(read_build(path), 400).events if rising in e.caused_by]
    assert {e.kind for e in rows} == {EventKind.CLIENT_ROSE, EventKind.LEFT_OVERLORD}
    assert all(320 <= e.start.year <= 339 for e in rows)
    ids, columns = kingdom_table(path, 400)
    freed = {e.who[0].id for e in rows if e.kind is EventKind.LEFT_OVERLORD}
    assert freed and all(int(columns["lord"][ids.index(k)]) == -1 for k in freed)
    fate = fates(path, 400)["event-the-rising"]
    assert (fate.fate, fate.notes, fate.share) == (Fate.HONOURED, (), 0.2)


def test_a_court_holds_its_faith_on_the_last_days_of_its_years_and_the_rules_change_it_after(
        ground: Ground, tmp_path: Path) -> None:
    """A court held in the dawn from 290 until 395; the dusk is founded in its seat in 380
    and converts it. The conversion starts no earlier than the court's years end: without
    that bound the dating stage places it in 390."""
    from test_history_authored import FAITH

    seat = {"lon": -77.0, "lat": -5.64}
    doc = BASE | {"faiths": [FAITH, {"id": "faith-the-dusk", "founded": 380, "place": seat}],
                  "events": [
        {"id": "event-the-held-court", "kind": "court_converted", "start": {"year": 290},
         "lasts": {"years": 105},
         "who": [{"role": "court", "select": {"holds": seat}},
                 {"role": "faith", "id": "faith-the-dawn"}]}]}
    path = built(ground, doc, tmp_path / "court.history", 400)
    held = next(e for e in read_century(read_build(path), 300).events
                if e.id == Identity.parse("event-the-held-court"))
    court = next(p.id for p in held.who if p.role == "court")
    ids, columns = kingdom_table(path, 300)
    assert int(columns["creed"][ids.index(court)]) == 1  # the dawn on the last day of 300
    rows = {e.id: e for e in read_century(read_build(path), 400).events}
    [turned] = [e for e in rows.values() if e.kind is EventKind.COURT_CONVERTED
                and any(p.id == court and p.role == "court" for p in e.who)]
    [founding] = [rows[c] for c in turned.caused_by]
    assert founding.kind is EventKind.FAITH_FOUNDED and founding.start.year == 380
    assert {p.role: str(p.id) for p in turned.who} == {
        "court": str(court), "faith": "faith-the-dusk", "former_faith": "faith-the-dawn"}
    assert turned.start.year >= 395  # its cause is of 380: the court's years decided
    ids, columns = kingdom_table(path, 400)
    assert int(columns["creed"][ids.index(court)]) == 2
    for year, share in ((300, 0.11), (400, 0.94)):
        fate = fates(path, year)["event-the-held-court"]
        assert (fate.fate, fate.notes, fate.share) == (Fate.HONOURED, (), share), year
