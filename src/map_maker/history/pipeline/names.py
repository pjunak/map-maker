"""Names by formula and their lookup (ADR-0165).

``generate`` draws a name by hash from an identity, a sound set and the key of its
endings (an entity's kind, or a finer key such as a feature's sub-kind). ``Names``
gives the name a reader's people uses in a year: the owner's name rows first, then
names inside history, then the formula with the sound set of the people that named
the thing. Two things of one kind named by one people never share a formula name
within ``distinct_km``: the later one (by the year it began, then identity) draws
again, so a thing that begins later never renames one before it.
"""

import re
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from copy import copy
from dataclasses import dataclass, replace
from math import asin, cos, radians, sin, sqrt

from map_maker.history.domain import chance
from map_maker.history.domain.ids import Cell, Identity, generated
from map_maker.history.domain.names import (
    NAMES_STAGE,
    PLACEHOLDER,
    NameRow,
    SoundSet,
    check_patterns,
)
from map_maker.history.domain.record import EntityKind, Fact, FactOp, Predicate
from map_maker.history.domain.selectors import Point

STAGE = NAMES_STAGE
STEM = chance.salt("history.names")  # the stem and ending of a name, per identity and attempt

DISTINCT_KM = 1500.0  # two things of one kind and people share no name within this distance
MAX_ATTEMPTS = 64  # draws of a name before a sound set counts as too small
MIN_LETTERS = 3  # a shorter stem gains a syllable
MAX_LETTERS = 9  # a longer stem is drawn again
_DRAWS_PER_ATTEMPT = 1 << 10

_VOWELS = frozenset("aeiouyáéíóúäëïöüâêîôû")
_TRIPLE = re.compile(r"(.)\1\1+", re.IGNORECASE)


class _Draws:
    """Uniform numbers for one name: the year slot of a draw carries the attempt and the
    draw's place in the name, since a name has no year."""

    def __init__(self, identity: Identity, attempt: int, seed: int) -> None:
        self._identity = identity
        self._base = attempt * _DRAWS_PER_ATTEMPT
        self._seed = seed
        self._count = 0

    def __call__(self) -> float:
        if self._count == _DRAWS_PER_ATTEMPT:
            raise RuntimeError(f"A name of {self._identity} needed more than "
                               f"{_DRAWS_PER_ATTEMPT} draws.")
        value = chance.uniform(self._identity, self._base + self._count, STEM, self._seed)
        self._count += 1
        return value

    def pick(self, items: Sequence[str]) -> str:
        return items[int(self() * len(items))]


def _stem(sounds: SoundSet, draw: _Draws, tail: str) -> str:
    """A stem of the set's length, a syllable shorter before a suffix (``tail``, what the
    ending puts right after the stem); a stem longer than ``MAX_LETTERS`` is drawn again,
    a few times at most."""
    least, most = sounds.length
    count = least + int(draw() * (most - least + 1))
    count = max(1, count - 1) if tail[:1].isalpha() else count
    stem = ""
    for _ in range(8):
        syllables = _syllables(sounds, draw, count)
        if tail[:1].isalpha() and tail[0].lower() not in _VOWELS and len(syllables[-1][2]) > 1:
            single = tuple(coda for coda in sounds.codas if len(coda) == 1)
            syllables[-1][2] = draw.pick(single) if single else ""  # no three consonants
        stem = "".join("".join(syllable) for syllable in syllables)
        if len(stem) <= MAX_LETTERS:
            break
    return stem


def _syllables(sounds: SoundSet, draw: _Draws, count: int) -> list[list[str]]:
    """Onset, vowel and coda of each syllable."""
    syllables: list[list[str]] = []
    while len(syllables) < count or sum(len("".join(s)) for s in syllables) < MIN_LETTERS:
        shape = draw.pick(sounds.patterns)
        onset = draw.pick(sounds.onsets) if "O" in shape else ""
        vowel = draw.pick(sounds.vowels)
        coda = draw.pick(sounds.codas) if "C" in shape else ""
        if syllables:
            before = syllables[-1]
            if not onset and not before[2]:
                onset = draw.pick(sounds.onsets)  # no two vowels across syllables
            if onset and len(before[2]) + len(onset) > 2:
                before[2] = ""  # no three consonants between vowels
        syllables.append([onset, vowel, coda])
    return syllables


def _join(ending: str, stem: str) -> str:
    """The ending with the stem in its place: a vowel the stem ends in gives way to a
    suffix's first vowel, and no letter stands three times in a row."""
    head, tail = ending.split(PLACEHOLDER)
    if tail[:1].lower() in _VOWELS and stem[-1:].lower() in _VOWELS:
        trimmed = stem.rstrip("".join(_VOWELS))
        stem = trimmed if len(trimmed) >= 2 else stem[:-1]
    word = stem[:1].upper() + stem[1:]
    return _TRIPLE.sub(lambda match: match.group(0)[:2], head + word + tail)


def generate(identity: Identity, sounds: SoundSet, kind: str, seed: int, attempt: int = 0) -> str:
    """The name of ``identity`` in ``sounds`` with an ending of ``kind`` (an entity's kind
    or a sub-kind), drawn by hash under the names stage seed; another ``attempt`` draws
    another name."""
    if attempt < 0:
        raise ValueError(f"An attempt must not be negative, not {attempt}.")
    draw = _Draws(identity, attempt, seed)
    ending = draw.pick(sounds.endings_of(kind))
    return _join(ending, _stem(sounds, draw, ending.split(PLACEHOLDER)[1]))


@dataclass(frozen=True)
class Named:
    """What the formula needs of a thing: the people that named it, the year it began,
    where (None: never told from others by distance), the key of its endings (None: its
    kind) and, for a person, the family whose name follows its given name."""

    id: Identity
    people: Identity
    year: int
    where: Point | None = None
    endings: str | None = None
    family: Identity | None = None

    def __post_init__(self) -> None:
        if self.people.kind != EntityKind.PEOPLE:
            raise ValueError(f"{self.people} must be of kind 'people'.")
        if self.family is not None and (self.id.kind != EntityKind.PERSON
                                        or self.family.kind != EntityKind.FAMILY):
            raise ValueError(f"Only a person has a family, and a family is of kind 'family': "
                             f"{self.id}, {self.family}.")


def _rows_by_identity(rows: Iterable[NameRow]) -> dict[Identity, tuple[NameRow, ...]]:
    grouped: dict[Identity, list[NameRow]] = {}
    for row in rows:
        grouped.setdefault(row.id, []).append(row)
    return {identity: tuple(group) for identity, group in grouped.items()}


def _latest(rows: Sequence[NameRow], by: Identity | None, year: int) -> NameRow | None:
    """The row by ``by`` that holds in ``year``; of several, the one begun last, then the
    one listed last."""
    held = [(row.start, n, row) for n, row in enumerate(rows)
            if row.by == by and row.holds_in(year)]
    if not held:
        return None
    return max(held, key=lambda item: (item[0] is not None, item[0] or 0, item[1]))[2]


class Names:
    """Names of a world's things, looked up by identity for a reader's people and a year.

    ``sounds`` gives each people's sound set, ``named`` what the formula needs of each
    thing, ``overrides`` the owner's name rows and ``history`` the names given inside
    history. ``seed`` is the names stage seed and ``radius_km`` the planet's radius.
    """

    def __init__(self, sounds: Mapping[Identity, SoundSet], named: Iterable[Named], seed: int,
                 radius_km: float, *, overrides: Sequence[NameRow] = (),
                 history: Sequence[NameRow] = (), distinct_km: float = DISTINCT_KM) -> None:
        if not radius_km > 0 or not distinct_km >= 0:
            raise ValueError("A planet's radius must be positive and a distance not negative.")
        check_patterns((*overrides, *history))
        self._sounds = dict(sounds)
        self._named: dict[Identity, Named] = {}
        for entry in named:
            if entry.id in self._named:
                raise ValueError(f"{entry.id} is named twice.")
            if entry.people not in self._sounds:
                raise ValueError(f"{entry.people} has no sound set.")
            self._named[entry.id] = entry
        self._overrides = _rows_by_identity(overrides)
        self._history = _rows_by_identity(history)
        self._seed = seed
        self._angle = distinct_km / radius_km
        self._formula: dict[Identity, str] = {}

    def lookup(self, identity: Identity, reader: Identity | None, year: int) -> str:
        """The name of ``identity`` that ``reader``'s people uses in ``year`` (None: the
        game master, who reads the name of the people that named it)."""
        return self._name(identity, reader, year, ())

    def with_history(self, history: Sequence[NameRow]) -> Names:
        """These names with other ones given inside history, as those of another day."""
        check_patterns((*(row for rows in self._overrides.values() for row in rows), *history))
        names = copy(self)
        names._history = _rows_by_identity(history)
        return names

    def bare(self) -> Iterator[tuple[Identity, str]]:
        """Every thing the formula names, with the name it gives."""
        for identity in self._named:
            yield identity, self._formula_name(identity, None, 0, (identity,))

    @property
    def rows_of(self) -> frozenset[Identity]:
        """The things that have a name of the owner's or one given inside history."""
        return frozenset((*self._overrides, *self._history))

    def renamed(self, identity: Identity) -> tuple[int, ...]:
        """The years from which a name given inside history holds, the earliest first."""
        return tuple(sorted({row.start for row in self._history.get(identity, ())
                             if row.start is not None}))

    def people_of(self, identity: Identity) -> Identity | None:
        """The people that named a thing (None: a thing the formula does not know)."""
        entry = self._named.get(identity)
        return None if entry is None else entry.people

    def _name(self, identity: Identity, reader: Identity | None, year: int,
              path: tuple[Identity, ...]) -> str:
        if identity in path:
            raise ValueError("Names refer to each other in a circle: "
                             + " -> ".join(map(str, (*path, identity))) + ".")
        row = self._row(identity, reader, year)
        if row is None:
            return self._formula_name(identity, reader, year, (*path, identity))
        return row.pattern.fill(lambda other: self._name(other, reader, year, (*path, identity)))

    def _row(self, identity: Identity, reader: Identity | None, year: int) -> NameRow | None:
        overrides = self._overrides.get(identity, ())
        history = self._history.get(identity, ())
        if reader is not None and (row := _latest(overrides, reader, year)) is not None:
            return row
        if (row := _latest(overrides, None, year)) is not None:
            return row
        speaker = reader if reader is not None and _latest(history, reader, year) else None
        if speaker is None and identity in self._named:
            speaker = self._named[identity].people
        if speaker is not None and (row := (_latest(overrides, speaker, year)
                                            or _latest(history, speaker, year))) is not None:
            return row
        return _latest(history, None, year)

    def _formula_name(self, identity: Identity, reader: Identity | None, year: int,
                      path: tuple[Identity, ...]) -> str:
        entry = self._named.get(identity)
        if entry is None:
            raise LookupError(f"{identity} has no name row and no people that named it.")
        if identity not in self._formula:
            self._name_group(identity.kind, entry.people)
        given = self._formula[identity]
        if entry.family is None:
            return given
        return f"{given} {self._name(entry.family, reader, year, path)}"

    def _name_group(self, kind: str, people: Identity) -> None:
        """Formula names of every thing of ``kind`` named by ``people``, the older first, so
        none shares a name with an older one within the distance."""
        sounds = self._sounds[people]
        group = sorted((e for e in self._named.values()
                        if e.id.kind == kind and e.people == people),
                       key=lambda e: (e.year, str(e.id)))
        taken: dict[str, list[Point]] = {}
        for entry in group:
            def near(name: str, where: Point | None = entry.where) -> bool:
                return where is not None and any(_angle(where, other) < self._angle
                                                 for other in taken.get(name, ()))

            name = _first_free(entry.id, sounds, entry.endings or kind, self._seed, near)
            self._formula[entry.id] = name
            if entry.where is not None:
                taken.setdefault(name, []).append(entry.where)


def renamings(facts: Iterable[Fact]) -> tuple[NameRow, ...]:
    """The names given inside history: a ``named`` fact gives its subject the name of its
    value for every people from the fact's year on, until the fact is ended (who gave the
    name the record does not hold). Facts of one date keep the record's order."""
    rows: list[NameRow | None] = []
    held: dict[tuple[Identity, str], int] = {}
    named = sorted((f for f in facts if f.p is Predicate.NAMED), key=lambda f: f.at.sort_key())
    for fact in named:
        if not isinstance(fact.v, str):
            raise ValueError(f"A renaming of {fact.s} at {fact.at.year} gives no name.")
        key = (fact.s, fact.v)
        if fact.op is FactOp.SET:
            held[key] = len(rows)
            rows.append(NameRow(fact.s, fact.v, None, fact.at.year, None, fact.origin))
        elif key in held:
            n = held.pop(key)
            row = rows[n]
            assert row is not None and row.start is not None
            rows[n] = replace(row, until=fact.at.year) if fact.at.year > row.start else None
    return tuple(row for row in rows if row is not None)


def _first_free(identity: Identity, sounds: SoundSet, endings: str, seed: int,
                taken: Callable[[str], bool]) -> str:
    """The first name of ``identity`` by attempt that is not ``taken``."""
    for attempt in range(MAX_ATTEMPTS):
        name = generate(identity, sounds, endings, seed, attempt)
        if not taken(name):
            return name
    raise ValueError(f"{sounds.id} gave {identity} no name of its own within {MAX_ATTEMPTS} "
                     "draws; it needs more sounds.")


def sample(sounds: SoundSet, kind: str, count: int, seed: int) -> tuple[str, ...]:
    """Names of ``count`` things of ``kind`` begun in one place in one year, so no two
    alike; a person's given name is followed by a family name."""
    def names(of: str) -> list[str]:
        found: list[str] = []
        for n in range(count):
            identity = generated(of, 0, Cell(0, 0, 0, 0), n)
            found.append(_first_free(identity, sounds, of, seed, found.__contains__))
        return found

    if kind != EntityKind.PERSON:
        return tuple(names(kind))
    return tuple(f"{given} {family}"
                 for given, family in zip(names(kind), names(EntityKind.FAMILY), strict=True))


def _angle(a: Point, b: Point) -> float:
    """The angle between two points on a sphere (radians)."""
    dlat, dlon = radians(b.lat - a.lat), radians(b.lon - a.lon)
    h = sin(dlat / 2) ** 2 + cos(radians(a.lat)) * cos(radians(b.lat)) * sin(dlon / 2) ** 2
    return 2 * asin(min(1.0, sqrt(h)))
