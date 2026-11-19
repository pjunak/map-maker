"""Risings: provinces far from the court and clients that rise against their overlord (LW-B7).

Ported from the research prototype (``unions.Unions.merge`` and the revolt block of
``t2_towns.py``), after the reports on
[provinces that break away](../../../../docs/research/2026-11-18-provinces-that-break-away.md)
and [clients that rise](../../../../docs/research/2026-11-18-clients-that-rise.md):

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
  and its crown are enemies that century.

Every rising is fought: the crown's army marches on the province's seat or the client's
court (``RisingWar``). Its way and its plunder are LW-B5's, its dates the last stage's.
Rows are written undated with the century and their causes. Draws are hashes of the
heart of the province or client, the year and the rule's salt; the province rule draws
with the seed of the stage that merges unions.
"""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from math import asin, atan2, degrees, sqrt
from typing import Any

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain import chance
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import Effect, Event, EventKind, Lever, Place
from map_maker.history.domain.settings import Settings
from map_maker.history.pipeline import town_records as rows
from map_maker.history.pipeline.draws import Draws
from map_maker.history.pipeline.relations import Forced, Forcing, Standing
from map_maker.history.pipeline.spans import March, Side, Spot, War

type B = NDArray[np.bool_]
type I64 = NDArray[np.int64]
type F64 = NDArray[np.float64]
type Units = NDArray[np.floating[Any]]

STAGE = "history.risings"
ALGORITHM = "risings@1"

PROVINCE_RISES = chance.salt("history.risings.province")  # a province far from the court rises
PROVINCE_WINS = chance.salt("history.risings.province_wins")  # its rising breaks it away
CLIENT_RISES = chance.salt("history.risings.client")  # a client rises against its overlord

LEAST_BAND_KM = 1.0  # a band of distances is never narrower than this

IMPORTANCE = 0.0  # the knowledge tables (LW-G1) raise it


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

    def at(self, node: int) -> Spot | None:
        """The town at ``node``, if one stands there this century."""
        found = np.flatnonzero(self.node == node)
        return None if len(found) == 0 else Spot(self.ids[int(found[0])], node)

    def serving(self, node: int) -> Spot | None:
        """The town whose market serves ``node``."""
        town = int(self.serves[node])
        return None if town < 0 else Spot(self.ids[town], int(self.node[town]))


@dataclass(frozen=True, eq=False)
class RisingWar:
    """A war a rising starts, as its rule knows it: the rising's event, the crown that
    marches, the defender (the client, or the province's seat town), the defender's
    land, the target (the client's court or the province's seat town; None when no
    town stands there) and the kingdoms of the century before the march sets out from
    and goes to (-1 for a province). LW-B5 finds the way; the last stage of the step
    places the war after its causes and plans it with ``war``."""

    parent: Identity
    march: March
    attacker: Identity
    defender: Identity
    land: I64
    target: Spot | None
    attacker_before: int
    defender_before: int

    @property
    def winner(self) -> Side:
        winner = self.march.winner
        assert winner is not None, "a rising is never a raid"
        return winner

    def war(
        self, *, year: int, placed: int, after: int, depth: int, way: Sequence[int],
        strongholds: tuple[Spot, ...] = (),
    ) -> War:
        """The war to plan, with what later stages decide: its year, its placement after
        its causes, the latest end of its causes, its depth in the century's chain of
        wars, the way LW-B5 found and the strongholds that stand."""
        if self.target is None:
            raise ValueError(f"The war of {self.parent} has no town to march on.")
        return War(
            parent=self.parent, march=self.march, attacker=self.attacker,
            defender=self.defender, winner=self.winner, year=year, placed=placed, after=after,
            depth=depth, way=tuple(way), land=self.land, strongholds=strongholds,
            target=self.target,
        )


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


def provinces(
    year: int, settings: Settings, draws: Draws, members: I64, head: int, hearts: I64,
    court: int, unit: Units, radius_km: float,
) -> tuple[tuple[int, bool], ...]:
    """Which ``members`` of a union (settled kingdoms with their ``hearts``) other than
    its ``head`` rise against the court at the node ``court``, and whether each breaks
    away, in the order of ``members``."""
    rules = settings.unions
    if rules.rise <= 0 or len(members) < 2:
        return ()
    rose: list[tuple[int, bool]] = []
    for y in members.tolist():
        if y == head:
            continue
        seat = hearts[y:y + 1]
        km = km_between(unit, int(seat[0]), court, radius_km)
        odds = far_chance(rules.rise, km, rules.rise_km)
        if odds <= 0 or float(draws.uniform(seat, year, PROVINCE_RISES)[0]) >= odds:
            continue
        rose.append((y, bool(float(draws.uniform(seat, year, PROVINCE_WINS)[0]) < rules.rise_wins)))
    return tuple(rose)


@dataclass(frozen=True, eq=False)
class ProvinceRows:
    """The rows of the century's provincial risings: one ``province_rose`` per rising,
    the enmity of each province that broke away with its crown, and the wars."""

    events: tuple[Event, ...]
    foes: tuple[Forced, ...]
    wars: tuple[RisingWar, ...]


def record_provinces(
    year: int, settings: Settings, risen: Sequence[ProvinceRising],
    kingdoms: Sequence[Identity], pred: I64, towns: TownSpots, unit: Units,
) -> ProvinceRows:
    """Rows of the provinces that rose in the century ``year``. ``kingdoms`` are the
    identities of the century's kingdoms after the merge and ``pred`` the kingdom of
    the century before each goes on from."""
    events: list[Event] = []
    foes: list[Forced] = []
    wars: list[RisingWar] = []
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
                           effects=effects, importance=IMPORTANCE)
        events.append(event)
        if enemy:
            foes.append(Forced(rising.crown, rising.kingdom, Forcing.HOSTILE, by=event))
        by = int(pred[rising.crown])
        if by < 0 or seat_town is None:
            continue  # no army marches without a court of the century before, or a town
        wars.append(RisingWar(
            parent=event.id, march=March.BROKE_AWAY if rising.won else March.RISING_PUT_DOWN,
            attacker=crown, defender=seat_town.id, land=rising.land, target=seat_town,
            attacker_before=by, defender_before=-1,
        ))
    return ProvinceRows(tuple(events), tuple(foes), tuple(wars))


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


def rise_clients(
    year: int, settings: Settings, draws: Draws, *, bond: I64 | None, pred: I64, succ: I64,
    crown_before: I64, courts_before: I64, hearts_before: I64, hearts: I64,
    creed: I64 | None, disposed: B | None, unit: Units, radius_km: float,
) -> RisenClients:
    """The clients of last century's blocs that rise in the century ``year``.

    ``bond`` holds the overlord who keeps each kingdom (``relations.bonds``); ``pred``
    and ``succ`` link the century's kingdoms with last century's, whose crowns, courts
    (nodes, -1 none) and hearts are given; ``creed`` is the faith of each court (None:
    no faiths) and ``disposed`` the land disposed to division. A client rises only while
    overlords are loyal: its rising breaks that bond.
    """
    rules = settings.unions
    if bond is None or (rules.revolt <= 0 and rules.revolt_faith <= 0 and rules.revolt_free <= 0):
        return RisenClients(bond, ())
    bond = bond.copy()
    risen: list[ClientRising] = []
    for y in range(len(hearts)):
        x = int(pred[y])
        if x < 0 or crown_before[x] == x:
            continue
        top_was = int(crown_before[x])
        top = int(succ[top_was])
        if top < 0 or top == y:
            continue  # its crown ended in the century
        heart = int(hearts[y])
        court = int(courts_before[top_was])
        if court < 0:
            court = int(hearts_before[top_was])
        km = km_between(unit, heart, court, radius_km)
        far = far_chance(rules.revolt, km, rules.revolt_km)
        faith = rules.revolt_faith if creed is not None and creed[y] != creed[top] else 0.0
        free = rules.revolt_free if disposed is not None and disposed[heart] else 0.0
        odds = far + faith + free
        if odds <= 0:
            continue
        if float(draws.uniform(hearts[y:y + 1], year, CLIENT_RISES)[0]) >= min(odds, 1.0):
            continue
        risen.append(ClientRising(y, top, x, top_was, km, far, faith, free))
        bond[y] = -1
    return RisenClients(bond, tuple(risen))


@dataclass(frozen=True, eq=False)
class SettledClients:
    """The final relations once strength decided the risings, the risings with their
    outcome, and the enmities between clients that broke free and their crowns."""

    standing: Standing
    risings: tuple[ClientRising, ...]
    foes: tuple[Forced, ...]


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
    crown = standing.crown
    foes: tuple[Forced, ...] = ()
    if settings.unions.revolt_foe:
        foes = tuple(Forced(r.crown, r.client, Forcing.HOSTILE) for r in risen
                     if crown[r.client] != crown[r.crown])
        if foes:
            standing = relate([*forced, *foes])
    crown = standing.crown
    decided = tuple(replace(r, won=bool(crown[r.client] != crown[r.crown])) for r in risen)
    return SettledClients(standing, decided, foes)


@dataclass(frozen=True, eq=False)
class ClientRows:
    """The rows of the century's client risings: one ``client_rose`` per rising, by
    client as ``relations.record`` takes them, the enmities with their events, and the
    wars."""

    events: tuple[Event, ...]
    rose: Mapping[int, Event]
    foes: tuple[Forced, ...]
    wars: tuple[RisingWar, ...]


def record_clients(
    year: int, settled: SettledClients, kingdoms: Sequence[Identity], hearts: I64,
    previous_own: I64, courts_before: I64, towns: TownSpots, unit: Units,
) -> ClientRows:
    """Rows of the clients that rose in the century ``year``: ``kingdoms`` and
    ``hearts`` are the century's, ``previous_own`` is the kingdom of each place a
    century ago and ``courts_before`` the courts then."""
    hostile = {(f.a, f.b) for f in settled.foes}
    events: list[Event] = []
    rose: dict[int, Event] = {}
    foes: list[Forced] = []
    wars: list[RisingWar] = []
    for rising in settled.risings:
        client, crown = kingdoms[rising.client], kingdoms[rising.crown]
        enemy = (rising.crown, rising.client) in hostile
        effects = (Effect(Lever.RELATION, client, {"relation": "hostile", "with": str(crown)}),
                   ) if enemy else ()
        event = rows.event(
            EventKind.CLIENT_ROSE, year, place_at(unit, int(hearts[rising.client])),
            ((client, "client"), (crown, "overlord")), effects=effects, importance=IMPORTANCE,
        )
        events.append(event)
        rose[rising.client] = event
        if enemy:
            foes.append(Forced(rising.crown, rising.client, Forcing.HOSTILE, by=event))
        court = int(courts_before[rising.client_before])
        wars.append(RisingWar(
            parent=event.id, march=March.BROKE_FREE if rising.won else March.CLIENT_PUT_DOWN,
            attacker=crown, defender=client,
            land=np.flatnonzero(previous_own == rising.client_before).astype(np.int64),
            target=None if court < 0 else towns.at(court),
            attacker_before=rising.crown_before, defender_before=rising.client_before,
        ))
    return ClientRows(tuple(events), rose, tuple(foes), tuple(wars))

