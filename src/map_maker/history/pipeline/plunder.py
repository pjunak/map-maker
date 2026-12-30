"""Plunder: which towns armies, raids and unrest plunder in a century, and why (LW-B5).

Ported from the research prototype (the plunder draw and ``UNREST`` of ``t2_towns.py``),
after the reports on [costly wars](../../../../docs/research/2026-11-11-costly-wars.md),
[annexation with a reach](../../../../docs/research/2026-11-14-annexation-with-a-reach.md)
and [clients that rise](../../../../docs/research/2026-11-18-clients-that-rise.md):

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
row), an ``unrest`` for a town plundered in unrest. They carry the harm through the
``town_damage`` lever: a plunder's lasting loss of trade (half at once, the rest later),
a sack's blow regained within the town's lag. ``damage`` reads the harms back from the
effects, so a ward that turns an effect away (LW-E2) spares the town. The lasting loss is
the towns' scar of the plunder (``towns.scar_shock``), drawn with the towns' draws so
that the record and the town agree. Arms bring a town one a century, whole on the
earliest sack that earned it (``charged``, once the rows are dated): a march that
plundered it, a raid that took it or a storm, never one that only sacked the capital.

A conqueror who moves his court into a town he stormed (the towns stage) sacks it:
``storm`` adds the storm to his war's ``sack`` of the town, or writes one.
The ``why`` bits of a town are 1 by an army, 2 its stronghold fell to a raid, 4 a raid's
prize, 8 stormed by a conqueror who moved in (the towns stage) and 16 in unrest.

A town a ward spares (LW-E2) is not plundered by armies (``sack``) or in unrest
(``unrest``); the draws of every other town stay as they were, and ``Plundered.spared``
says what was turned away.
"""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace
from typing import Protocol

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
from map_maker.history.pipeline.wards import Turned

type B = NDArray[np.bool_]
type U8 = NDArray[np.uint8]
type I64 = NDArray[np.int64]
type F32 = NDArray[np.float32]
type F64 = NDArray[np.float64]

STAGE = "history.plunder"
ALGORITHM = "plunder@5"

DRAW = chance.salt("history.plunder.draw")  # a town is plundered by an army
UNREST = chance.salt("history.plunder.unrest")  # a town is plundered in unrest

ON_MARCH, STRONGHOLD_FELL, PRIZE, STORMED, IN_UNREST = 1, 2, 4, 8, 16
BY_ARMS = ON_MARCH | STRONGHOLD_FELL | PRIZE


class PlunderError(ValueError):
    """Sacks that cannot be told apart: the build stops."""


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
    certain, the plundered towns and why, the rows, the drafts of the century's wars with
    their sacks, and the sacks by arms, which can bear a town's lasting loss."""

    chance: F64
    sure: B
    plundered: B
    why: U8
    events: tuple[Event, ...]
    drafts: tuple[WarDraft, ...]
    by_arms: frozenset[Identity]
    spared: tuple[Turned, ...] = ()


def plunder(
    year: int, settings: Settings, draws: Draws, towns: I64, town_ids: Sequence[Identity],
    old: B, struck: Struck, peace: Peace, kingdom_ids: Sequence[Identity],
    drafts: Sequence[WarDraft], unit: F32, radius_km: float, lon: F64, lat: F64, *,
    shock: F64, spared_sack: B | None = None, spared_unrest: B | None = None,
) -> Plundered:
    """The plunder of the century ending in ``year`` in its towns (``towns``, their
    identities and whether each stood last century: only those get rows). ``shock`` is
    each town's scar of a plunder (``towns.scar_shock``); ``spared_sack`` and
    ``spared_unrest`` the towns a ward spares armies and unrest (LW-E2)."""
    wars = settings.wars
    count = len(towns)
    hit = np.array(struck.chance, dtype=np.float64, copy=True)
    sits = peace.court[peace.court >= 0]
    hit[sits] *= wars.war_capital
    sure = struck.sure.copy()
    marched = draws.uniform(towns, year, DRAW) < np.minimum(hit, 1.0)
    turned: list[Turned] = []
    if spared_sack is not None:
        for t in np.flatnonzero(marched & spared_sack).tolist():
            blame = struck.chance_by[t]
            turned.append(Turned(town_ids[t], wards.SACK, None if blame is None else blame.cause,
                                 None if blame is None else blame.attacker))
        marched &= ~spared_sack
    plundered = marched | sure
    why = np.zeros(count, dtype=np.uint8)
    why[marched] |= ON_MARCH
    why[struck.fell] |= STRONGHOLD_FELL
    why[struck.prize] |= PRIZE
    if wars.unrest > 0:
        far = _far(peace, towns, unit, radius_km, settings)
        risen = draws.uniform(towns, year, UNREST) < np.minimum(wars.unrest * peace.grow * far, 1.0)
        if spared_unrest is not None:
            turned += (Turned(town_ids[t], wards.UNREST, None)
                       for t in np.flatnonzero(risen & spared_unrest).tolist())
            risen &= ~spared_unrest
        plundered |= risen
        why[risen] |= IN_UNREST
    events, sacks, by_arms = _rows(year, settings, towns, town_ids, old, struck, peace,
                                   kingdom_ids, drafts, plundered, why, shock, lon, lat)
    by_parent: dict[Identity, list[tuple[Sack, SackKind]]] = {}
    for parent, sack, kind in sacks:
        by_parent.setdefault(parent, []).append((sack, kind))
    dated = tuple(with_sacks(d, by_parent[d.parent]) if d.parent in by_parent else d
                  for d in drafts)
    return Plundered(hit, sure, plundered, why, events, dated, by_arms, tuple(turned))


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


def _lasting(town: Identity, shock: float) -> Effect:
    """A plunder's lasting loss of the town's trade."""
    return Effect(Lever.TOWN_DAMAGE, town, {"share": float(1 - np.exp(-shock)), "lasting": True})


def _is_lasting(effect: Effect) -> bool:
    return effect.lever is Lever.TOWN_DAMAGE and effect.numbers.get("lasting") is True


def _claims(struck: Struck, t: int, why: int) -> dict[Identity, tuple[Blame, bool]]:
    """Every war or raid a sack of the town is laid to, the one that sacked it as a capital
    first, then the raids that took it and the army whose chance it was; and whether it
    took the town by arms, not only its capital."""
    found: dict[Identity, tuple[Blame, bool]] = {}

    def claim(blame: Blame | None, by_arms: bool) -> None:
        if blame is not None:
            first, armed = found.get(blame.cause, (blame, False))
            found[blame.cause] = first, armed or by_arms

    if struck.sacked[t]:
        claim(struck.sacked_by[t], False)
    if why & (STRONGHOLD_FELL | PRIZE):
        for blame in struck.taken_by[t]:
            claim(blame, True)
    if why & ON_MARCH:
        claim(struck.chance_by[t], True)
    return found


def _rows(
    year: int, settings: Settings, towns: I64, town_ids: Sequence[Identity], old: B,
    struck: Struck, peace: Peace, kingdom_ids: Sequence[Identity], drafts: Sequence[WarDraft],
    plundered: B, why: U8, shock: F64, lon: F64, lat: F64,
) -> tuple[tuple[Event, ...], list[tuple[Identity, Sack, SackKind]], frozenset[Identity]]:
    """A ``sack`` for every war or raid that plundered a town of last century or sacked it as
    a capital, one without a cause where none is known, and an ``unrest`` for every town
    plundered in unrest; the sacks of each war; and the sacks by arms. The capital's blow
    is on the first of a town's sacks, the lasting loss on the first by arms until
    ``charged`` knows the dates."""
    wars = settings.wars
    harmed = np.flatnonzero(old & (plundered | struck.sacked))
    by_parent = {d.parent: d for d in drafts}
    events: list[Event] = []
    sacks: list[tuple[Identity, Sack, SackKind]] = []
    armed: set[Identity] = set()
    for t, loss in zip(harmed.tolist(), shock[harmed].tolist(), strict=True):
        town, node = town_ids[t], int(towns[t])
        place = rows.place_of(float(lon[node]), float(lat[node]))
        lasting = _lasting(town, loss)
        blow = [Effect(Lever.TOWN_DAMAGE, town, {"share": wars.sack, "lasting": False})
                ] if struck.sacked[t] else []
        loss_by_arms = [lasting] if why[t] & BY_ARMS else []
        claims = _claims(struck, t, int(why[t]))
        if not claims and (blow or loss_by_arms):  # nobody is known to have done it
            event = rows.event(EventKind.SACK, year, place, [(town, "town")],
                               effects=(*blow, *loss_by_arms))
            events.append(event)
            if loss_by_arms:
                armed.add(event.id)
        for cause, (blame, by_arms) in claims.items():
            who = [(town, "town")]
            if blame.attacker is not None:
                who.append((blame.attacker, "attacker"))
            event = rows.event(
                EventKind.SACK, year, place, who, caused_by=(cause,),
                effects=(*blow, *(loss_by_arms if by_arms else ())),
                identity=act_identity(EventKind.SACK.value, cause, town))
            blow = []
            if by_arms:
                loss_by_arms = []
                armed.add(event.id)
            events.append(event)
            if cause in by_parent:
                draft = by_parent[cause]
                kind = blame.kind
                if kind is SackKind.TARGET and not (
                        draft.stormed and draft.target is not None and draft.target.node == node):
                    kind = SackKind.OTHER
                sacks.append((cause, Sack(event.id, Spot(town, node)), kind))
        if why[t] & IN_UNREST:
            kingdom = int(peace.town_kingdom[t])
            who = [(town, "town")] + ([(kingdom_ids[kingdom], "kingdom")] if kingdom >= 0 else [])
            events.append(rows.event(EventKind.UNREST, year, place, who, effects=(lasting,)))
    return tuple(events), sacks, frozenset(armed)


class Stormed(Protocol):
    """What the towns stage tells of conquerors who moved in (``towns.Grown``): per
    kingdom, the town stormed (-1 none) and the event of the taking."""

    @property
    def stormed(self) -> I64: ...

    @property
    def stormed_by(self) -> tuple[Identity | None, ...]: ...


def storm(
    year: int, grown: Stormed, towns: I64, town_ids: Sequence[Identity], shock: F64,
    events: Sequence[Event], drafts: Sequence[WarDraft], by_arms: frozenset[Identity],
    lon: F64, lat: F64,
) -> tuple[tuple[Event, ...], tuple[WarDraft, ...], frozenset[Identity]]:
    """The century's sacks once every conqueror who moved his court in sacked the town he
    stormed (``grown.stormed``), the drafts with them, and the sacks by arms. A war's storm
    and its other harms to a town are one act: its ``sack`` of the town, which is by arms
    from then on, or a new one. A town bears one lasting loss (``shock``) by arms a century,
    so the storm brings it only when no sack of the town has it. A new sack goes with the
    draft of the taking: as its stormed target, as a town on its way, or else as another
    sack."""
    out = list(events)
    at = {event.id: i for i, event in enumerate(out)}
    plans = list(drafts)
    armed = set(by_arms)
    scarred = {
        effect.target for event in out if event.kind is EventKind.SACK
        for effect in event.effects if _is_lasting(effect)
    }
    for y in np.flatnonzero(grown.stormed >= 0).tolist():
        t, taking = int(grown.stormed[y]), grown.stormed_by[y]
        town, node = town_ids[t], int(towns[t])
        mine = next((i for i, d in enumerate(plans) if taking is not None and d.parent == taking),
                    None)
        attacker = [] if mine is None else [(plans[mine].attacker, "attacker")]
        sack = rows.event(
            EventKind.SACK, year, rows.place_of(float(lon[node]), float(lat[node])),
            [(town, "town"), *attacker], caused_by=() if taking is None else (taking,),
            identity=None if taking is None else act_identity(EventKind.SACK.value, taking, town))
        known = sack.id in at
        if not known:
            at[sack.id] = len(out)
            out.append(sack)
        armed.add(sack.id)
        if town not in scarred:
            scarred.add(town)
            was = out[at[sack.id]]
            out[at[sack.id]] = replace(
                was, effects=(*was.effects, _lasting(town, float(shock[t]))))
        if known or mine is None:
            continue
        draft = plans[mine]
        if draft.stormed and draft.target is not None and draft.target.node == node:
            kind = SackKind.TARGET
        elif node in draft.way:
            kind = SackKind.ON_WAY
        else:
            kind = SackKind.OTHER
        plans[mine] = with_sacks(draft, [(Sack(sack.id, Spot(town, node)), kind)])
    return tuple(out), tuple(plans), frozenset(armed)


def charged(events: Iterable[Event], by_arms: frozenset[Identity]) -> tuple[Event, ...]:
    """The century's dated rows with each town's lasting loss by arms on the earliest of its
    sacks ``by_arms`` (by start, then identity): the sack that brought it."""
    out = list(events)
    of_town: dict[Identity, list[int]] = {}
    for i, event in enumerate(out):
        if event.kind is EventKind.SACK:
            of_town.setdefault(event.who[0].id, []).append(i)
    for town, sacks in of_town.items():
        losses = [(i, effect) for i in sacks for effect in out[i].effects if _is_lasting(effect)]
        if not losses:
            continue
        armed = [i for i in sacks if out[i].id in by_arms]
        if len(losses) > 1 or not armed:
            raise PlunderError(f"{town} has {len(losses)} lasting losses by arms in a century "
                               f"and {len(armed)} sacks that can bear one.")
        [(holder, loss)] = losses
        first = min(armed, key=lambda i: (out[i].start.sort_key(), str(out[i].id)))
        if first != holder:
            out[holder] = replace(
                out[holder], effects=tuple(e for e in out[holder].effects if e is not loss))
            out[first] = replace(out[first], effects=(*out[first].effects, loss))
    return tuple(out)


def damage(events: Iterable[Event], town_ids: Sequence[Identity]) -> tuple[B, B]:
    """The towns whose capital was sacked and those plundered, read from the
    ``town_damage`` effects of ``sack`` and ``unrest`` events: what the towns stage
    applies after wards have turned their effects away."""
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
