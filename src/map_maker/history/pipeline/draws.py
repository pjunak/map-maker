"""Draws of chance for the rules of history, by place, year and a rule's salt (ADR-0161).

A rule draws through a ``Draws``: a uniform, normal or Gumbel number for each key (a
place, usually a mesh node) in a year under the rule's own salt. ``HashDraws`` draws
whole arrays with ``domain/chance.py`` and the stage seed, so the order of a run never
matters. The reference harness gives a ``Draws`` that repeats the research prototype's
numbers, so a ported rule can be held against the prototype draw for draw.
"""

from dataclasses import dataclass
from typing import Protocol

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain import chance

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]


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
    """Draws by ``domain.chance`` with one stage seed, a whole array of keys at once."""

    seed: int

    @staticmethod
    def _keys(keys: I64) -> NDArray[np.uint64]:
        array = np.asarray(keys)
        if array.dtype.kind not in "iu":
            raise TypeError(f"Keys of a draw must be integers, not {array.dtype}.")
        if array.dtype.kind == "i" and array.size and int(array.min()) < 0:
            raise ValueError("Keys of a draw must not be negative.")
        return array.astype(np.uint64)

    def uniform(self, keys: I64, year: int, salt: chance.Salt) -> F64:
        return chance.uniform_many(self._keys(keys), year, salt, self.seed)

    def normal(self, keys: I64, year: int, salt: chance.Salt) -> F64:
        return chance.normal_many(self._keys(keys), year, salt, self.seed)

    def gumbel(self, keys: I64, year: int, salt: chance.Salt) -> F64:
        return chance.gumbel_many(self._keys(keys), year, salt, self.seed)
