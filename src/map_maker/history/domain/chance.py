"""Chance drawn by hash (ADR-0161).

Every draw is a hash of a key (an identity, or an integer such as a place's number),
the year, a salt that names the rule and the stage seed. There is no running random
generator, so the order of a run never matters and a run can continue from any
century. Each rule registers its own salt; no two rules share one.

The hash chains the SplitMix64 finaliser of ``pipeline/planet_grid.py`` over the key,
the year, the salt and the seed, so a later array version over integer keys can draw
the same numbers.
"""

import re
from dataclasses import dataclass
from hashlib import sha256
from math import cos, log, pi, sqrt

from map_maker.history.domain.ids import Identity
from map_maker.terrain.domain.seeds import MAX_MASTER_SEED

_MASK = 2**64 - 1
_UNIT = 2.0**-53
_SALT_DOMAIN = b"map-maker.history-salt@1\x00"
_KEY_DOMAIN = b"map-maker.history-chance-key@1\x00"
_SALT_NAME = re.compile(r"[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*", re.ASCII)

# Separate streams under one salt, so a rule's uniform, normal and Gumbel draws of one
# key and year are independent of each other.
_UNIFORM, _NORMAL_RADIUS, _NORMAL_ANGLE, _GUMBEL = range(4)


@dataclass(frozen=True)
class Salt:
    """A rule's name for its draws, and the 64-bit number hashed from it."""

    name: str
    number: int


_salts: dict[str, Salt] = {}
_numbers: dict[int, str] = {}


def salt(name: str) -> Salt:
    """Register the salt of one rule; a name already registered is refused."""
    if not 1 <= len(name) <= 128 or _SALT_NAME.fullmatch(name) is None:
        raise ValueError(
            f"Salt {name!r} must be 1-128 lower-case ASCII letters and digits, "
            "joined by '.', '-' or '_'."
        )
    if name in _salts:
        raise ValueError(f"Salt {name!r} is already registered; every rule needs its own.")
    number = int.from_bytes(sha256(_SALT_DOMAIN + name.encode("ascii")).digest()[:8], "big")
    if number in _numbers:
        raise ValueError(f"Salt {name!r} hashes like {_numbers[number]!r}; choose another name.")
    registered = Salt(name, number)
    _salts[name] = registered
    _numbers[number] = name
    return registered


def registered_salts() -> tuple[str, ...]:
    """The names of every salt registered so far, sorted."""
    return tuple(sorted(_salts))


def _mix(z: int) -> int:
    """SplitMix64 finaliser on a 64-bit integer."""
    z = (z + 0x9E3779B97F4A7C15) & _MASK
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK
    return z ^ (z >> 31)


def _key_number(key: Identity | int) -> int:
    if isinstance(key, Identity):
        return int.from_bytes(sha256(_KEY_DOMAIN + str(key).encode("ascii")).digest()[:8], "big")
    if isinstance(key, bool) or not 0 <= key <= _MASK:
        raise ValueError(f"An integer key must be 0 to 2**64 - 1, not {key!r}.")
    return key


def _bits(key: Identity | int, year: int, salt: Salt, seed: int, stream: int) -> int:
    """53 well-mixed bits fixed to the key, year, salt, seed and stream."""
    if _salts.get(salt.name) != salt:
        raise ValueError(f"Salt {salt.name!r} is not registered.")
    if isinstance(seed, bool) or not 0 <= seed <= MAX_MASTER_SEED:
        raise ValueError(f"A stage seed must be 0 to {MAX_MASTER_SEED:,}, not {seed!r}.")
    z = _mix(_key_number(key))
    z = _mix(z ^ (year & _MASK))
    z = _mix(z ^ salt.number ^ stream)
    return _mix(z ^ seed) >> 11


def uniform(key: Identity | int, year: int, salt: Salt, seed: int) -> float:
    """A uniform number in [0, 1)."""
    return _bits(key, year, salt, seed, _UNIFORM) * _UNIT


def normal(key: Identity | int, year: int, salt: Salt, seed: int) -> float:
    """A standard normal number (Box-Muller)."""
    radius = (_bits(key, year, salt, seed, _NORMAL_RADIUS) + 1) * _UNIT  # in (0, 1]
    angle = _bits(key, year, salt, seed, _NORMAL_ANGLE) * _UNIT
    return sqrt(-2 * log(radius)) * cos(2 * pi * angle)


def gumbel(key: Identity | int, year: int, salt: Salt, seed: int) -> float:
    """A standard Gumbel number, for choosing by weight with the Gumbel-max trick."""
    u = (_bits(key, year, salt, seed, _GUMBEL) + 0.5) * _UNIT  # in (0, 1)
    return -log(-log(u))
