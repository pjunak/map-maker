"""Local calendars (LW-C4): standard dates shown in a people's or a kingdom's calendar."""

import json
import re
from dataclasses import replace
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from test_history_pages import (
    PEOPLE,
    Record,
    fixture_record,
    fixture_scenario,
    small_planet,
    write_fixture,
)

from map_maker.history.adapters.knowledge_files import CACHE
from map_maker.history.adapters.pages import PAGES, page_path
from map_maker.history.adapters.scenario_files import (
    ScenarioFileError,
    encode_scenario,
    scenario_from_bytes,
)
from map_maker.history.application.pages import write_build_pages
from map_maker.history.domain.calendars import (
    Festival,
    LocalCalendar,
    LocalDate,
    Month,
    festivals_on,
    from_local,
    local_text,
    local_years,
    to_local,
    week_day,
)
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.scenario import SCHEMA, Calendar, Local, Scenario

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = Draft202012Validator(json.loads(
    (ROOT / "schemas/history/scenario-v1.schema.json").read_text(encoding="utf-8")))

DAY = Precision.DAY
WEEK = ("First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh")

RIVERS = LocalCalendar(
    epoch_year=412, new_year_day=81,
    months=(Month("Thaw", 31), Month("Sowing", 29), Month("Long Days", 92),
            Month("Harvest", 61), Month("Dark", 147)),
    week=WEEK,
    festivals=(Festival("Lantern Night", 1, 1), Festival("Midsummer", 3, 47),
               Festival("Dark Moon", 5, 147)),
    era="AR",
)
"""Uneven months, a week of seven days in a year of 360 and an era from 412, day 81."""

FEASTS = LocalCalendar(
    epoch_year=0, new_year_day=1,
    months=(Month("Icemoot", 30), Month("Midwinter", 1), Month("Thawing", 30),
            Month("Seedtime", 30), Month("Bloom", 30), Month("Greengrass", 1),
            Month("Highsun", 30), Month("Ripening", 30), Month("Midsummer", 1),
            Month("Reaping", 30), Month("Fading", 30), Month("Highharvest", 1),
            Month("Mists", 30), Month("Frostfall", 30), Month("Moonfeast", 1),
            Month("Longnight", 30), Month("Yearturn", 30)),
    week=tuple(f"Day {n}" for n in range(1, 11)),
    festivals=(Festival("Midwinter Revels", 2, 1),),
)
"""A year of 365 days: twelve months of 30 and five days of their own between them, a
week of ten days and no era name."""


def _day(year: int, day: int) -> StandardDate:
    return StandardDate(year, day, DAY)


# Arithmetic


@pytest.mark.parametrize("calendar", [RIVERS, FEASTS], ids=["uneven", "days-between"])
def test_every_day_of_a_year_is_one_local_date_and_back(calendar: LocalCalendar) -> None:
    length = calendar.days_per_year
    for year in (-2, 0, 411, 412, 413, 1340, 2999):
        seen: dict[LocalDate, StandardDate] = {}
        for day in range(1, length + 1):
            date = _day(year, day)
            local = to_local(date, calendar)
            assert from_local(local, calendar) == date
            assert local not in seen
            seen[local] = date
        assert len(seen) == length
        assert {local.year for local in seen} == set(local_years(year, calendar))
    for year in (-1, 0, 1, 929):
        for number, month in enumerate(calendar.months, start=1):
            for day in range(1, month.days + 1):
                local = LocalDate(year, number, day)
                assert to_local(from_local(local, calendar), calendar) == local


def test_the_era_counts_from_its_year_and_day() -> None:
    assert to_local(_day(412, 81), RIVERS) == LocalDate(1, 1, 1)
    assert local_text(_day(412, 81), RIVERS) == "First, 1 Thaw 1 AR, Lantern Night"
    assert to_local(_day(412, 80), RIVERS) == LocalDate(0, 5, 147)
    assert local_text(_day(412, 80), RIVERS) == "Seventh, 147 Dark 0 AR, Dark Moon"
    assert local_text(_day(1340, 187), RIVERS) == "Seventh, 47 Long Days 929 AR, Midsummer"
    assert local_text(_day(1340, 186), RIVERS) == "Sixth, 46 Long Days 929 AR"
    assert local_text(_day(0, 1), RIVERS) == "First, 68 Dark -412 AR"
    assert local_text(_day(1340, 187), RIVERS, with_week_day=False) == (
        "47 Long Days 929 AR, Midsummer")
    assert local_text(_day(1, 1), FEASTS, with_week_day=False) == "1 Icemoot 2"
    shifted = replace(RIVERS, epoch_year=1000)
    assert to_local(_day(1340, 187), shifted) == LocalDate(341, 3, 47)


def test_a_day_between_months_is_shown_by_its_name() -> None:
    midwinter = from_local(LocalDate(5, 2, 1), FEASTS)
    assert midwinter == _day(4, 31)
    assert local_text(midwinter, FEASTS) == "Day 1, Midwinter 5, Midwinter Revels"
    assert local_text(_day(4, 32), FEASTS) == "Day 2, 1 Thawing 5"
    assert local_text(_day(4, 305), FEASTS) == "Day 5, Moonfeast 5"
    assert local_text(_day(4, 365), FEASTS) == "Day 5, 30 Yearturn 5"
    assert FEASTS.days_per_year == 365


def test_the_week_runs_on_across_years() -> None:
    names = [week_day(_day(year, day), RIVERS) for year in range(1338, 1342)
             for day in range(1, 361)]
    for before, after in pairwise(names):
        assert before is not None and after is not None
        assert WEEK.index(after) == (WEEK.index(before) + 1) % len(WEEK)
    # A year of 360 days is 51 weeks and 3 days: each new year begins 3 days later.
    firsts = [week_day(from_local(LocalDate(year, 1, 1), RIVERS), RIVERS)
              for year in (1, 2, 3, 4)]
    assert firsts == ["First", "Fourth", "Seventh", "Third"]
    assert week_day(_day(1340, 187), replace(RIVERS, week=())) is None


def test_a_festival_falls_on_its_day() -> None:
    for year in (-3, 1, 929, 2600):
        day = from_local(LocalDate(year, 1, 1), RIVERS)
        assert day.day == 81
        assert festivals_on(to_local(day, RIVERS), RIVERS) == ("Lantern Night",)
    for year in range(1338, 1342):
        shown = [day for day in range(1, 361)
                 if "Lantern Night" in local_text(_day(year, day), RIVERS)]
        assert shown == [81]
    both = replace(RIVERS, festivals=(Festival("Fair", 2, 3), Festival("Moot", 2, 3)))
    assert local_text(from_local(LocalDate(9, 2, 3), both), both).endswith(
        "3 Sowing 9 AR, Fair, Moot")
    assert festivals_on(LocalDate(9, 2, 4), both) == ()


def test_dates_placed_in_a_year_show_local_years_and_no_day() -> None:
    assert local_years(1340, RIVERS) == (928, 929)
    assert local_text(StandardDate(1340, None, Precision.YEAR), RIVERS) == "928/929 AR"
    assert local_text(StandardDate(1343, None, Precision.DECADE), RIVERS) == "about 931/932 AR"
    assert local_text(StandardDate(1340, None, Precision.CENTURY), RIVERS) == (
        "about 928/929 AR")
    assert local_years(1340, FEASTS) == (1341, 1341)
    assert local_text(StandardDate(1340, None, Precision.YEAR), FEASTS) == "1341"
    with pytest.raises(ValueError, match="known to the day"):
        week_day(StandardDate(1340, None, Precision.YEAR), RIVERS)


def test_a_calendar_refuses_what_it_cannot_show() -> None:
    with pytest.raises(ValueError, match="Festival 'Feast' falls on day 2"):
        replace(FEASTS, festivals=(Festival("Feast", 2, 2),))
    with pytest.raises(ValueError, match="falls in month 18 of 17"):
        replace(FEASTS, festivals=(Festival("Feast", 18, 1),))
    with pytest.raises(ValueError, match="era needs a name"):
        replace(RIVERS, era=" ")
    with pytest.raises(ValueError, match="day of the week"):
        replace(RIVERS, week=("First", ""))
    with pytest.raises(ValueError, match="outside a year"):
        to_local(_day(1340, 361), RIVERS)


# The scenario


def _document(calendar: dict[str, Any]) -> dict[str, Any]:
    return {"schema": SCHEMA, "planet": "../planet", "calendar": calendar,
            "races": [{"id": "race-humans", "peoples": [{"id": "people-lowlanders"},
                                                        {"id": "people-hillfolk"}]}]}


def _rivers(**changes: Any) -> dict[str, Any]:
    return {"id": "calendar-of-the-rivers", "used_by": ["people-lowlanders"],
            "epoch_year": 412, "new_year_day": 81, "era": "AR",
            "months": [{"name": m.name, "days": m.days} for m in RIVERS.months],
            "week": list(WEEK), "festivals": [{"name": "Lantern Night", "month": 1, "day": 1}],
            **changes}


def _read(document: dict[str, Any]) -> Scenario:
    return scenario_from_bytes(json.dumps(document).encode())


def test_the_scenario_refuses_a_calendar_that_does_not_count_the_standard_year() -> None:
    with pytest.raises(ScenarioFileError, match="calendar: The months of calendar-of-the-"
                                                "rivers add up to 360 days, not 365"):
        _read(_document({"days_per_year": 365, "local": [_rivers()]}))
    with pytest.raises(ValueError, match="add up to 365 days, not 360"):
        Calendar(360, (Local(Identity("calendar", "feasts"), FEASTS),))
    feasts = {"id": "calendar-feasts", "epoch_year": 0, "new_year_day": 1,
              "months": [{"name": m.name, "days": m.days} for m in FEASTS.months],
              "week": list(FEASTS.week)}
    scenario = _read(_document({"days_per_year": 365, "local": [feasts]}))
    assert scenario.calendar.local[0].calendar == replace(FEASTS, festivals=())


def test_a_calendar_belongs_to_peoples_and_kingdoms_one_each() -> None:
    kingdom = "kingdom-2c9v5m1x8qpa"  # made by a build, so the scenario does not define it
    crown = _rivers(id="calendar-of-the-crown", used_by=[kingdom, "people-hillfolk"],
                    era=None)
    document = _document({"local": [_rivers(), crown]})
    scenario = _read(document)
    users = scenario.calendar.by_user
    assert users[Identity.parse(kingdom)] == users[Identity("people", "hillfolk")]
    assert users[Identity("people", "lowlanders")].era == "AR"
    assert users[Identity.parse(kingdom)].era is None
    resolved = json.loads(encode_scenario(scenario))
    assert resolved["calendar"]["local"][1]["era"] is None
    assert list(VALIDATOR.iter_errors(resolved)) == []  # pyright: ignore[reportUnknownMemberType]
    assert list(VALIDATOR.iter_errors(document)) == []  # pyright: ignore[reportUnknownMemberType]
    assert _read(resolved) == scenario
    twice = _rivers(id="calendar-of-the-crown", used_by=["people-lowlanders"])
    with pytest.raises(ScenarioFileError, match="people-lowlanders uses both "
                                                "calendar-of-the-rivers and calendar-of-the-crown"):
        _read(_document({"local": [_rivers(), twice]}))
    with pytest.raises(ScenarioFileError, match=r"used_by\[0\]: people-nobody is not a people"):
        _read(_document({"local": [_rivers(used_by=["people-nobody"])]}))
    with pytest.raises(ScenarioFileError, match="must be of kind 'people' or 'kingdom'"):
        _read(_document({"local": [_rivers(used_by=["town-silverford"])]}))


# Pages

CROWN = LocalCalendar(
    epoch_year=0, new_year_day=101,
    months=tuple(Month(name, 30) for name in (
        "Thaw", "Sowing", "Rains", "Greening", "Bloom", "Highsun", "Ripening", "Reaping",
        "Leaffall", "Mists", "Frost", "Deepwinter")),
    week=("Ash", "Birch", "Cedar", "Elm", "Oak", "Yew"),
    festivals=(Festival("Day of Banners", 1, 28),),
    era="AC",
)


def _with_calendars(record: Record, *locals_: Local) -> Scenario:
    return replace(fixture_scenario(record), calendar=Calendar(360, locals_))


def _page(build: Path, identity: Identity) -> str:
    return (build / PAGES / page_path(identity)).read_text(encoding="utf-8")


def _unlinked(text: str) -> str:
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)


def _hashes(build: Path) -> dict[str, str]:
    """The build's files but its pages and the knowledge cache the pages read."""
    return {path.relative_to(build).as_posix(): sha256(path.read_bytes()).hexdigest()
            for path in sorted(build.rglob("*"))
            if path.is_file() and PAGES not in path.relative_to(build).parts
            and path.name != CACHE}


@pytest.fixture(scope="module")
def crowned(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Record]:
    """The pages' fixture with a calendar for the first kingdom only."""
    record = fixture_record()
    scenario = _with_calendars(record, Local(Identity("calendar", "of-the-crown"), CROWN,
                                             (record.ids["a"],)))
    build, record = write_fixture(tmp_path_factory.mktemp("calendars") / "a.history", scenario)
    before = _hashes(build)
    write_build_pages(build, planet=small_planet())
    assert _hashes(build) == before  # local dates go into pages only
    return build, record


def test_pages_show_both_forms_where_a_calendar_applies(crowned: tuple[Path, Record]) -> None:
    build, record = crowned
    ids = record.ids
    sack = _unlinked(_page(build, ids["sk"]))  # its attacker is the crowned kingdom
    assert "for three days on day 128 of 340 (Elm, 28 Thaw 341 AC, Day of Banners)." in sack
    assert "| When | on day 128 of 340 (Elm, 28 Thaw 341 AC, Day of Banners) |" in sack
    assert "| Until | on day 131 of 340 (Ash, 1 Sowing 341 AC) |" in sack
    assert "start: {year: 340, day: 128, precision: day}" in sack  # front matter: standard
    town = _unlinked(_page(build, ids["t2"]))  # now belongs to the crowned kingdom
    assert "- 340, day 128 (28 Thaw 341 AC, Day of Banners) · Sack of Silverford: " in town
    assert " (since 340, day 140 (10 Sowing 341 AC)) |" in town
    assert "| State | standing (since about 25 (about 25/26 AC)) |" in town
    assert "| Since | in the 1st century, about 25 (about 25/26 AC) |" in town
    pestilence = _unlinked(_page(build, ids["pe"]))  # told by Silverford
    assert "near Silverford in 470 (470/471 AC), lasting 2 years." in pestilence
    house = _unlinked(_page(build, ids["h2"]))  # rules the crowned kingdom
    assert "(about 231/232 AC)" in house


def test_pages_show_only_standard_dates_where_no_calendar_applies(
        crowned: tuple[Path, Record]) -> None:
    build, record = crowned
    ids = record.ids
    for name in ("b", "t4", "t5", "h1", "h3", "cm2"):
        page = _page(build, ids[name])
        assert " AC" not in page and "Thaw" not in page, name
    assert "| Since | in the 1st century, about 45 |" in _page(build, ids["b"])
    for index in [*sorted((build / PAGES).glob("_*/*.md")), build / PAGES / "index.md"]:
        assert " AC" not in index.read_text(encoding="utf-8"), index


def test_a_kingdom_calendar_comes_before_that_of_the_people(tmp_path: Path) -> None:
    record = fixture_record()
    scenario = _with_calendars(
        record, Local(Identity("calendar", "of-the-crown"), CROWN, (record.ids["a"],)),
        Local(Identity("calendar", "of-the-rivers"), RIVERS, (PEOPLE,)))
    build, record = write_fixture(tmp_path / "a.history", scenario)
    write_build_pages(build, planet=small_planet())
    assert " AC)" in _page(build, record.ids["t2"]) and " AR" not in _page(build, record.ids["t2"])
    other = _unlinked(_page(build, record.ids["t5"]))  # the other kingdom's: the people's
    assert "| Since | in the 3rd century, about 250 (about -162/-161 AR) |" in other
    assert " AC" not in other
