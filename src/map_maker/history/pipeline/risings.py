"""Risings: provinces far from the court and clients that rise against their overlord (LW-B7).

Ported from the research prototype (``unions.Unions.merge`` and the revolt block of
``t2_towns.py``), after the reports on
[provinces that break away](docs/research/living-world/2026-11-18-provinces-that-break-away.md)
and [clients that rise](docs/research/living-world/2026-11-18-clients-that-rise.md):

- **A province** is a kingdom settled inside a union's land that is not the unifier's.
  It rises with a chance of ``RISE`` that grows from nothing at the first km of
  ``RISE_KM`` from the union's court to the full chance beyond the second; the rising
  breaks it away with the chance ``RISE_WINS`` and it stands alone that century, else it
  is put down and merged. With ``RISE_FOE`` a province that broke away and its crown are
  enemies that century. The merge of a union decides it (``unions.merge``).
- **A client** of last century's bloc rises when its overlord's court lies far
  (``REVOLT`` over ``REVOLT_KM``), when the crown holds another faith (``REVOLT_FAITH``)
  or when its heart lies in land disposed to division (``REVOLT_FREE``); the chances
  add. A rising breaks the bond of loyalty, and strength decides: the client is free
  only if its crown cannot subject it anew. With ``REVOLT_FOE`` a client that broke free
  and its crown are enemies that century. The strengths are those of the year the rising is
  placed in (``years``, ``settle_by_year``, LW-R8); the century's relations keep each
  strength by the share of the century it holds.

Every rising is fought: the crown's army marches on the province's seat or the client's
court. The step hands the risings to the wars (``marches.ProvinceRising``,
``marches.ClientRising``), which find the way and the plunder; the dating stage dates them,
a client's in the year drawn here unless something it follows ends later.
Rows are written undated with the century and their causes. Draws are hashes of the
heart of the province or client, the year and the rule's salt; the province rule draws
with the seed of the stage that merges unions.
"""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from math import asin, atan2, degrees, sqrt
from typing import Any

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain import chance, placement
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity, event_identity
from map_maker.history.domain.overrides import Local
from map_maker.history.domain.record import Effect, Event, EventKind, Lever, Place
from map_maker.history.domain.settings import Settings
from map_maker.history.pipeline import town_records as rows
from map_maker.history.pipeline.draws import Draws
from map_maker.history.pipeline.relations import Forced, Forcing, Standing
from map_maker.history.pipeline.spans import Spot

type B = NDArray[np.bool_]
type I64 = NDArray[np.int64]
type F64 = NDArray[np.float64]
type Units = NDArray[np.floating[Any]]

STAGE = "history.risings"
ALGORITHM = "risings@3"

PROVINCE_RISES = chance.salt("history.risings.province")  # a province far from the court rises
PROVINCE_WINS = chance.salt("history.risings.province_wins")  # its rising breaks it away
CLIENT_RISES = chance.salt("history.risings.client")  # a client rises against its overlord

LEAST_BAND_KM = 1.0  # a band of distances is never narrower than this



def km_between(unit: Units, a: int, b: int, radius_km: float) -> float:
    """The great-circle distance between the places ``a`` and ``b``, from their unit
    vectors in the precision they are given."""
    dot = float(unit[a] @ unit[b])
    return radius_km * float(np.arccos(np.clip(dot, -1.0, 1.0)))


def far_chance(full: float, km: float, band: tuple[float, float]) -> float:
    """``full`` beyond the second km of ``band``, nothing within the first, a straight
    rise between."""
    ramp = (km - band[0]) / max(band[1] - band[0], LEAST_BAND_KM)
    return full * float(np.clip(ramp, 0.0, 1.0))


def place_at(unit: Units, node: int) -> Place:
    """The position of a place with its identity cell."""
    x, y, z = (float(v) for v in unit[node])
    norm = sqrt(x * x + y * y + z * z)
    return rows.place_of(degrees(atan2(y, x)), degrees(asin(min(max(z / norm, -1.0), 1.0))))


@dataclass(frozen=True, eq=False)
class TownSpots:
    """This century's towns as the risings name them: each town's node and identity,
    and the town whose market serves each place (-1 none)."""

    node: I64
    ids: tuple[Identity, ...]
    serves: I64

    def __post_init__(self) -> None:
        if len(self.node) != len(self.ids):
            raise ValueError("Every town needs a node and an identity.")

    def serving(self, node: int) -> Spot | None:
        """The town whose market serves ``node``."""
        town = int(self.serves[node])
        return None if town < 0 else Spot(self.ids[town], int(self.node[town]))


# -- provinces ---------------------------------------------------------------------------


@dataclass(frozen=True, eq=False)
class ProvinceRising:
    """A province that rose against its union's court: its heart, its kingdom among the
    century's settled kingdoms, the merged kingdom it rose against, its own kingdom
    after the merge (-1 when it was put down), whether it broke away, its people and its
    land (nodes)."""

    seat: int
    settled: int
    crown: int
    kingdom: int
    won: bool
    people: float
    land: I64


@dataclass(frozen=True, eq=False)
class Steer:
    """What authored entries set for the risings of a century (LW-E1), by kingdom (the
    settled kingdoms for provinces, the century's for clients): settings resolved for
    each where a scoped override sets them (``local``); a factor on the chance of a
    rising (``odds``: ``likely``, 0 for ``never``); the kingdoms that rise whatever the
    chance (``forced``), with an outcome set by hand (True wins, False is put down) or
    None (the rule decides it); and, for a union set by hand, that no province rises by
    the distance from the court (``pinned``)."""

    local: Local | None = None
    odds: Mapping[int, float] = field(default_factory=dict[int, float])
    forced: Mapping[int, bool | None] = field(default_factory=dict[int, bool | None])
    pinned: bool = False


def provinces(
    year: int, settings: Settings, draws: Draws, members: I64, head: int, hearts: I64,
    court: int, unit: Units, radius_km: float, steer: Steer | None = None,
) -> tuple[tuple[int, bool], ...]:
    """Which ``members`` of a union (settled kingdoms with their ``hearts``) other than
    its ``head`` rise against the court at the node ``court``, and whether each breaks
    away, in the order of ``members``. ``steer`` holds what authored entries set."""
    rules = settings.unions
    local = None if steer is None else steer.local
    forced: Mapping[int, bool | None] = {} if steer is None else steer.forced
    some = rules.rise > 0 or (local is not None and local.any_above("RISE", 0.0))
    if len(members) < 2 or not (some or any(y in forced for y in members.tolist())):
        return ()
    rose: list[tuple[int, bool]] = []
    for y in members.tolist():
        if y == head:
            continue
        seat = hearts[y:y + 1]
        wins = rules.rise_wins if local is None else local.number("RISE_WINS", y, rules.rise_wins)
        if y in forced:
            outcome = forced[y]
            if outcome is None:
                outcome = bool(float(draws.uniform(seat, year, PROVINCE_WINS)[0]) < wins)
            rose.append((y, outcome))
            continue
        if steer is not None and steer.pinned:
            continue  # a union set by hand holds its provinces while it is set
        km = km_between(unit, int(seat[0]), court, radius_km)
        if local is None:
            odds = far_chance(rules.rise, km, rules.rise_km)
        else:
            odds = far_chance(local.number("RISE", y, rules.rise), km,
                              local.band("RISE_KM", y, rules.rise_km))
        if steer is not None and y in steer.odds:
            odds *= steer.odds[y]
        if odds <= 0 or float(draws.uniform(seat, year, PROVINCE_RISES)[0]) >= odds:
            continue
        rose.append((y, bool(float(draws.uniform(seat, year, PROVINCE_WINS)[0]) < wins)))
    return tuple(rose)


@dataclass(frozen=True, eq=False)
class ProvinceRows:
    """The rows of the century's provincial risings: one ``province_rose`` per rising, in
    the order of the risings, and the enmity of each province that broke away with its
    crown."""

    events: tuple[Event, ...]
    foes: tuple[Forced, ...]


def record_provinces(
    year: int, settings: Settings, risen: Sequence[ProvinceRising],
    kingdoms: Sequence[Identity], towns: TownSpots, unit: Units,
) -> ProvinceRows:
    """Rows of the provinces that rose in the century ``year``. ``kingdoms`` are the
    identities of the century's kingdoms after the merge."""
    events: list[Event] = []
    foes: list[Forced] = []
    for rising in risen:
        crown = kingdoms[rising.crown]
        seat_town = towns.serving(rising.seat)
        who = [(crown, "crown")]
        if seat_town is not None:
            who.append((seat_town.id, "province"))
        effects: list[Effect] = []
        enemy = rising.won and rising.kingdom >= 0 and settings.unions.rise_foe
        if rising.won and rising.kingdom >= 0:
            who.append((kingdoms[rising.kingdom], "kingdom"))
        if enemy:
            effects.append(Effect(Lever.RELATION, kingdoms[rising.kingdom],
                                  {"relation": "hostile", "with": str(crown)}))
        event = rows.event(EventKind.PROVINCE_ROSE, year, place_at(unit, rising.seat), who,
                           effects=effects)
        events.append(event)
        if enemy:
            foes.append(Forced(rising.crown, rising.kingdom, Forcing.HOSTILE, by=event))
    return ProvinceRows(tuple(events), tuple(foes))


# -- clients -----------------------------------------------------------------------------


@dataclass(frozen=True, eq=False)
class ClientRising:
    """A client that rose: its kingdom and its crown's this century and the century
    before, the km from its heart to the crown's court, the chances of each cause, and
    whether it broke free (set once strength has decided)."""

    client: int
    crown: int
    client_before: int
    crown_before: int
    km: float
    far: float
    faith: float
    free: float
    won: bool = False


@dataclass(frozen=True, eq=False)
class RisenClients:
    """The bonds of loyalty once risings broke them (None when overlords are not loyal),
    and the clients that rose."""

    bond: I64 | None
    risings: tuple[ClientRising, ...]


def rises_against(y: int, pred: I64, succ: I64, crown_before: I64) -> int:
    """The crown the kingdom ``y`` of the century could rise against: the heir of last
    century's crown of its predecessor, if that one was a client and its crown goes on;
    else -1."""
    x = int(pred[y])
    if x < 0 or crown_before[x] == x:
        return -1
    top = int(succ[int(crown_before[x])])
    return -1 if top < 0 or top == y else top


def rise_clients(
    year: int, settings: Settings, draws: Draws, *, bond: I64 | None, pred: I64, succ: I64,
    crown_before: I64, courts_before: I64, hearts_before: I64, hearts: I64,
    creed: I64 | None, disposed: B | None, unit: Units, radius_km: float,
    steer: Steer | None = None,
) -> RisenClients:
    """The clients of last century's blocs that rise in the century ``year``.

    ``bond`` holds the overlord who keeps each kingdom (``relations.bonds``); ``pred``
    and ``succ`` link the century's kingdoms with last century's, whose crowns, courts
    (nodes, -1 none) and hearts are given; ``creed`` is the faith of each court (None:
    no faiths) and ``disposed`` the land disposed to division. A client rises only while
    overlords are loyal: its rising breaks that bond. ``steer`` holds what authored
    entries set; the outcome of a forced rising is set through the final relations.
    """
    rules = settings.unions
    local = None if steer is None else steer.local
    forced: Mapping[int, bool | None] = {} if steer is None else steer.forced
    some = (rules.revolt > 0 or rules.revolt_faith > 0 or rules.revolt_free > 0
            or bool(forced) or (local is not None and any(
                local.any_above(name, 0.0) for name in ("REVOLT", "REVOLT_FAITH",
                                                        "REVOLT_FREE"))))
    if bond is None or not some:
        return RisenClients(bond, ())
    bond = bond.copy()
    risen: list[ClientRising] = []
    for y in range(len(hearts)):
        top = rises_against(y, pred, succ, crown_before)
        if top < 0:
            continue  # no client last century, or its crown ended in the century
        x = int(pred[y])
        top_was = int(crown_before[x])
        heart = int(hearts[y])
        court = int(courts_before[top_was])
        if court < 0:
            court = int(hearts_before[top_was])
        km = km_between(unit, heart, court, radius_km)
        if local is None:
            revolt, band = rules.revolt, rules.revolt_km
            by_faith, by_free = rules.revolt_faith, rules.revolt_free
        else:
            revolt = local.number("REVOLT", y, rules.revolt)
            band = local.band("REVOLT_KM", y, rules.revolt_km)
            by_faith = local.number("REVOLT_FAITH", y, rules.revolt_faith)
            by_free = local.number("REVOLT_FREE", y, rules.revolt_free)
        far = far_chance(revolt, km, band)
        faith = by_faith if creed is not None and creed[y] != creed[top] else 0.0
        free = by_free if disposed is not None and disposed[heart] else 0.0
        odds = far + faith + free
        if steer is not None and y in steer.odds:
            odds *= steer.odds[y]
        if y not in forced:
            if odds <= 0:
                continue
            if float(draws.uniform(hearts[y:y + 1], year, CLIENT_RISES)[0]) >= min(odds, 1.0):
                continue
        risen.append(ClientRising(y, top, x, top_was, km, far, faith, free))
        bond[y] = -1
    return RisenClients(bond, tuple(risen))


def years(
    year: int, risen: Sequence[ClientRising], kingdoms: Sequence[Identity], hearts: I64,
    unit: Units, seed: int, held: Mapping[int, tuple[int, int]],
) -> dict[int, int]:
    """The year of the century ``year`` each client rises in, by client: the year in which
    the dating stage places the war of its row (``seed`` is the wars'), within the first and
    the last year of the entries that make it rise (``held``)."""
    out: dict[int, int] = {}
    for y in (rising.client for rising in risen):
        cell = place_at(unit, int(hearts[y])).cell
        assert cell is not None
        row = event_identity(EventKind.CLIENT_ROSE, year, cell, kingdoms[y])
        first, last = held.get(y, (0, year))
        out[y] = placement.place(row, year, seed, (StandardDate(first, None, Precision.CENTURY),),
                                 latest=last).year
    return out


@dataclass(frozen=True, eq=False)
class SettledClients:
    """The final relations once strength decided the risings, the risings with their
    outcome, and the enmities between clients that broke free and their crowns."""

    standing: Standing
    risings: tuple[ClientRising, ...]
    foes: tuple[Forced, ...]


def _broke_free(standing: Standing, rising: ClientRising) -> bool:
    """Whether its crown did not take a risen client back: also where the client now heads
    its old crown."""
    head = int(standing.crown[rising.client])
    return head == rising.client or head != int(standing.crown[rising.crown])


def settle_clients(
    risen: Sequence[ClientRising], relate: Callable[[Sequence[Forced]], Standing],
    forced: Sequence[Forced], settings: Settings,
) -> SettledClients:
    """Strength decides the risings: ``relate`` gives the final relations with the
    forced ones (the bonds of risen clients already broken). A client that its crown
    does not take back broke free; with ``REVOLT_FOE`` it and its crown are made enemies
    and the relations worked out again."""
    standing = relate(forced)
    if not risen:
        return SettledClients(standing, (), ())
    foes: tuple[Forced, ...] = ()
    if settings.unions.revolt_foe:
        foes = tuple(Forced(r.crown, r.client, Forcing.HOSTILE) for r in risen
                     if _broke_free(standing, r))
        if foes:
            standing = relate([*forced, *foes])
    decided = tuple(replace(r, won=_broke_free(standing, r)) for r in risen)
    return SettledClients(standing, decided, foes)


def settle_by_year(
    risen: Sequence[ClientRising], drawn: Mapping[int, int],
    relate: Callable[[F64 | None, Sequence[Forced], Sequence[Forced]], Standing],
    forced: Sequence[Forced], settings: Settings, share: F64 | None,
    strengths: Callable[[int], F64 | None],
) -> SettledClients:
    """The risings where strengths change inside the century: each is decided, and its
    enmity made, by the strengths of its year (``drawn``, by client; ``strengths`` gives
    what each kingdom counts for on a year's first day), the relations by the century's
    (``share``). ``relate`` gives the relations by such strengths with the forced ones and
    with outcomes, which what is set by hand overrides. Where the century's strengths would
    end a rising otherwise than its year did, its outcome is forced: free of any overlord,
    or its crown's client."""
    runs: dict[bytes, SettledClients] = {}
    won: dict[int, bool] = {}
    foes: list[Forced] = []
    for r in risen:
        factor = strengths(drawn[r.client])
        key = b"" if factor is None else factor.tobytes()
        if key not in runs:
            runs[key] = settle_clients(
                risen, lambda pins, by=factor: relate(by, pins, ()), forced, settings)
        won[r.client] = next(s.won for s in runs[key].risings if s.client == r.client)
        foes += (f for f in runs[key].foes if f.b == r.client)
    given: dict[int, Forced] = {}
    while True:  # an outcome forced changes the relations, and so perhaps another outcome
        standing = relate(share, (*forced, *foes), tuple(given.values()))
        other = [r for r in risen
                 if _broke_free(standing, r) != won[r.client] and r.client not in given]
        if not other:
            return SettledClients(
                standing, tuple(replace(r, won=won[r.client]) for r in risen), tuple(foes))
        for r in other:
            given[r.client] = (Forced(r.client, r.client, Forcing.CROWN) if won[r.client]
                               else Forced(r.crown, r.client, Forcing.CLIENT))


@dataclass(frozen=True, eq=False)
class ClientRows:
    """The rows of the century's client risings: one ``client_rose`` per rising, by
    client as ``relations.record`` takes them, and the enmities with their events."""

    events: tuple[Event, ...]
    rose: Mapping[int, Event]
    foes: tuple[Forced, ...]


def record_clients(
    year: int, settled: SettledClients, kingdoms: Sequence[Identity], hearts: I64,
    unit: Units,
) -> ClientRows:
    """Rows of the clients that rose in the century ``year``: ``kingdoms`` and
    ``hearts`` are the century's."""
    hostile = {(f.a, f.b) for f in settled.foes}
    events: list[Event] = []
    rose: dict[int, Event] = {}
    foes: list[Forced] = []
    for rising in settled.risings:
        client, crown = kingdoms[rising.client], kingdoms[rising.crown]
        enemy = (rising.crown, rising.client) in hostile
        effects = (Effect(Lever.RELATION, client, {"relation": "hostile", "with": str(crown)}),
                   ) if enemy else ()
        event = rows.event(
            EventKind.CLIENT_ROSE, year, place_at(unit, int(hearts[rising.client])),
            ((client, "client"), (crown, "overlord")), effects=effects,
        )
        events.append(event)
        rose[rising.client] = event
        if enemy:
            foes.append(Forced(rising.crown, rising.client, Forcing.HOSTILE, by=event))
    return ClientRows(tuple(events), rose, tuple(foes))

