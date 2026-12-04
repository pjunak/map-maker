"""Each value of a century is set once (LW-R11).

The step refuses a second write of a member of ``Work`` or of the plan, a read before the
write, and a change of an array it stored. A recorder, patched in with the clock, also
holds every write, and every key written to a container the blocks gather in, to the
block of ``WRITERS``; it makes the arrays of every member read-only two levels deep. A
block is the part of ``century()`` between two calls of the clock, named by its stage and,
from the second time a stage runs, its place (``history.relations#2``); ``setup`` comes
before the first."""

import dataclasses
from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from typing import Any, cast

import numpy as np
import pytest
from history_ground import synthetic_ground
from test_history_authored import AUTHORED, BASE, scenario
from test_history_wards import ALL

from map_maker.history.adapters.record_files import encode_rows
from map_maker.history.domain.ground import Ground
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import Snapshot
from map_maker.history.pipeline import authored, fates, kingdoms, step
from map_maker.history.pipeline.world import World

type Writers = Mapping[str, tuple[str, ...]]

# The block of each write. ``work.x`` and ``plan.x``: the member; ``work.rows[stage]``: a
# key; ``work.fixed[]``: any key of a container whose keys are not named here. A member
# written in either of two blocks is written in the first with faiths off (the faith
# stages do not run) or on the path that settles no kingdom. Every key of a container is
# written by one block.
PEOPLE, SITES, KINGDOMS = "history.people", "history.town-sites", "history.kingdoms"
LINEAGE, RELATIONS, RISINGS = "history.kingdoms.lineage", "history.relations", "history.risings"
COURT, STEP, UNIONS = "history.faith-court", "history.step", "history.unions"
EMPTY = "history.troubles"  # the century without kingdoms ends in this block
WRITERS: Writers = {
    # Work(...) and the plan's ``of``
    **{f"work.{m}": (PEOPLE,) for m in (
        "year", "settings", "previous", "people", "plan", "ward", "ledger", "under_way",
        "spared_troubles")},
    **{f"plan.{m}": ("setup",) for m in (
        "scenario", "year", "active", "overrides_before", "carried_scopes", "ledger",
        "reaching", "lingering", "claims", "fits", "resolved", "applied", "beliefs", "acted",
        "union_realms", "province_risers", "provinces", "clients", "realms_given")},
    "work.empty": (SITES, KINGDOMS),  # where the step chooses its path
    "work.sites": (SITES,), "work.town_ids": (SITES,), "work.old": (SITES,),
    "plan.towns": (SITES,),
    "work.rivers": ("history.division",), "work.divided": ("history.division",),
    "work.potentials": ("history.kingdoms.potential",),
    "work.ruled": (KINGDOMS,), "work.settled": (KINGDOMS,),
    "work.pins": (UNIONS,), "work.steer": (UNIONS,), "work.merger": (UNIONS,),
    "plan.union_realms[]": (UNIONS,), "plan.province_risers[]": (UNIONS,),
    "plan.provinces[]": (UNIONS,), "plan.realms_given[]": (UNIONS,),
    "plan.claims[rising/province]": (UNIONS,), "plan.claims[realm]": (UNIONS,),
    "work.fallen": ("history.kingdoms.falls",),
    **{f"work.{m}": (LINEAGE,) for m in ("link", "kingdoms", "ids", "ever", "realm", "rows")},
    **{f"work.{m}": (RELATIONS,) for m in (
        "borders", "power", "plain", "authored_rows", "unified")},
    **{f"plan.{m}": (RELATIONS,) for m in ("kingdoms", "overrides", "found_scopes")},
    "plan.resolved[]": (RELATIONS,),
    "plan.fits[]": (RELATIONS, COURT, f"{RELATIONS}#2", STEP, EMPTY),
    # with faiths off the faith of courts writes nothing of its own: the block before
    "work.court": (COURT, RELATIONS), "work.court_record": (COURT, RELATIONS),
    "plan.beliefs[]": (COURT,), "plan.applied[]": (COURT, f"{RELATIONS}#2"),
    "plan.claims[creed]": (COURT,),
    "work.ruling": ("history.houses",), "work.rows[history.houses]": ("history.houses",),
    "work.provinces": (RISINGS,), "work.bond": (RISINGS,), "work.risen": (RISINGS,),
    "plan.union_clients": (RISINGS,), "plan.clients[]": (RISINGS,),
    "plan.acted[]": (RISINGS,), "plan.claims[rising/client]": (RISINGS,),
    "plan.claims[overlord]": (RISINGS,), "plan.claims[stance]": (RISINGS,),
    "work.clients": (f"{RELATIONS}#2",),
    "work.client_rows": (f"{RISINGS}#2",), "work.authored_causes": (f"{RISINGS}#2",),
    "work.rows[history.risings]": (f"{RISINGS}#2",),
    "work.relations": (f"{RELATIONS}#3",), "work.rows[history.relations]": (f"{RELATIONS}#3",),
    # ``_union_clients_taken`` runs before the clock names the next block
    "work.seat": ("history.house-seat",), "work.unified_clients": ("history.house-seat",),
    # with faiths off, the wars of faith are written empty in the block before
    "work.holy": (f"{COURT}#2", "history.house-seat"),
    "work.holy_record": (f"{COURT}#2", "history.house-seat"),
    "work.rows[history.faith-court]": (f"{COURT}#2",),
    "work.others": ("history.wars",), "work.wars": ("history.wars",),
    "work.cap_town": ("history.raids",), "work.worth": ("history.raids",),
    "work.raided": ("history.raids",), "work.rows[history.raids]": ("history.raids",),
    "work.shock": ("history.plunder",), "work.harm": ("history.plunder",),
    "work.grown": ("history.towns-courts",), "work.spared": ("history.towns-courts",),
    "work.rows[history.town-sites]": ("history.towns-courts",),
    "work.rows[history.towns-courts]": ("history.towns-courts",),
    "plan.claims[size]": ("history.towns-courts",),
    "work.plundered": ("history.plunder#2",), "work.drafts": ("history.plunder#2",),
    "work.rows[history.wars]": ("history.plunder#2",),
    "work.rows[history.plunder]": ("history.plunder#2",),
    "work.roads": ("history.roads",),
    "work.after": (f"{UNIONS}#2",), "work.fixed": (f"{UNIONS}#2",),
    "work.rows[history.unions]": (f"{UNIONS}#2",),
    "work.land": ("history.faith-land", f"{UNIONS}#2"),
    "work.rows[history.faith-land]": ("history.faith-land",),
    "work.rows[history.troubles]": (EMPTY,),
    "work.rows[history.wards]": (STEP,), "work.rows[history.authored]": (STEP,),
    "work.fixed[]": (STEP,), "work.results": (STEP,), "work.results[]": (STEP,),
    "work.same_date": (STEP,), "work.same_date[]": (STEP,), "work.linked": (STEP,),
    "work.columns": (STEP, EMPTY), "work.snapshot": (STEP, EMPTY),
    "work.linked[history.state-facts]": ("history.state-facts",),
    "work.dated": ("history.dating", EMPTY), "work.plans": ("history.dating",),
    "work.fates": ("history.fates", EMPTY),
}


class Mismatch(AssertionError):
    """A write by a block the table does not name."""


class Recorder:
    """The block the step is in, each write with its block, the blocks that read the
    ledger's rows and the calls of ``authored.entries``."""

    def __init__(self, writers: Writers | None) -> None:
        self.writers = writers  # None: learn the table instead of holding writes to it
        self.learned: dict[str, set[str]] = {}
        self.block = "setup"
        self.seen: Counter[str] = Counter()
        self.keys: dict[tuple[int, object], str] = {}
        self.ledger_reads: list[str] = []
        self.entries = 0

    def clock(self, stage: str) -> None:
        self.seen[stage or "done"] += 1
        count = self.seen[stage or "done"]
        self.block = (stage or "done") + ("" if count == 1 else f"#{count}")

    def century(self) -> None:
        self.block, self.keys, self.entries = "setup", {}, 0
        self.seen.clear()

    def wrote(self, what: str, container: object = None, key: object = None) -> None:
        if container is not None:  # a key of a container: by one block
            first = self.keys.setdefault((id(container), key), self.block)
            if first != self.block:
                raise Mismatch(f"{what} key {key!r} written in {self.block}, and before in "
                               f"{first}")
        if self.writers is None:
            self.learned.setdefault(what, set()).add(self.block)
            return
        allowed = self.writers.get(what)
        if allowed is None and container is not None:
            allowed = self.writers.get(what.split("[")[0] + "[]")
        if allowed is None:
            raise Mismatch(f"{what} is written in {self.block}; WRITERS does not name it")
        if self.block not in allowed:
            raise Mismatch(f"{what} key {key!r} written in {self.block}, not in {allowed}"
                           if container is not None else
                           f"{what} written in {self.block}, not in {allowed}")


def freeze(value: object, depth: int = 0) -> None:
    """Make the arrays of a value read-only, two levels deep."""
    if isinstance(value, np.ndarray):
        value.setflags(write=False)
    elif depth >= 2:
        return
    elif dataclasses.is_dataclass(value) and not isinstance(value, type):
        for f in dataclasses.fields(value):
            if hasattr(value, f.name):
                freeze(getattr(value, f.name), depth + 1)
    elif isinstance(value, (tuple, list)):
        for item in cast(Iterable[object], value):
            freeze(item, depth + 1)
    elif isinstance(value, dict):
        for item in cast(dict[object, object], value).values():
            freeze(item, depth + 1)


def recording(recorder: Recorder, what: str, value: Any, key_of: Callable[[Any], str] = str
              ) -> Any:
    """``value`` as a container that tells the recorder each key written to it."""

    def note(container: object, key: object) -> None:
        recorder.wrote(f"{what}[{key_of(key)}]", container, key)

    if type(value) is dict:
        class Keys(dict[Any, Any]):
            def __setitem__(self, key: Any, item: Any) -> None:
                note(self, key)
                super().__setitem__(key, item)

            def setdefault(self, key: Any, default: Any = None) -> Any:
                note(self, key)
                return super().setdefault(key, default)

            def update(self, *args: Any, **kwargs: Any) -> None:
                for key in dict[Any, Any](*args, **kwargs):
                    note(self, key)
                super().update(*args, **kwargs)

            def pop(self, key: Any, *default: Any) -> Any:
                note(self, key)
                return super().pop(key, *default)

        return Keys(cast(dict[Any, Any], value))
    if type(value) is list:
        class Items(list[Any]):
            def append(self, item: Any) -> None:
                recorder.wrote(f"{what}[]")
                super().append(item)

            def extend(self, items: Iterable[Any]) -> None:
                recorder.wrote(f"{what}[]")
                super().extend(items)

        return Items(cast(list[Any], value))
    if type(value) is set:
        class Members(set[Any]):
            def add(self, item: Any) -> None:
                recorder.wrote(f"{what}[]")
                super().add(item)

        return Members(cast(set[Any], value))
    return value


# Containers whose keys are recorded, and how a key is named in WRITERS.
NAMED_KEYS = {"rows": str, "linked": str}
KEYED = ("fixed", "results", "same_date", "authored_rows", "authored_causes", "unified",
         "unified_clients")
GATHERING = ("fits", "resolved", "applied", "beliefs", "acted", "union_realms",
             "province_risers", "provinces", "clients", "realms_given")


def claim_kind(thing: Any) -> str:
    return f"{thing[0]}/{thing[1]}" if thing[0] == "rising" else str(thing[0])


def install(monkeypatch: pytest.MonkeyPatch, recorder: Recorder) -> None:
    """Patch the recorder into the step: ``Work``, the plan, the clock, the ledger's rows
    and ``authored.entries``."""
    base_work, base_plan = step.Work, authored.Century

    class Recording(base_work):
        def __setattr__(self, name: str, value: object) -> None:
            recorder.wrote(f"work.{name}")
            if name in NAMED_KEYS or name in KEYED:
                value = recording(recorder, f"work.{name}", value,
                                  NAMED_KEYS.get(name, lambda _: ""))
            freeze(value)
            super().__setattr__(name, value)

    class RecordingPlan(base_plan):
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            super().__init__(*args, **kwargs)
            for name in GATHERING:
                object.__setattr__(self, name, recording(recorder, f"plan.{name}",
                                                         getattr(self, name), lambda _: ""))
            object.__setattr__(self.claims, "known", recording(
                recorder, "plan.claims", self.claims.known, claim_kind))

        def __setattr__(self, name: str, value: object) -> None:
            recorder.wrote(f"plan.{name}")
            freeze(value)
            super().__setattr__(name, value)

    tick = step._Clock.__call__  # pyright: ignore[reportPrivateUsage]

    def clock(self: Any, stage: str) -> None:
        tick(self, stage)
        recorder.clock(stage)

    rows = fates.Ledger.rows

    def ledger_rows(self: fates.Ledger) -> Any:
        recorder.ledger_reads.append(recorder.block)
        return rows(self)

    entries = authored.entries

    def counted(made: Scenario) -> Any:
        recorder.entries += 1
        return entries(made)

    monkeypatch.setattr(step, "Work", Recording)
    monkeypatch.setattr(authored, "Century", RecordingPlan)
    monkeypatch.setattr(step._Clock, "__call__", clock)  # pyright: ignore[reportPrivateUsage]
    monkeypatch.setattr(fates.Ledger, "rows", ledger_rows)
    monkeypatch.setattr(authored, "entries", counted)


def stored(work: step.Work) -> tuple[bytes, ...]:
    """A century as the build stores it, in bytes: its rows, fates, algorithms and every
    array of its snapshot."""
    century = work.century()
    out = [encode_rows(century.entities), encode_rows(century.events),
           encode_rows(century.facts), repr(century.fates).encode(),
           repr(sorted(century.algorithms.items())).encode()]
    for name, table in sorted(century.snapshot.tables.items()):
        for column, values in sorted(table.columns.items()):
            out.append(f"{name}.{column}:{values.dtype}:{values.shape}".encode())
            out.append(np.ascontiguousarray(values).tobytes())
    return tuple(out)


type Case = tuple[Scenario, Snapshot, Iterable[int], step.Given | None]


def run(world: World, case: Case, recorder: Recorder | None = None
        ) -> list[tuple[step.Work, tuple[bytes, ...]]]:
    made, previous, years, given = case
    out: list[tuple[step.Work, tuple[bytes, ...]]] = []
    for year in years:
        if recorder is not None:
            recorder.century()
        work = step.century(previous, world, made, year, given=given)
        if recorder is not None:
            assert recorder.entries == 1
            ledger = {b for b in recorder.ledger_reads}
            assert ledger <= ({"history.troubles"} if work.empty else {"history.fates"})
            recorder.ledger_reads.clear()
        out.append((work, stored(work)))
        previous = work.snapshot
    return out


@pytest.fixture(scope="module")
def ground() -> Ground:
    return synthetic_ground()


def plain_until(ground: Ground, made: Scenario, last: int) -> list[step.Work]:
    world = World.of(ground, made)
    return [w for w, _ in run(world, (made, Snapshot.empty(0), range(100, last + 1, 100),
                                      None))]


def make_cases(ground: Ground) -> dict[str, tuple[World, Case]]:
    """The gate's cases on the synthetic world."""
    authored_s = scenario(AUTHORED)
    town = plain_until(ground, authored_s, 200)[-1].town_ids[0]
    warded = scenario(AUTHORED | {"events": [*AUTHORED["events"], {
        "id": "event-the-ward", "kind": "custom", "start": {"year": 230},
        "lasts": {"years": 150},
        "effects": [{"lever": "protect", "target": str(town), "harms": list(ALL)}]}]})
    no_faith = Scenario("synthetic", settings=Settings().with_values({"FAITH": False}))
    disloyal = Scenario("synthetic", settings=Settings().with_values({"LOYAL": False}))
    plain = Scenario("synthetic")
    famine_doc = BASE | {"events": [e for e in AUTHORED["events"]
                                    if e["id"] == "event-the-famine"]}
    famine = scenario(famine_doc)
    nobody = np.zeros(ground.mesh.xyz.shape[0])
    empty = step.Given(people=nobody, low=nobody)
    out: dict[str, tuple[World, Case]] = {}
    for name, made, start, years, given in (
            ("authored", authored_s, None, range(100, 401, 100), None),
            ("warded", warded, None, range(100, 401, 100), None),
            ("no faith", no_faith, None, range(100, 301, 100), None),
            ("not loyal", disloyal, None, (100,), None),
            ("no kingdoms", plain, 200, (300,), empty),
            ("famine without kingdoms", famine, 500, (600,), empty)):
        world = World.of(ground, made)
        previous = Snapshot.empty(0) if start is None else plain_until(
            ground, made, start)[-1].snapshot
        out[name] = world, (made, previous, years, given)
    return out


@pytest.fixture(scope="module")
def cases(ground: Ground) -> dict[str, tuple[World, Case]]:
    return make_cases(ground)


CASES = ("authored", "warded", "no faith", "not loyal", "no kingdoms",
         "famine without kingdoms")


@pytest.mark.parametrize("name", CASES)
def test_every_value_is_written_once_by_the_block_of_the_table(
        cases: dict[str, tuple[World, Case]], name: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    world, case = cases[name]
    plain = [s for _, s in run(world, case)]
    recorder = Recorder(WRITERS)
    install(monkeypatch, recorder)
    recorded = run(world, case, recorder)
    assert [s for _, s in recorded] == plain  # the recorder changes nothing
    if name.endswith("without kingdoms") or name == "no kingdoms":
        assert all(w.empty for w, _ in recorded)
    else:
        assert not any(w.empty for w, _ in recorded)


def one_century(ground: Ground) -> tuple[World, Scenario]:
    made = scenario(AUTHORED)
    return World.of(ground, made), made


def blocks(monkeypatch: pytest.MonkeyPatch) -> Recorder:
    """The clock's block alone, without the recorder's checks: the step's own refusals."""
    recorder = Recorder(None)
    tick = step._Clock.__call__  # pyright: ignore[reportPrivateUsage]

    def clock(self: Any, stage: str) -> None:
        tick(self, stage)
        recorder.clock(stage)

    monkeypatch.setattr(step._Clock, "__call__", clock)  # pyright: ignore[reportPrivateUsage]
    return recorder


def test_a_read_before_the_write_fails(ground: Ground, monkeypatch: pytest.MonkeyPatch
                                       ) -> None:
    world, made = one_century(ground)
    recorder = blocks(monkeypatch)
    others = step._others  # pyright: ignore[reportPrivateUsage]

    def early(work: step.Work, subjected: Any) -> Any:
        assert work.grown is not None  # written later, by history.towns-courts
        return others(work, subjected)

    monkeypatch.setattr(step, "_others", early)
    with pytest.raises(AttributeError, match="grown"):
        step.century(Snapshot.empty(0), world, made, 100)
    assert recorder.block == "history.wars"


def test_a_second_write_fails(ground: Ground, monkeypatch: pytest.MonkeyPatch) -> None:
    world, made = one_century(ground)
    recorder = blocks(monkeypatch)
    fit = step._fit_unions  # pyright: ignore[reportPrivateUsage]

    def twice(work: step.Work, *args: Any) -> None:
        work.power = work.power
        fit(work, *args)

    monkeypatch.setattr(step, "_fit_unions", twice)
    with pytest.raises(step.StepError, match=r"work\.power is written twice"):
        step.century(Snapshot.empty(0), world, made, 100)
    assert recorder.block == "history.relations"


def test_a_change_of_a_stored_array_fails(ground: Ground, monkeypatch: pytest.MonkeyPatch
                                          ) -> None:
    world, made = one_century(ground)
    recorder = blocks(monkeypatch)
    settle = kingdoms.settle

    def changed(*args: Any) -> Any:
        divided = args[5]
        divided[0] = not divided[0]
        return settle(*args)

    monkeypatch.setattr(kingdoms, "settle", changed)
    with pytest.raises(ValueError, match="read-only"):
        step.century(Snapshot.empty(0), world, made, 100)
    assert recorder.block == "history.kingdoms"


def test_a_key_written_by_another_block_fails(ground: Ground,
                                              monkeypatch: pytest.MonkeyPatch) -> None:
    world, made = one_century(ground)
    others = step._others  # pyright: ignore[reportPrivateUsage]

    def keyed(work: step.Work, subjected: Any) -> Any:
        out = others(work, subjected)
        work.authored_rows[Identity.parse("event-a-late-row")] = work.kingdoms.events[0]
        return out

    install(monkeypatch, Recorder(WRITERS))
    monkeypatch.setattr(step, "_others", keyed)
    with pytest.raises(Mismatch, match=r"work\.authored_rows.*history\.wars"):
        step.century(Snapshot.empty(0), world, made, 100)
