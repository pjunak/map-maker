"""Each value of a century is set once (LW-R11).

The step refuses a second write of a member of ``Work`` or of the plan, a read before the
write (no member has a default), and a change of an array or a container it stored. A
recorder, patched in with the clock, also holds every write, and every key written to a
container the blocks gather in, to the block of ``WRITERS`` on the century's path; it
makes the arrays of every member read-only two levels deep and, at the century's end,
fails when a gathering container was changed through another name than the member. A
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

# The block of each write on the path with kingdoms and faiths. ``work.x`` and ``plan.x``:
# the member; ``work.rows[stage]``: a key; ``work.fixed[]``: any key of a container whose
# keys are not named here. ``NO_FAITH`` and ``EMPTY_PATH`` give the blocks that differ with
# faiths off (the faith stages do not run) and on the path that settles no kingdom. Every
# key of a container is written by one block.
PEOPLE, SITES, KINGDOMS = "history.people", "history.town-sites", "history.kingdoms"
LINEAGE, RELATIONS, RISINGS = "history.kingdoms.lineage", "history.relations", "history.risings"
COURT, STEP, UNIONS = "history.faith-court", "history.step", "history.unions"
EMPTY = "history.troubles"  # the century without kingdoms ends in this block
WRITERS: Writers = {
    # Work(...) and the plan's ``of``
    **{f"work.{m}": (PEOPLE,) for m in (
        "year", "settings", "previous", "people", "plan", "ward", "ledger", "spared_troubles")},
    **{f"plan.{m}": ("setup",) for m in (
        "scenario", "year", "active", "overrides_before", "carried_scopes", "ledger",
        "reaching", "claims", "fits", "resolved", "applied", "beliefs", "acted",
        "union_realms", "province_risers", "provinces", "clients", "realms_given")},
    "work.empty": (KINGDOMS,),  # where the step chooses its path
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
    "plan.fits[]": (RELATIONS, COURT, f"{RELATIONS}#2", STEP),
    "work.court": (COURT,), "work.court_record": (COURT,),
    "plan.beliefs[]": (COURT,), "plan.applied[]": (COURT, f"{RELATIONS}#2"),
    "plan.claims[creed]": (COURT,),
    "work.ruling": ("history.houses",), "work.rows[history.houses]": ("history.houses",),
    "work.provinces": (RISINGS,), "work.bond": (RISINGS,), "work.risen": (RISINGS,),
    "plan.union_clients": (RISINGS,), "plan.clients[]": (RISINGS,),
    "plan.acted[]": (RISINGS,), "plan.claims[rising/client]": (RISINGS,),
    "plan.claims[overlord]": (RISINGS,), "plan.claims[stance]": (RISINGS,),
    "work.clients": (f"{RELATIONS}#2",),
    "work.client_rows": (f"{RISINGS}#2",), "work.authored_causes": (f"{RISINGS}#2",),
    "work.placed": (f"{RISINGS}#2",),
    "work.rows[history.risings]": (f"{RISINGS}#2",),
    "work.relations": (f"{RELATIONS}#3",), "work.rows[history.relations]": (f"{RELATIONS}#3",),
    # ``_union_clients_taken`` runs before the clock names the next block
    "work.seat": ("history.house-seat",), "work.unified_clients": ("history.house-seat",),
    "work.holy": (f"{COURT}#2",), "work.holy_record": (f"{COURT}#2",),
    "work.rows[history.faith-court]": (f"{COURT}#2",),
    "work.others": ("history.wars",), "work.wars": ("history.wars",),
    "work.cap_town": ("history.raids",), "work.worth": ("history.raids",),
    "work.raided": ("history.raids",), "work.rows[history.raids]": ("history.raids",),
    "work.shock": ("history.plunder",), "work.plundered": ("history.plunder",),
    "work.judged": ("history.wards",), "work.harm": ("history.wards",),
    "work.grown": ("history.towns-courts",), "work.spared": ("history.towns-courts",),
    "work.rows[history.town-sites]": ("history.plunder",),
    "work.rows[history.towns-courts]": ("history.towns-courts",),
    "plan.claims[size]": ("history.towns-courts",),
    "work.storms": ("history.plunder#2",),
    "work.rows[history.wars]": ("history.plunder",),
    "work.rows[history.plunder]": ("history.plunder#2",),
    "work.roads": ("history.roads",),
    "work.after": (f"{UNIONS}#2",), "work.fixed": (f"{UNIONS}#2",),
    "work.rows[history.unions]": (f"{UNIONS}#2",),
    "work.land": ("history.faith-land",),
    "work.rows[history.faith-land]": ("history.faith-land",),
    "work.rows[history.troubles]": (EMPTY,),
    "work.rows[history.authored]": (EMPTY,), "work.rows[history.wards]": (STEP,),
    "work.fixed[]": (STEP,), "work.results": (STEP,), "work.results[]": (STEP,),
    "work.same_date": (STEP,), "work.same_date[]": (STEP,), "work.linked": (STEP,),
    "work.columns": (STEP,), "work.snapshot": (STEP,),
    "work.linked[history.state-facts]": ("history.state-facts",),
    "work.dated": ("history.dating#2",), "work.plans": ("history.dating#2",),
    "work.fates": ("history.fates",),
}
# With faiths off the faith stages write their members empty in the block before.
NO_FAITH: Writers = {
    "work.court": (RELATIONS,), "work.court_record": (RELATIONS,),
    "work.holy": ("history.house-seat",), "work.holy_record": ("history.house-seat",),
    "work.land": (f"{UNIONS}#2",),
}
# The century without kingdoms: chosen after the town sites (none) or the kingdoms (none
# settled); ``_empty`` writes the rest in the troubles' block.
EMPTY_PATH: Writers = {
    "work.empty": (SITES, KINGDOMS), "plan.kingdoms": (SITES, KINGDOMS),
    "plan.fits[]": (EMPTY,),
    **{f"work.{m}": (EMPTY,) for m in ("columns", "snapshot", "dated", "fates")},
}


class Mismatch(AssertionError):
    """A write by a block the table does not name."""


class Recorder:
    """The block the step is in and the century's path, each write with its block, the
    gathering containers the step handed over, the blocks that read the ledger's rows and
    the calls of ``authored.entries``."""

    def __init__(self, writers: Writers | None) -> None:
        self.writers = writers  # None: learn the table instead of holding writes to it
        self.learned: dict[str, set[str]] = {}
        self.block = "setup"
        self.seen: Counter[str] = Counter()
        self.keys: dict[tuple[int, object], str] = {}
        self.ledger_reads: list[str] = []
        self.entries = 0
        self.faith: bool | None = None  # the path, as ``settings`` and ``empty`` tell it
        self.empty: bool | None = None
        self.handed: list[tuple[str, Any, Any]] = []  # a member, its object, its content

    def clock(self, stage: str) -> None:
        self.seen[stage or "done"] += 1
        count = self.seen[stage or "done"]
        self.block = (stage or "done") + ("" if count == 1 else f"#{count}")

    def century(self) -> None:
        self.block, self.keys, self.entries = "setup", {}, 0
        self.faith = self.empty = None
        self.handed = []
        self.seen.clear()

    def allowed(self, what: str) -> tuple[str, ...] | None:
        """The blocks that may write ``what`` on the century's path."""
        assert self.writers is not None
        for table, on in ((EMPTY_PATH, self.empty is True), (NO_FAITH, self.faith is False)):
            if on and what in table:
                return table[what]
        return self.writers.get(what)

    def wrote(self, what: str, container: object = None, key: object = None) -> None:
        if container is not None:  # a key of a container: by one block
            first = self.keys.setdefault((id(container), key), self.block)
            if first != self.block:
                raise Mismatch(f"{what} key {key!r} written in {self.block}, and before in "
                               f"{first}")
        if self.writers is None:
            self.learned.setdefault(what, set()).add(self.block)
            return
        allowed = self.allowed(what)
        if allowed is None and container is not None:
            allowed = self.allowed(what.split("[")[0] + "[]")
        if allowed is None:
            raise Mismatch(f"{what} is written in {self.block}; WRITERS does not name it")
        if self.block not in allowed:
            raise Mismatch(f"{what} key {key!r} written in {self.block}, not in {allowed}"
                           if container is not None else
                           f"{what} written in {self.block}, not in {allowed}")

    def hand(self, what: str, value: dict[Any, Any]) -> None:
        """The step stored ``value`` as a gathering member: the recorder holds a copy, so
        a change of ``value`` itself would go unseen; ``finish`` refuses one."""
        self.handed.append((what, value, list(value.items())))

    def finish(self) -> None:
        """At the century's end: no container the step handed over has changed since."""
        for what, value, held in self.handed:
            now = list(cast(dict[Any, Any], value).items())
            if len(now) != len(held) or any(
                    a[0] != b[0] or a[1] is not b[1] for a, b in zip(now, held, strict=True)):
                raise Mismatch(f"{what} was changed through another name after the step "
                               "stored it")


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


# The methods that change a dict, a list and a set in place.
DICT_WRITES = ("__setitem__", "__delitem__", "setdefault", "pop", "update", "__ior__",
               "popitem", "clear")
LIST_WRITES = ("append", "extend", "insert", "__setitem__", "__delitem__", "__iadd__",
               "__imul__", "pop", "remove", "clear", "sort", "reverse")
SET_WRITES = ("add", "update", "__ior__", "__iand__", "__isub__", "__ixor__", "discard",
              "remove", "pop", "clear", "difference_update", "intersection_update",
              "symmetric_difference_update")


def noting(base: type, names: Iterable[str],
           note: Callable[[Any, str, tuple[Any, ...], dict[str, Any]], None]) -> type:
    """A subclass of ``base`` whose methods ``names`` call ``note`` before they change it."""

    def wrapped(name: str) -> Callable[..., Any]:
        method = getattr(base, name)

        def write(self: Any, *args: Any, **kwargs: Any) -> Any:
            note(self, name, args, kwargs)
            return method(self, *args, **kwargs)

        return write

    return type(f"Recording{base.__name__}", (base,), {n: wrapped(n) for n in names})


def written_keys(container: dict[Any, Any], name: str, args: tuple[Any, ...],
                 kwargs: dict[str, Any]) -> list[Any]:
    """The keys a call of the dict method ``name`` changes."""
    if name in ("update", "__ior__"):
        return list(dict[Any, Any](*args, **kwargs))
    if name == "clear":
        return list(container)
    if name == "popitem":
        return list(container)[-1:]
    return [args[0]]


def recording(recorder: Recorder, what: str, value: Any, key_of: Callable[[Any], str] = str
              ) -> Any:
    """``value`` as a container that tells the recorder each key written to it (each
    change of a list or a set)."""

    def keys(container: Any, name: str, args: tuple[Any, ...], kwargs: dict[str, Any]
             ) -> None:
        for key in written_keys(container, name, args, kwargs):
            recorder.wrote(f"{what}[{key_of(key)}]", container, key)

    def items(container: Any, name: str, args: tuple[Any, ...], kwargs: dict[str, Any]
              ) -> None:
        recorder.wrote(f"{what}[]")

    if type(value) is dict:
        return noting(dict, DICT_WRITES, keys)(value)
    if type(value) is list:
        return noting(list, LIST_WRITES, items)(value)
    if type(value) is set:
        return noting(set, SET_WRITES, items)(value)
    return value


# Containers whose keys are recorded, and how a key is named in WRITERS.
NAMED_KEYS = {"rows": str, "linked": str}
KEYED = ("fixed", "results", "same_date", "authored_rows", "authored_causes", "unified")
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
            if name == "settings":
                recorder.faith = bool(cast(Settings, value).faith.faith)
            elif name == "empty":
                recorder.empty = bool(value)
            recorder.wrote(f"work.{name}")
            if name in NAMED_KEYS or name in KEYED:
                recorder.hand(f"work.{name}", cast(dict[Any, Any], value))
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
            recorder.finish()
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


# The members that gather keys from several blocks: they alone are stored mutable, and
# the plan's alone are made empty with the plan.
WORK_GATHERING = frozenset(("rows", "linked", "fixed", "results", "same_date",
                            "authored_rows", "authored_causes", "unified"))
PLAN_GATHERING = frozenset(("resolved", "clients", "provinces", "fits", "claims", "beliefs",
                            "acted", "province_risers", "union_realms", "realms_given",
                            "applied"))


@pytest.mark.parametrize(("owner", "gathering"), ((step.Work, frozenset[str]()),
                                                  (authored.Century, PLAN_GATHERING)))
def test_no_member_has_a_default(owner: type, gathering: frozenset[str]) -> None:
    defaults = {f.name for f in dataclasses.fields(owner)
                if f.default is not dataclasses.MISSING
                or f.default_factory is not dataclasses.MISSING}
    assert defaults == gathering
    assert step.Work.GATHERING == WORK_GATHERING
    assert authored.Century.GATHERING == PLAN_GATHERING


def test_a_stored_container_cannot_change(ground: Ground, monkeypatch: pytest.MonkeyPatch
                                          ) -> None:
    world, made = one_century(ground)
    recorder = blocks(monkeypatch)
    others = step._others  # pyright: ignore[reportPrivateUsage]

    def changed(work: step.Work, subjected: Any) -> Any:
        assert work.plan is not None
        towns = cast(Any, work.plan.towns)
        first = next(iter(towns))
        towns[first] = towns[first]
        return others(work, subjected)

    monkeypatch.setattr(step, "_others", changed)
    with pytest.raises(TypeError, match="does not support item assignment"):
        step.century(Snapshot.empty(0), world, made, 100)
    assert recorder.block == "history.wars"


@pytest.mark.parametrize("name", ("warded", "no faith", "no kingdoms"))
def test_only_the_gathering_containers_are_stored_mutable(
        cases: dict[str, tuple[World, Case]], name: str) -> None:
    world, (made, previous, years, given) = cases[name]
    for work, _ in run(world, (made, previous, list(years)[:2], given)):
        mutable = {n for n, v in vars(work).items() if isinstance(v, (dict, list, set))}
        assert mutable <= WORK_GATHERING
        if work.plan is not None:
            assert {n for n, v in vars(work.plan).items()
                    if isinstance(v, (dict, list, set))} <= PLAN_GATHERING


def test_a_gathering_container_changed_through_another_name_fails(
        ground: Ground, monkeypatch: pytest.MonkeyPatch) -> None:
    world, made = one_century(ground)
    kept: list[dict[Identity, list[Identity]]] = []
    by_hand = step._risings_by_hand  # pyright: ignore[reportPrivateUsage]
    others = step._others  # pyright: ignore[reportPrivateUsage]

    def keep(work: step.Work) -> dict[Identity, list[Identity]]:
        kept.append(by_hand(work))
        return kept[-1]

    def change(work: step.Work, subjected: Any) -> Any:
        kept[0][Identity.parse("event-a-late-cause")] = []
        return others(work, subjected)

    recorder = Recorder(WRITERS)
    install(monkeypatch, recorder)
    monkeypatch.setattr(step, "_risings_by_hand", keep)
    monkeypatch.setattr(step, "_others", change)
    with pytest.raises(Mismatch, match=r"work\.authored_causes was changed"):
        run(world, (made, Snapshot.empty(0), (100,), None), recorder)


# A member written in either of two blocks by path: the block of the other path refuses.
OTHER_PATH = (
    *((f"work.{m}", RELATIONS, "faiths", "no faiths") for m in ("court", "court_record")),
    *((f"work.{m}", "history.house-seat", "faiths", "no faiths")
      for m in ("holy", "holy_record")),
    ("work.land", f"{UNIONS}#2", "faiths", "no faiths"),
    ("plan.fits[]", EMPTY, "kingdoms", "no kingdoms"),
    *((f"work.{m}", EMPTY, "kingdoms", "no kingdoms")
      for m in ("columns", "snapshot", "dated", "fates")),
)


@pytest.mark.parametrize(("what", "block", "wrong", "right"), OTHER_PATH)
def test_a_block_of_the_other_path_is_refused(what: str, block: str, wrong: str, right: str
                                              ) -> None:
    def on(path: str) -> Recorder:
        recorder = Recorder(WRITERS)
        recorder.faith, recorder.empty = path != "no faiths", path == "no kingdoms"
        recorder.block = block
        return recorder

    on(right).wrote(what)
    with pytest.raises(Mismatch, match="not in"):
        on(wrong).wrote(what)


def test_a_faith_member_written_in_the_block_before_fails_with_faiths(
        ground: Ground, monkeypatch: pytest.MonkeyPatch) -> None:
    world, made = one_century(ground)
    fit = step._fit_unions  # pyright: ignore[reportPrivateUsage]

    def early(work: step.Work, *args: Any) -> None:
        fit(work, *args)
        work.court = None  # as the step writes it with faiths off

    install(monkeypatch, Recorder(WRITERS))
    monkeypatch.setattr(step, "_fit_unions", early)
    with pytest.raises(Mismatch, match=r"work\.court written in history\.relations"):
        step.century(Snapshot.empty(0), world, made, 100)
