"""Local calendars: how a standard date is shown to a people or a kingdom (ADR-0160).

The record, the scenario and every tool use the standard date. A local calendar only
shows it: an era (the standard year and day its year 1 begins on, and a name shown
after the year), months that fill one standard year, a week that runs on across years
and festivals on fixed days. Every day of a standard year is exactly one local date and
back. Nothing here is stored.

A date known to the day is shown with its week day, day, month, year and festivals. A
date placed only in a year, decade or century is shown by its local year and never by a
day made up for it: a standard year that does not begin on the local new year lies in
two local years, and both are shown.
"""

from dataclasses import dataclass

from map_maker.history.domain.dates import Precision, StandardDate


@dataclass(frozen=True)
class Month:
    """A month of a local calendar. A month of one day is a day of its own between
    months (a feast outside the count of months) and is shown by its name alone."""

    name: str
    days: int

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("A month needs a name.")
        if self.days < 1:
            raise ValueError(f"Month {self.name!r} must have at least one day.")


@dataclass(frozen=True)
class Festival:
    """A festival on a fixed day of a month, both counted from 1."""

    name: str
    month: int
    day: int

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("A festival needs a name.")


@dataclass(frozen=True)
class LocalCalendar:
    """A local calendar: its year 1 begins on day ``new_year_day`` of the standard year
    ``epoch_year`` (the era), years before it are 0 and less, and its months fill one
    standard year. ``era`` is shown after the year (None: the number alone). The week's
    first day is the era's first day; the week runs on across years."""

    epoch_year: int
    new_year_day: int
    months: tuple[Month, ...]
    week: tuple[str, ...] = ()
    festivals: tuple[Festival, ...] = ()
    era: str | None = None

    def __post_init__(self) -> None:
        if not self.months:
            raise ValueError("A local calendar needs at least one month.")
        if not 1 <= self.new_year_day <= self.days_per_year:
            raise ValueError(
                f"New year's day must be 1 to {self.days_per_year}, not {self.new_year_day}."
            )
        if any(not day.strip() for day in self.week):
            raise ValueError("Every day of the week needs a name.")
        if self.era is not None and not self.era.strip():
            raise ValueError("An era needs a name; leave it out to show the year alone.")
        for festival in self.festivals:
            if not 1 <= festival.month <= len(self.months):
                raise ValueError(f"Festival {festival.name!r} falls in month {festival.month} "
                                 f"of {len(self.months)}.")
            days = self.months[festival.month - 1].days
            if not 1 <= festival.day <= days:
                raise ValueError(f"Festival {festival.name!r} falls on day {festival.day} of a "
                                 f"month of {days}.")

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


def _since_era(year: int, day: int, calendar: LocalCalendar) -> int:
    """Days from the era's first day to a standard day; negative before it."""
    length = calendar.days_per_year
    return (year - calendar.epoch_year) * length + day - calendar.new_year_day


def _day_of(date: StandardDate, calendar: LocalCalendar) -> int:
    if date.day is None:
        raise ValueError("Only a date known to the day has a local date.")
    if date.day > calendar.days_per_year:
        raise ValueError(f"Day {date.day} lies outside a year of {calendar.days_per_year} "
                         "days.")
    return date.day


def to_local(date: StandardDate, calendar: LocalCalendar) -> LocalDate:
    """The local date of a standard date known to the day."""
    years, day = divmod(_since_era(date.year, _day_of(date, calendar), calendar),
                        calendar.days_per_year)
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


def week_day(date: StandardDate, calendar: LocalCalendar) -> str | None:
    """The name of the week day of a standard date known to the day (None: the calendar
    has no week)."""
    if not calendar.week:
        return None
    since = _since_era(date.year, _day_of(date, calendar), calendar)
    return calendar.week[since % len(calendar.week)]


def festivals_on(date: LocalDate, calendar: LocalCalendar) -> tuple[str, ...]:
    """The festivals of a local date, in the calendar's order."""
    return tuple(festival.name for festival in calendar.festivals
                 if (festival.month, festival.day) == (date.month, date.day))


def local_years(year: int, calendar: LocalCalendar) -> tuple[int, int]:
    """The first and the last local year that days of a standard year fall in: the same
    year when the local year begins on the standard year's first day."""
    length = calendar.days_per_year
    return (_since_era(year, 1, calendar) // length + 1,
            _since_era(year, length, calendar) // length + 1)


def _year(year: int, calendar: LocalCalendar) -> str:
    return str(year) if calendar.era is None else f"{year} {calendar.era}"


def local_text(date: StandardDate, calendar: LocalCalendar, *, with_week_day: bool = True
               ) -> str:
    """A standard date in a local calendar, only as precisely as the date is known:
    ``Second, 3 Thaw 929 AR, Lantern Night`` for a day (the week day only when asked
    for), ``928/929 AR`` for a year, ``about 928/929 AR`` for a decade or a century."""
    if date.precision is not Precision.DAY:
        first, last = local_years(date.year, calendar)
        years = str(first) if first == last else f"{first}/{last}"
        shown = years if calendar.era is None else f"{years} {calendar.era}"
        return shown if date.precision is Precision.YEAR else f"about {shown}"
    local = to_local(date, calendar)
    month = calendar.months[local.month - 1]
    day = month.name if month.days == 1 else f"{local.day} {month.name}"
    parts = [f"{day} {_year(local.year, calendar)}", *festivals_on(local, calendar)]
    if with_week_day and (named := week_day(date, calendar)) is not None:
        parts.insert(0, named)
    return ", ".join(parts)
