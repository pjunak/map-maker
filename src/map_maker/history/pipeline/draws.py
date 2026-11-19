"""Draws of chance for the rules of history, by place, year and a rule's salt (ADR-0161).

A rule draws through a ``Draws``: a uniform, normal or Gumbel number for each key (a
place, usually a mesh node) in a year under the rule's own salt. ``HashDraws`` draws
with ``domain/chance.py`` and the stage seed, so the order of a run never matters. The
reference harness gives a ``Draws`` that repeats the research prototype's numbers, so a
ported rule can be held against the prototype draw for draw.
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain import chance

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type Draw = Callable[[int, int, chance.Salt, int], float]


class Draws(Protocol):
    """Numbers fixed by a key, a year and a rule's salt."""

    def uniform(self, keys: I64, year: int, salt: chance.Salt) -> F64:
        """A uniform number in [0, 1) per key."""
        ...

    def normal(self, keys: I64, year: int, salt: chance.Salt) -> F64:
        """A standard normal number per key."""
        ...

    def gumbel(self, keys: I64, year: int, salt: chance.Salt) -> F64:
        """A standard Gumbel number per key, for a choice by weight."""
        ...


@dataclass(frozen=True)
class HashDraws:
    """Draws by ``domain.chance`` with one stage seed."""

    seed: int

    def _each(self, keys: I64, year: int, salt: chance.Salt, draw: Draw) -> F64:
        return np.fromiter(
            (draw(int(key), year, salt, self.seed) for key in keys.tolist()),
            dtype=np.float64, count=len(keys),
        )

    def uniform(self, keys: I64, year: int, salt: chance.Salt) -> F64:
        return self._each(keys, year, salt, chance.uniform)

    def normal(self, keys: I64, year: int, salt: chance.Salt) -> F64:
        return self._each(keys, year, salt, chance.normal)

    def gumbel(self, keys: I64, year: int, salt: chance.Salt) -> F64:
        return self._each(keys, year, salt, chance.gumbel)
