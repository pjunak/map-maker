"""Standard dates and durations (ADR-0160).

Every file and tool uses the one standard calendar: years counted from the start of
the history and days from 1 to ``days_per_year``. A local calendar only shows a date
(``calendars.py``); converting to it and back never changes the standard date.

A day number counts days from day 1 of the year 0 (number 0), so a span of days is two
whole numbers: its first day and the first day after it.
"""

from dataclasses import dataclass
from enum import StrEnum
from functools import total_ordering


class Precision(StrEnum):
    """How well a date is known, coarsest first."""

    CENTURY = "century"
    DECADE = "decade"
    YEAR = "year"
    DAY = "day"


_RANK = {precision: rank for rank, precision in enumerate(Precision)}


@total_ordering
@dataclass(frozen=True)
class StandardDate:
    """A year and, at day precision, the day of that year (1 to ``days_per_year``).

    Dates order by year, then day (a date without a day first), then precision,
    coarsest first.
    """

    year: int
    day: int | None
    precision: Precision

    def __post_init__(self) -> None:
        if (self.day is None) != (self.precision is not Precision.DAY):
            raise ValueError("A standard date has a day exactly when its precision is 'day'.")
        if self.day is not None and self.day < 1:
            raise ValueError(f"Day of the year must be at least 1, not {self.day}.")

    def sort_key(self) -> tuple[int, int, int]:
        return self.year, self.day or 0, _RANK[self.precision]

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, StandardDate):
            return NotImplemented
        return self.sort_key() < other.sort_key()


def first_day(date: StandardDate, days_per_year: int) -> int:
    """The day number a date begins on: day 1 of its year where no day is known."""
    return date.year * days_per_year + (0 if date.day is None else date.day - 1)


def date_of(day: int, days_per_year: int) -> StandardDate:
    """The date of a day number, at precision ``day``."""
    year, within = divmod(day, days_per_year)
    return StandardDate(year, within + 1, Precision.DAY)


class DurationUnit(StrEnum):
    YEARS = "years"
    DAYS = "days"


@dataclass(frozen=True)
class Duration:
    """How long an event lasts: a whole number of years or of days. An instant has none."""

    amount: int
    unit: DurationUnit

    def __post_init__(self) -> None:
        if self.amount < 1:
            raise ValueError(f"A duration must be at least 1 {self.unit}, not {self.amount}.")
