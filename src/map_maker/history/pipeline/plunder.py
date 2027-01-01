"""Plunder: which towns armies, raids and unrest plunder in a century, and why (LW-B5).

Ported from the research prototype (the plunder draw and ``UNREST`` of ``t2_towns.py``),
after the reports on [costly wars](docs/research/living-world/2026-11-11-costly-wars.md),
[annexation with a reach](docs/research/living-world/2026-11-14-annexation-with-a-reach.md)
and [clients that rise](docs/research/living-world/2026-11-18-clients-that-rise.md):

- A town is plundered with the chance its armies gave it (``marches.py``), a sitting
  capital ``WAR_CAPITAL`` times as likely, and for certain when its stronghold fell to
  a raid or a raid took it as its prize (``raids.py``); one draw belongs to the town and
  the century.
- Far from its court a town is plundered in revolts, feuds and by bands nobody stops:
  with ``UNREST`` at 20,000 people, growing with its people, from nothing at the first
  distance of ``UNREST_KM`` to the full chance at the second; a client's town far from
  its overlord's court with ``UNREST_LORD`` of that. A court keeps its own seat.

Every harm is an event: a ``sack`` for each war or raid that plundered a town or sacked it
as a capital (LW-R8: every raid that took it, so a cause that goes takes only its own
row), an ``unrest`` for a town plundered in unrest. ``plunder`` proposes them, with what
each cause did (``Act``); once they are dated and the judge (``harm.py``) has turned away
those that fall on a day of a ward, ``charged`` gives those that stand their effects,
through the ``town_damage`` lever: a plunder's lasting loss of trade (half at once, the
rest later), a sack's blow regained within the town's lag. How severe the lasting losses
of a town and century are is one draw of the towns' (``towns.scar_shock``). Several weigh
less and less (LW-R8): the first harm by day takes the whole share, the second half of it,
the third a quarter. An unrest counts as one, and so does everything a war or raid did to
the town, but a sack of the capital alone does not. ``felt`` and ``Scars`` read the harms
back from the effects for the towns, so that the record and the town agree.

A conqueror who moves his court into a town he stormed (the towns stage) sacks it on the
century's last day (LW-R8): ``storm`` adds the storm to his war's ``sack`` of the town,
or writes one, and it brings the town's next lasting loss, unless that sack has one.
The ``why`` bits of a town are 1 by an army, 2 its stronghold fell to a raid, 4 a raid's
prize, 8 stormed by a conqueror who moved in (the towns stage) and 16 in unrest.
"""

from collections import Counter
from collections.abc import Iterable, Mapping, Sequence, Set
from dataclasses import dataclass, replace
from typing import Protocol, cast

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain import chance
from map_maker.history.domain.ids import Identity, act_identity
from map_maker.history.domain.record import Effect, Event, EventKind, Lever
from map_maker.history.domain.settings import Settings
from map_maker.history.pipeline import town_records as rows
from map_maker.history.pipeline import wards
from map_maker.history.pipeline.draws import Draws
from map_maker.history.pipeline.marches import Blame, WarDraft, Wars, with_sacks
from map_maker.history.pipeline.raids import Raided
from map_maker.history.pipeline.spans import Sack, SackKind, Spot

type B = NDArray[np.bool_]
type U8 = NDArray[np.uint8]
type I64 = NDArray[np.int64]
type F32 = NDArray[np.float32]
type F64 = NDArray[np.float64]

STAGE = "history.plunder"
ALGORITHM = "plunder@8"

DRAW = chance.salt("history.plunder.draw")  # a town is plundered by an army
UNREST = chance.salt("history.plunder.unrest")  # a town is plundered in unrest

ON_MARCH, STRONGHOLD_FELL, PRIZE, STORMED, IN_UNREST = 1, 2, 4, 8, 16
SCARRING = frozenset({wards.SACK, wards.RAID, wards.UNREST})
"""The harms that bring a town a lasting loss."""
_BITS: Mapping[str, int] = {
    wards.CONQUEST: 0, wards.SACK: ON_MARCH, wards.RAID: STRONGHOLD_FELL | PRIZE,
    wards.UNREST: IN_UNREST,
}


@dataclass(frozen=True)
class Act:
    """What one war, raid or unrest did to a town: the town's index, the event that caused
    it and the kingdom that brought it (None where there is none), its harms as wards list
    them, its ``why`` bits and its row, which a town founded in the century does not
    have."""

    town: int
    cause: Identity | None
    attacker: Identity | None
    harms: frozenset[str]
    why: int
    row: Identity | None

    def without(self, away: Set[str]) -> Act:
        """The act without the harms ``away``."""
        gone = sum(_BITS[harm] for harm in away)
        return replace(self, harms=self.harms - away, why=self.why & ~gone)


@dataclass(frozen=True, eq=False)
class Struck:
    """What the century's wars and raids did to each town before the plunder draw: the
    chance armies gave it and the war that gave it, its capital sacked and by whom, and
    plundered for certain because its stronghold fell or as a prize, and by which raids."""

    chance: F64
    chance_by: tuple[Blame | None, ...]
    sacked: B
    sacked_by: tuple[Blame | None, ...]
    sure: B
    fell: B
    prize: B
    taken_by: tuple[tuple[Blame, ...], ...]

    @classmethod
    def of(cls, wars: Wars, raided: Raided) -> Struck:
        return cls(wars.chance, wars.chance_by, wars.sacked, wars.sacked_by, raided.taken,
                   raided.fell, raided.prize, raided.by)


@dataclass(frozen=True, eq=False)
class Peace:
    """Where the peace is kept: each town's kingdom (-1 nobody) and the weight of its
    people (``marches.weight`` with ``WAR_SIZE``); each kingdom's crown and the town its
    court sits in before it is chosen anew (-1 none), and the town of its court or else of
    its heart."""

    town_kingdom: I64
    grow: F64
    crown: I64
    court: I64
    capital: I64


@dataclass(frozen=True, eq=False)
class Plundered:
    """The chance of plunder after a sitting capital's defence, the towns plundered for
    certain, the plundered towns and why, the rows without their effects, the drafts of the
    century's wars with their sacks, and what each cause did to each town."""

    chance: F64
    sure: B
    plundered: B
    why: U8
    events: tuple[Event, ...]
    drafts: tuple[WarDraft, ...]
    acts: tuple[Act, ...]


def plunder(
    year: int, settings: Settings, draws: Draws, towns: I64, town_ids: Sequence[Identity],
    old: B, struck: Struck, peace: Peace, kingdom_ids: Sequence[Identity],
    drafts: Sequence[WarDraft], unit: F32, radius_km: float, lon: F64, lat: F64,
) -> Plundered:
    """The plunder of the century ending in ``year`` in its towns (``towns``, their
    identities and whether each stood last century: only those get rows)."""
    wars = settings.wars
    count = len(towns)
    hit = np.array(struck.chance, dtype=np.float64, copy=True)
    sits = peace.court[peace.court >= 0]
    hit[sits] *= wars.war_capital
    sure = struck.sure.copy()
    marched = draws.uniform(towns, year, DRAW) < np.minimum(hit, 1.0)
    plundered = marched | sure
    why = np.zeros(count, dtype=np.uint8)
    why[marched] |= ON_MARCH
    why[struck.fell] |= STRONGHOLD_FELL
    why[struck.prize] |= PRIZE
    if wars.unrest > 0:
        far = _far(peace, towns, unit, radius_km, settings)
        risen = draws.uniform(towns, year, UNREST) < np.minimum(wars.unrest * peace.grow * far, 1.0)
        plundered |= risen
        why[risen] |= IN_UNREST
    events, sacks, acts = _rows(year, towns, town_ids, old, struck, peace, kingdom_ids, drafts,
                                why, lon, lat)
    by_parent: dict[Identity, list[tuple[Sack, SackKind]]] = {}
    for parent, sack, kind in sacks:
        by_parent.setdefault(parent, []).append((sack, kind))
    dated = tuple(with_sacks(d, by_parent[d.parent]) if d.parent in by_parent else d
                  for d in drafts)
    return Plundered(hit, sure, plundered, why, events, dated, acts)


def _far(peace: Peace, towns: I64, unit: F32, radius_km: float, settings: Settings) -> F64:
    """How far beyond the peace of its court (0 to 1) every town lies."""
    wars = settings.wars
    near, beyond = wars.unrest_km
    mine = np.maximum(peace.town_kingdom, 0)

    def far_from(court: I64) -> F64:
        km = np.zeros(len(towns))
        has = court >= 0
        dots = np.einsum("ij,ij->i", unit[towns[has]], unit[towns[court[has]]])
        km[has] = radius_km * np.arccos(np.clip(dots, -1.0, 1.0))
        return np.clip((km - near) / max(beyond - near, 1.0), 0.0, 1.0)

    ruled = peace.town_kingdom >= 0
    far = far_from(np.where(ruled, peace.capital[mine], -1))
    if wars.unrest_lord > 0:  # a client's court keeps part of the peace its overlord cannot
        lords = np.where(ruled, peace.capital[peace.crown[mine]], -1)
        far = np.maximum(far, wars.unrest_lord * far_from(lords))
    far[peace.capital[peace.capital >= 0]] = 0.0  # a court keeps its own seat
    return far


def _share(severity: float, before: int) -> float:
    """The share of its trade a town loses for good to the harm that follows ``before``
    others of its century: the first takes its ``severity`` (in logs), each later one half
    of what the one before took."""
    return float(1 - np.exp(-severity)) / 2**before


def _lasting(town: Identity, share: float) -> Effect:
    """A plunder's lasting loss of the town's trade."""
    return Effect(Lever.TOWN_DAMAGE, town, {"share": share, "lasting": True})


@dataclass(frozen=True, eq=False)
class Scars:
    """The lasting losses of a century's towns: how severe a first one is and the sum of
    them, both in logs of the town's trade; how many rows of the town bring one, and the
    wars and raids whose sack did."""

    severity: F64
    shock: F64
    count: I64
    sacks: frozenset[tuple[int, Identity | None]]

    @classmethod
    def of(cls, events: Iterable[Event], town_ids: Sequence[Identity], severity: F64) -> Scars:
        index = {town: t for t, town in enumerate(town_ids)}
        shock, count = np.zeros(len(town_ids)), np.zeros(len(town_ids), dtype=np.int64)
        sacks: set[tuple[int, Identity | None]] = set()
        for event in events:
            for effect in event.effects:
                if effect.numbers.get("lasting") is not True:
                    continue
                t = index[cast(Identity, effect.target)]
                shock[t] -= np.log1p(-cast(float, effect.numbers["share"]))
                count[t] += 1
                if event.kind is EventKind.SACK:
                    sacks.add((t, event.caused_by[0] if event.caused_by else None))
        return cls(severity, shock, count, frozenset(sacks))

    def storm(self, town: int, taking: Identity | None) -> float | None:
        """The share the storm of a town by the war ``taking`` takes, on the century's last
        day and so after every other harm; None where that war's sack of it has its loss."""
        if (town, taking) in self.sacks:
            return None
        return _share(float(self.severity[town]), int(self.count[town]))


@dataclass
class _Claim:
    """A sack of a town while it is laid to its cause: how the cause came to it, its harms
    and its ``why`` bits."""

    blame: Blame | None
    harms: set[str]
    why: int = 0


def _claims(struck: Struck, t: int, why: int) -> list[_Claim]:
    """Every war or raid a sack of the town is laid to, the one that sacked it as a capital
    first, then the raids that took it and the army whose chance it was, with what each
    did; and what nobody is known to have done."""
    found: dict[Identity | None, _Claim] = {}

    def claim(blame: Blame | None, harm: str, bits: int) -> None:
        mine = found.setdefault(None if blame is None else blame.cause, _Claim(blame, set()))
        mine.harms.add(harm)
        mine.why |= bits

    if struck.sacked[t]:
        claim(struck.sacked_by[t], wards.CONQUEST, 0)
    taken = why & (STRONGHOLD_FELL | PRIZE)
    if taken:
        for blame in struck.taken_by[t]:
            bit = STRONGHOLD_FELL if blame.kind is SackKind.STRONGHOLD_TOWN else PRIZE
            claim(blame, wards.RAID, bit)
            taken &= ~bit
        if taken:
            claim(None, wards.RAID, taken)
    if why & ON_MARCH:
        claim(struck.chance_by[t], wards.SACK, ON_MARCH)
    return list(found.values())


def sack_row(year: int, town: Identity, node: int, cause: Identity | None,
             attacker: Identity | None, lon: F64, lat: F64) -> Event:
    """The ``sack`` of a town by a war or raid (None: nobody known), undated and without
    its effects. A war's acts at one town are one row: its key is the cause and the town."""
    who = [(town, "town")] + ([] if attacker is None else [(attacker, "attacker")])
    return rows.event(
        EventKind.SACK, year, rows.place_of(float(lon[node]), float(lat[node])), who,
        caused_by=() if cause is None else (cause,),
        identity=None if cause is None else act_identity(EventKind.SACK.value, cause, town))


def _rows(
    year: int, towns: I64, town_ids: Sequence[Identity], old: B, struck: Struck, peace: Peace,
    kingdom_ids: Sequence[Identity], drafts: Sequence[WarDraft], why: U8, lon: F64, lat: F64,
) -> tuple[tuple[Event, ...], list[tuple[Identity, Sack, SackKind]], tuple[Act, ...]]:
    """A ``sack`` for every war or raid that plundered a town of last century or sacked it as
    a capital, one without a cause where none is known, and an ``unrest`` for every town
    plundered in unrest; the sacks of each war; and what each cause did, also to a town
    founded in the century."""
    by_parent = {d.parent: d for d in drafts}
    events: list[Event] = []
    sacks: list[tuple[Identity, Sack, SackKind]] = []
    acts: list[Act] = []
    for t in np.flatnonzero((why > 0) | struck.sacked).tolist():
        town, node = town_ids[t], int(towns[t])
        for claim in _claims(struck, t, int(why[t])):
            blame = claim.blame
            cause, attacker = (None, None) if blame is None else (blame.cause, blame.attacker)
            act = Act(t, cause, attacker, frozenset(claim.harms), claim.why, None)
            if old[t]:
                event = sack_row(year, town, node, cause, attacker, lon, lat)
                events.append(event)
                act = replace(act, row=event.id)
                if blame is not None and blame.cause in by_parent:
                    draft = by_parent[blame.cause]
                    kind = blame.kind
                    if kind is SackKind.TARGET and not (
                            draft.stormed and draft.target is not None
                            and draft.target.node == node):
                        kind = SackKind.OTHER
                    sacks.append((blame.cause, Sack(event.id, Spot(town, node)), kind))
            acts.append(act)
        if why[t] & IN_UNREST:
            row: Identity | None = None
            if old[t]:
                kingdom = int(peace.town_kingdom[t])
                who = [(town, "town")] + (
                    [(kingdom_ids[kingdom], "kingdom")] if kingdom >= 0 else [])
                event = rows.event(EventKind.UNREST, year,
                                   rows.place_of(float(lon[node]), float(lat[node])), who)
                events.append(event)
                row = event.id
            acts.append(Act(t, None, None, frozenset({wards.UNREST}), IN_UNREST, row))
    return tuple(events), sacks, tuple(acts)


class Stormed(Protocol):
    """What the towns stage tells of conquerors who moved in (``towns.Grown``): per
    kingdom, the town stormed (-1 none) and the event of the taking."""

    @property
    def stormed(self) -> I64: ...

    @property
    def stormed_by(self) -> tuple[Identity | None, ...]: ...


def storm(
    year: int, grown: Stormed, towns: I64, town_ids: Sequence[Identity], scars: Scars,
    events: Sequence[Event], drafts: Sequence[WarDraft], lon: F64, lat: F64,
) -> tuple[tuple[Event, ...], frozenset[Identity]]:
    """The century's sacks (``events``, ``charged``) once every conqueror who moved his
    court in sacked the town he stormed (``grown.stormed``), and which of them that added,
    undated. A war's storm and its other harms to a town are one act: its ``sack`` of the
    town, or a new one, with the loss the storm brings (``scars``, of ``events``). A town is
    one kingdom's, so one storms it. ``drafts`` name the attacker of each war."""
    out = list(events)
    at = {event.id: i for i, event in enumerate(out)}
    attackers = {draft.parent: draft.attacker for draft in drafts}
    added: set[Identity] = set()
    for y in np.flatnonzero(grown.stormed >= 0).tolist():
        t, taking = int(grown.stormed[y]), grown.stormed_by[y]
        town, node = town_ids[t], int(towns[t])
        sack = sack_row(year, town, node, taking,
                        None if taking is None else attackers.get(taking), lon, lat)
        if sack.id not in at:
            at[sack.id] = len(out)
            out.append(sack)
            added.add(sack.id)
        share = scars.storm(t, taking)
        if share is not None:
            was = out[at[sack.id]]
            out[at[sack.id]] = replace(was, effects=(*was.effects, _lasting(town, share)))
    return tuple(out), frozenset(added)


def charged(events: Iterable[Event], acts: Iterable[Act], town_ids: Sequence[Identity],
            severity: F64, sack: float) -> tuple[Event, ...]:
    """The century's dated sacks and unrest with what each does to its town: the blow of
    the capital's sack (the share ``sack``) on the war that sacked it, and a lasting loss on
    every other, less and less of the town's ``severity`` by start, then identity.
    ``acts`` are those of the rows."""
    out = list(events)
    by_row = {act.row: act for act in acts if act.row is not None}
    before: dict[Identity, int] = {}  # by row that scars its town: the town's earlier ones
    count: Counter[int] = Counter()
    for event in sorted(out, key=lambda e: (e.start.sort_key(), str(e.id))):
        act = by_row[event.id]
        if act.harms & SCARRING:
            before[event.id] = count[act.town]
            count[act.town] += 1
    for i, event in enumerate(out):
        act = by_row[event.id]
        town = town_ids[act.town]
        effects: list[Effect] = []
        if wards.CONQUEST in act.harms:
            effects.append(Effect(Lever.TOWN_DAMAGE, town, {"share": sack, "lasting": False}))
        if event.id in before:
            share = _share(float(severity[act.town]), before[event.id])
            effects.append(_lasting(town, share))
        out[i] = replace(event, effects=tuple(effects))
    return tuple(out)


def felt(events: Iterable[Event], acts: Iterable[Act], town_ids: Sequence[Identity]
         ) -> tuple[B, B, U8]:
    """What the towns stage applies of the harms that stand: the towns whose capital was
    sacked and those plundered (``damage`` of the rows), and why. A town founded in the
    century has no rows and is not plundered, but its capital can be sacked."""
    sacked, plundered = damage(events, town_ids)
    why = np.zeros(len(town_ids), dtype=np.uint8)
    for act in acts:
        why[act.town] |= act.why
        if act.row is None:
            sacked[act.town] |= wards.CONQUEST in act.harms
    return sacked, plundered, why


def damage(events: Iterable[Event], town_ids: Sequence[Identity]) -> tuple[B, B]:
    """The towns whose capital was sacked and those plundered, read from the
    ``town_damage`` effects of ``sack`` and ``unrest`` events."""
    index = {town: t for t, town in enumerate(town_ids)}
    sacked = np.zeros(len(town_ids), dtype=bool)
    plundered = np.zeros(len(town_ids), dtype=bool)
    for event in events:
        if event.kind not in (EventKind.SACK, EventKind.UNREST):
            continue
        for effect in event.effects:
            if effect.lever is not Lever.TOWN_DAMAGE or not isinstance(effect.target, Identity):
                continue
            t = index.get(effect.target)
            if t is None:
                continue
            if effect.numbers.get("lasting") is True:
                plundered[t] = True
            elif event.kind is EventKind.SACK:
                sacked[t] = True
    return sacked, plundered
