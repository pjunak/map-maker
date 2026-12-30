# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false
"""One whole century of the product held against a dumped century of the prototype
(LW-B9a).

The world is made from the reference planet and held against the dump's ``start``; the
step runs the century from the prototype's carried state with each stage's prototype
draws and the prototype's people (and, by default, its potentials); each stage's owned
arrays and lists are held against the boundary its case names, the roads against the
reference run's ``roads-YYYY.npz`` and the snapshot against the prototype's carried state
at the century's end.
"""

import importlib
import sys
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.cases import carried as carried_case
from benchmarks.history_reference.cases import division as division_case
from benchmarks.history_reference.cases import (
    faith_common,
    faith_court,
    faith_land,
    house_seat,
    town_sites,
    towns_common,
    towns_courts,
    unions_common,
    wars_common,
)
from benchmarks.history_reference.cases import houses as houses_case
from benchmarks.history_reference.cases import kingdoms as kingdoms_case
from benchmarks.history_reference.cases import people as people_case
from benchmarks.history_reference.cases import plunder as plunder_case
from benchmarks.history_reference.cases import raids as raids_case
from benchmarks.history_reference.cases import relations as relations_case
from benchmarks.history_reference.cases import unions as unions_case
from benchmarks.history_reference.cases import wars as wars_case
from benchmarks.history_reference.compare import Difference, Rule, compare_arrays
from benchmarks.history_reference.dumps import Boundary, open_dump
from benchmarks.history_reference.stages import STAGES
from map_maker.history.adapters.ground import read_ground
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.scenario import PeopleEntry, Race, Scenario
from map_maker.history.domain.settings import SETTINGS, Settings, SettingValue
from map_maker.history.domain.sounds import DEFAULT_SOUND_SETS
from map_maker.history.domain.state import CENTURY_YEARS, Column, Snapshot, Table
from map_maker.history.pipeline import faith as faiths
from map_maker.history.pipeline import (
    houses,
    marches,
    markets,
    plunder,
    raids,
    risings,
    step,
    towns,
    unions,
)
from map_maker.history.pipeline.draws import Draws
from map_maker.history.pipeline.potential import Potentials
from map_maker.history.pipeline.world import World

PLANET = Path("artifacts") / "aethelara" / "planet-3200k-v32"
# Tables whose rows are a set, with the columns they are ordered by to be compared.
SETS = {unions.LAND_TABLE: ("union", "kingdom")}


def reference_settings(given: Mapping[str, str], people: Boundary) -> Settings:
    """The settings of the dumped run as the stage cases read them, joined: every value
    a case reads from the dump that differs from the product's default. Two cases that
    read one setting must agree."""
    doc = faith_common.document(people)
    towns_common.settings_check(given)
    parts = (
        wars_common.settings_of(given, people),
        unions_common.settings_of(given, doc.get("defaults", {})),
        division_case.settings_of(given),
        faith_common.settings_of(doc),
        Settings(kingdoms=kingdoms_case.settings_of(given)),
    )
    base = Settings()
    values: dict[str, SettingValue] = {}
    for part in parts:
        for name in SETTINGS:
            value = part.value(name)
            if value == base.value(name):
                continue
            if name in values and values[name] != value:
                raise ValueError(f"The cases read {name} as {values[name]!r} and {value!r}.")
            values[name] = value
    return base.with_values(values)


# The one people of the reference scenario: the fitted behaviour (every trait 1), no
# habitat and no homelands set, named with the first default sound set. The stages read
# no people (LW-H1, LW-H2); names and pages do.
REFERENCE_RACE = Race(Identity("race", "reference"), peoples=(
    PeopleEntry(Identity("people", "reference"), sounds=DEFAULT_SOUND_SETS[0].id),))


def reference_scenario(given: Mapping[str, str], people: Boundary) -> Scenario:
    """The dumped run as a product scenario: its settings, the faiths of its faith
    document in their order, and one people that names things."""
    doc = faith_common.document(people)
    return Scenario(PLANET.name, settings=reference_settings(given, people),
                    races=(REFERENCE_RACE,), faiths=faith_common.faiths_of(doc))


# -- the world --------------------------------------------------------------------------------


def world_arrays(world: World) -> dict[str, NDArray[Any]]:
    """The world's arrays under the names of the dump's ``start``."""
    return {
        "w.walk": world.walk_h, "w.travel": world.travel_h, "w.freight": world.freight_h,
        "w.rule": world.rule_h, "w.bonus": world.site_bonus, "w.ok": world.capacity.habitable,
        "w.k": world.capacity.k, "w.area": world.area_km2,
        "hours.indptr": world.plain.ptr, "hours.indices": world.plain.nbr,
        "hours.data": world.plain.hours, "barrier.0": world.barriers.extra,
        "barrier.1": world.barriers.kind, "ground.march_h": world.barriers.march_h,
        "ground.unit": world.unit32, "d.q": world.discharge_m3_s, "d.land": world.land,
    }


def world_differences(world: World, start: Boundary) -> list[Difference]:
    """The world against the prototype's ``start``, and the sailable water of its trade
    ground against the prototype's formula on the planet's fields."""
    got = world_arrays(world)
    expected = {name: start[name] for name in got}
    found = [Difference(f"start.{d.name}", d.what) for d in compare_arrays(expected, got)]
    with np.load(PLANET / "planet.npz", allow_pickle=False) as data:
        warm, coast = data["warm_season_c"], data["coast_distance_m"]
    sailable = ~start["d.land"] & (warm > 0) & (coast <= towns_common.SEAFARING_KM * 500.0)
    if not np.array_equal(sailable, world.trade.sailable):
        count = int(np.count_nonzero(sailable != world.trade.sailable))
        found.append(Difference("world.sailable", f"{count} places differ"))
    return found


# -- the roads --------------------------------------------------------------------------------


def roads_arrays(roads: towns.Roads) -> dict[str, NDArray[Any]]:
    """The roads under the names of the reference run's ``roads-YYYY.npz``."""
    return {
        "nodes": roads.nodes, "ptr": np.append(roads.first, len(roads.nodes)),
        "klass": roads.klass[roads.link], "kind": roads.kind,
    }


def roads_differences(roads: towns.Roads, history: Path, year: int) -> list[Difference]:
    """The roads against the reference run's roads of ``year``; values as integers."""
    with np.load(history / f"roads-{year:04d}.npz", allow_pickle=False) as data:
        expected = {name: data[name].astype(np.int64) for name in data.files}
    got = {name: value.astype(np.int64) for name, value in roads_arrays(roads).items()}
    rules = dict.fromkeys(expected, Rule.EXACT)
    return [Difference(f"roads.{d.name}", d.what) for d in compare_arrays(expected, got, rules)]


def orders_of(courts: Boundary) -> markets.Orders:
    """The orders of towns the prototype held at the end of the century."""
    got = tuple(courts[f"o.got.{i}"] for i in range(4) if f"o.got.{i}" in courts)
    parent = tuple(courts[f"o.parent.{i}"].astype(np.int64) for i in range(3)
                   if f"o.parent.{i}" in courts)
    return markets.Orders(got, parent, tuple(int(s) for s in np.atleast_1d(courts["o.steps"])))


# -- the century ------------------------------------------------------------------------------


def prototype_draws(doc: Mapping[str, Any]) -> Callable[[str], Draws]:
    """Each stage's draws as the prototype drew them, by stage."""
    union = unions_common.PrototypeDraws()
    belief = faith_common.PrototypeDraws(int(doc["defaults"]["seed"]))
    town = towns_common.PrototypeDraws()
    war = wars_common.Draws()
    by_stage: dict[str, Draws] = {
        unions.STAGE: union, risings.STAGE: union, faiths.COURT_STAGE: belief,
        faiths.LAND_STAGE: belief, houses.STAGE: town, houses.SEAT_STAGE: town,
        towns.TOWNS_STAGE: town, marches.STAGE: war, raids.STAGE: war, plunder.STAGE: war,
    }

    def draws(stage: str) -> Draws:
        if stage not in by_stage:
            raise KeyError(f"The prototype draws nothing for {stage}.")
        return by_stage[stage]

    return draws


def peak_working_set_mb() -> float:
    """The most memory this process has held, in MB."""
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes

        class Counters(ctypes.Structure):
            _fields_ = [
                ("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        counters = Counters()
        counters.cb = ctypes.sizeof(Counters)
        current = ctypes.windll.kernel32.GetCurrentProcess
        current.restype = wintypes.HANDLE
        info = ctypes.windll.psapi.GetProcessMemoryInfo
        info.argtypes = (wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD)
        info.restype = wintypes.BOOL
        if not info(current(), ctypes.byref(counters), counters.cb):
            raise OSError("The process's memory could not be read.")
        return float(counters.PeakWorkingSetSize) / 2**20
    import resource

    return float(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) / 2**10


@dataclass
class Report:
    """What a century comparison found and measured."""

    found: list[Difference] = field(default_factory=list[Difference])
    notes: list[str] = field(default_factory=list[str])
    seconds: dict[str, float] = field(default_factory=dict[str, float])

    def add(self, where: str, found: list[Difference]) -> None:
        self.found += [Difference(f"{where}: {d.name}", d.what) for d in found]

    def time(self, stage: str, seconds: float) -> None:
        self.seconds[stage] = self.seconds.get(stage, 0.0) + seconds


def _held[T](report: Report, where: str, check: Callable[[], T]) -> T | None:
    """Run a case's check of lists, recording a refusal as a difference."""
    try:
        return check()
    except AssertionError as error:
        report.found.append(Difference(where, str(error)))
        return None


def _owned(report: Report, stage: str, boundary: Boundary,
           got: Mapping[str, NDArray[Any]] | None) -> None:
    """A stage's arrays against the arrays its case owns at its boundary."""
    if got is None:
        return
    module = importlib.import_module(f"benchmarks.history_reference.cases.{stage}")
    table = STAGES[stage]
    owns: frozenset[str] | None = getattr(module, "OWNS", table.owns)
    close: frozenset[str] = getattr(module, "CLOSE", table.close)
    expected: dict[str, NDArray[Any]] = {key: boundary[key] for key in boundary}
    if owns is not None:
        absent = sorted(owns - set(expected))
        report.add(stage, [Difference(key, "owned, but not in the dump") for key in absent])
        expected = {key: expected[key] for key in sorted(owns) if key in expected}
    rules = dict.fromkeys(close, Rule.CLOSE)
    report.add(stage, compare_arrays(expected, got, rules, tolerance=table.tolerance))


def compare_stages(report: Report, work: step.Work, reads: Mapping[str, Boundary],
                   given: Mapping[str, str], book: faiths.FaithBook) -> None:
    """Every stage of the century against the boundary its case owns, and its lists."""
    assert work.sites is not None and work.divided is not None and work.potentials is not None
    assert work.settled is not None and work.merger is not None and work.fallen is not None
    assert work.link is not None and work.ruling is not None and work.clients is not None
    assert work.seat is not None and work.wars is not None and work.raided is not None
    assert work.cap_town is not None and work.worth is not None
    assert work.plundered is not None and work.grown is not None and work.after is not None
    assert work.harm is not None and work.borders is not None and work.plain is not None
    assert work.risen is not None and work.provinces is not None and work.old is not None
    year, sites, link, ruling, clients = work.year, work.sites, work.link, work.ruling, work.clients
    wars, raided, plundered, provinces = work.wars, work.raided, work.plundered, work.provinces
    people_b = reads["people"]
    _owned(report, "people", people_b, people_case.arrays(work.people))
    _owned(report, "town_sites", reads["towns-sites"], _held(
        report, "town_sites", lambda: town_sites.arrays(sites, people_b, year)))
    rules = division_case.settings_of(given).division
    _owned(report, "division", reads["division"], division_case.arrays(work.divided, rules))
    _owned(report, "kingdoms", reads["kingdoms"], kingdoms_case.arrays(
        work.potentials, work.settled, work.merger, work.fallen, link))
    report.found += [Difference("kingdoms (merge)", note) for note in
                     kingdoms_case.merge_differences(
                         work.merger, reads["kingdoms"],
                         people_b["prev_step.own"].astype(np.int64))]
    plain: dict[str, NDArray[Any]] = {f"bd.{name}": getattr(work.borders, name) for name in (
        "a", "b", "length_km", "open_km", "contact", "sea_share", "divide_share",
        "river_share", "thin_share", "hours")}
    plain.update({k: v for k, v in relations_case.arrays(None, work.plain).items()
                  if k.startswith("rel.")})
    report.add("relations (plain)",
               compare_arrays({k: reads["kingdoms"][k] for k in plain}, plain))
    court, record = work.court, work.court_record
    if court is not None and record is not None:
        _held(report, "faith_court", lambda: faith_court.check_rows(
            record, court, link.pred, work.previous.creed))
        _owned(report, "faith_court", reads["faith-court"], faith_court.arrays(court, book))
    _owned(report, "houses", reads["houses"], _held(report, "houses", lambda: houses_case.arrays(
        ruling, link.pred, work.previous.houses, people_b.lists().get("houses") or [],
        reads["houses"].lists().get("houses"))))
    _held(report, "relations (forced)",
          lambda: relations_case.check_foes(provinces.foes, reads["houses"]))
    _held(report, "relations (risings)",
          lambda: relations_case.check_clients(clients, reads["relations"]))
    _owned(report, "relations", reads["relations"],
           relations_case.arrays(work.risen.bond, clients.standing))
    _owned(report, "house_seat", reads["house-seat"], house_seat.arrays(work.seat))
    holy = work.holy
    _held(report, "faith_land (wars of faith)",
          lambda: faith_land.check_subjected(holy, reads["house-seat"]))
    _held(report, "wars", lambda: wars_case.check_lists(wars, reads["wars"]))
    _owned(report, "wars", reads["wars"], wars_case.arrays(wars, sites.resettled))
    _held(report, "raids", lambda: raids_case.check_lists(raided, reads["raids"]))
    sure = np.zeros(len(sites.node), dtype=bool)
    _owned(report, "raids", reads["raids"],
           raids_case.arrays(raided, work.cap_town, work.worth, sure))
    old = work.old
    _held(report, "plunder (lever)", lambda: plunder_case.check_lever(
        plundered, plunder.charged(work.judged.dated.rows[plunder.STAGE].events,
                                   work.judged.acts, work.town_ids, work.shock,
                                   work.settings.wars.sack),
        work.town_ids, old, wars.sacked))
    _owned(report, "plunder", reads["plunder"], plunder_case.arrays(plundered))
    harm = work.harm
    for name, mine, theirs in (("sacked", harm.sacked, wars.sacked),
                               ("plundered", harm.plundered, plundered.plundered),
                               ("why", harm.why, plundered.why)):
        if not np.array_equal(mine, theirs):
            report.found.append(Difference(f"harm.{name}", "differs from the stages' arrays"))
    _owned(report, "towns_courts", reads["towns-courts"], towns_courts.arrays(work.grown))
    _, stormed = plunder.damage(work.dated[plunder.STAGE].events, work.town_ids)
    if not np.array_equal(stormed, work.grown.plundered):
        count = int(np.count_nonzero(stormed != work.grown.plundered))
        report.found.append(Difference("plunder (storm)", f"the rows plunder {count} towns "
                                       "other than the towns stage"))
    found = unions_common.check_unions("unions", work.after.unions, work.fallen.own,
                                       reads["unions"])
    report.found += [Difference("unions (list)", note) for note in found]
    _owned(report, "unions", reads["unions"], unions_case.arrays(work.after))
    if work.land is not None:
        _owned(report, "faith_land", reads["faith-land"], faith_land.arrays(work.land, book))


def _in_order(table: Table, keys: tuple[str, ...]) -> Table:
    """The rows of a table that is a set, sorted by ``keys``."""
    if not table.rows or any(key not in table.columns for key in keys):
        return table
    order = np.lexsort(tuple(table[key] for key in reversed(keys)))
    return Table({name: values[order] for name, values in table.columns.items()})


def compare_snapshot(snapshot: Snapshot, carried: Snapshot) -> list[Difference]:
    """The step's snapshot against the prototype's carried state, column by column, the
    made-up identities and leagues left out. A union's land is a set of kingdoms: its
    rows are held in order of union and kingdom."""
    found: list[Difference] = []
    for table_name, table in carried.tables.items():
        mine = snapshot.table(table_name)
        if table_name in SETS:
            table, mine = _in_order(table, SETS[table_name]), _in_order(mine, SETS[table_name])
        for name, theirs in table.columns.items():
            column = Column(table_name, name, theirs.dtype, theirs.ndim)
            if column in carried_case.MADE_UP:
                continue
            if name not in mine.columns:
                found.append(Difference(f"{column}", "missing"))
                continue
            got = mine[name]
            if got.dtype != theirs.dtype or got.shape != theirs.shape:
                found.append(Difference(f"{column}", f"{got.dtype}{got.shape}, expected "
                                                     f"{theirs.dtype}{theirs.shape}"))
                continue
            if not np.array_equal(got, theirs):
                count = int(np.count_nonzero(got != theirs))
                found.append(Difference(f"{column}", f"{count} of {got.size} values differ"))
    return found


def compare_century(history: Path, year: int, *, draws: str = "prototype",
                    potentials: str = "dump") -> Report:
    """The product's century ``year`` against the prototype's dump of it."""
    report = Report()
    dump = open_dump(history, year)
    given = dump.settings()
    people_b = dump.boundary("people")
    scenario = reference_scenario(given, people_b)
    doc = faith_common.document(people_b)
    started = time.perf_counter()
    world = World.of(read_ground(PLANET), scenario)
    report.time("world", time.perf_counter() - started)
    report.add("world", world_differences(world, dump.boundary("start")))
    start = dump.boundary("start")  # read again: only the unit vectors are wanted now
    reads = {name: dump.boundary(name) for name in dump.boundaries() if name != "start"}
    previous = carried_case.snapshot_of(people_b, start, year - CENTURY_YEARS,
                                         (world.lon, world.lat))
    made = reads["kingdoms"]
    theirs = Potentials(made["k.u_p"].astype(np.float64), made["k.u_k"].astype(np.float64))
    handed = step.Given(people_b["people"].astype(np.float64),
                        people_b["low"].astype(np.float64),
                        theirs if potentials == "dump" else None)
    work = step.century(previous, world, scenario, year,
                        draws=prototype_draws(doc) if draws == "prototype" else None,
                        given=handed, timings=report.time)
    if work.empty:
        report.found.append(Difference("century", "settled no kingdom"))
        return report
    report.notes.append(
        f"{len(work.ids)} kingdoms, {len(work.town_ids)} towns, {len(work.events())} events, "
        f"{len(work.plundered.drafts)} drafts of wars, {len(work.results)} results of wars")
    if potentials == "product":
        assert work.potentials is not None and work.fallen is not None
        for name, mine, dumped in (("k.u_p", work.potentials.near, theirs.near),
                                   ("k.u_k", work.potentials.wide, theirs.wide)):
            top = float(np.abs(dumped).max())
            gap = np.abs(mine - dumped)
            scale = np.maximum(np.maximum(np.abs(mine), np.abs(dumped)), 1e-3 * top)
            report.notes.append(
                f"{name}: largest difference {float(gap.max()) / top:.2g} of the largest "
                f"potential; {int(np.count_nonzero(gap > 1e-6 * scale))} places differ by "
                f"more than 1e-6, {int(np.count_nonzero(gap > 1e-4 * scale))} by more than "
                f"1e-4, largest {float((gap / scale).max()):.2g}")
            report.add("potentials", compare_arrays({name: dumped}, {name: mine},
                                                    {name: Rule.CLOSE}, tolerance=1e-3))
        moved = int(np.count_nonzero(work.fallen.own != made["k.own"]))
        report.notes.append(f"places whose kingdom differs: {moved}")
        return report
    if draws == "product":
        return report
    book = faiths.FaithBook.of(faith_common.faiths_of(doc))
    compare_stages(report, work, reads, given, book)
    assert work.roads is not None and work.snapshot is not None
    report.add("roads", roads_differences(work.roads, history, year))
    carried = carried_case.snapshot_of(reads["carry"], start, year, (world.lon, world.lat))
    report.add("snapshot", compare_snapshot(work.snapshot, carried))
    return report


def main(history: Path, year: int, draws: str, potentials: str) -> int:
    started = time.perf_counter()
    report = compare_century(history, year, draws=draws, potentials=potentials)
    for difference in report.found:
        print(f"{difference.name}: {difference.what}")
    for note in report.notes:
        print(note)
    stages = ", ".join(f"{stage} {seconds:.1f}" for stage, seconds in report.seconds.items())
    print(f"seconds: {stages}; all {time.perf_counter() - started:.0f}")
    print(f"peak working set {peak_working_set_mb():.0f} MB")
    print("same" if not report.found else f"{len(report.found)} differences")
    return 1 if report.found else 0
