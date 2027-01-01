"""Residents of a town at a date, by formula (ADR-0164, LW-D2).

A town's size N(s) in every year comes from its snapshot sizes and the events that took
its people. ``R(s) = N(s) * Σ_k sh_k / (E * L_k)`` births a year keep that size. Every
year of birth has persons of rank 0, 1, 2, …; a person's position starts at its rank
plus an offset of the year and moves down when someone below it is removed: by an
event (it died or fled), or when the town shrank under it (it left). A person is in
the town while its position is under the births a year, and listed while it is also
alive by its own age at death. So a shorter list is a part of a longer one, and a
person removed never comes back.

The list follows ranks 0 to M - 1 of every year of birth in arrays, one pass over the
years, and doubles M until every year of birth has a followed person above the list.
Persons below a followed one never depend on those above it, so ``fate`` follows only
the ranks up to the person's own.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from math import ceil, prod
from types import MappingProxyType

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain import chance
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.persons import (
    TRAITS,
    Fate,
    Leaving,
    person_numbers,
    year_numbers,
)
from map_maker.history.domain.record import EventKind
from map_maker.history.domain.settings import Persons
from map_maker.history.pipeline.lifetable import OLDEST, LifeTable

type B = NDArray[np.bool_]
type I32 = NDArray[np.int32]
type I64 = NDArray[np.int64]
type U64 = NDArray[np.uint64]
type F64 = NDArray[np.float64]

PEOPLE = chance.salt("person.people")
SEX = chance.salt("person.sex")
DEATH = chance.salt("person.death")
TRAIT = MappingProxyType({trait: chance.salt(f"person.{trait}") for trait in TRAITS})
OFFSET = chance.salt("residents.offset")
EVENT = chance.salt("residents.event")
DIED = chance.salt("residents.died")

CENTURY = 100  # years between snapshots
MOST_Q = 0.999  # the largest share one event removes
SPARE = 8  # ranks followed above the list at first
LEFT = 1  # removal code of those the town lost as it shrank; an event's is 2 + its index


def _frozen[T: np.generic](values: object, dtype: type[T], what: str) -> NDArray[T]:
    array = np.array(values, dtype=dtype)
    if array.dtype.kind == "f" and not np.isfinite(array).all():
        raise ValueError(f"{what} must be finite.")
    array.flags.writeable = False
    return array


@dataclass(frozen=True)
class PeopleOf:
    """A people as persons read it: its lifespan and the four traits of LW-D1."""

    id: Identity
    lifespan: float = 1.0
    traits: Mapping[str, float] = field(default_factory=lambda: MappingProxyType({}))

    def __post_init__(self) -> None:
        if not (np.isfinite(self.lifespan) and self.lifespan > 0):
            raise ValueError(f"{self.id} needs a positive lifespan, not {self.lifespan}.")
        values = {trait: float(self.traits.get(trait, 1.0)) for trait in TRAITS}
        if any(not (np.isfinite(v) and v > 0) for v in values.values()):
            raise ValueError(f"{self.id} needs positive traits.")
        object.__setattr__(self, "traits", MappingProxyType(values))


@dataclass(frozen=True)
class Blow:
    """An event that removes the share ``q`` of a town's people in the year ``year``."""

    id: Identity
    kind: str
    year: int
    q: float

    def __post_init__(self) -> None:
        if not 0 <= self.q <= 1:
            raise ValueError(f"{self.id} removes a share of 0 to 1, not {self.q}.")


@dataclass(frozen=True, eq=False)
class TownHistory:
    """What the residents of one town are worked out from: the build's snapshot years
    with the town's size (0 where it does not stand), the shares of peoples at its
    place and its kinds (capital, stronghold) in each, whether it is a port, the years
    it was founded, resettled and abandoned, and the events that took its people.
    ``built`` are those as the build has them, when a campaign moved or cancelled some."""

    id: Identity
    years: I64
    size: F64
    peoples: tuple[PeopleOf, ...]
    shares: F64  # (snapshots, peoples)
    capital: B
    stronghold: B
    port: bool = False
    founded: int | None = None
    resettled: tuple[int, ...] = ()
    abandoned: tuple[int, ...] = ()
    blows: tuple[Blow, ...] = ()
    built: tuple[Blow, ...] | None = None

    def __post_init__(self) -> None:
        years = _frozen(self.years, np.int64, "Snapshot years")
        if years.ndim != 1 or not len(years) or (years % CENTURY).any() or (
                np.diff(years) != CENTURY).any():
            raise ValueError("A town's snapshot years are consecutive centuries.")
        size = _frozen(self.size, np.float64, "Sizes")
        shares = _frozen(self.shares, np.float64, "Shares")
        capital = _frozen(self.capital, np.bool_, "Capitals")
        stronghold = _frozen(self.stronghold, np.bool_, "Strongholds")
        if not self.peoples or len({people.id for people in self.peoples}) != len(self.peoples):
            raise ValueError("A town needs its peoples, each once.")
        if size.shape != years.shape or capital.shape != years.shape or (
                stronghold.shape != years.shape):
            raise ValueError("A town has one size and one of each kind per snapshot.")
        if shares.shape != (len(years), len(self.peoples)) or (shares < 0).any():
            raise ValueError("A town has a share of 0 or more per snapshot and people.")
        if (size < 0).any():
            raise ValueError("A town's sizes must not be negative.")
        if not np.allclose(shares[size > 0].sum(axis=1), 1.0, atol=1e-6):
            raise ValueError("The shares of a standing town add up to 1.")
        object.__setattr__(self, "years", years)
        object.__setattr__(self, "size", size)
        object.__setattr__(self, "shares", shares)
        object.__setattr__(self, "capital", capital)
        object.__setattr__(self, "stronghold", stronghold)
        for name in ("blows", "built"):
            if (blows := getattr(self, name)) is not None:
                object.__setattr__(self, name, tuple(sorted(
                    blows, key=lambda b: (b.year, str(b.id)))))

    @property
    def key(self) -> int:
        """K: the key number of the town's identity."""
        return chance.key_number(self.id)

    @property
    def lifespans(self) -> F64:
        return np.array([people.lifespan for people in self.peoples])

    @property
    def last(self) -> int:
        return int(self.years[-1])


# Size by year


def _between(n0: float, n1: float, a: int, s1: int, blows: list[tuple[int, float]],
             years: I64) -> F64:
    """N0 at ``a`` to N1 at ``s1``, geometric, with each blow dropping it in its year."""
    if s1 == a:
        return np.full(len(years), n1)
    now = np.ones(len(years))
    for year, q in blows:
        now[years >= year] *= 1 - q
    f = (years - a) / (s1 - a)
    return n0 * (n1 / n0 / prod(1 - q for _, q in blows)) ** f * now


def _changed(path: F64, was: Sequence[tuple[int, float]], now: Sequence[tuple[int, float]],
             s1: int, years: I64) -> F64:
    """The sizes of a century ending at ``s1`` by other blows than those of the build. What a
    campaign changed counts from its year on and fades until the next snapshot, whose size
    stands: the years before it, and who lived in them, stay as they were."""
    was, now = list(was), list(now)
    for blow in tuple(was):
        if blow in now:
            was.remove(blow)
            now.remove(blow)
    path = path.copy()
    for blows, sign in ((was, -1), (now, 1)):
        for year, q in blows:
            after = years >= year
            path[after] *= (1 - q) ** (sign * (s1 - years[after]) / max(s1 - year, 1))
    return path


def _century(town: TownHistory, j: int, years: I64) -> F64:
    s1 = int(town.years[j])
    s0 = s1 - CENTURY
    n0 = float(town.size[j - 1]) if j > 0 else 0.0
    n1 = float(town.size[j])

    def within(every: Iterable[Blow], after: int = s0) -> list[tuple[int, float]]:
        return [(b.year, min(b.q, MOST_Q)) for b in every if after < b.year <= s1]

    blows = within(town.blows)
    built = town.blows if town.built is None else town.built
    if n0 > 0 and n1 > 0:
        path = _changed(_between(n0, n1, s0, s1, within(built), years), within(built), blows,
                        s1, years)
        for gone in sorted(y for y in town.abandoned if s0 < y <= s1):
            back = [y for y in town.resettled if gone < y <= s1]
            if back:
                path[(years >= gone) & (years < min(back))] = 0.0
        return path
    if n1 > 0:
        marks = [y for y in (town.founded, *town.resettled) if y is not None and s0 < y <= s1]
        start = max(marks) if marks else s0 + 1
        path = _changed(_between(n1, n1, start, s1, within(built, start), years),
                        within(built, start), within(town.blows, start), s1, years)
        path[years < start] = 0.0
        return path
    if n0 > 0:
        ends = [y for y in town.abandoned if s0 < y <= s1]
        end = min(ends) if ends else s1
        path = _between(n0, n0, s0, s0, [], years)
        for year, q in blows:
            path[years >= year] *= 1 - q
        path[years >= end] = 0.0
        return path
    return np.zeros(len(years))


def size_path(town: TownHistory, years: I64) -> F64:
    """N: the town's size in each year; 0 where it does not stand and before the
    century of the build's first snapshot. A year after the last snapshot is refused."""
    years = np.asarray(years, dtype=np.int64)
    if len(years) and int(years.max()) > town.last:
        raise ValueError(f"Year {int(years.max())} comes after the build's last year "
                         f"({town.last}).")
    path = np.zeros(len(years))
    for j, s1 in enumerate(town.years.tolist()):
        inside = (years > s1 - CENTURY) & (years <= s1)
        if inside.any():
            path[inside] = _century(town, j, years[inside])
    return path


def _snapshots(town: TownHistory, years: I64, size: F64) -> I64:
    """The snapshot each year reads its shares and kinds from: the one at or after it;
    in the century a town was abandoned, the one before; in a year it does not stand,
    the next it stands in, else the last."""
    count = len(town.years)
    at = np.minimum(np.searchsorted(town.years, years, side="left"), count - 1)
    standing = town.size > 0
    index = at.copy()
    off = ~standing[at]
    index[off & (size > 0)] -= 1
    stood = np.flatnonzero(standing)
    if len(stood):
        lost = off & (size <= 0)
        after = np.searchsorted(stood, at[lost], side="left")
        index[lost] = np.where(after < len(stood), stood[np.minimum(after, len(stood) - 1)],
                               stood[-1])
    return index


@dataclass(frozen=True, eq=False)
class TownYears:
    """The town in each year from ``first`` on: its size N, the births a year R that
    keep it, the year (as an index) the town is read from (the year itself where it
    stands, else the next it stands in, else the last; -1 where it never stands) and
    that year's snapshot."""

    first: int
    size: F64
    births: F64
    standing: I64
    snapshot: I64

    def index(self, years: I64) -> I64:
        return np.asarray(years, dtype=np.int64) - self.first


def per_person(town: TownHistory, table: LifeTable) -> F64:
    """Births a year per person of each snapshot: Σ_k sh_k / (E * L_k)."""
    return (town.shares / (table.e * town.lifespans)).sum(axis=1)


def town_years(town: TownHistory, first: int, last: int, table: LifeTable) -> TownYears:
    years = np.arange(first, last + 1, dtype=np.int64)
    size = size_path(town, years)
    standing = np.arange(len(years))
    nxt = np.minimum.accumulate(np.where(size > 0, standing, len(years))[::-1])[::-1]
    prv = np.maximum.accumulate(np.where(size > 0, standing, -1))
    standing = np.where(nxt < len(years), nxt, prv)
    snapshot = _snapshots(town, years[np.maximum(standing, 0)], size[np.maximum(standing, 0)])
    births = size * per_person(town, table)[snapshot]
    return TownYears(first, size, births, standing, snapshot)


def births_threshold(town: TownHistory, years: I64, table: LifeTable) -> F64:
    """R: births a year that keep the town's size in each year."""
    years = np.asarray(years, dtype=np.int64)
    if not len(years):
        return np.zeros(0)
    window = town_years(town, int(years.min()), int(years.max()), table)
    return window.births[window.index(years)]


# Following ranks


def _blows_by_year(town: TownHistory, first: int, last: int) -> dict[int, list[
        tuple[int, float, int]]]:
    """The events of the years after ``first`` up to ``last``, by year: their index,
    their share (at most MOST_Q) and their key number, in the order of the town's
    events."""
    found: dict[int, list[tuple[int, float, int]]] = {}
    for n, blow in enumerate(town.blows):
        if first < blow.year <= last:
            found.setdefault(blow.year, []).append(
                (n, min(blow.q, MOST_Q), chance.key_number(blow.id)))
    return found


@dataclass(frozen=True, eq=False)
class _Walk:
    position: F64  # (years of birth, ranks)
    code: I32  # 0 still in the records, LEFT, or 2 + the event's index
    when: I64  # the year it was removed
    came: I64 | None  # the year it first stood under the births a year; -1 never


def _walk(town: int, born: I64, numbers: U64, window: TownYears,
          blows: Mapping[int, Sequence[tuple[int, float, int]]], last: int, seed: int,
          *, came: bool = False) -> _Walk:
    """Follow the persons of ``numbers`` (one row per year of birth, ascending in
    ``born``; ranks from 0 in columns) from their birth to ``last``."""
    rows, ranks = numbers.shape
    offset = chance.uniform_many(year_numbers(town, born), 0, OFFSET, seed)
    position = np.arange(ranks, dtype=np.float64)[None, :] + offset[:, None]
    code = np.zeros((rows, ranks), dtype=np.int32)
    when = np.zeros((rows, ranks), dtype=np.int64)
    arrived = None
    if came:
        at_birth = window.births[window.index(born)][:, None]
        arrived = np.where(position < at_birth, born[:, None], -1).astype(np.int64)
    for year in range(int(born[0]) + 1, last + 1):
        k = int(np.searchsorted(born, year, side="left"))
        before = float(window.births[year - 1 - window.first])
        now = float(window.births[year - window.first])
        todays = blows.get(year, ())
        p, q, w = position[:k], code[:k], when[:k]
        if todays or now < before:
            bound = np.full((k, 1), before)
            for n, share, event in todays:
                r, c = np.nonzero((q == 0) & (p < bound))
                if not len(r):
                    continue
                keys = chance.mix_many(numbers[r, c] ^ np.uint64(event))
                chosen = chance.uniform_many(keys, year, EVENT, seed) < share
                hit = np.zeros((k, ranks), dtype=bool)
                hit[r[chosen], c[chosen]] = True
                q[hit] = 2 + n
                w[hit] = year
                p -= np.cumsum(hit, axis=1) - hit
                bound = bound - hit.sum(axis=1, keepdims=True)
            drop = np.maximum(bound - now, 0.0)
            if (drop > 0).any():
                free = q == 0
                band = free & (p >= now) & (p < bound)
                q[band] = LEFT
                w[band] = year
                p -= np.where(free & (p >= bound), drop, 0.0)
        if arrived is not None:
            a = arrived[:k]
            a[(q == 0) & (a < 0) & (p < now)] = year
    return _Walk(position, code, when, arrived)


# Persons of a list


def died_in(persons: Persons, kind: str) -> float:
    """The chance that a person an event of ``kind`` removes dies (else it flees)."""
    own = {
        EventKind.PESTILENCE.value: persons.died_in_pestilence,
        EventKind.DROUGHT.value: persons.died_in_drought,
        EventKind.COLD_SPELL.value: persons.died_in_cold_spell,
        EventKind.ERUPTION.value: persons.died_in_eruption,
        EventKind.EARTHQUAKE.value: persons.died_in_earthquake,
        EventKind.SEA_WAVE.value: persons.died_in_sea_wave,
    }
    return own.get(kind, persons.died_in)


def _peoples(town: TownHistory, window: TownYears, born: I64, numbers: U64,
             seed: int) -> I64:
    """Each person's people: by the shares of births b_k ∝ sh_k / L_k of its year of
    birth (as the town stands then, or next)."""
    index = window.standing[window.index(born)]
    births = town.shares[window.snapshot[index]] / town.lifespans
    cumulative = np.cumsum(births / births.sum(axis=1, keepdims=True), axis=1)
    u = chance.uniform_many(numbers, 0, PEOPLE, seed)
    found = (u[:, None] >= cumulative).sum(axis=1)
    return np.minimum(found, len(town.peoples) - 1).astype(np.int64)


def ages_at_death(town: TownHistory, table: LifeTable, people: I64, numbers: U64,
                  seed: int) -> F64:
    """Each person's age at death in years: its people's lifespan times the age drawn."""
    u = chance.uniform_many(numbers, 0, DEATH, seed)
    return town.lifespans[people] * table.age_at_death(u)


@dataclass(frozen=True, eq=False)
class Removed:
    """Persons followed for a list who were removed, with the year and how: ``code``
    is LEFT or 2 + the index of the town's event; ``died`` whether the event killed
    them."""

    number: U64
    born: I64
    rank: I64
    year: I64
    code: I32
    died: B


@dataclass(frozen=True, eq=False)
class Listing:
    """The residents of a town in the year ``year``, in the order of their positions."""

    town: TownHistory
    year: int
    size: float  # N in the year
    window: TownYears
    number: U64
    born: I64
    rank: I64
    position: F64
    people: I64  # index into the town's peoples
    woman: B
    age_at_death: F64  # years
    removed: Removed
    followed: int  # ranks followed of every year of birth

    @property
    def count(self) -> int:
        return len(self.number)

    @property
    def age(self) -> I64:
        return self.year - self.born


def residents(town: TownHistory, year: int, count: int | None = None, *, persons: Persons,
              seed: int) -> Listing:
    """``residents(town, t, count)``: everyone born from t - 100 * the longest lifespan
    to t who is not removed, whose position is under ``R_list`` (the births a year of
    ``min(count, N(t))`` people; without count, of N(t)) and who is alive at t."""
    if count is not None and count < 0:
        raise ValueError(f"A count must not be negative, not {count}.")
    table = LifeTable.of(persons)
    first = year - ceil(OLDEST * float(town.lifespans.max()))
    window = town_years(town, first, year, table)
    size = float(window.size[-1])
    people_now = window.births[-1] / size if size > 0 else 0.0
    limit = window.births[-1] if count is None else min(count, size) * people_now
    blows = _blows_by_year(town, first, year)
    keep = prod(1 - q for todays in blows.values() for _, q, _ in todays)
    born = np.arange(first, year + 1, dtype=np.int64)
    followed = ceil((limit + SPARE) / keep)
    while True:
        numbers = person_numbers(town.key, born, np.arange(followed, dtype=np.int64))
        walk = _walk(town.key, born, numbers, window, blows, year, seed)
        free = walk.code == 0
        top = np.where(free, walk.position, -np.inf).max(axis=1)
        if limit <= 0 or bool((top >= limit).all()):
            break
        followed *= 2
    rows, ranks = np.nonzero(free & (walk.position < limit))
    candidates = numbers[rows, ranks]
    table_people = _peoples(town, window, born[rows], candidates, seed)
    death = ages_at_death(town, table, table_people, candidates, seed)
    alive = death > year - born[rows]
    order = np.lexsort((ranks[alive], rows[alive], walk.position[rows, ranks][alive]))
    pick = np.flatnonzero(alive)[order]
    listed = candidates[pick]
    out_r, out_c = np.nonzero(walk.code != 0)
    out_numbers = numbers[out_r, out_c]
    out_code = walk.code[out_r, out_c]
    out_year = walk.when[out_r, out_c]
    died = np.zeros(len(out_numbers), dtype=bool)
    for n, blow in enumerate(town.blows):
        hit = out_code == 2 + n
        if hit.any():
            keys = chance.mix_many(out_numbers[hit] ^ np.uint64(chance.key_number(blow.id)))
            died[hit] = chance.uniform_many(keys, blow.year, DIED, seed) < died_in(
                persons, blow.kind)
    return Listing(
        town, year, size, window, listed, born[rows[pick]], ranks[pick].astype(np.int64),
        walk.position[rows[pick], ranks[pick]], table_people[pick],
        chance.uniform_many(listed, 0, SEX, seed) < 0.5, death[pick],
        Removed(out_numbers, born[out_r], out_c.astype(np.int64), out_year, out_code, died),
        followed,
    )


def traits(listing: Listing, persons: Persons, seed: int) -> F64:
    """The four traits of each listed person (columns in the order of ``TRAITS``):
    ``T_k * exp(PERSON_SPREAD * z - PERSON_SPREAD² / 2)``, averaging its people's."""
    spread = persons.person_spread
    values = np.empty((listing.count, len(TRAITS)))
    for n, trait in enumerate(TRAITS):
        own = np.array([people.traits[trait] for people in listing.town.peoples])
        z = chance.normal_many(listing.number, 0, TRAIT[trait], seed)
        values[:, n] = own[listing.people] * np.exp(spread * z - spread * spread / 2)
    return values


def fate(town: TownHistory, born: int, rank: int, *, persons: Persons, seed: int) -> Fate:
    """When the person (town, born, rank) came to the town's list, and the year and how
    it left it, up to the build's last year."""
    if rank < 0:
        raise ValueError(f"A rank must not be negative, not {rank}.")
    last = town.last
    if born > last:
        raise ValueError(f"Year {born} comes after the build's last year ({last}).")
    table = LifeTable.of(persons)
    window = town_years(town, born, last, table)
    if not (window.size > 0).any():
        return Fate(None, None, None)
    years = np.array([born], dtype=np.int64)
    numbers = person_numbers(town.key, years, np.arange(rank + 1, dtype=np.int64))
    walk = _walk(town.key, years, numbers, window, _blows_by_year(town, born, last), last,
                 seed, came=True)
    number = numbers[:, rank]
    people = _peoples(town, window, years, number, seed)
    dies = born + ceil(float(ages_at_death(town, table, people, number, seed)[0]))
    came = int(walk.came[0, rank]) if walk.came is not None else -1
    if came < 0 or came >= dies:
        return Fate(None, None, None)
    code = int(walk.code[0, rank])
    removed = int(walk.when[0, rank])
    if code == LEFT and removed < dies:
        return Fate(came, removed, Leaving.LEFT)
    if code > LEFT and removed < dies:
        blow = town.blows[code - 2]
        key = chance.mix_many(number ^ np.uint64(chance.key_number(blow.id)))
        died = bool(chance.uniform_many(key, blow.year, DIED, seed)[0] < died_in(persons,
                                                                               blow.kind))
        return Fate(came, removed, Leaving.DIED if died else Leaving.FLED, blow.id)
    if dies <= last:
        return Fate(came, dies, Leaving.OLD_AGE)
    return Fate(came, None, None)
