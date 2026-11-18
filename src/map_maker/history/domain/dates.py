"""Standard dates, durations and local calendars given as data (ADR-0160).

Every file and tool uses the one standard calendar: years counted from the start of
the history and days from 1 to ``days_per_year``. A local calendar is only a way of
showing a date; converting to it and back never changes the standard date.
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


@dataclass(frozen=True)
class Month:
    name: str
    days: int

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("A month needs a name.")
        if self.days < 1:
            raise ValueError(f"Month {self.name!r} must have at least one day.")


@dataclass(frozen=True)
class LocalCalendar:
    """A local calendar as data: its year 1 begins on day ``new_year_day`` of the
    standard year ``epoch_year``, and its months fill one standard year."""

    epoch_year: int
    new_year_day: int
    months: tuple[Month, ...]

    def __post_init__(self) -> None:
        if not self.months:
            raise ValueError("A local calendar needs at least one month.")
        if not 1 <= self.new_year_day <= self.days_per_year:
            raise ValueError(
                f"New year's day must be 1 to {self.days_per_year}, not {self.new_year_day}."
            )

    @property
    def days_per_year(self) -> int:
        return sum(month.days for month in self.months)


@dataclass(frozen=True)
class LocalDate:
    """A date in a local calendar: its year (1 is the epoch's, 0 and less before
    it), its month and the day of that month, both from 1."""

    year: int
    month: int
    day: int


def to_local(date: StandardDate, calendar: LocalCalendar) -> LocalDate:
    """The local date of a standard date known to the day."""
    if date.day is None:
        raise ValueError("Only a date known to the day has a local date.")
    length = calendar.days_per_year
    if date.day > length:
        raise ValueError(f"Day {date.day} lies outside a year of {length} days.")
    offset = (date.year - calendar.epoch_year) * length + date.day - calendar.new_year_day
    years, day = divmod(offset, length)
    for number, month in enumerate(calendar.months, start=1):
        if day < month.days:
            return LocalDate(years + 1, number, day + 1)
        day -= month.days
    raise AssertionError("months fill the year")


def from_local(date: LocalDate, calendar: LocalCalendar) -> StandardDate:
    """The standard date, at day precision, of a local date."""
    if not 1 <= date.month <= len(calendar.months):
        raise ValueError(f"Month {date.month} is not one of {len(calendar.months)}.")
    month = calendar.months[date.month - 1]
    if not 1 <= date.day <= month.days:
        raise ValueError(f"{month.name} has {month.days} days, not day {date.day}.")
    length = calendar.days_per_year
    within = sum(m.days for m in calendar.months[: date.month - 1]) + date.day - 1
    absolute = calendar.epoch_year * length + calendar.new_year_day - 1
    absolute += (date.year - 1) * length + within
    year, day = divmod(absolute, length)
    return StandardDate(year, day + 1, Precision.DAY)
