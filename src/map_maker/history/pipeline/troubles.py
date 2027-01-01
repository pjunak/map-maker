# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Troubles (LW-B1): pestilences, droughts and cold spells as a schedule drawn by hash.

Ports ``troubles.schedule`` of the research prototype
([troubles and falls](docs/research/living-world/2026-11-11-troubles-and-falls.md)). The
prototype draws each century's schedule from a seeded generator; here every number is a
hash of the century, the event's place in the century and a named salt, so the schedule
of any century is drawn alone. It depends on the world and the seed only, never on the
people, so two histories with other settings meet the same troubles.

* **Lean spell.** A drought or cold spell over a round region for decades to centuries.
  The land's capacity is worked out again under less water or a colder summer, so dry
  and cold margins lose most. It sets in within ``SET_IN_YEARS`` and lifts within
  ``LIFT_YEARS`` after its end.
* **Pestilence.** It breaks out at a place, travels the freight ways (ships carry it
  far) and kills a share at once, sparing a patchwork of country.

Events are written with the ``harvest`` lever (lean spells) and the ``people`` lever
(pestilences) and dated by the schedule itself, to the day. A pestilence also names every
town of its century whose market area it touched, with the share it killed there
(``reached``).

The schedule and the people step count time from the start of the year 1: the century of
200 runs from the time 100 to the time 200, and a trouble's time 149.5 is the middle of
the year 150. ``Trouble.days`` turns times into days of the calendar, which every other
rule and the record count by.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from math import ceil, exp, log, pi

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.history.domain import chance
from map_maker.history.domain.dates import Duration, DurationUnit, date_of
from map_maker.history.domain.ground import Ground
from map_maker.history.domain.ids import Identity, cell_of, generated
from map_maker.history.domain.record import Effect, Event, EventKind, Lever, Origin, Place
from map_maker.history.domain.settings import Settings
from map_maker.history.domain.state import CENTURY_YEARS, check_century
from map_maker.history.pipeline.capacity import Capacity, Habitat, LandFields, capacity
from map_maker.history.pipeline.graphs import least_cost
from map_maker.history.pipeline.travel import contagion_hours

type B = NDArray[np.bool_]
type F32 = NDArray[np.float32]
type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

STAGE = "history.troubles"
ALGORITHM = "history-troubles-v3"

LEAN = chance.salt("history.troubles.lean")
PESTILENCE = chance.salt("history.troubles.pestilence")

DROUGHT_SHARE = 0.6  # share of lean spells that are droughts; the rest are cold spells
SET_IN_YEARS = 20.0
LIFT_YEARS = 30.0
LEAST_CUT = 0.01  # a place losing less of its capacity is outside a lean spell
PEST_EDGE = 0.25  # share of its reach over which a pestilence fades out
PEST_WAVES = 5  # waves of the patchwork a pestilence spares, about 600 km across
PEST_WAVE_PER_MM = 10.0  # their frequency per thousand km of radius
PEST_PATCH = (0.65, 0.9, 0.25)  # mean, spread and least share of the deaths
PEST_FAR_KM = 1500.0  # a pestilence breaking out farther from habitable land never starts
_STRIDE = 32  # hash keys of one event's numbers


@dataclass(frozen=True, eq=False)
class Trouble:
    """One trouble: when, where and how hard, with the places it touches and the share
    of the capacity (lean spells) or of the people (pestilences) it takes at each."""

    id: Identity
    kind: EventKind
    start: float  # years from the start of the year 1
    end: float  # a pestilence ends where it starts
    centre: tuple[float, float, float]  # unit vector; a pestilence's place of outbreak
    radius_km: float  # lean spells
    strength: float  # lean spells: times a full drought or cold spell; pestilences: deaths
    reach_h: float  # pestilences: freight hours it travels
    nodes: I64
    cut: F32
    turned: tuple[tuple[int, int], ...] = ()  # days (from, until) wards turn a lean spell away

    @property
    def lean(self) -> bool:
        return self.kind is not EventKind.PESTILENCE

    @property
    def year(self) -> int:
        """The year of the calendar it starts in."""
        return max(ceil(self.start), 1)

    def days(self, days_per_year: int) -> tuple[int, int]:
        """The days it acts: the day it starts on, and the first day after it (a lean
        spell's once it has lifted)."""
        first = max(ceil(self.start * days_per_year) - 1 + days_per_year,
                    self.year * days_per_year)
        if not self.lean:
            return first, first + 1
        return first, ceil((self.end + LIFT_YEARS) * days_per_year) + days_per_year

    def left(self, first: int, after: int, days_per_year: int) -> float:
        """The share of a lean spell's days from ``first`` until ``after`` that no ward turns
        away."""
        begin, end = self.days(days_per_year)
        begin, end = max(begin, first), min(end, after)
        away = sum(max(min(b, end) - max(a, begin), 0) for a, b in self.turned)
        return 1.0 - away / (end - begin) if away else 1.0

    def acts(self, begin: int, year: int) -> bool:
        """Whether the trouble may change people between the years ``begin`` and ``year``."""
        if self.lean:
            return self.start < year and self.end + LIFT_YEARS > begin
        return begin < self.start <= year or (begin == 0 and self.start <= 0)


def lean_now(trouble: Trouble, year: float) -> float:
    """How far a lean spell has set in by ``year``, 0 to 1."""
    if year <= trouble.start or year >= trouble.end + LIFT_YEARS:
        return 0.0
    if year < trouble.start + SET_IN_YEARS:
        return (year - trouble.start) / SET_IN_YEARS
    if year > trouble.end:
        return 1.0 - (year - trouble.end) / LIFT_YEARS
    return 1.0


@dataclass(frozen=True, eq=False)
class TroubleGround:
    """What the schedule reads of the world, worked out once for a history."""

    xyz: F64
    radius_m: float
    ptr: I64
    nbr: I64
    carried: B  # places whose land carries anyone
    drought: F64  # capacity under a full drought, as a share of the normal capacity
    cold: F64
    home: I64  # habitable nodes
    home_tree: KDTree
    all_tree: KDTree
    contagion: F64  # freight hours of a pestilence per directed link


def prepare(
    ground: Ground, fields: LandFields, carrying: Capacity, walk: F64, habitat: Habitat,
    settings: Settings,
) -> TroubleGround:
    """The world as the schedule reads it."""
    t, k0 = settings.troubles, carrying.k
    dry = replace(fields, aridity=fields.aridity * t.dry)
    cold = replace(fields, summer_c=fields.summer_c - t.cold_c,
                   temperature_c=fields.temperature_c - t.cold_c)

    def ratio(changed: LandFields) -> F64:
        k = capacity(ground, changed, habitat, settings.people).k
        return np.where(k0 > 0, np.clip(k / np.maximum(k0, 1e-9), 0.0, 1.0), 1.0)

    home = np.flatnonzero(carrying.habitable)
    mesh = ground.mesh
    return TroubleGround(
        mesh.xyz, mesh.radius_m, mesh.ptr, mesh.nbr, k0 > 0, ratio(dry), ratio(cold), home,
        KDTree(mesh.xyz[home]), KDTree(mesh.xyz),
        contagion_hours(ground, fields, walk, habitat, settings.people, t.sea_h_per_km),
    )


def _arc_km(tg: TroubleGround, chord: F64) -> F64:
    return 2 * tg.radius_m * np.arcsin(np.clip(chord / 2, 0, 1)) / 1000


def lean_spell(
    tg: TroubleGround, id: Identity, kind: EventKind, start: float, years: float,
    centre: F64, radius_km: float, strength: float,
) -> Trouble | None:
    """A drought or cold spell with its places; None where it touches no carrying land."""
    chord = 2 * np.sin(min(radius_km * 1000 / tg.radius_m, np.pi) / 2)
    nodes = np.sort(np.array(tg.all_tree.query_ball_point(centre, chord), dtype=np.int64))
    nodes = nodes[tg.carried[nodes]]
    if not len(nodes):
        return None
    km = _arc_km(tg, np.linalg.norm(tg.xyz[nodes] - centre, axis=1))
    shape = (1 - (km / radius_km) ** 2) ** 2
    ratio = tg.drought if kind is EventKind.DROUGHT else tg.cold
    cut = strength * shape * (1 - ratio[nodes])
    keep = cut > LEAST_CUT
    if not keep.any():
        return None
    x, y, z = (float(v) for v in centre)
    return Trouble(id, kind, start, start + years, (x, y, z), radius_km, strength, 0.0,
                   nodes[keep], cut[keep].astype(np.float32))


def pestilence(
    tg: TroubleGround, id: Identity, start: float, centre: F64, reach_h: float, deaths: float,
    waves: list[tuple[F64, float]],
) -> Trouble | None:
    """A pestilence from the habitable place nearest ``centre``; None if it lies too far."""
    chord, at = tg.home_tree.query(centre)
    if 2 * tg.radius_m * np.arcsin(min(float(chord) / 2, 1.0)) / 1000 > PEST_FAR_KM:
        return None
    origin = int(tg.home[int(at)])
    dist, _, _ = least_cost(tg.ptr, tg.nbr, tg.contagion, np.array([origin], dtype=np.int64),
                            np.zeros(1), reach_h)
    nodes = np.flatnonzero(np.isfinite(dist) & tg.carried)
    if not len(nodes):
        return None
    edge = np.clip((reach_h - dist[nodes]) / (PEST_EDGE * reach_h), 0, 1)
    wave = np.mean([np.sin(PEST_WAVE_PER_MM * tg.radius_m / 1e6 * (tg.xyz[nodes] @ v) + ph)
                    for v, ph in waves], axis=0)
    mean, spread, least = PEST_PATCH
    kill = (deaths * edge * np.clip(mean + spread * wave, least, 1.0)).astype(np.float32)
    keep = kill > 0
    x, y, z = (float(v) for v in tg.xyz[origin])
    return Trouble(id, EventKind.PESTILENCE, start, start, (x, y, z), 0.0, deaths, reach_h,
                   nodes[keep], kill[keep])


def _poisson(mean: float, u: float) -> int:
    """The Poisson count of ``mean`` at the uniform draw ``u`` (inverse CDF)."""
    count, term = 0, exp(-mean)
    total = term
    while u >= total and term > 0:
        count += 1
        term *= mean / count
        total += term
    return count


def _between(u: float, band: tuple[float, float]) -> float:
    """A number log-uniform in ``band`` at the uniform draw ``u``."""
    lo, hi = band
    return exp(log(lo) + u * (log(hi) - log(lo)))


def _unit(salt: chance.Salt, key: int, year: int, seed: int) -> F64:
    v = np.array([chance.normal(key + i, year, salt, seed) for i in range(3)])
    return v / np.linalg.norm(v)


def _identity(start: float, centre: tuple[float, float, float], taken: dict[str, int]) -> Identity:
    year = max(ceil(start), 1)
    x, y, z = centre
    cell = cell_of(float(np.degrees(np.arctan2(y, x))), float(np.degrees(np.arcsin(z))))
    key = f"{year}/{cell}"
    counter = taken.get(key, 0)
    taken[key] = counter + 1
    return generated("event", year, cell, counter)


def century(tg: TroubleGround, settings: Settings, seed: int, year: int) -> tuple[Trouble, ...]:
    """The troubles that begin in the century ending in ``year``, in order of their start."""
    check_century(year)
    t = settings.troubles
    if not t.schedule or t.troubles <= 0:
        return ()
    found: list[Trouble] = []
    taken: dict[str, int] = {}
    placeholder = Identity("event", "drawn")
    for n in range(_poisson(t.lean_per_century * t.troubles, chance.uniform(0, year, LEAN, seed))):
        key = (n + 1) * _STRIDE

        def u(field: int, key: int = key) -> float:
            return chance.uniform(key + field, year, LEAN, seed)

        kind = EventKind.DROUGHT if u(4) < DROUGHT_SHARE else EventKind.COLD_SPELL
        lo, hi = t.lean_strength
        spell = lean_spell(tg, placeholder, kind, year - CENTURY_YEARS * u(7),
                           _between(u(5), t.lean_years), _unit(LEAN, key, year, seed),
                           _between(u(3), t.lean_km), lo + (hi - lo) * u(6))
        if spell is not None:
            found.append(spell)
    for n in range(_poisson(t.pest_per_century * t.troubles,
                            chance.uniform(0, year, PESTILENCE, seed))):
        key = (n + 1) * _STRIDE

        def p(field: int, key: int = key) -> float:
            return chance.uniform(key + field, year, PESTILENCE, seed)

        lo, hi = t.pest_deaths
        waves = [(_unit(PESTILENCE, key + 8 + 4 * w, year, seed), 2 * pi * p(7 + 4 * w))
                 for w in range(PEST_WAVES)]
        found_pest = pestilence(tg, placeholder, year - CENTURY_YEARS * p(4),
                                _unit(PESTILENCE, key, year, seed), _between(p(3), t.pest_hours),
                                lo + (hi - lo) * p(5), waves)
        if found_pest is not None:
            found.append(found_pest)
    found.sort(key=lambda trouble: trouble.start)
    return tuple(replace(trouble, id=_identity(trouble.start, trouble.centre, taken))
                 for trouble in found)


def reached(
    trouble: Trouble, owner: NDArray[np.integer], town_ids: Sequence[Identity], k: F64,
) -> tuple[tuple[Identity, float], ...]:
    """The towns whose market area (``owner``: the town of each place, -1 none) a
    pestilence touched, with the share it killed there: its deaths weighted by what the
    land carries (``k``) over all the places of the town's market area. Towns in order."""
    if trouble.lean or not len(town_ids):
        return ()
    owner = np.asarray(owner, dtype=np.int64)
    mine = owner >= 0
    carried = np.bincount(owner[mine], weights=k[mine], minlength=len(town_ids))
    town = owner[trouble.nodes]
    hit = town >= 0
    killed = np.bincount(town[hit], weights=trouble.cut[hit].astype(np.float64) * k[
        trouble.nodes[hit]], minlength=len(town_ids))
    touched = np.flatnonzero((killed > 0) & (carried > 0))
    return tuple((town_ids[t], float(killed[t] / carried[t])) for t in touched.tolist())


def events(
    troubles: tuple[Trouble, ...], killed: Mapping[Identity, float],
    reached: Mapping[Identity, Sequence[tuple[Identity, float]]] | None = None,
    days_per_year: int = 360,
) -> tuple[Event, ...]:
    """The record's events of ``troubles``, dated to the day they start on.
    ``reached`` names, by pestilence, the towns it touched and the share it killed there:
    one ``people`` effect each besides the effect at its place."""
    reached = reached or {}
    rows: list[Event] = []
    for trouble in troubles:
        x, y, z = trouble.centre
        lon, lat = float(np.degrees(np.arctan2(y, x))), float(np.degrees(np.arcsin(z)))
        start = date_of(trouble.days(days_per_year)[0], days_per_year)
        if trouble.lean:
            where = Place(lon, lat, cell_of(lon, lat), km=trouble.radius_km)
            years = max(round(trouble.end - trouble.start), 1)
            effect = Effect(Lever.HARVEST, where, {"strength": trouble.strength, "years": years})
            lasts: Duration | None = Duration(years, DurationUnit.YEARS)
        else:
            where = Place(lon, lat, cell_of(lon, lat))
            effect = Effect(Lever.PEOPLE, where, {
                "share": trouble.strength, "reach_h": trouble.reach_h,
                "killed": killed.get(trouble.id, 0.0),
            })
            lasts = None
        towns = tuple(Effect(Lever.PEOPLE, town, {"share": share})
                      for town, share in reached.get(trouble.id, ()))
        rows.append(Event(trouble.id, trouble.kind, start, lasts, where, (), (), None,
                          (effect, *towns), Origin.GENERATED, 0.0, 0.0))
    return tuple(rows)
