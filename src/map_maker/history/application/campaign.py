"""Play a campaign on a history build (ADR-0173, LW-G0): begin one, move the party, move
the present, look ahead, change what is to come and keep local events (LW-G6).

A campaign lives in a folder of its own and never changes the build. Everything is
checked and worked out before the first file is written, so a refused command leaves the
campaign as it was. Each command that changes the campaign writes ``now.md`` again.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from secrets import token_hex

from map_maker.history.adapters.build_files import HistoryBuild, read_build
from map_maker.history.adapters.campaign_files import (
    CARDS,
    read_forecast,
    read_kept,
    write_campaign,
)
from map_maker.history.adapters.card_pages import kept_line
from map_maker.history.adapters.scenario_files import relative_path
from map_maker.history.application.cards import Locals, cards_of, own_cards
from map_maker.history.application.journal import (
    entries_of,
    entry_words,
    lacks,
    reminders,
    shown_lines,
    stay_words,
)
from map_maker.history.application.knowledge import SECRET_BYTES
from map_maker.history.application.reading import (
    Reading,
    check_day,
    in_years,
    is_campaign,
    last_day,
    open_campaign,
    played_by,
    read,
    scenario_of,
)
from map_maker.history.domain.campaign import Campaign, Party
from map_maker.history.domain.dates import (
    Duration,
    DurationUnit,
    StandardDate,
    date_of,
    first_day,
    parse_date,
)
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import date_plus
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.selectors import Point
from map_maker.history.domain.text import counted, short_date
from map_maker.history.pipeline.agenda import AHEAD_YEARS
from map_maker.history.pipeline.edits import Edits
from map_maker.history.pipeline.forecast import Lines
from map_maker.history.pipeline.kept_cards import Kept, State, changed, find, kept_as
from map_maker.history.pipeline.local_events import NEAR_KM
from map_maker.history.pipeline.now import (
    NowPage,
    change_lines,
    forecast_lines,
    misfit_lines,
    now_page,
    passed_lines,
)


@dataclass(frozen=True)
class Written:
    """A campaign as a command left it: its page of the world now, where that lies, how many
    years the build runs on after the present, and a line for each card it keeps anew."""

    page: NowPage
    path: Path
    years_left: int
    kept: tuple[str, ...]


def party_place(town: str | None, lon: float | None, lat: float | None) -> Identity | Point:
    """Where the party is, from the words of a command: a town or a position."""
    if (town is None) == (lon is None and lat is None) or (lon is None) != (lat is None):
        raise ValueError("Give the party's place as a town or as --lon and --lat.")
    if town is not None:
        return Identity.parse(town)
    assert lon is not None and lat is not None
    return Point(lon, lat)


def _identity(text: str | None) -> Identity | None:
    return None if text is None else Identity.parse(text)


def new_campaign(build_path: Path, folder: Path, date: str, place: Identity | Point, *,
                 homes: Sequence[str] = (), people: str | None = None,
                 faith: str | None = None, kingdom: str | None = None,
                 orders: Sequence[str] = (), secret: str | None = None) -> Written:
    """Begin a campaign on the build at ``build_path`` in the new folder ``folder`` on the
    day ``date`` (``YEAR/DAY``). Its homes are the town of ``place`` unless given."""
    if folder.exists():
        raise FileExistsError(f"{folder} already exists; a campaign begins in a new folder.")
    build = read_build(build_path)
    if folder.resolve().is_relative_to(build.path.resolve()):
        raise ValueError(f"{folder} lies inside the build, which is never changed; begin the "
                         "campaign in a folder outside it.")
    scenario = scenario_of(build)
    home = tuple(Identity.parse(town) for town in homes)
    if not home:
        if not isinstance(place, Identity):
            raise ValueError("A party that begins at a position needs a home town (--home).")
        home = (place,)
    party = Party(_identity(people), _identity(faith), _identity(kingdom),
                  tuple(Identity.parse(order) for order in orders))
    began = parse_date(date, scenario.calendar.days_per_year)
    campaign = Campaign(
        relative_path(build.path, folder), build.build_sha256, began, began, place, home,
        party, token_hex(SECRET_BYTES) if secret is None else secret)
    check_day(build, scenario, began)
    reading = read(campaign, {}, build, scenario)
    for town in campaign.home:
        reading.world.check(town)
    for identity in campaign.party.named:
        if not reading.world.known(identity):
            raise ValueError(f"{identity} is not in the build.")
    return _placed(folder, {}, reading, scenario)


def move_party(folder: Path, place: Identity | Point, left: str | None = None
               ) -> tuple[Written, list[str]]:
    """Put the party of the campaign in ``folder`` at a place, which it left the last one for on
    the day ``left`` (``YEAR/DAY``; the present unless given); and what that says of where it
    was."""
    campaign, build, scenario = open_campaign(folder)
    entries_of(folder, campaign, scenario)  # a journal with a fault is refused first
    moved = campaign.moved(
        place, None if left is None else _day(left, scenario.calendar.days_per_year))
    lines = read_forecast(folder)
    reading = _read(folder, moved, lines, build, scenario)
    return _placed(folder, lines, reading, scenario), _stay_lines(campaign, moved, reading, left)


def _stay_lines(before: Campaign, after: Campaign, reading: Reading, left: str | None
                ) -> list[str]:
    """What a move of the party says of its stays: the one that ended, and a place it had come to
    on the same day, which does not count."""
    def name(place: Identity | Point) -> str:
        return reading.world.name(place) if isinstance(place, Identity) \
            else f"{place.lon:g}, {place.lat:g}"

    said: list[str] = []
    was = before.stays[-1]
    if was.until is None and was.since == before.present and was.place != after.place:
        said.append(f"{name(was.place)} does not count: the party came there today.")
    if after.been and after.been != before.been:
        ended = after.been[-1]
        said.append(f"The party was in {stay_words(ended, name(ended.place))}."
                    + (" If it set out earlier, say when with --left YEAR/DAY."
                       if left is None and ended.until == after.present != ended.since else ""))
    return said


def advance(folder: Path, to: str) -> tuple[Written, list[str]]:
    """Move the present of the campaign in ``folder`` to a day (``YEAR/DAY``) or on by days
    (``+DAYS``), and the report of what has passed. The events passed to which the build
    gives no day keep the day they came on."""
    campaign, build, scenario = open_campaign(folder)
    kept = read_forecast(folder)
    since, present = campaign.present, _later(campaign.present, to,
                                              scenario.calendar.days_per_year)
    if present <= since:
        raise ValueError(f"The present only moves forward: it is {short_date(since)}.")
    _check_ahead(present, last_day(build, scenario))
    entries, _ = entries_of(folder, replace(campaign, present=present), scenario)
    reading = _read(folder, replace(campaign, present=present), kept, build, scenario)
    agenda = reading.agenda
    lines = passed_lines(agenda, since)
    until = min(in_years(present, AHEAD_YEARS), agenda.last)
    if more := agenda.to_come(in_years(since, AHEAD_YEARS), until):
        lines.append(f"Now within {AHEAD_YEARS} years: {counted(len(more), 'more event')} "
                     f"(campaign forecast {folder} --until {until.year}/{until.day}).")
    lines += misfit_lines(agenda)
    reached = [entry for entry in entries if since < entry.day]
    if reached:
        lines += ["", "In the journal:", *(f"  {entry_words(entry)}" for entry in reached)]
    return _write(folder, kept | agenda.days_passed(since),
                  _locals(folder, reading, scenario)), lines


def look_ahead(folder: Path, until: str | None = None, km: float | None = None) -> list[str]:
    """What is to come in the campaign in ``folder`` up to a day, a year ahead unless given,
    within ``km`` of the party when given."""
    campaign, build, scenario = open_campaign(folder)
    last = last_day(build, scenario)
    if until is None:
        end = min(in_years(campaign.present, 1), last)
    else:
        end = _day(until, scenario.calendar.days_per_year)
        if end <= campaign.present:
            raise ValueError(f"{until} is not ahead: it is {short_date(campaign.present)}.")
        _check_ahead(end, last)
    reading = read(campaign, read_forecast(folder), build, scenario, end)
    return forecast_lines(reading.agenda, end, km)


def shift_event(folder: Path, event: str, to: str) -> tuple[Written, list[str]]:
    """Move an event to come of the campaign in ``folder`` to a day (``YEAR/DAY``) or by days
    from where it stands (``+DAYS``, ``-DAYS``), and what that did."""
    def shifted(edits: Edits, identity: Identity, days_per_year: int) -> Lines:
        start = edits.start(identity)
        if to[:1] in ("+", "-") and to[1:].isdecimal():
            day = date_of(first_day(start, days_per_year) + int(to), days_per_year)
        elif to.isdecimal():
            raise ValueError(f"Write +{to} or -{to} for days, or a date with its day, such as "
                             f"{to}/81.")
        else:
            day = _day(to, days_per_year)
        return edits.shifted(identity, day)

    return _change(folder, event, shifted)


def cancel_event(folder: Path, event: str) -> tuple[Written, list[str]]:
    """Leave an event to come out of the campaign in ``folder``, and what that did."""
    return _change(folder, event, lambda edits, identity, _: edits.cancelled(identity))


def restore_event(folder: Path, event: str) -> tuple[Written, list[str]]:
    """Put an event that was shifted or cancelled back where the build has it, and what that
    did."""
    return _change(folder, event, lambda edits, identity, _: edits.restored(identity))


def _change(folder: Path, event: str, change: Callable[[Edits, Identity, int], Lines]
            ) -> tuple[Written, list[str]]:
    """Change an event of the campaign in ``folder``, and what that did."""
    campaign, build, scenario = open_campaign(folder)
    lines, identity = read_forecast(folder), Identity.parse(event)
    reading = _read(folder, campaign, lines, build, scenario, last_day(build, scenario))
    lines = change(Edits(reading.forecast, lines, began=campaign.began, present=campaign.present,
                         last=reading.last), identity, reading.days_per_year)
    after = reading.with_lines(lines)
    said = [*change_lines(reading.agenda, after.agenda, identity), *misfit_lines(after.agenda)]
    return _write(folder, lines, _locals(folder, after, scenario)), said


def keep_card(folder: Path, state: State, card: str, *, town: str | None = None,
              anywhere: bool = False, force: bool = False, end: int | None = None,
              note: str | None = None) -> Written:
    """Pin, dismiss or play a card of the campaign in ``folder`` in a town, the party's unless
    given, or ``anywhere``: pinned it waits for a place, dismissed it is offered no more.
    ``force`` pins one that does not fit. ``end`` is the number of the end that came about."""
    campaign, build, scenario = open_campaign(folder)
    lines, kept = read_forecast(folder), read_kept(folder)
    place = _card_place(campaign, town, anywhere)
    events = _locals(folder, _read(folder, campaign, lines, build, scenario), scenario)

    def offer() -> Kept:
        if anywhere and any(known.id == card for known in events.cards):
            return Kept(card, state, campaign.present)
        return events.about(place, near=0, only=card).pin(card, force=force)

    old = find(kept, card, place)
    new = kept_as(state, old, offer, campaign.present, end, note)
    return _write(folder, lines, events, changed(kept, old, new))


def drop_card(folder: Path, card: str, *, town: str | None = None, anywhere: bool = False
              ) -> tuple[Written, str]:
    """Forget what the campaign in ``folder`` keeps of a card in a town, or of the card
    itself, and what that was."""
    campaign, build, scenario = open_campaign(folder)
    lines, kept = read_forecast(folder), read_kept(folder)
    old = find(kept, card, _card_place(campaign, town, anywhere))
    if old is None:
        raise ValueError(f"{CARDS} has no line of {card} there; the lines name their towns "
                         "(--at), or none (--anywhere).")
    reading = _read(folder, campaign, lines, build, scenario)
    written = _write(folder, lines, _locals(folder, reading, scenario), changed(kept, old, None))
    return written, kept_line(old, reading.world.name, campaign.present)


def _card_place(campaign: Campaign, town: str | None, anywhere: bool) -> Identity | None:
    """The town a card is kept in; None for the card itself."""
    if anywhere:
        return None
    place = campaign.place if town is None else Identity.parse(town)
    if not isinstance(place, Identity):
        raise ValueError("The party is in no town: name one with --at.")
    return place


def _locals(folder: Path, reading: Reading, scenario: Scenario) -> Locals:
    return Locals(reading, scenario, cards_of(scenario, own_cards(
        folder, reading.world.campaign)))


def _day(text: str, days_per_year: int) -> StandardDate:
    """A date with a day, written ``YEAR/DAY``."""
    date = parse_date(text, days_per_year)
    if date.day is None:
        raise ValueError(f"A campaign's date has a day: {date.year}/81.")
    return date


def _later(present: StandardDate, to: str, days_per_year: int) -> StandardDate:
    """The day a step of the present leads to."""
    if to.startswith("+") and to[1:].isdecimal():
        days = int(to[1:])
        return date_plus(present, Duration(days, DurationUnit.DAYS), days_per_year) \
            if days else present
    if to.isdecimal():
        raise ValueError(f"Write +{to} for days, or a date with its day, such as {to}/81.")
    return _day(to, days_per_year)


def _check_ahead(date: StandardDate, last: StandardDate) -> None:
    if date > last:
        raise ValueError(f"The build ends with the year {last.year}.")


def _read(folder: Path, campaign: Campaign, lines: Lines, build: HistoryBuild,
          scenario: Scenario, until: StandardDate | None = None) -> Reading:
    """The world of a campaign that is to be written (``reading.read``), with its whole past when
    an account is to be made."""
    return read(campaign, lines, build, scenario, until, past=lacks(folder, campaign, scenario))


def _placed(folder: Path, lines: Lines, reading: Reading, scenario: Scenario) -> Written:
    """Write a campaign whose party has been put where a town must stand."""
    if isinstance(place := reading.world.campaign.place, Identity):
        reading.world.check(place)
    return _write(folder, lines, _locals(folder, reading, scenario))


def _write(folder: Path, lines: Lines, events: Locals, kept: Sequence[Kept] | None = None
           ) -> Written:
    """Write a campaign. A card that waited for a place the party has now reached is pinned
    there."""
    reading, before = events.reading, read_kept(folder)
    world, agenda = reading.world, reading.agenda
    local = events.about(near=NEAR_KM)
    kept = local.settled(before if kept is None else kept)
    # An entry has the words of a card also when this command drops it.
    shown = shown_lines(folder, lambda: played_by(reading, events.scenario), world.campaign,
                        events.scenario, (*kept, *before)) if is_campaign(folder) else ()
    told = reminders(entries_of(folder, world.campaign, events.scenario)[0], shown)
    path = write_campaign(folder, world.campaign, lines, kept, shown,
                          now_page(agenda.with_tokens()),
                          local.events(NEAR_KM, whole=False, kept=kept), told, world.name)
    return Written(now_page(agenda), path, reading.last.year - world.present.year,
                   tuple(kept_line(line, world.name, world.present)
                         for line in kept if line not in before))
