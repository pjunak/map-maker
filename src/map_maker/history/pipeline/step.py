"""One century of a history (LW-B9): every stage in its order, the causes between them
and the snapshot at the century's end.

``century(previous, world, scenario, year)`` runs the stages of one century from the
snapshot of the century before (``Previous`` reads it by name) in the order of the
research prototype's ``run()`` and keeps every result in a ``Work``. The rules write their
rows undated, at the century's year with precision ``century`` (only the schedule of
troubles dates its own); the ``dating`` stage dates them in causal order and keeps the
plan of each war (LW-B9b). It runs twice (LW-R8): over the rows the century has once its
wars, raids and plunder are drawn, so that what they did to a town has its day before the
towns grow; and over all rows at the end, where those of the first run keep their dates.
Before each run ``causes`` links the rows of one stage to the rows of another that caused
them: the results of the century's wars, the houses that begin and fall with their
kingdoms, the kingdoms a union took; it says which rows share a date and which years the
rules drew. Before the last run come the snapshot and the facts of state (who holds what)
from the snapshot before and the snapshot after (LW-B10).

Authored entries (LW-E1, ``authored.Century``) enter where the rules leave room: the
people and harvest levers in the people step, overrides of ``DIVISION`` after the river
towns, unions set by hand in the merge, the forced risings and relations and the strength
of kingdoms in the final relations, belief and the courts converted by hand in the faith of
courts, the wars of unification in the wars, the per-kingdom settings of yielding and
absorbing. An authored event's row keeps its own date and is written in the century of its
start; the rows it causes name it and are dated after its start.

Wards (LW-E2, ``wards.Wards``) are read where a harm falls on a town: troubles in its market
area before the people step, raids, the sacks of wars, plunder, the conqueror's storm and the
size of towns. What they turned away is written as ``spared`` events before the authored
rows, and the century records the algorithm of wards.

The fates of the scenario's entries (LW-R5, ``fates.Ledger``) are kept in every century of
a scenario with entries: the overrides tell the ledger where a rule read a setting they
set, the authored entries what they claimed and what the century made of them; once the
century is dated, the notes that need its dates are added and the rows written.

A century in which no town site is placed or no kingdom settled keeps the state it
received: its snapshot is the one before with the century's people, and nothing that
happened in a century is carried from the one before; it honours only authored people and
harvest.

Each value of a century is set once (LW-R11): every member of ``Work``, and every member
of the plan (``authored.Century``) that a block of the step writes, is written once and
has no default. A read before the write raises ``AttributeError``, a second write
``StepError``, and an array written as a member is read-only, so no stage can read what a
later stage writes or change what an earlier one read. A value that changes in the
century has a name for each state: ``rows`` as the stages gather them, ``linked`` with
the causes between stages, ``dated`` once the dating stage has dated them. The test of
the step's order holds the table of which block writes what.

``Step`` holds the world and is the step of ``application/build.py``.
"""

import time
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from typing import Any, ClassVar

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.dates import first_day
from map_maker.history.domain.fates import FateRow
from map_maker.history.domain.ground import Ground
from map_maker.history.domain.ids import Identity, generated_of
from map_maker.history.domain.record import (
    ENDS,
    EntityKind,
    Event,
    EventKind,
    Fact,
    Lever,
    Predicate,
    refuse_own_importance,
)
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.state import (
    CENTURY_YEARS,
    Century,
    Column,
    Snapshot,
    check_century,
)
from map_maker.history.pipeline import (
    authored,
    capacity,
    courts,
    dating,
    division,
    falls,
    fates,
    houses,
    kingdoms,
    lineage,
    marches,
    markets,
    people,
    plunder,
    potential,
    raids,
    relations,
    risings,
    state_facts,
    strongholds,
    towns,
    travel,
    troubles,
    unions,
    wards,
)
from map_maker.history.pipeline import faith as faiths
from map_maker.history.pipeline.authored import StepError as StepError  # the step's refusal
from map_maker.history.pipeline.dating import Rows
from map_maker.history.pipeline.draws import Draws, HashDraws
from map_maker.history.pipeline.spans import Plan, SpanSettings, Spot
from map_maker.history.pipeline.world import World, settings_at
from map_maker.terrain.domain.seeds import stage_seed
from map_maker.terrain.pipeline.control import CancellationToken, check_cancelled

type B = NDArray[np.bool_]
type I8 = NDArray[np.int8]
type I32 = NDArray[np.int32]
type I64 = NDArray[np.int64]
type U64 = NDArray[np.uint64]
type F64 = NDArray[np.float64]
type Timings = Callable[[str, float], None]

STAGE = "history.step"
ALGORITHM = "step@4"

# Every stage whose rule can change a century, with its algorithm.
ALGORITHMS: Mapping[str, str] = {
    capacity.STAGE: capacity.ALGORITHM, travel.STAGE: travel.ALGORITHM,
    people.STAGE: people.ALGORITHM, troubles.STAGE: troubles.ALGORITHM,
    towns.SITES_STAGE: towns.SITES_ALGORITHM, division.STAGE: division.ALGORITHM,
    potential.STAGE: potential.ALGORITHM, kingdoms.STAGE: kingdoms.ALGORITHM,
    unions.STAGE: unions.ALGORITHM, falls.STAGE: falls.ALGORITHM,
    lineage.STAGE: lineage.ALGORITHM, relations.STAGE: relations.ALGORITHM,
    faiths.COURT_STAGE: faiths.COURT_ALGORITHM, houses.STAGE: houses.ALGORITHM,
    risings.STAGE: risings.ALGORITHM, houses.SEAT_STAGE: houses.SEAT_ALGORITHM,
    marches.STAGE: marches.ALGORITHM, raids.STAGE: raids.ALGORITHM,
    strongholds.STAGE: strongholds.ALGORITHM, plunder.STAGE: plunder.ALGORITHM,
    towns.TOWNS_STAGE: towns.TOWNS_ALGORITHM, towns.ROADS_STAGE: towns.ROADS_ALGORITHM,
    faiths.LAND_STAGE: faiths.LAND_ALGORITHM, STAGE: ALGORITHM,
    state_facts.STAGE: state_facts.ALGORITHM, dating.STAGE: dating.ALGORITHM,
    authored.STAGE: authored.ALGORITHM, fates.STAGE: fates.ALGORITHM,
}
# The stages of a century without kingdoms: people and the schedule of troubles.
EMPTY_STAGES = (capacity.STAGE, travel.STAGE, people.STAGE, troubles.STAGE, STAGE,
                fates.STAGE)
# The stages that run only with faiths.
FAITH_STAGES = frozenset({faiths.COURT_STAGE, faiths.LAND_STAGE})
# Columns that tell what happened in a century, cleared when nothing did.
HAPPENED: tuple[Column[Any], ...] = (
    towns.FLAGS, towns.WHY, towns.PLUNDERED, raids.GATE, raids.HELD, courts.MOVED_IN,
)


# -- the century before --------------------------------------------------------------------


def _optional[S: np.generic](snapshot: Snapshot, column: Column[S]) -> NDArray[S] | None:
    return snapshot[column] if snapshot.has(column) else None


@dataclass(frozen=True, eq=False)
class Previous:
    """What the stages read of the snapshot of the century before, by name. Before the
    first century every per-place array is -1, 0 or false and every per-kingdom array
    empty."""

    snapshot: Snapshot
    own: I64  # the kingdom of each place, -1 nobody's
    people: F64
    ever: B
    divided: B | None
    count: int  # kingdoms
    ids: tuple[Identity, ...]
    identity: U64
    hearts: I64
    power: F64
    lord: I64
    crown: I64
    code: I8
    capital: I64
    creed: I64 | None
    held: I32 | None
    towns: towns.TownTable | None
    deserted: towns.DesertedSites
    houses: houses.HouseTable | None
    unions: unions.UnionTable
    strongholds: strongholds.Strongholds
    faith: faiths.FaithState
    before: relations.Before | None
    march_before: marches.Before
    stronghold_spots: tuple[Spot, ...]

    @classmethod
    def of(cls, snapshot: Snapshot, world: World) -> Previous:
        size = world.size
        kingdom = _optional(snapshot, kingdoms.KINGDOM_OF)
        own = np.full(size, -1, np.int64) if kingdom is None else kingdom.astype(np.int64)
        held_people = _optional(snapshot, people.PEOPLE)
        ever = _optional(snapshot, lineage.EVER_RULED)
        identity = _optional(snapshot, lineage.IDENTITY)
        identity = np.zeros(0, np.uint64) if identity is None else identity
        ids = tuple(generated_of(EntityKind.KINGDOM, int(n)) for n in identity.tolist())
        count = len(ids)

        def per_kingdom[S: np.generic](column: Column[S], dtype: type[S]) -> NDArray[S]:
            values = _optional(snapshot, column)
            return np.zeros(0, dtype) if values is None else values.astype(dtype)

        hearts = per_kingdom(kingdoms.HEART, np.int64)
        power = per_kingdom(relations.POWER, np.float64)
        lord = per_kingdom(relations.LORD, np.int64)
        crown = per_kingdom(relations.CROWN, np.int64)
        code = _optional(snapshot, relations.CODE)
        code = np.zeros((0, 0), np.int8) if code is None else code
        capital = per_kingdom(courts.CAPITAL, np.int64)
        creed = faiths.creeds_of(snapshot)
        stand = strongholds.Strongholds.of(snapshot)
        spots = tuple(
            Spot(strongholds.stronghold_identity(float(world.lon[n]), float(world.lat[n]), b), n)
            for n, b in zip(stand.node.tolist(), stand.built.tolist(), strict=True)
        )
        return cls(
            snapshot=snapshot, own=own,
            people=np.zeros(size) if held_people is None else held_people.astype(np.float64),
            ever=np.zeros(size, bool) if ever is None else ever.astype(bool),
            divided=division.carried(snapshot), count=count, ids=ids, identity=identity,
            hearts=hearts, power=power, lord=lord, crown=crown, code=code, capital=capital,
            creed=creed, held=_optional(snapshot, unions.HELD),
            towns=towns.TownTable.of(snapshot), deserted=towns.DesertedSites.of(snapshot),
            houses=houses.HouseTable.of(snapshot), unions=unions.UnionTable.of(snapshot),
            strongholds=stand,
            faith=faiths.FaithState.of(snapshot, size, world.book),
            before=relations.Before.of(snapshot, ids),
            march_before=marches.Before(
                own, hearts, power, crown, lord, code, capital,
                np.zeros(0, np.int64) if creed is None else creed,
            ),
            stronghold_spots=spots,
        )


# -- the work of a century --------------------------------------------------------------------


@dataclass(frozen=True, eq=False)
class Given:
    """What the reference harness hands a century in place of a stage's own work: the
    people and the fewest people of the century (the prototype read them from another
    run) and the potentials."""

    people: F64 | None = None
    low: F64 | None = None
    potentials: potential.Potentials | None = None


def events(rows: Mapping[str, Rows]) -> tuple[Event, ...]:
    """The events of rows by stage, in the order of the stages."""
    return tuple(e for written in rows.values() for e in written.events)


@dataclass(eq=False)
class Work:
    """Everything one century made: each call's result, the rows of each stage as the
    stages gathered them (``rows``), with their causes (``linked``) and dated (``dated``),
    the causes between stages, the plan of each war and the snapshot.

    Each member is written once in a century and has no default (``authored.write_once``):
    until a block writes it, it does not exist. A member is None where its stage ran
    with nothing to give (``court`` without faiths, ``bond`` without an overlord to keep);
    on the path without kingdoms the stages that do not run write nothing. A dict stored
    is a read-only copy, except the containers of ``GATHERING``, whose keys several stages
    add."""

    year: int
    settings: Any
    previous: Previous
    people: people.Century
    plan: authored.Century | None
    ward: wards.Wards | None
    ledger: fates.Ledger | None
    spared_troubles: tuple[wards.Turned, ...]  # what a ward turned away in the people step
    empty: bool = field(init=False)
    sites: towns.Sites = field(init=False)
    town_ids: tuple[Identity, ...] = field(init=False)
    old: B = field(init=False)
    rivers: B = field(init=False)  # land disposed to division by its river towns, carried
    divided: B = field(init=False)  # the same once authored overrides set land by hand
    potentials: potential.Potentials = field(init=False)
    ruled: potential.RuleGraph = field(init=False)
    settled: kingdoms.Settled = field(init=False)
    pins: tuple[unions.Pin, ...] = field(init=False)
    steer: risings.Steer | None = field(init=False)  # what entries set for the provinces' risings
    merger: unions.Merger = field(init=False)
    fallen: falls.Fallen = field(init=False)
    link: lineage.Link = field(init=False)
    kingdoms: lineage.Record = field(init=False)
    ids: tuple[Identity, ...] = field(init=False)
    ever: B = field(init=False)
    realm: courts.Realm = field(init=False)
    rows: dict[str, Rows] = field(init=False)  # made by the lineage, gathered from the stages
    borders: relations.Borders = field(init=False)
    power: F64 = field(init=False)
    plain: relations.Standing = field(init=False)
    authored_rows: dict[Identity, Event] = field(init=False)
    unified: dict[int, Event] = field(init=False)
    court: faiths.CourtFaiths | None = field(init=False)
    court_record: faiths.Record | None = field(init=False)
    ruling: houses.Houses = field(init=False)
    provinces: risings.ProvinceRows = field(init=False)
    bond: I64 | None = field(init=False)
    risen: risings.RisenClients = field(init=False)
    clients: risings.SettledClients = field(init=False)
    client_rows: risings.ClientRows = field(init=False)
    authored_causes: dict[Identity, list[Identity]] = field(init=False)
    relations: relations.Record = field(init=False)
    seat: houses.HouseSeat = field(init=False)
    unified_clients: Mapping[tuple[int, int], Event] = field(init=False)
    holy: tuple[faiths.HolyWar, ...] = field(init=False)
    holy_record: faiths.Record | None = field(init=False)
    others: marches.Others = field(init=False)
    wars: marches.Wars = field(init=False)
    cap_town: I64 = field(init=False)
    worth: F64 = field(init=False)
    raided: raids.Raided = field(init=False)
    shock: F64 = field(init=False)
    harm: towns.Harm = field(init=False)
    grown: towns.Grown = field(init=False)
    spared: tuple[wards.Turned, ...] = field(init=False)  # the troubles', wars', ... towns'
    plundered: plunder.Plundered = field(init=False)
    storms: frozenset[Identity] = field(init=False)  # the sacks a conqueror's storm added
    roads: towns.Roads = field(init=False)
    after: unions.After = field(init=False)
    fixed: dict[Identity, int] = field(init=False)
    land: faiths.LandFaiths | None = field(init=False)
    results: dict[Identity, tuple[Identity, ...]] = field(init=False)
    same_date: dict[Identity, Identity] = field(init=False)
    linked: dict[str, Rows] = field(init=False)  # the rows with the causes between stages
    columns: Mapping[Column[Any], NDArray[Any]] = field(init=False)
    snapshot: Snapshot = field(init=False)
    dated: Mapping[str, Rows] = field(init=False)  # the rows dated
    plans: Mapping[Identity, Plan] = field(init=False)
    fates: tuple[FateRow, ...] = field(init=False)

    GATHERING: ClassVar[frozenset[str]] = frozenset((
        "rows", "linked", "fixed", "results", "same_date", "authored_rows", "authored_causes",
        "unified"))

    def __setattr__(self, name: str, value: object) -> None:
        authored.write_once(self, "work", name, value, self.GATHERING)

    def events(self) -> tuple[Event, ...]:
        """The century's events, dated."""
        return events(self.dated)

    def century(self) -> Century:
        """The century as the build stores it, with the algorithms of the stages that
        ran."""
        stages = EMPTY_STAGES if self.empty else tuple(
            stage for stage in ALGORITHMS
            if self.settings.faith.faith or stage not in FAITH_STAGES)
        algorithms = {stage: ALGORITHMS[stage] for stage in stages}
        if self.ward is not None:
            algorithms[wards.STAGE] = wards.ALGORITHM
        return Century(
            self.snapshot,
            tuple(e for rows in self.dated.values() for e in rows.entities),
            self.events(),
            tuple(f for rows in self.dated.values() for f in rows.facts),
            algorithms,
            self.fates,
        )


class _Clock:
    """Each stage's seconds, to an optional callback, and cancellation between stages."""

    def __init__(self, timings: Timings | None, cancellation: CancellationToken | None) -> None:
        self.timings = timings
        self.cancellation = cancellation
        self.stage = ""
        self.start = time.perf_counter()

    def __call__(self, stage: str) -> None:
        now = time.perf_counter()
        if self.stage and self.timings is not None:
            self.timings(self.stage, now - self.start)
        check_cancelled(self.cancellation)
        self.stage, self.start = stage, now

    def done(self) -> None:
        self("")


# -- one century ------------------------------------------------------------------------------


def century(
    previous: Snapshot,
    world: World,
    scenario: Scenario,
    year: int,
    *,
    draws: Callable[[str], Draws] | None = None,
    given: Given | None = None,
    cancellation: CancellationToken | None = None,
    timings: Timings | None = None,
) -> Work:
    """Every stage of the century ``year`` from the snapshot of the century before.

    ``draws`` gives each stage's draws by its identifier (by default ``HashDraws`` of its
    stage seed); ``given`` hands in what the reference harness takes from the prototype;
    ``timings`` is told each stage's seconds.
    """
    check_century(year)
    if previous.year != year - CENTURY_YEARS:
        raise ValueError(f"The century of {year} steps from {year - CENTURY_YEARS}, not from "
                         f"the snapshot of {previous.year}.")
    if world.scenario is not scenario and world.scenario != scenario:
        raise ValueError("The world was made for another scenario.")
    clock = _Clock(timings, cancellation)

    def stage_draws(stage: str) -> Draws:
        if draws is not None:
            return draws(stage)
        return HashDraws(stage_seed(scenario.seed, stage))

    settings = settings_at(scenario, year)
    with_faith = settings.faith.faith
    days = scenario.calendar.days_per_year
    prev = Previous.of(previous, world)
    size = world.size
    found = authored.entries(scenario)
    ledger = fates.Ledger.of(scenario, year, (e for e in found if e.reaches(year)))
    plan = (authored.Century.of(scenario, year, world.radius_km, previous, found, ledger)
            if authored.applies(scenario) else None)
    ward = None if plan is None else _wards(plan.active, days) or None

    clock(people.STAGE)
    acting: tuple[troubles.Trouble, ...] = ()  # as the people step met them
    spared_troubles: tuple[wards.Turned, ...] = ()
    if given is not None and given.people is not None:
        low = given.people if given.low is None else given.low
        peak_before = _optional(previous, people.PEAK)
        peak = given.people if peak_before is None else np.maximum(given.people, peak_before)
        grown_people = people.Century(given.people, low, peak, {})
    else:
        acting = world.acting(year)
        if ward is not None and ward.troubles and prev.towns is not None:
            areas = wards.market_areas(world.trade, prev.towns.node, previous[towns.IDENTITY],
                                       prev.towns.founded,
                                       {w.town for w in ward.wards if w.harms & ward.troubles})
            acting, spared_troubles = wards.spare_troubles(acting, _wards(found, days), areas,
                                                           year)
        grown_people = people.step(
            previous, world.settlement, acting, year, settings.people,
            world.people_levers.acting((year - CENTURY_YEARS + 1) * days, (year + 1) * days),
            days)
    work = Work(year, settings, prev, grown_people, plan, ward=ward, ledger=ledger,
                spared_troubles=spared_troubles)

    clock(towns.SITES_STAGE)
    sites = towns.place_sites(year, grown_people.people, world.trade, prev.towns, prev.deserted)
    work.sites = sites
    work.town_ids = towns.town_ids(world.trade, sites.node, sites.founded)
    work.old = (prev.towns.index(sites.node, size) >= 0 if prev.towns is not None
                else np.zeros(len(sites.node), bool))
    if plan is not None:
        plan.towns = dict(zip(work.town_ids, sites.node.tolist(), strict=True))

    settled: kingdoms.Settled | None = None
    if len(sites.node):
        clock(division.STAGE)
        work.rivers = division.divided(year, world.river, sites.node, sites.markets.owner,
                                       prev.towns, prev.divided, settings.division)
        # Before ``resolve`` the overrides hold the kingdom scopes carried from the century
        # before; division reads no kingdom scope.
        work.divided = work.rivers if plan is None else plan.overrides_before.divided(
            work.rivers, world.xyz, prev.faith.belief if with_faith else None, world.book.ids)
        clock(potential.STAGE)
        work.potentials = (given.potentials if given is not None and given.potentials is not None
                           else potential.potentials(world.plain, grown_people.people,
                                                     world.area_km2, settings.kingdoms))
        clock(kingdoms.STAGE)
        work.ruled = (faiths.rule_hours(world.plain, prev.faith.belief,
                                        settings.faith.faith_border_h)
                      if with_faith else world.plain)
        candidates = markets.market_sites(world.trade, grown_people.people,
                                          np.zeros(0, np.int64))[1]
        work.settled = settled = kingdoms.settle(work.ruled, grown_people.people, candidates,
                                                 world.site_bonus, work.potentials,
                                                 work.divided, settings.kingdoms)
    work.empty = settled is None or len(settled.hearts) == 0
    if work.empty:
        if plan is not None:
            plan.kingdoms = None  # read by the authored rows and the fates
        clock(troubles.STAGE)
        _empty(work, world, year)
        clock.done()
        return work

    _kingdoms(work, world, settings, year, stage_draws, clock)
    _middle(work, world, settings, year, stage_draws, clock, with_faith)
    harmed = _end(work, world, settings, year, stage_draws, clock, with_faith, acting)
    clock(STAGE)
    if ward is not None:
        _spared_rows(work, world)
    links = causes(work, world, work.rows)
    work.results, work.same_date = links.results, links.same_date
    work.fixed.update(links.fixed)
    work.fixed.update(_at_the_end(work, harmed))
    work.linked = links.rows
    work.columns = _columns(work, with_faith)
    work.snapshot = Snapshot.of(year, work.columns)
    clock(state_facts.STAGE)
    work.linked[state_facts.STAGE] = Rows(facts=_state_facts(work, world, previous, year))
    _refuse_own_importance(work.linked)
    clock(dating.STAGE)
    dated = dating.date(_undated(work, world, Links(
        work.results, work.same_date, work.fixed, work.linked)), harmed)
    dated_rows = dict(dated.rows)
    if plan is not None:
        dated_rows[authored.STAGE] = replace(dated_rows[authored.STAGE], facts=plan.facts_inside(
            _held_before(work, world),
            {e.id: e.born for rows in dated.rows.values() for e in rows.entities},
            {e.who[0].id: e.start for e in events(dated.rows) if e.kind in ENDS and e.who},
            (f for rows in dated.rows.values() for f in rows.facts)))
    work.dated, work.plans = dated_rows, dated.plans
    clock(fates.STAGE)
    _fates(work, world)
    clock.done()
    return work


def _undated(work: Work, world: World, links: Links) -> dating.Undated:
    """The century's rows as the dating stage takes them."""
    scenario = world.scenario
    latest, earliest = ({}, {}) if work.plan is None else work.plan.bounds(events(links.rows))
    return dating.Undated(
        work.year, scenario.seed, links.rows, work.plundered.drafts, links.results,
        links.same_date, links.fixed, world.march,
        SpanSettings(work.settings, scenario.calendar.days_per_year), latest, earliest)


def _wards(found: Iterable[authored.Entry], days: int) -> wards.Wards:
    return wards.Wards.of(((e.event, e.start, e.end) for e in found), days)


def _fates(work: Work, world: World) -> None:
    """The fates of the century's entries, once its rows are dated."""
    plan = work.plan
    if plan is not None:
        plan.settle()
        plan.after_dating(work.events())
        if work.ward is not None and not work.empty:
            _ward_fates(work, world)
    work.fates = () if work.ledger is None else work.ledger.rows()


def _refuse_own_importance(rows: Mapping[str, Rows]) -> None:
    """The century's rows by stage hold no generated row with an importance of its own."""
    for stage, written in rows.items():
        refuse_own_importance((*written.entities, *written.events, *written.facts),
                              f"Stage {stage}")


def _empty(work: Work, world: World, year: int) -> None:
    """A century without kingdoms: the snapshot before with the century's people; the
    columns that tell what happened in a century are cleared; the rows are the
    troubles', whose pestilences name no town. They need no dating: ``dated`` is written
    here, and neither ``rows`` nor ``linked``."""
    previous = work.previous.snapshot
    schedule = world.schedule(year)
    dated = {troubles.STAGE: Rows(events=troubles.events(
        schedule, work.people.killed, days_per_year=world.scenario.calendar.days_per_year))}
    if work.plan is not None:
        work.plan.check_empty()
        dated[authored.STAGE] = Rows(events=tuple(
            work.plan.row(entry, work.people.killed, world.lon, world.lat)
            for entry in work.plan.begun()))
    _refuse_own_importance(dated)
    work.dated = dated
    _fates(work, world)
    values: dict[Column[Any], NDArray[Any]] = dict(work.people.columns())
    for column in HAPPENED:
        if previous.has(column):
            values[column] = np.zeros_like(previous[column])
    work.columns = values
    work.snapshot = previous.with_columns(year, values)


def _kingdoms(
    work: Work, world: World, settings: Any, year: int, stage_draws: Callable[[str], Draws],
    clock: _Clock,
) -> None:
    """Unions merge the settled kingdoms, kingdoms fall, the lineage and the plain
    relations."""
    prev, settled = work.previous, work.settled
    grown_people = work.people
    plan = work.plan
    clock(unions.STAGE)
    work.pins = () if plan is None else plan.pins(world.xyz, settled.own)
    work.steer = steer = None if plan is None else plan.province_steer(
        settled.own, settled.hearts, world.xyz, world.lon, world.lat, prev.faith.belief,
        world.book.ids)
    work.merger = merger = unions.merge(
        year, settings, stage_draws(unions.STAGE), prev.unions, settled.own, settled.hearts,
        grown_people.people, previous_own=prev.own if prev.count else None,
        courts_before=prev.capital if prev.count else None, unit=world.unit32,
        radius_km=world.radius_km, pins=work.pins, steer=steer,
    )
    if plan is not None:
        plan.check_provinces(merger.provinces, merger.into, merger.kept)
    count = len(merger.hearts)
    clock(falls.STAGE)
    work.fallen = fallen = falls.fall(
        prev.own, prev.count, merger.own, count, settled.dist, grown_people.people, prev.people,
        grown_people.low, settings.kingdoms, merged=merger.merged,
    )
    clock(lineage.STAGE)
    work.link = link = lineage.link(
        prev.own, prev.count, fallen.own, count, grown_people.people, prev.people,
        fell=fallen.fell.tolist(), ruined=prev.ever & (prev.own < 0), merged=merger.merged,
    )
    work.kingdoms = record = lineage.record(year, link, prev.identity, prev.hearts,
                                            merger.hearts, world.xyz)
    work.rows = {lineage.STAGE: Rows(record.entities, record.events)}
    work.ids = ids = tuple(generated_of(EntityKind.KINGDOM, int(n))
                           for n in record.identities.tolist())
    work.ever = lineage.ever_ruled(prev.ever if prev.count else None, fallen.own)
    work.realm = courts.Realm(fallen.own, merger.hearts, settled.dist, link.pred, link.parent,
                              link.succ, ids, prev.ids)
    clock(relations.STAGE)
    work.borders = relations.borders(world.plain.ptr, world.plain.nbr, work.ruled.hours,
                                     fallen.own, work.potentials.near, settled.dist,
                                     world.border, settings)
    work.power = relations.kingdom_power(fallen.own, grown_people.people, count)
    work.plain = relations.relate(work.power, work.borders, settings)
    if plan is None:
        work.authored_rows, work.unified = {}, {}
    else:
        plan.resolve(_kingdom_view(work, world))
        work.authored_rows = {entry.event.id: plan.row(entry, grown_people.killed, world.lon,
                                                       world.lat)
                              for entry in plan.active}
        _fit_unions(work, world, stage_draws)


def _middle(
    work: Work, world: World, settings: Any, year: int, stage_draws: Callable[[str], Draws],
    clock: _Clock, with_faith: bool,
) -> None:
    """Faith at court, houses, risings, the final relations and the house seat."""
    prev, sites, merger, fallen, link = (work.previous, work.sites, work.merger, work.fallen,
                                         work.link)
    ids, realm, grown_people = work.ids, work.realm, work.people
    plan = work.plan
    creed: I64 | None = None
    if not with_faith:  # the faith of courts does not run
        work.court, work.court_record = None, None
    else:
        clock(faiths.COURT_STAGE)
        frealm = faiths.Realm(fallen.own, merger.hearts, link.pred, work.plain.crown)
        by_hand: dict[int, authored.Entry] = {}
        if plan is None:
            court = faiths.faith_court(
                year, settings, world.book, stage_draws(faiths.COURT_STAGE), world.faith,
                prev.faith, sites.node, sites.markets.served_all, frealm, grown_people.people,
                prev.creed,
            )
        else:
            court, by_hand = _court_by_hand(work, world, settings, year, stage_draws, frealm)
        work.court = court
        court_record = faiths.court_record(
            year, world.book, world.faith, prev.faith, court, frealm, prev.creed, ids,
            sites.node, work.town_ids,
        )
        if by_hand:
            court_record = _converted_by_hand(court_record, by_hand, work.authored_rows, year)
        work.court_record = court_record
        creed = court.creed
    clock(houses.STAGE)
    work.ruling = ruling = houses.rule_houses(
        year, settings, stage_draws(houses.STAGE), realm, world.plain, prev.houses, prev.capital,
        sites.node, prev.towns, world.lon, world.lat,
    )
    work.rows[houses.STAGE] = Rows(ruling.entities, ruling.events)
    clock(risings.STAGE)
    spots = risings.TownSpots(sites.node, work.town_ids, sites.markets.owner.astype(np.int64))
    work.provinces = provinces = risings.record_provinces(year, settings, merger.provinces, ids,
                                                          spots, world.unit32)
    if prev.count:
        work.bond = relations.bonds(link.pred, link.succ, prev.lord, ruling.fell, settings)
    elif settings.relations.loyal:  # nobody had an overlord to keep
        work.bond = np.full(len(merger.hearts), -1, dtype=np.int64)
    else:
        work.bond = None
    steer = None
    if plan is not None:
        plan.claim_relations(world.xyz, world.lon, world.lat)
    if plan is not None and prev.count:
        steer = plan.client_steer(link.pred, link.succ, prev.crown, world.xyz, world.lon,
                                  world.lat)
    work.risen = risen = risings.rise_clients(
        year, settings, stage_draws(risings.STAGE), bond=work.bond, pred=link.pred,
        succ=link.succ, crown_before=prev.crown, courts_before=prev.capital,
        hearts_before=prev.hearts, hearts=merger.hearts, creed=creed, disposed=work.divided,
        unit=world.unit32, radius_km=world.radius_km, steer=steer,
    )
    clock(relations.STAGE)
    faith = None if creed is None else relations.CourtFaith(creed, world.book.zeal)
    power, borders = work.power, work.borders
    disposed = work.divided[merger.hearts]
    before: tuple[relations.Forced, ...] = ()  # set by hand: relations, unions of clients
    after: tuple[relations.Forced, ...] = ()  # set by hand: the outcome of risings
    factor: F64 | None = None
    if plan is not None:
        before, after, factor = _forced_by_hand(work, world, risen)
    rising = len(provinces.foes)

    def final(pins: Sequence[relations.Forced]) -> relations.Standing:
        forced = (*before, *pins[:rising], *after, *pins[rising:])
        return relations.relate(power, borders, settings, bond=risen.bond,
                                house_falls=ruling.fell, faith=faith, disposed=disposed,
                                forced=forced, factor=factor)

    work.clients = clients = risings.settle_clients(risen.risings, final, provinces.foes,
                                                    settings)
    if plan is not None:
        natural = relations.relate(power, borders, settings, bond=risen.bond,
                                   house_falls=ruling.fell, faith=faith, disposed=disposed,
                                   forced=provinces.foes)
        _fit_risings(work, natural, risen)
        _fit_union_clients(work, natural)
        plan.settle_relations(clients.standing)
        if creed is not None:
            plan.settle_creeds(creed, world.book.ids)
    clock(risings.STAGE)
    work.client_rows = client_rows = risings.record_clients(year, clients, ids, merger.hearts,
                                                            world.unit32)
    work.rows[risings.STAGE] = Rows(events=(*provinces.events, *client_rows.events))
    work.authored_causes = {} if plan is None else _risings_by_hand(work)
    clock(relations.STAGE)
    work.relations = relations.record(
        clients.standing, ids, world.xyz[merger.hearts], prev.before, year,
        forced=(*provinces.foes, *client_rows.foes, *before, *after),
        house_fell=_house_fell(ruling, ids), rose=client_rows.rose,
    )
    work.rows[relations.STAGE] = Rows(work.relations.entities, work.relations.events,
                                      work.relations.facts)
    clock(houses.SEAT_STAGE)
    work.seat = houses.house_seat(year, settings, stage_draws(houses.SEAT_STAGE), realm, ruling,
                                  sites.node, prev.towns)


def _house_fell(ruling: houses.Houses, ids: Sequence[Identity]) -> dict[int, Event]:
    """By kingdom of the century, the last ``house_fell`` that names it."""
    index = {identity: y for y, identity in enumerate(ids)}
    fell: dict[int, Event] = {}
    for event in ruling.events:
        if event.kind is not EventKind.HOUSE_FELL:
            continue
        for who in event.who:
            if who.role == "kingdom" and who.id in index:
                fell[index[who.id]] = event
    return fell


def _end(
    work: Work, world: World, settings: Any, year: int, stage_draws: Callable[[str], Draws],
    clock: _Clock, with_faith: bool, acting: Sequence[troubles.Trouble],
) -> dating.Dated:
    """Wars of faith, wars, raids and plunder, which are dated with the rows written so
    far (LW-R8); then towns and courts, roads, unions after the century and faith in the
    land. Returns that first dating. ``acting`` are the troubles as the people step met
    them."""
    prev, sites, merger, fallen, link = (work.previous, work.sites, work.merger, work.fallen,
                                         work.link)
    ids, realm, standing, seat, ruling = (work.ids, work.realm, work.clients.standing,
                                          work.seat, work.ruling)
    old, town_ids = work.old, work.town_ids
    court = work.court
    plan = work.plan
    ward = work.ward

    def spares(harm: str) -> B | None:
        return None if ward is None else ward.spares(harm, town_ids)

    subjected: tuple[marches.Subjected, ...] = ()
    united = _union_clients_taken(work, world)
    if not with_faith:  # no wars of faith
        work.holy, work.holy_record = (), None
    else:
        assert court is not None and work.court_record is not None
        clock(faiths.COURT_STAGE)
        drawn = faiths.holy_wars(settings, standing.lord, link.pred, prev.lord, court.creed)
        work.holy = holy = tuple(h for h in drawn if (h.overlord, h.client) not in united)
        work.holy_record = holy_record = faiths.war_record(
            year, world.faith, holy, merger.hearts, ids, work.court_record.converted)
        subjected = tuple(
            marches.Subjected(h.overlord, h.client, courts.WarKind.FAITH, event.id)
            for h, event in zip(holy, holy_record.events, strict=True)
        )
        record = work.court_record
        work.rows[faiths.COURT_STAGE] = Rows(
            record.entities, (*record.events, *holy_record.events), record.facts)
    subjected += tuple(marches.Subjected(lord, client, courts.WarKind.UNION, event.id)
                       for (lord, client), event in united.items())
    clock(marches.STAGE)
    work.others = others = _others(work, subjected)
    yielding = None
    if plan is not None and prev.count:
        yielding = plan.overrides.local(
            ("YIELD", "YIELD_FREE", "YIELD_FAITH"),
            [authored.node_point(world.lon, world.lat, int(h)) for h in prev.hearts.tolist()],
            list(prev.ids), _creeds(prev.creed, world.book.ids, prev.count))
    size_before = (np.zeros(len(sites.node)) if prev.towns is None else np.where(
        old, prev.towns.size[np.maximum(prev.towns.index(sites.node, world.size), 0)], 0.0))
    owner = sites.markets.owner.astype(np.int64)
    work.wars = wars = marches.wars(
        year, settings, stage_draws(marches.STAGE), realm, prev.march_before, link.changes,
        marches.Towns(sites.node, town_ids, size_before, owner, sites.freight), prev.ever,
        others, prev.stronghold_spots, world.lon, world.lat, prone=work.divided,
        local=yielding, spared=spares(wards.CONQUEST),
    )
    clock(raids.STAGE)
    work.cap_town = cap_town = raids.capital_towns(seat.court, sites.node, owner, merger.hearts)
    work.worth = marches.weight(wars.size_was, settings.raids.prize_size)
    neighbours = raids.Neighbours(
        work.borders.a, work.borders.b, work.borders.length_km, standing.pair_code,
        standing.power, standing.league, None if court is None else court.creed,
        None if court is None else world.book.zeal,
    )
    work.raided = raided = raids.raids(
        year, settings, stage_draws(raids.STAGE), world.raid, realm, neighbours, sites.node,
        town_ids, cap_town, work.worth, prev.strongholds, prev.own, world.lon, world.lat,
        spared=spares(wards.RAID),
    )
    work.rows[raids.STAGE] = Rows(raided.entities, raided.events)
    clock(plunder.STAGE)
    work.shock = shock = towns.scar_shock(settings, stage_draws(towns.TOWNS_STAGE), sites.node,
                                          year)
    peace = plunder.Peace(wars.now_own, wars.grow, standing.crown,
                          raids.court_towns(seat.court, sites.node), cap_town)
    plundered = plunder.plunder(
        year, settings, stage_draws(plunder.STAGE), sites.node, town_ids, old,
        plunder.Struck.of(wars, raided), peace, ids, (*wars.drafts, *raided.drafts),
        world.unit32, world.radius_km, world.lon, world.lat, shock=shock,
        spared_sack=spares(wards.SACK), spared_unrest=spares(wards.UNREST),
    )
    work.plundered = plundered  # the plunder stage's own; its rows gain the storm
    work.rows[marches.STAGE] = Rows(events=wars.events)
    work.rows[towns.SITES_STAGE] = Rows(sites.entities, sites.events)
    clock(troubles.STAGE)
    _trouble_rows(work, world, acting)
    if plan is not None:
        _authored_rows(work, world)
    clock(dating.STAGE)
    harmed = dating.date(_undated(work, world, causes(
        work, world, {**work.rows, plunder.STAGE: Rows(events=plundered.events)})))
    sacks = plunder.charged(harmed.rows[plunder.STAGE].events, plundered.by_arms)
    sacked, robbed = plunder.damage(sacks, town_ids)
    work.harm = harm = towns.Harm(
        sacked | (wars.sacked & ~old), wars.nobody, robbed | (plundered.plundered & ~old),
        np.where(old & ~robbed, 0, plundered.why).astype(np.uint8), wars.armies, prev.own,
    )
    clock(towns.TOWNS_STAGE)
    work.grown = grown = towns.grow_towns(
        year, settings, stage_draws(towns.TOWNS_STAGE), world.trade, sites, prev.towns, realm,
        courts.Blocs(standing.crown, standing.empire, standing.code, standing.power,
                     standing.friction),
        towns.CourtPlan(seat.court, ruling.deep, prev.capital, seat.moved_by), harm,
        spared=spares(wards.CONQUEST), band=None if plan is None else plan.bands(town_ids),
    )
    work.spared = (*work.spared_troubles, *wars.spared, *raided.spared, *plundered.spared,
                   *grown.spared)
    work.rows[towns.TOWNS_STAGE] = Rows(events=grown.events)
    clock(plunder.STAGE)
    sacks, work.storms = plunder.storm(year, grown, sites.node, town_ids, shock, sacks,
                                       plundered.drafts, world.lon, world.lat)
    work.rows[plunder.STAGE] = Rows(events=sacks)
    clock(towns.ROADS_STAGE)
    work.roads = towns.roads(sites.freight, grown.orders)
    clock(unions.STAGE)
    work.after = done = unions.after(
        year, settings, stage_draws(unions.STAGE), merger.unions, fallen.own, merger.hearts,
        standing.crown, ruling.fell, pred=link.pred, held_before=prev.held,
        crown_before=prev.crown if prev.count else None, disposed=work.divided,
        unit=world.unit32, radius_km=world.radius_km, pins=work.pins,
        local=None if plan is None else plan.kingdom_local(
            ("ANNEX", "ANNEX_P", "ANNEX_KM", "ANNEX_FREE", "UNION_BREAKS"), world.lon,
            world.lat),
    )
    work.rows[unions.STAGE] = Rows(events=unions.record_after(
        year, merger.unions, done, ids, merger.hearts, world.unit32,
        house_fell=_house_fell(ruling, ids)))
    fixed: dict[Identity, int] = {}  # the years of rows the dating stage keeps
    if done.ended_by:  # a union set by hand breaks up once its years end
        ends = {pin.event: pin.until for pin in work.pins}
        for event in work.rows[unions.STAGE].events:
            if event.kind is EventKind.UNION_BROKE and event.caused_by and (
                    event.caused_by[0] in ends):
                fixed[event.id] = _clamp(year, ends[event.caused_by[0]])
    work.fixed = fixed
    if not with_faith:
        work.land = None
    else:
        assert court is not None
        clock(faiths.LAND_STAGE)
        work.land = faiths.faith_land(
            year, settings, world.book, stage_draws(faiths.LAND_STAGE), world.faith, court.state,
            fallen.own, court.creed, sites.node, grown.size,
        )
        work.rows[faiths.LAND_STAGE] = Rows(facts=faiths.land_record(
            year, world.book, work.land, sites.node, town_ids).facts)
    return harmed


def _trouble_rows(work: Work, world: World, acting: Sequence[troubles.Trouble]) -> None:
    """The rows of the century's troubles, with the towns each pestilence reached."""
    schedule, days = world.schedule(work.year), world.scenario.calendar.days_per_year
    spared = {t.id: t for t in acting if not t.lean}  # without the places a ward spared
    reached = {t.id: troubles.reached(spared.get(t.id, t), work.sites.markets.owner,
                                      work.town_ids, world.capacity.k)
               for t in schedule if not t.lean}
    if work.ward is not None:
        began = {t.id: t.days(days)[0] for t in schedule}
        reached = {t: wards.unreached(r, work.ward.towns_at(
            wards.TROUBLES[EventKind.PESTILENCE], began[t])) for t, r in reached.items()}
    work.rows[troubles.STAGE] = Rows(events=troubles.events(schedule, work.people.killed,
                                                            reached, days))


def _others(work: Work, subjected: tuple[marches.Subjected, ...]) -> marches.Others:
    """What other rules decided for the wars: courts subjected by arms, the clients and
    provinces that rose, and the event that ended each kingdom that fell into chaos or was
    partitioned."""
    rose = work.client_rows.rose
    clients = tuple(marches.ClientRising(r.crown_before, r.client_before, r.won,
                                         rose[r.client].id) for r in work.clients.risings)
    size = len(work.previous.own)
    provinces: list[marches.ProvinceRising] = []
    for p, event in zip(work.merger.provinces, work.provinces.events, strict=True):
        land = np.zeros(size, dtype=bool)
        land[p.land] = True
        provinces.append(marches.ProvinceRising(p.crown, p.seat, land, p.won, event.id))
    first = {identity: x for x, identity in enumerate(work.previous.ids)}
    ended: dict[int, Identity] = {}
    for event in work.kingdoms.events:
        if event.kind in (EventKind.FELL_INTO_CHAOS, EventKind.PARTITIONED):
            x = first.get(event.who[0].id)
            if x is not None and x not in ended:
                ended[x] = event.id
    unified = {x: event.id for x, event in work.unified.items()}
    return marches.Others(unified, subjected, clients, tuple(provinces), ended)


# -- authored entries (LW-E1) ---------------------------------------------------------------


def _creeds(creed: I64 | None, faith_ids: Sequence[Identity], count: int
            ) -> list[Identity | None]:
    """The faith of each court by identity (None: the old ways, or no faiths)."""
    if creed is None or not len(creed):
        return [None] * count
    return [None if c <= 0 else faith_ids[c - 1] for c in creed.tolist()]


def _held_before(work: Work, world: World) -> dict[authored.State, Identity]:
    """The overlord and the creed of each kingdom of the snapshot before, where it had
    one."""
    prev = work.previous
    held: dict[authored.State, Identity] = {
        (kingdom, Predicate.CREED): creed for kingdom, creed in zip(
            prev.ids, _creeds(prev.creed, world.book.ids, prev.count), strict=True)
        if creed is not None}
    if prev.before is not None:
        kingdoms, lords = prev.before.kingdoms, prev.before.lord
        held.update({(kingdoms[x], Predicate.OVERLORD): kingdoms[int(lords[x])]
                     for x in np.flatnonzero(lords >= 0).tolist()})
    return held


def _kingdom_view(work: Work, world: World) -> authored.Kingdoms:
    """The century's kingdoms as authored entries resolve them: settled and merged, with
    the plain crowns, and the capital, house and creed they had at the century's start."""
    prev, link, merger, fallen = work.previous, work.link, work.merger, work.fallen
    snapshot = prev.snapshot
    town_of: dict[int, Identity] = {}
    if prev.towns is not None and snapshot.has(towns.IDENTITY):
        town_of = {int(n): generated_of(EntityKind.TOWN, int(k)) for n, k in zip(
            prev.towns.node.tolist(), snapshot[towns.IDENTITY].tolist(), strict=True)}
    before = _creeds(prev.creed, world.book.ids, prev.count)
    capital: list[Identity | None] = []
    house: list[Identity | None] = []
    creed: list[Identity | None] = []
    for y in range(len(merger.hearts)):
        x = int(link.pred[y]) if len(link.pred) else -1
        node = int(prev.capital[x]) if x >= 0 else -1
        capital.append(town_of.get(node))
        house.append(None if x < 0 or prev.houses is None
                     else generated_of(EntityKind.HOUSE, int(prev.houses.identity[x])))
        creed.append(None if x < 0 else before[x])
    return authored.Kingdoms.of(
        xyz=world.xyz, lon=world.lon, lat=world.lat, own=fallen.own, ids=work.ids,
        hearts=merger.hearts, crown=work.plain.crown, power=work.power,
        borders_a=work.borders.a, borders_b=work.borders.b, capital=capital, house=house,
        creed=creed, town_nodes=work.sites.node, town_ids=work.town_ids)


def _fit_unions(work: Work, world: World, stage_draws: Callable[[str], Draws]) -> None:
    """The kingdoms a union set by hand took by arms, each in a war of unification; and in
    every century it merges, its fit (how much of its circle the rules' own merge, run
    without the unions set by hand, gave the unifier) and the kingdoms of its circle that
    end the century outside the unifier's realm."""
    plan, merger, link, settled = work.plan, work.merger, work.link, work.settled
    fallen = work.fallen
    assert plan is not None
    prev = work.previous
    merged = merger.merged
    taken_by: dict[Identity, int] = {}
    unified: dict[int, Event] = {}
    if merged is not None:
        for i, event in enumerate(merger.pinned_by):
            if event is None:
                continue
            founder = int(merged.founders[i])
            taken = [c.old for c in link.changes
                     if c.kind is lineage.ChangeKind.TAKEN and c.union and c.by == founder]
            unified.update(authored.unification_wars(
                work.year, [(x, founder, event) for x in taken], prev.ids, prev.hearts,
                world.lon, world.lat))
            taken_by[event] = taken_by.get(event, 0) + len(taken)
    work.unified = unified
    unions_set = [e for e in plan.of_kind(EventKind.UNION)
                  if bool(e.event.outcome.get("merge", True))]
    if not unions_set:
        return
    ruled = settled.own >= 0
    people_of = np.bincount(settled.own[ruled], weights=work.people.people[ruled],
                            minlength=len(settled.hearts))
    natural = unions.merge(
        work.year, work.settings, stage_draws(unions.STAGE), prev.unions, settled.own,
        settled.hearts, work.people.people, previous_own=prev.own if prev.count else None,
        courts_before=prev.capital if prev.count else None, unit=world.unit32,
        radius_km=world.radius_km, pins=(), steer=work.steer,
    )
    for entry in unions_set:
        node = plan.place_node(entry, world.xyz)
        unifier = int(settled.own[node])
        if unifier < 0:
            continue
        inside = np.flatnonzero(plan.circle(entry, world.xyz)[settled.hearts]).tolist()
        kept = [bool(natural.into[y] == natural.into[unifier]) for y in inside]
        plan.fit_union(entry, [float(people_of[y]) for y in inside], kept,
                       taken_by.get(entry.event.id, 0))
        realm = int(fallen.own[int(settled.hearts[unifier])])
        plan.missed(entry, [(y, authored.node_point(world.lon, world.lat,
                                                    int(settled.hearts[y])))
                            for y in inside
                            if int(fallen.own[int(settled.hearts[y])]) != realm])


def _fit_union_clients(work: Work, natural: relations.Standing) -> None:
    """The fit of each union of clients set by hand, from the relations without forcing."""
    plan, fallen = work.plan, work.fallen
    assert plan is not None
    if not plan.union_clients:
        return
    ruled = fallen.own >= 0
    people_of = np.bincount(fallen.own[ruled], weights=work.people.people[ruled],
                            minlength=len(natural.lord))
    for head, members, entry in plan.union_clients:
        circle = [head, *members]
        plan.fit_union_clients(entry, [float(people_of[y]) for y in circle],
                               [y == head or int(natural.lord[y]) == head for y in circle])


def _court_by_hand(
    work: Work, world: World, settings: Any, year: int, stage_draws: Callable[[str], Draws],
    frealm: faiths.Realm,
) -> tuple[faiths.CourtFaiths, dict[int, authored.Entry]]:
    """The faith of courts with authored belief and courts converted by hand: the faiths
    founded, then belief, then the courts, then the courts set by hand."""
    plan, sites, fallen = work.plan, work.sites, work.fallen
    assert plan is not None
    prev = work.previous
    draws = stage_draws(faiths.COURT_STAGE)
    state, founded = faiths.found(year, settings, world.book, draws, world.faith, prev.faith,
                                  sites.node, sites.markets.served_all)
    belief = plan.belief(state.belief, fallen.own, world.xyz, world.book.ids)
    if belief is not state.belief:
        state = replace(state, belief=belief)
    court = faiths.courts(year, settings, world.book, draws, world.faith, state, frealm,
                          work.people.people, prev.creed, founded)
    creed, by = plan.creeds(court.creed, court.share, world.book.ids,
                            settings.faith.faith_court_turns)
    return (replace(court, creed=creed) if by else court), by


def _converted_by_hand(record: faiths.Record, by: Mapping[int, authored.Entry],
                       rows: Mapping[Identity, Event], year: int) -> faiths.Record:
    """In the century a court is converted by hand, the rule's own ``court_converted`` row
    gives way to the authored one, which sets the creed."""
    dropped: dict[Identity, Identity] = {}
    converted = dict(record.converted)
    for court, entry in by.items():
        row = rows.get(entry.event.id)
        if row is None or not entry.begins(year):
            continue
        own = converted.get(court)
        if own is not None:
            dropped[own.id] = row.id
        converted[court] = row
    events = tuple(e for e in record.events if e.id not in dropped)
    facts = tuple(replace(f, by=dropped[f.by]) if f.by is not None and f.by in dropped else f
                  for f in record.facts)
    return replace(record, events=events, facts=facts, converted=converted)


def _forced_by_hand(work: Work, world: World, risen: risings.RisenClients
                    ) -> tuple[tuple[relations.Forced, ...], tuple[relations.Forced, ...],
                               F64 | None]:
    """The relations set by hand: relation effects and unions of clients (before the
    rule's own forced relations), the outcome of risings set by hand (after them), and
    what each kingdom counts for."""
    plan, link = work.plan, work.link
    assert plan is not None
    prev = work.previous
    before = (*plan.relation_pins(work.authored_rows),
              *plan.union_client_pins(work.authored_rows))
    free: list[int] = []
    if prev.count:
        free = plan.free_kingdoms(link.pred, link.succ, prev.crown, world.xyz)
    rows = {r.kingdom: work.authored_rows[r.entry.event.id] for r in plan.clients
            if r.entry.event.id in work.authored_rows}
    after = plan.outcome_pins(risen.risings, prev.lord, link.succ, free, rows)
    return before, after, plan.strengths()


def _fit_risings(work: Work, natural: relations.Standing, risen: risings.RisenClients) -> None:
    """The fit of relations and risings set by hand, in their first century."""
    plan = work.plan
    assert plan is not None
    plan.fit_relations(natural)
    chances = {r.client: r.far + r.faith + r.free for r in risen.risings}
    freed = {r.client: bool(natural.crown[r.client] != natural.crown[r.crown])
             for r in risen.risings}
    plan.fit_risings(chances, freed, float(work.settings.unions.rise_wins))


def _risings_by_hand(work: Work) -> dict[Identity, list[Identity]]:
    """By row, the authored entries that forced the rising the rule wrote."""
    plan, merger = work.plan, work.merger
    assert plan is not None
    caused: dict[Identity, list[Identity]] = {}
    for rising in plan.clients:
        row = work.client_rows.rose.get(rising.kingdom)
        if row is not None:
            caused.setdefault(row.id, []).append(rising.entry.event.id)
    by_settled = {r.kingdom: r.entry for r in plan.provinces}
    for province, row in zip(merger.provinces, work.provinces.events, strict=True):
        entry = by_settled.get(province.settled)
        if entry is not None:
            caused.setdefault(row.id, []).append(entry.event.id)
    return caused


def _union_clients_taken(work: Work, world: World) -> Mapping[tuple[int, int], Event]:
    """The courts a union of clients set by hand made its clients this century, each by a
    war of unification caused by the union."""
    link, clients, plan = work.link, work.clients, work.plan
    prev = work.previous
    lord = clients.standing.lord
    out: dict[tuple[int, int], Event] = {}
    for head, members, entry in () if plan is None else plan.union_clients:
        by = int(link.pred[head]) if len(link.pred) else -1
        for y in members:
            x = int(link.pred[y]) if len(link.pred) else -1
            if lord[y] != head or x < 0 or by < 0 or int(prev.lord[x]) == by:
                continue
            out[(head, y)] = authored.unification_wars(
                work.year, [(x, by, entry.event.id)], prev.ids, prev.hearts, world.lon,
                world.lat, clients=True)[x]
    work.unified_clients = out
    return work.unified_clients


def _spared_rows(work: Work, world: World) -> None:
    """The ``spared`` events of what the century's wards turned away, dated no earlier than
    their causes and wards; and each ward's fit."""
    ward, plan, grown = work.ward, work.plan, work.grown
    assert ward is not None and plan is not None
    events, fixed = wards.spared(work.year, work.spared, ward, plan.towns, world.lon, world.lat)
    work.rows[wards.STAGE] = Rows(events=events)
    work.fixed.update(fixed)
    plan.settle_bands(work.town_ids, grown.size)
    index = {town: t for t, town in enumerate(work.town_ids)}
    for entry in plan.active:
        mine = [w for w in ward.wards if w.event == entry.event.id]
        if not mine or (entry.inside(work.year) and not any(w.harms for w in mine)):
            continue  # no ward, or a band that found no size to hold
        harms = [t.harm for t in work.spared
                 if any(w.event == entry.event.id for w in ward.turned_by(t))]
        moved: list[tuple[float, float]] = []
        if grown.unbanded is not None:
            for town in dict.fromkeys(w.town for w in mine if w.least is not None):
                if not plan.holds_band(entry, town):
                    continue  # its band did not set the century's snapshot
                t = index[town]
                if grown.unbanded[t] != grown.size[t]:
                    moved.append((float(grown.unbanded[t]), float(grown.size[t])))
        plan.fit_ward(entry, harms, moved)


def _ward_fates(work: Work, world: World) -> None:
    """Notes on the wards whose days cut the century: each raid, sack, conquest or unrest
    turned away whose cause starts outside the ward's days (by its dated row; unrest, and
    a sack without a war, have no cause to date). A trouble was turned away on days the
    ward holds."""
    plan, ward = work.plan, work.ward
    assert plan is not None and ward is not None
    days = world.scenario.calendar.days_per_year
    first, after = (work.year - CENTURY_YEARS + 1) * days, (work.year + 1) * days
    cut = {e.event.id: e for e in plan.active if e.start > first or e.end < after}
    if not cut:
        return
    dated = {e.id: e for e in work.events()}
    for turned in work.spared:
        if turned.day is not None:
            continue
        for w in ward.turned_by(turned):
            entry = cut.get(w.event)
            if entry is None:
                continue
            part = _protect_part(entry, turned.harm)
            words = f"{turned.harm.replace('_', ' ')} turned away from {turned.town}"
            row = None if turned.cause is None else dated.get(turned.cause)
            start = None if row is None else first_day(row.start, days)
            if start is None:
                plan.note(entry, part, fates.Code.WHOLE_CENTURY,
                          f"Harms are decided once a century: {words} has no cause to date, and "
                          f"the ward's years cut the century to {work.year}.", where=turned.town)
            elif start < entry.start or start >= entry.end:
                plan.note(entry, part, fates.Code.WHOLE_CENTURY,
                          f"Harms are decided once a century: {words} began in "
                          f"{start // days}, outside the ward's years "
                          f"{entry.event.start.year} to {entry.latest()}.",
                          where=turned.town,
                          when=None if row is None else row.start)


def _protect_part(entry: authored.Entry, harm: str) -> int | None:
    """The effect of a ward that lists ``harm``."""
    for m, effect in enumerate(entry.event.effects):
        listed = effect.numbers.get("harms", ())
        if effect.lever is Lever.PROTECT and harm in (
                listed if isinstance(listed, tuple) else (listed,)):
            return m
    return None


def _authored_rows(work: Work, world: World) -> None:
    """The rows of the authored entries that begin in the century and the wars of
    unification they caused."""
    plan = work.plan
    assert plan is not None
    events: list[Event] = []
    for entry in plan.begun():
        row = work.authored_rows.get(entry.event.id)
        if row is None:
            row = plan.row(entry, work.people.killed, world.lon, world.lat)
        events.append(row)
    events += work.unified.values()
    events += work.unified_clients.values()
    work.rows[authored.STAGE] = Rows(events=tuple(events))


# -- causes between stages ------------------------------------------------------------------


@dataclass(frozen=True, eq=False)
class Links:
    """What binds the rows of one stage to those of another: the wars that decided each
    result, the row whose date each row shares, the year a rule drew for a row, and the
    rows by stage with the causes added."""

    results: dict[Identity, tuple[Identity, ...]]
    same_date: dict[Identity, Identity]
    fixed: dict[Identity, int]
    rows: dict[str, Rows]


class _Edits:
    """The links of a century's rows as they are found: causes added to rows of any stage,
    by event, the results of wars, the rows of one date and the years the rules drew."""

    def __init__(self) -> None:
        self.causes: dict[Identity, list[Identity]] = {}
        self.results: dict[Identity, tuple[Identity, ...]] = {}
        self.same_date: dict[Identity, Identity] = {}
        self.fixed: dict[Identity, int] = {}

    def cause(self, event: Identity, *causes: Identity) -> None:
        mine = self.causes.setdefault(event, [])
        mine += (c for c in causes if c not in mine)

    def result(self, event: Identity, war: Identity) -> None:
        self.cause(event, war)
        wars = self.results.get(event, ())
        if war not in wars:
            self.results[event] = (*wars, war)

    def links(self, written: Mapping[str, Rows]) -> Links:
        """The links, with the causes added to the rows ``written`` by stage."""
        return Links(self.results, self.same_date, self.fixed, {
            stage: replace(rows, events=tuple(
                replace(e, caused_by=(*e.caused_by, *(c for c in self.causes[e.id]
                                                      if c not in e.caused_by)))
                if e.id in self.causes else e
                for e in rows.events
            )) for stage, rows in written.items()})


class _Index:
    """The century's events by kind and participant: the first of each kind whose first
    participant is an identity, and the first in which one takes a role."""

    def __init__(self, events: Iterable[Event]) -> None:
        self.by_first: dict[tuple[EventKind, Identity], Event] = {}
        self.by_role: dict[tuple[EventKind, Identity, str], Event] = {}
        for event in events:
            if event.who:
                self.by_first.setdefault((event.kind, event.who[0].id), event)
            for who in event.who:
                self.by_role.setdefault((event.kind, who.id, who.role), event)

    def first(self, kind: EventKind, who: Identity) -> Event | None:
        return self.by_first.get((kind, who))

    def role(self, kind: EventKind, who: Identity, role: str) -> Event | None:
        return self.by_role.get((kind, who, role))


def causes(work: Work, world: World, written: Mapping[str, Rows]) -> Links:
    """The rows ``written`` so far by stage, those of one stage linked to those of another
    that caused them; the results of wars, the rows that share a date and the years the
    rules drew. Both datings of a century ask for them."""
    edits = _Edits()
    index = _Index(events(written))
    prev, ids = work.previous, work.ids
    ended = {x: index.first(EventKind.KINGDOM_ENDED, identity)
             for x, identity in enumerate(prev.ids)}
    succ = work.link.succ
    for army in work.wars.armies:
        war = army.cause
        if war is None:
            continue
        loser = ended.get(army.on)
        heir = int(succ[army.on]) if len(succ) else -1
        became = (index.role(EventKind.BECAME_CLIENT, ids[heir], "client") if heir >= 0
                  else None)
        rows: tuple[Event | None, ...] = ()
        match army.kind:
            case courts.WarKind.TAKEN:
                rows = (loser,)
            case courts.WarKind.UNION:  # taken into a union, or made its client
                rows = (loser if loser is not None else became,)
            case courts.WarKind.PARTITIONED:
                rows = (index.first(EventKind.PARTITIONED, prev.ids[army.on]), loser)
            case courts.WarKind.YIELDED:
                rows = (loser if loser is not None else became,)
            case courts.WarKind.FAITH:
                rows = (became,)
            case courts.WarKind.BROKE_FREE:
                rows = (index.role(EventKind.LEFT_OVERLORD, ids[heir], "client")
                        if heir >= 0 else None,)
            case _:
                pass
        for row in rows:
            if row is not None:
                edits.result(row.id, war)
    for province in work.others.provinces:
        if not province.won:
            continue
        rising = next(p for p in work.merger.provinces if p.seat == province.seat)
        if rising.kingdom >= 0 and work.link.pred[rising.kingdom] < 0:
            began = index.first(EventKind.KINGDOM_BEGAN, ids[rising.kingdom])
            if began is not None:
                edits.result(began.id, province.cause)
    _houses(work, edits, index, ended)
    _unions(work, world, edits, ended)
    _faiths(work, world, edits)
    for event, by in work.authored_causes.items():
        edits.cause(event, *by)
    return edits.links(written)


def _at_the_end(work: Work, harmed: dating.Dated) -> dict[Identity, int]:
    """The years of the rows that the state at the century's end decides (LW-R8): its last
    year for a storm that added a sack and for a court that moved to a larger town or with
    a conqueror, unless its war ends later in it. A court that moves with a new house does
    so in the year the house began (``harmed``: the first dating)."""
    began = {e.id: e.start.year for e in harmed.rows[houses.STAGE].events}
    years = dict.fromkeys(work.storms, work.year)
    for moved in work.grown.events:
        years[moved.id] = next((began[c] for c in moved.caused_by if c in began), work.year)
    return years


def _clamp(year: int, drawn: int) -> int:
    return min(max(drawn, year - CENTURY_YEARS + 1), year)


def _houses(work: Work, edits: _Edits, events: _Index, ended: Mapping[int, Event | None]
            ) -> None:
    """A house falls no earlier than it began; one that ends with its kingdom falls on
    the kingdom's end; a new kingdom and its first house begin together."""
    ruling, ids = work.ruling, work.ids
    began = {e.who[0].id: e for e in ruling.events if e.kind is EventKind.HOUSE_BEGAN}
    by_kingdom_ended = {x: e for x, e in ended.items() if e is not None}
    before = {identity: x for x, identity in enumerate(work.previous.ids)}
    first_house: dict[int, Event] = {}
    index = {identity: y for y, identity in enumerate(ids)}
    for event in ruling.events:
        house = event.who[0].id
        kingdom = next((p.id for p in event.who if p.role == "kingdom"), None)
        if event.kind is EventKind.HOUSE_FELL:
            start = began.get(house)
            if start is not None:
                edits.cause(event.id, start.id)
            x = before.get(kingdom) if kingdom is not None else None
            if x is not None and x in by_kingdom_ended and kingdom not in index:
                end = by_kingdom_ended[x]
                edits.cause(event.id, end.id)
                edits.same_date[event.id] = end.id
        elif event.kind is EventKind.HOUSE_BEGAN and not event.caused_by:
            y = index.get(kingdom) if kingdom is not None else None
            if y is not None and work.link.pred[y] < 0:
                first_house[y] = event
    for event_id, drawn in ruling.years.items():
        edits.fixed[event_id] = _clamp(work.year, drawn)
    for y, house in first_house.items():
        kingdom_began = events.first(EventKind.KINGDOM_BEGAN, ids[y])
        if kingdom_began is None:
            continue
        edits.same_date[house.id] = kingdom_began.id
        edits.fixed[kingdom_began.id] = edits.fixed.pop(house.id)


def _unions(work: Work, world: World, edits: _Edits, ended: Mapping[int, Event | None]
            ) -> None:
    """A kingdom a union took was brought in by the ``absorbed`` event of the century its
    land came to the union: the last century before this one that had kingdoms."""
    prev = work.previous
    table = prev.unions
    absorbed = {int(x): int(when) for x, when in zip(
        table.land_kingdom.tolist(), table.land_absorbed.tolist(), strict=True) if when > 0}
    for change in work.link.changes:
        if change.kind is not lineage.ChangeKind.TAKEN or not change.union:
            continue
        x = change.old
        end = ended.get(x)
        if end is None or x not in absorbed:
            continue
        edits.cause(end.id, unions.absorbed_identity(absorbed[x], prev.ids[x],
                                                     int(prev.hearts[x]), world.unit32))


def _faiths(work: Work, world: World, edits: _Edits) -> None:
    """A faith is founded in the year the scenario gives it."""
    rows = work.rows.get(faiths.COURT_STAGE)
    if rows is None:
        return
    number = {identity: k + 1 for k, identity in enumerate(world.book.ids)}
    for event in rows.events:
        if event.kind in (EventKind.FAITH_FOUNDED, EventKind.SCHISM):
            k = number[event.who[0].id]
            edits.fixed[event.id] = _clamp(work.year, int(world.book.founded[k]))


# -- facts of state ---------------------------------------------------------------------------


def _state_facts(work: Work, world: World, previous: Snapshot, year: int) -> tuple[Fact, ...]:
    """Who holds what, from the snapshot before and the snapshot after, with the wars and
    risings of the century that took land."""
    before = state_facts.State.of(previous, world.lon, world.lat)
    after = state_facts.State.of(work.snapshot, world.lon, world.lat)
    taken = state_facts.takings(work.wars.armies, work.link.succ, before.kingdoms,
                                after.kingdoms, work.merger.provinces, work.provinces.events)
    return state_facts.facts(year, before, after, events(work.linked), taken)


# -- the snapshot ---------------------------------------------------------------------------


def _columns(work: Work, with_faith: bool) -> dict[Column[Any], NDArray[Any]]:
    """Every stage's columns of the snapshot."""
    values: dict[Column[Any], NDArray[Any]] = {
        **work.people.columns(),
        **division.columns(work.rivers),
        kingdoms.KINGDOM_OF: work.fallen.own.astype(np.int32),
        lineage.EVER_RULED: work.ever.astype(bool),
        kingdoms.HEART: work.merger.hearts.astype(np.int64),
        lineage.IDENTITY: work.kingdoms.identities.astype(np.uint64),
        **relations.columns(work.clients.standing, work.relations.leagues),
        **work.ruling.table.columns(), **work.grown.columns(work.sites),
        **work.after.columns(), **work.raided.columns(), **work.roads.columns(),
    }
    if with_faith:
        assert work.court is not None and work.land is not None
        values[faiths.CREED] = work.court.creed.astype(np.int16)
        values.update(work.land.state.columns())
    if work.plan is not None and work.plan.found_scopes:
        values.update(authored.scope_columns(work.plan.found_scopes))
    return values


# -- the step of a build ----------------------------------------------------------------------


@dataclass(frozen=True, eq=False)
class Step:
    """The step of ``application/build.py``: one century from the snapshot before, with
    the world of the build."""

    world: World
    cancellation: CancellationToken | None = None
    timings: Timings | None = None

    def __call__(self, previous: Snapshot, ground: Ground, scenario: Scenario,
                 year: int) -> Century:
        if ground.size != self.world.size:
            raise ValueError("The step's world was made from another ground.")
        work = century(previous, self.world, scenario, year, cancellation=self.cancellation,
                       timings=self.timings)
        return work.century()

