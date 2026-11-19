"""Persons worked out from their town, year of birth and rank (ADR-0164, LW-D2).

A person is a function of its town, its year of birth and its rank among the births of
that year. Its 64-bit number chains the SplitMix64 finaliser of ``chance.py`` over the
town's key number, the year and the rank; every draw of the person takes the number as
key and year 0, so a person is the same whenever it is worked out. A family's number
chains the town, its people, its line and its number within them. Identities of
persons and families are the top 60 bits of their numbers in base32. Every draw of
persons uses the stage seed of ``STAGE``. Nothing here is stored until it is shown.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from hashlib import sha256
from types import MappingProxyType

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.chance import mix, mix_many
from map_maker.history.domain.ids import BASE32, KEY_LENGTH, Identity
from map_maker.history.domain.record import EntityKind

STAGE = "history.persons"
"""The stage identifier of every draw of persons."""

TRAITS = ("aggression", "loyalty", "unity", "zeal")
"""The traits a person and a ruling house draw about their people's (LW-D1)."""

_MASK = 2**64 - 1
type U64 = NDArray[np.uint64]
type I64 = NDArray[np.int64]


def name_number(name: str) -> int:
    """D(name): the first eight bytes of SHA-256 of a name, as a number."""
    return int.from_bytes(sha256(name.encode("utf-8")).digest()[:8], "big")


PERSON = name_number("person")
FAMILY = name_number("family")


def year_number(town: int, year: int) -> int:
    """``mix(mix(K) ⊕ y)``: a town's number for one year of births."""
    return mix(mix(town) ^ (year & _MASK))


def person_number(town: int, year: int, rank: int) -> int:
    """The number of the person of rank ``rank`` born in ``year`` in the town whose key
    number is ``town``."""
    return mix(year_number(town, year) ^ rank ^ PERSON)


def year_numbers(town: int, years: I64) -> U64:
    """``year_number`` of every year of an array."""
    base = np.full(len(years), mix(town), dtype=np.uint64)
    return mix_many(base ^ np.asarray(years, dtype=np.int64).astype(np.uint64))


def person_numbers(town: int, years: I64, ranks: I64) -> U64:
    """``person_number`` of every year (rows) and rank (columns)."""
    rows = year_numbers(town, years)[:, None]
    return mix_many(rows ^ np.asarray(ranks, dtype=np.uint64)[None, :] ^ np.uint64(PERSON))


def family_number(town: int, people: int, line: str, number: int) -> int:
    """The number of family ``number`` of a line and a people in a town, by the key
    numbers of the town and of the people."""
    return mix(mix(mix(mix(town) ^ people) ^ name_number(line)) ^ number ^ FAMILY)


def family_numbers(town: int, people: U64, lines: U64, numbers: I64) -> U64:
    """``family_number`` for arrays of people key numbers, line numbers D(line) and
    family numbers."""
    first = mix_many(np.full(len(people), mix(town), dtype=np.uint64) ^ people)
    return mix_many(mix_many(first ^ lines) ^ numbers.astype(np.uint64) ^ np.uint64(FAMILY))


def key_of(number: int) -> str:
    """The twelve base32 characters of a number's top 60 bits."""
    top = number >> (64 - 5 * KEY_LENGTH)
    return "".join(BASE32[(top >> (5 * k)) & 31] for k in reversed(range(KEY_LENGTH)))


def person_identity(number: int) -> Identity:
    return Identity(EntityKind.PERSON, key_of(number))


def family_identity(number: int) -> Identity:
    return Identity(EntityKind.FAMILY, key_of(number))


class Sex(StrEnum):
    WOMAN = "woman"
    MAN = "man"


class Leaving(StrEnum):
    """How a person left a town's list."""

    LEFT = "left"  # the town shrank
    DIED = "died"  # an event killed it
    FLED = "fled"  # an event drove it out
    OLD_AGE = "old_age"  # died at its own age


NOBLE = "noble"
"""The line, and the trade, of the nobility."""
COMMON = "common"
"""The line of those born into no trade and no noble household."""
CHILD = "child"
"""The trade of a person too young for one."""


@dataclass(frozen=True)
class Person:
    """A resident of a town at a date: the trade is the one it practises then."""

    id: Identity
    town: Identity
    born: int
    rank: int
    people: Identity
    sex: Sex
    family: Identity
    line: str
    trade: str
    age_at_death: float
    traits: Mapping[str, float] = field(default_factory=lambda: MappingProxyType({}))

    def __post_init__(self) -> None:
        if self.id.kind != EntityKind.PERSON or self.family.kind != EntityKind.FAMILY:
            raise ValueError(f"{self.id} needs a person's identity and a family's.")
        if self.rank < 0 or self.age_at_death < 0:
            raise ValueError(f"{self.id} needs a rank and an age at death of 0 or more.")
        object.__setattr__(self, "traits", MappingProxyType(dict(self.traits)))


@dataclass(frozen=True)
class Fate:
    """When a person came to its town's list and when and how it left it: ``came`` is
    its year of birth when it was born in the town, None when it never came alive;
    ``left`` is None while it is still listed in the build's last year."""

    came: int | None
    left: int | None
    how: Leaving | None
    event: Identity | None = None

    def __post_init__(self) -> None:
        if (self.left is None) != (self.how is None):
            raise ValueError("A fate has a year it left exactly when it says how.")
        if self.came is None and self.left is not None:
            raise ValueError("A person that never came cannot leave.")
        if (self.event is not None) != (self.how in (Leaving.DIED, Leaving.FLED)):
            raise ValueError("A person who died or fled in an event, and only one, names it.")
