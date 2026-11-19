"""The life table of persons (LW-D2).

The chance of dying at age x is Siler's ``a1·e^(-b1·x) + a2 + a3·e^(b3·x)``, in years of
a lifespan of 1: a person of a people with lifespan L dies at L times the age drawn. The
defaults give a life expectancy at birth of about 30 (the level-5 West table of Coale
and Demeny). ``E`` is the number alive per yearly birth: a person born in year y is
alive in year y + a when its age at death exceeds a.
"""

from dataclasses import dataclass, field

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.settings import Persons

type F64 = NDArray[np.float64]

STEP = 0.01  # years of the grid the survival curve is inverted on
OLDEST = 100  # the most years of a lifespan of 1 anyone lives


def survival(x: F64, a1: float, b1: float, a2: float, a3: float, b3: float) -> F64:
    """The share of births alive at age ``x``."""
    x = np.asarray(x, dtype=np.float64)
    infancy = a1 / b1 * -np.expm1(-b1 * x) if b1 > 0 else a1 * x
    old_age = a3 / b3 * np.expm1(b3 * x) if b3 > 0 else a3 * x
    return np.exp(-(infancy + a2 * x + old_age))


@dataclass(frozen=True, eq=False)
class LifeTable:
    a1: float
    b1: float
    a2: float
    a3: float
    b3: float
    ages: F64 = field(init=False, repr=False)  # the grid
    alive: F64 = field(init=False, repr=False)  # survival on the grid, 0 at OLDEST
    whole: F64 = field(init=False, repr=False)  # survival at whole ages 0 to OLDEST

    def __post_init__(self) -> None:
        ages = np.linspace(0.0, OLDEST, round(OLDEST / STEP) + 1)
        alive = survival(ages, self.a1, self.b1, self.a2, self.a3, self.b3)
        whole = survival(np.arange(OLDEST + 1.0), self.a1, self.b1, self.a2, self.a3, self.b3)
        alive[-1] = 0.0
        object.__setattr__(self, "ages", ages)
        object.__setattr__(self, "alive", alive)
        object.__setattr__(self, "whole", whole)

    @classmethod
    def of(cls, persons: Persons) -> LifeTable:
        return cls(persons.life_a1, persons.life_b1, persons.life_a2, persons.life_a3,
                   persons.life_b3)

    @property
    def e(self) -> float:
        """E: the number alive per yearly birth, Σ S(a) over whole ages 0 to 100."""
        return float(self.whole.sum())

    def adult_share(self, adult_age: float) -> float:
        """A: the share of the living who are ``adult_age`` or older (the same at every
        lifespan)."""
        return float(self.whole[np.arange(OLDEST + 1) >= adult_age].sum() / self.whole.sum())

    def age_at_death(self, u: F64) -> F64:
        """The age at which S equals ``u`` (0 to 1), on the grid; at most 100."""
        return np.interp(u, self.alive[::-1], self.ages[::-1])

    def age_at_death_after(self, u: F64, age: F64) -> F64:
        """The age at death of someone alive at ``age``."""
        return self.age_at_death(np.asarray(u) * np.interp(age, self.ages, self.alive))
