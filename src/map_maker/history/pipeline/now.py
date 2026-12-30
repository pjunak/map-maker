"""What the game master of a campaign reads, in plain words (LW-G0): the page of the world
now, the report of a step of the present, the list of what is to come and what a change of it
does.

Everything is called by its name. The page gives no identity, and it is worked out from the
campaign and the build alone, so equal campaigns have equal pages.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from math import inf
from types import MappingProxyType

from map_maker.history.domain.dates import Duration, DurationUnit, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import date_plus
from map_maker.history.domain.record import EVENT_KIND, Event, Predicate
from map_maker.history.domain.text import (
    coordinates,
    counted,
    duration_words,
    short_date,
    words,
)
from map_maker.history.pipeline.agenda import (
    AHEAD_YEARS,
    Agenda,
    Entry,
    Happening,
    whole_km,
)
from map_maker.history.pipeline.campaign_world import World
from map_maker.history.pipeline.forecast import Misfit, Why
from map_maker.history.pipeline.pages import short_when

LISTED = 15  # the entries of a span, the nearest
UNDER = 5  # the lines under an entry
_MONTH = Duration(30, DurationUnit.DAYS)
WHY: Mapping[Why, str] = MappingProxyType({
    Why.BEFORE_CAUSE: "it follows from {other}, which comes only on {date}",
    Why.BEFORE_END: "it follows from {other}, which is over only on {date}",
    Why.WITHOUT_CAUSE: "it follows from {other}, which no longer happens",
    Why.BEFORE_THING: "it names {other}, which begins only on {date}",
    Why.WITHOUT_THING: "it names {other}, which never begins",
    Why.AFTER_THING: "it names {other}, which ended on {date}",
    Why.WITHOUT_CAPITAL: "it leaves {other} without a capital",
})


@dataclass(frozen=True)
class Item:
    """An entry of a list and the lines under it."""

    text: str
    under: tuple[str, ...] = ()


@dataclass(frozen=True)
class More:
    """How many entries a span has beyond those listed, and the date, as a command takes
    it, up to which they reach."""

    count: int
    until: str


@dataclass(frozen=True)
class Span:
    """What begins in a span of the time to come."""

    title: str
    items: tuple[Item, ...]
    more: More | None


@dataclass(frozen=True)
class NowPage:
    """The page of the world now, in plain text; ``ends`` says so when the build ends
    before what is to come does, ``misfits`` what no longer fits the changes the game
    master made."""

    title: str
    here: str
    under_way: tuple[Item, ...]
    to_come: tuple[Span, ...]
    ends: str | None
    misfits: tuple[str, ...]


# Words


def _about(people: float) -> str:
    """A number of people to two figures."""
    whole = max(1, round(people))
    return f"{round(whole, 2 - len(str(whole))):,}"


def town_words(world: World, town: Identity) -> str:
    """A town in a few sentences: its size, who holds it and under whom, and the house and
    the faith of that kingdom."""
    name, size = world.name(town), world.size(town)
    text = f"{name} is a town" + ("" if size is None else f" of about {_about(size)} people")
    kingdom = world.held(town, Predicate.BELONGS_TO)
    if kingdom is None:
        return f"{text}. It belongs to no kingdom."
    held = world.name(kingdom)
    overlord = world.held(kingdom, Predicate.OVERLORD)
    text += f". It is held by {held}"
    text += "." if overlord is None else f", a client of {world.name(overlord)}."
    house, faith = world.held(kingdom, Predicate.RULED_BY), world.held(kingdom, Predicate.CREED)
    if house is not None:
        text += f" {world.name(house)} rules {held}."
    if faith is not None:
        text += f" The faith of its court is {world.name(faith)}."
    return text


def place_words(world: World) -> str:
    """Where the party is, by its name or position."""
    place = world.campaign.place
    return world.name(place) if isinstance(place, Identity) else coordinates(place.lon, place.lat)


def _far(km: float) -> str:
    whole = whole_km(km)
    return "place unknown" if whole == inf else "here" if whole == 0 else f"{whole:,} km"


def _day(date: StandardDate, now: StandardDate) -> str:
    """A day, with its year when that is another than the present's; the year alone of a
    date that has no day."""
    return short_date(date) if date.day is None or date.year != now.year else f"day {date.day}"


def _goes_on(event: Event) -> bool:
    """Whether an event takes more than a day."""
    lasts = event.lasts
    return lasts is not None and (lasts.unit is DurationUnit.YEARS or lasts.amount > 1)


def _until(shown: Happening, now: StandardDate) -> str:
    """How long an event goes on; nothing for one that is over on its day."""
    lasts = shown.event.lasts
    if lasts is None or not _goes_on(shown.event):
        return ""
    if lasts.unit is DurationUnit.YEARS:
        return f"for {duration_words(lasts)}"
    return f"until {_day(shown.end, now)}"


def _named(shown: Happening, now: StandardDate) -> str:
    return ", ".join(filter(None, (shown.title, _until(shown, now))))


# The page


def _here(world: World) -> tuple[str, Identity | None]:
    """What stands where the party is, and the town whose calendar is kept there."""
    place = world.campaign.place
    if isinstance(place, Identity) and world.stands(place):
        return town_words(world, place), place
    gone = f"Nobody lives in {world.name(place)} now. " if isinstance(place, Identity) else ""
    near = world.nearest_town(world.here)
    if near is None:
        return f"{gone}No town stands anywhere.", None
    town, km = near
    return (f"{gone}The nearest town is {world.name(town)}, {round(km):,} km away. "
            f"{town_words(world, town)}", town)


def _under_way(shown: Happening, now: StandardDate, days_per_year: int) -> Item:
    """An event under way: how long it has gone on, and marked as secret when and how it
    ends."""
    event, lasts = shown.event, shown.event.lasts
    assert lasts is not None  # an instant is never under way
    years = now.year - event.start.year
    if lasts.unit is DurationUnit.YEARS:
        at = years if event.start.day is None or (now.day or 0) >= event.start.day else years - 1
    else:
        at = years * days_per_year + (now.day or 0) - (event.start.day or 0)
    unit = lasts.unit.value.removesuffix("s")
    return Item(f"{shown.title}: {unit} {at + 1:,}; {_away(shown.place_km)}.",
                tuple(f"secret, {_day(shown.end, now)}: {text}"
                      for text in shown.brings or ("it is over",)))


def _away(km: float) -> str:
    far = _far(km)
    return f"{far} away" if far.endswith("km") else far


def _entry(entry: Entry, now: StandardDate) -> Item:
    """An event to come and, under it, what its end brings and as much as there is room for
    of what moves with it, by date, with a day where that is another than its own."""
    first = entry.first
    under = [(first.end, text) for text in first.brings]
    rest = [line for shown in entry.rest for line in (
        (shown.event.start, _named(shown, now)), *((shown.end, text) for text in shown.brings))]
    room = max(0, UNDER - len(under))
    under += sorted(rest, key=lambda line: line[0].sort_key())[:room]
    under.sort(key=lambda line: line[0].sort_key())
    lines = [text if date == first.event.start else f"{_day(date, now)}: {text}"
             for date, text in under]
    if len(rest) > room:
        lines.append(f"and {len(rest) - room:,} more")
    shifted = " (shifted)" if first.shifted else ""
    return Item(f"{_day(first.event.start, now)}{shifted}: {_named(first, now)}; "
                f"{_away(entry.km)}.", tuple(lines))


def now_page(agenda: Agenda) -> NowPage:
    """The page of the world now."""
    world, now, days = agenda.world, agenda.world.present, agenda.days_per_year
    here, town = _here(world)
    calendar = None if town is None else world.calendar(town)
    horizon = replace(now, year=now.year + AHEAD_YEARS)
    entries = agenda.entries(horizon)
    spans: list[Span] = []
    after = now
    for title, until in (("In the next 30 days", date_plus(now, _MONTH, days)),
                         ("In the next year", replace(now, year=now.year + 1)),
                         ("In the next ten years", horizon)):
        found = [entry for entry in entries if after < entry.first.event.start <= until]
        last = min(until, agenda.last)
        spans.append(Span(title, tuple(_entry(entry, now) for entry in found[:LISTED]),
                          More(len(found) - LISTED, f"{last.year}/{last.day}")
                          if len(found) > LISTED else None))
        after = until
    return NowPage(
        f"{place_words(world)}: {short_when(now, calendar)}", here,
        tuple(_under_way(shown, now, days) for shown in agenda.under_way()), tuple(spans),
        f"The build ends with the year {agenda.last.year}." if horizon > agenda.last else None,
        tuple(misfit_words(agenda, misfit) for misfit in agenda.misfits()))


def misfit_words(agenda: Agenda, misfit: Misfit) -> str:
    """An event that no longer fits, and why."""
    now, shown = agenda.world.present, agenda.find(misfit.event)
    assert shown is not None  # what never happens is out of the way of everything
    other = agenda.title(misfit.other) if misfit.other.kind == EVENT_KIND \
        else agenda.world.name(misfit.other)
    why = WHY[misfit.why].format(
        other=other, date="" if misfit.date is None else _day(misfit.date, now))
    return f"{_day(shown.event.start, now)}: {shown.title}: {why}."


# Reports


def passed_lines(agenda: Agenda, since: StandardDate) -> list[str]:
    """What has passed since a day, one line for each event and, once it is over, one for
    each kingdom that things pass to by it."""
    now, days = agenda.world.present, agenda.days_per_year
    count = (now.year - since.year) * days + (now.day or 0) - (since.day or 0)
    out = [f"{short_date(since)} to {short_date(now)} ({counted(count, 'day')}). "
           f"The party is at {place_words(agenda.world)}."]
    found = agenda.passed(since)
    out.append("Passed, nearest first:" if found else "Nothing has passed.")
    rows: list[tuple[str, ...]] = []
    for shown in found:
        when, how = agenda.passing(shown.event, since), _until(shown, now)
        if when != shown.event.start:
            how = "ends"
        elif how and shown.end > now:
            how = f"begins, {how}"
        rows.append((_day(when, now), how, shown.title, _far(shown.km), str(shown.event.id)))
    for shown, line in zip(found, _columns(rows), strict=True):
        out.append(line)
        if shown.end <= now:
            out += [f"    {text}" for text in shown.brings]
    return out


def forecast_lines(agenda: Agenda, until: StandardDate, within_km: float | None) -> list[str]:
    """What is to come up to a day, by date: date, kind, title, distance and identity; the
    kind tells how a war or a raid ends. An event that has been moved is marked. Up to ten
    years ahead any other without a day in the build has the day it will come on; later ones
    keep the date of the build."""
    now = agenda.world.present
    near = replace(now, year=now.year + AHEAD_YEARS)
    rows: list[tuple[str, ...]] = []
    for shown in agenda.to_come(now, until):
        if within_km is not None and shown.km > within_km:
            continue
        date = short_date(shown.event.start)
        if shown.shifted:
            date = f"{date} (shifted)"
        elif shown.built is not None:
            date = f"{date} (drawn)" if shown.event.start <= near else short_date(shown.built)
        rows.append(_row(date, shown, now))
    where = "" if within_km is None else f" within {within_km:,g} km of the party"
    return [f"To come{where}, from {short_date(now)} to {short_date(until)}: "
            f"{counted(len(rows), 'event')}.", *_columns(rows)]


def _row(date: str, shown: Happening, now: StandardDate) -> tuple[str, ...]:
    """An event in a list of what is to come."""
    return (date, words(shown.event.kind.value), _named(shown, now), _far(shown.km),
            str(shown.event.id))


def change_lines(before: Agenda, after: Agenda, event: Identity) -> list[str]:
    """What a change of the forecast did: to the event it was made to, and to others."""
    now = after.world.present
    title = before.title(event)
    was, stands = before.find(event), after.find(event)
    if stands is None:
        out = [f"{title}: left out."]
    elif was is None:
        out = [f"{title}: back on {short_date(stands.event.start)}."]
    else:
        out = [f"{title}: from {short_date(was.event.start)} to {short_date(stands.event.start)}."]
    lists: dict[str, list[tuple[str, ...]]] = {"Moved with it:": [], "Left out with it:": [],
                                               "Back with it:": []}
    for old, new in before.changes(after):
        shown = new or old
        assert shown is not None
        if shown.event.id != event:
            lists["Left out with it:" if new is None else "Back with it:" if old is None
                  else "Moved with it:"].append(_row(short_date(shown.event.start), shown, now))
    for heading, rows in lists.items():
        if rows:
            out += [heading, *_columns(rows)]
    return out


def misfit_lines(agenda: Agenda) -> list[str]:
    """What no longer fits, one line for each."""
    found = [f"  {misfit_words(agenda, misfit)}" for misfit in agenda.misfits()]
    return ["Does not fit:", *found] if found else ["Does not fit: nothing."]


def _columns(rows: Sequence[tuple[str, ...]]) -> list[str]:
    """Lines of the rows, each column as wide as its longest value."""
    widths = [max(map(len, column)) for column in zip(*rows, strict=True)]
    return ["  " + "  ".join(value.ljust(width) for value, width in zip(
        row, widths, strict=True)).rstrip() for row in rows]
