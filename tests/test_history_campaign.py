"""The folder and the commands of a campaign (LW-G0), on the written history of
``history_campaign_world.py``: what is written, what it says and what is refused."""

import json
import os
import random
import re
import shutil
from hashlib import sha256
from pathlib import Path
from typing import Any

import pytest
from history_campaign_world import make_campaign_world, make_long_world
from history_knowledge_world import World, write_planet, write_world
from jsonschema import Draft202012Validator

from map_maker.cli import main
from map_maker.history.adapters.build_files import (
    HistoryBuild,
    read_build,
    read_lasting_events,
    read_rows,
)
from map_maker.history.application import reading
from map_maker.history.domain.record import Entity, Event, Fact

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "schemas/history/campaign-v1.schema.json").read_text(encoding="utf-8"))
SECRET = "5a" * 32

type Built = tuple[Path, dict[str, str]]


@pytest.fixture(scope="module")
def world() -> World:
    return make_campaign_world()


@pytest.fixture(scope="module")
def built(world: World, tmp_path_factory: pytest.TempPathFactory) -> Built:
    """The history build and the identities of its things as text."""
    folder = tmp_path_factory.mktemp("campaign")
    planet = write_planet(world, folder / "planet")
    build = write_world(world, folder / "vale.history", planet)
    return build, {name: str(identity) for name, identity in world.ids.items()}


@pytest.fixture(scope="module")
def long(tmp_path_factory: pytest.TempPathFactory) -> Built:
    """The build of the longer history, in years of 400 days."""
    world, folder = make_long_world(), tmp_path_factory.mktemp("long")
    planet = write_planet(world, folder / "planet")
    build = write_world(world, folder / "vale.history", planet, (100, 200, 300))
    return build, {name: str(identity) for name, identity in world.ids.items()}


def _files(folder: Path) -> dict[str, str]:
    return {path.relative_to(folder).as_posix(): sha256(path.read_bytes()).hexdigest()
            for path in sorted(folder.rglob("*")) if path.is_file()}


def _run(*words: object) -> int:
    return main(["history", "campaign", *map(str, words)])


def _begin(built: Built, folder: Path, *more: object, date: str = "132/81",
           place: str = "h") -> Path:
    build, ids = built
    assert _run("new", build, "--output", folder, "--date", date, "--place", ids[place],
                "--secret", SECRET, *more) == 0
    return folder


def _now(folder: Path) -> str:
    return (folder / "now.md").read_text(encoding="utf-8")


def _campaign(folder: Path) -> dict[str, Any]:
    value = json.loads((folder / "campaign.json").read_text(encoding="utf-8"))
    Draft202012Validator(SCHEMA).validate(value)  # pyright: ignore[reportUnknownMemberType]
    return value


def test_new_writes_the_folder_and_leaves_the_build(built: Built, tmp_path: Path,
                                                    capsys: pytest.CaptureFixture[str]) -> None:
    build, ids = built
    before = _files(build)
    folder = _begin(built, tmp_path / "table" / "saturday.campaign")
    said = capsys.readouterr().out
    assert set(_files(folder)) == {"campaign.json", "forecast.jsonl", "now.md"}
    value = _campaign(folder)
    first = {"year": 132, "day": 81, "precision": "day"}
    assert value == {
        "schema": "history-campaign-v1", "build": value["build"],
        "build_sha256": read_build(build).build_sha256, "began": first, "present": first,
        "place": {"town": ids["h"]}, "home": [ids["h"]], "secret": SECRET,
        "party": {"people": None, "faith": None, "kingdom": None, "orders": []}}
    assert (folder / value["build"]).resolve() == build.resolve()
    here = ("Hollow is a town of about 5,500 people. It is held by Asterland, a client of "
            "Brann. House Aster rules Asterland. The faith of its court is the Old Way.")
    title = "Hollow: 132, day 81 (81 Thaw 113 AR)"  # the calendar of Asterland's crown
    assert _now(folder).startswith(
        f"# {title}\n\n## Here\n\n{here}\n\n## Local events (secret)\n\n")
    assert f"{title}. {here}\n" in said
    assert "runs on for 68 years, less than a century." in said
    assert f"The world now: {folder / 'now.md'}" in said
    assert _files(build) == before  # not even a cache is written
    again = _begin(built, tmp_path / "table" / "again")
    assert _files(again) == _files(folder)


def test_what_holds_follows_the_day(built: Built, tmp_path: Path) -> None:
    held = {date: _now(_begin(built, tmp_path / date.replace("/", "-"), date=date, place="n2"))
            for date in ("132/103", "132/104")}
    # The war that takes the town is over on day 104.
    assert "held by Asterland" in held["132/103"] and "held by Brann" in held["132/104"]
    assert "Its" not in held["132/104"]  # nothing is made up for a kingdom without a house
    # How large a town founded since the last snapshot is by the end of the century is ahead.
    wick = _now(_begin(built, tmp_path / "wick", date="136/1", place="w1"))
    assert "Wick is a town. It is held by Asterland" in wick


def test_the_party_moves_to_a_town_or_a_position(built: Built, tmp_path: Path,
                                                 capsys: pytest.CaptureFixture[str]) -> None:
    build, ids = built
    folder = _begin(built, tmp_path / "c")
    began, before = _files(folder), _files(build)
    capsys.readouterr()
    assert _run("place", folder, ids["c1"]) == 0
    assert _now(folder).startswith("# Silverford: 132, day 81")
    assert "Silverford is a town of about 55,000 people." in capsys.readouterr().out
    assert _run("place", folder, "--lon", 10.5, "--lat", 30) == 0
    page = _now(folder)
    assert page.startswith("# 10.50° E, 30.00° N: 132, day 81 (81 Thaw 113 AR)\n")
    assert "The nearest town is Hollow, " in page and " km away. Hollow is a town" in page
    value = _campaign(folder)
    assert value["place"] == {"lon": 10.5, "lat": 30.0} and value["home"] == [ids["h"]]
    assert _run("place", folder, ids["h"]) == 0
    assert _files(folder) == began and _files(build) == before


def _sections(folder: Path) -> dict[str, str]:
    """The parts of ``now.md`` by their headings."""
    parts = re.split(r"^(?:## (.+)|\*\*(.+)\*\*)$", _now(folder), flags=re.MULTILINE)
    return {a or b: text.strip() for a, b, text in zip(
        parts[1::3], parts[2::3], parts[3::3], strict=True)}


def test_the_page_says_what_is_under_way_and_what_is_to_come(built: Built, tmp_path: Path
                                                             ) -> None:
    folder = _begin(built, tmp_path / "c", place="n2")
    page = _sections(folder)
    # A drought of the century before is still felt, and is told where it is.
    assert page["Under way"] == ("- Drought near Hollow: year 38; 192 km away.\n"
                                 "  - secret, 155: it is over")
    # A war stands with what moves with it, where the town is that it takes.
    assert page["In the next 30 days"].startswith(
        "- day 98: War of Brann on Asterland, until day 104; here.\n"
        "  - day 101: Sack of Mill\n"
        "  - day 104: Conquest of Asterland by Brann\n"
        "  - day 104: Mill belongs to Brann\n"
        "  - day 104: Move of the court of Brann to Mill\n"
        "- day ")
    # A long list is cut, and says how to read the rest; an event stands in one span.
    year = page["In the next year"]
    assert year.count("\n- ") == 14 and "In the next 30 days" in page
    more = re.search(r"… and (\d+) more\. .*`map-maker history campaign forecast \. "
                     r"--until 133/81`$", year)
    assert more is not None and int(more[1]) > 0
    assert _run("advance", folder, "+18") == 0
    page = _sections(folder)
    assert page["Under way"] == ("- War of Brann on Asterland: day 2; 222 km away.\n"
                                 "  - secret, day 104: Conquest of Asterland by Brann\n"
                                 "  - secret, day 104: Mill belongs to Brann\n"
                                 "- Drought near Hollow: year 38; 192 km away.\n"
                                 "  - secret, 155: it is over")
    assert "- day 101: Sack of Mill; here.\n" in page["In the next 30 days"]
    assert not re.search(r"[a-z]+-[0-9a-z]{12}", _now(folder))  # names, no identities


def test_an_event_does_not_tell_its_end_before_it_is_over(
        long: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = _begin(long, tmp_path / "c", date="138/200")
    # Where Fen will be, the page is written by `place`, below by `advance`.
    assert _run("place", folder, "--lon", 40, "--lat", 20) == 0
    page = _sections(folder)["In the next year"]
    # An earthquake before the town began is not told by it. The founding of a town comes
    # after everything else, though it is the nearest; what comes on its day has no day.
    assert re.fullmatch(
        r"- 139, day 40: Earthquake at 40\.\d+° E, (19|20)\.\d+° N; (here|\d+ km away)\.\n"
        r"- 139, day 60: Earthquake near Fen; (here|\d+ km away)\.\n"
        r"- 139, day 100: War of Brann on Asterland, until 139, day 110; [\d,]+ km away\.\n"
        r"  - 139, day 110: Yielding of Asterland to Brann\n"
        r"- 139, day 200: Raid on Hollow; [\d,]+ km away\.\n"
        r"  - 139, day 201: Raid on Hollow turned back\n"
        r"- 139, day 50: Founding of Fen; (here|\d+ km away)\.\n"
        r"  - Fen belongs to Asterland", page)
    capsys.readouterr()

    def passed(to: str, name: str) -> list[str]:
        """The lines of a step that name an event."""
        assert _run("advance", folder, to) == 0
        return [re.sub(r"  +", "  ", line) for line in capsys.readouterr().out.splitlines()
                if long[1][name] in line]

    begun, = passed("139/105", "bent")
    assert "day 100  begins, until day 110  War of Brann on Asterland  " in begun
    page = _sections(folder)["Under way"]
    assert "War of Brann on Asterland: day 6; " in page
    assert "\n  - secret, day 110: Yielding of Asterland to Brann\n" in page
    over, = passed("139/110", "bent")
    assert "day 110  ends  Yielding of Asterland to Brann  " in over
    # A raid of one day is not told turned back on its day, but on the next.
    today, = passed("139/200", "brief")
    assert "  day 200  Raid on Hollow  " in today
    assert re.search(r"- Raid on Hollow: day 1; [\d,]+ km away\.\n"
                     r"  - secret, day 201: Raid on Hollow turned back$",
                     _sections(folder)["Under way"])
    over, = passed("+1", "brief")
    assert "  day 201  ends  Raid on Hollow turned back  " in over


def _advance(folder: Path, to: str, capsys: pytest.CaptureFixture[str]) -> list[str]:
    """The report of a step."""
    capsys.readouterr()
    assert _run("advance", folder, to) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[-1] == f"The world now: {folder / 'now.md'}"
    return [re.sub(r"  +", "  ", line) for line in lines[:-1]]


def _kept(folder: Path) -> dict[str, dict[str, Any] | None]:
    """The day the campaign holds of each event, None for one it has cancelled."""
    lines = (folder / "forecast.jsonl").read_text(encoding="utf-8").splitlines()
    return {line["event"]: line.get("start") for line in map(json.loads, lines)}


def test_advance_crosses_new_years_and_the_turn_of_a_century(
        long: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _, ids = long
    folder = _begin(long, tmp_path / "c", date="198/380", place="n1")
    assert _now(folder).startswith("# Nettle: 198, day 380 (180 Harvest 179 AR)\n")
    assert _advance(folder, "+25", capsys)[0] == (
        "198, day 380 to 199, day 5 (25 days). The party is at Nettle.")
    raid = _sections(folder)["Under way"]
    assert "Raid on Hollow: day 16; " in raid
    assert "  - secret, day 10: Raid on Hollow turned back" in raid
    other = tmp_path / "other"
    shutil.copytree(folder, other)
    # What no event explains happens on the last day of the century, day 400.
    _advance(folder, "200/399", capsys)
    assert "held by Asterland" in _now(folder)
    _advance(folder, "+1", capsys)
    assert "held by Brann" in _now(folder)
    assert _advance(folder, "+1", capsys)[0].startswith("200, day 400 to 201, day 1 (1 day).")
    _advance(folder, "201/400", capsys)
    lines = _advance(other, "201/400", capsys)
    assert lines[0].startswith("199, day 5 to 201, day 400 (1,195 days).")
    assert sum(ids[f"unrest_{year}"] in line for line in lines for year in (200, 201)) == 2
    kept = [_kept(folder)[ids[f"unrest_{year}"]] for year in (200, 201)]
    assert [day["year"] for day in kept if day] == [200, 201]
    assert _files(folder) == _files(other)
    assert _run("advance", folder, "300/400") == 0 and _run("advance", folder, "+1") == 1


def test_a_lasting_event_that_ends_in_a_year_is_told_with_its_year(
        built: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = _begin(built, tmp_path / "c", date="154/300")
    assert _advance(folder, "155/10", capsys)[1:] == [
        "Passed, nearest first:", f"  155  ends  Drought near Hollow  here  {built[1]['dry']}",
        "Does not fit: nothing."]


def test_a_day_the_campaign_sets_goes_before_the_one_drawn(
        built: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _, ids = built
    folder = _begin(built, tmp_path / "c", place="c1")

    def ahead() -> str:
        capsys.readouterr()
        assert _run("forecast", folder) == 0
        return next(re.sub(r"  +", "  ", line) for line in capsys.readouterr().out.splitlines()
                    if ids["fall"] in line)

    title = "Fall of House Aster in Asterland"
    drawn = re.match(r"  132, day (\d+) \(drawn\)  house fell  " + title, ahead())
    assert drawn is not None
    day = 200 if drawn[1] != "200" else 201
    (folder / "forecast.jsonl").write_text(json.dumps(
        {"event": ids["fall"], "start": {"year": 132, "day": day, "precision": "day"}}) + "\n",
        encoding="utf-8")
    assert ahead().startswith(f"  132, day {day} (shifted)  house fell  {title}")
    assert _run("place", folder, ids["c1"]) == 0
    assert f"\n- day {day} (shifted): {title}; here.\n" in _now(folder)
    assert not any(ids["fall"] in line for line in _advance(folder, f"132/{day - 1}", capsys))
    assert f"  day {day}  {title}  here  {ids['fall']}" in _advance(folder, "+1", capsys)
    assert title not in _now(folder)
    _advance(folder, "+100", capsys)
    assert _kept(folder)[ids["fall"]] == {"year": 132, "day": day, "precision": "day"}


def test_advance_tells_what_passed(built: Built, tmp_path: Path,
                                   capsys: pytest.CaptureFixture[str]) -> None:
    build, ids = built
    folder, before = _begin(built, tmp_path / "c", place="n2"), _files(build)

    def advance(to: str) -> list[str]:
        return _advance(folder, to, capsys)

    lines = advance("+21")
    assert lines[:4] == [
        "132, day 81 to 132, day 102 (21 days). The party is at Mill.",
        "Passed, nearest first:",
        f"  day 98  begins, until day 104  War of Brann on Asterland  here  {ids['war']}",
        f"  day 101  Sack of Mill  here  {ids['mill_sack']}"]
    kept = [json.loads(line) for line in (folder / "forecast.jsonl").read_text(
        encoding="utf-8").splitlines()]
    assert kept == sorted(kept, key=lambda line: line["event"]) and len(kept) == len(lines) - 5
    for line in kept:  # the war and its sack have days of the build
        Draft202012Validator(SCHEMA).validate(line)  # pyright: ignore[reportUnknownMemberType]
        assert line["event"] not in (ids["war"], ids["mill_sack"])
    lines = advance("132/104")
    assert lines[:4] == [
        "132, day 102 to 132, day 104 (2 days). The party is at Mill.",
        "Passed, nearest first:",
        f"  day 104  ends  Conquest of Asterland by Brann  here  {ids['war']}",
        "  Mill belongs to Brann"]
    assert f"  day 104  Move of the court of Brann to Mill  here  {ids['court']}" in lines
    assert "held by Brann" in _now(folder)
    assert advance("+1") == ["132, day 104 to 132, day 105 (1 day). The party is at Mill.",
                             "Nothing has passed.", "Does not fit: nothing."]
    # The ends of two kingdoms and of Wick, in 150, come within ten years.
    assert advance("140/360")[-2] == ("Now within 10 years: 3 more events "
                                      f"(campaign forecast {folder} --until 150/360).")
    assert _files(build) == before


def test_one_long_step_equals_several_short_ones(built: Built, tmp_path: Path) -> None:
    steps = {"one": ("+21",), "three": ("+7", "+7", "+7"), "day": ("132/95", "132/102"),
             "year": ("+360",), "months": ("+30",) * 12}
    folders = {name: _begin(built, tmp_path / name, place="n2") for name in steps}
    for name, folder in folders.items():
        for step in steps[name]:
            assert _run("advance", folder, step) == 0
    files = {name: _files(folder) for name, folder in folders.items()}
    assert files["one"] == files["three"] == files["day"]
    assert files["year"] == files["months"]
    # A present set back by hand goes over the same days again.
    path = folders["one"] / "campaign.json"
    data = path.read_text(encoding="utf-8")
    assert data.count('"day": 102') == 1
    path.write_text(data.replace('"day": 102', '"day": 90'), encoding="utf-8")
    assert _run("advance", folders["one"], "+12") == 0
    assert _files(folders["one"]) == files["one"]


def test_the_last_day_of_the_century_and_a_town_left_empty(built: Built, tmp_path: Path) -> None:
    folder = _begin(built, tmp_path / "c", place="n1", date="191/1")
    assert "The build ends with the year 200.\n" in _now(folder)
    # No event says why Nettle passed to Brann: it has on the last day of its century.
    assert _run("advance", folder, "200/359") == 0 and "held by Asterland" in _now(folder)
    assert _run("advance", folder, "+1") == 0 and "held by Brann" in _now(folder)
    # The party's town may die while time goes on.
    folder = _begin(built, tmp_path / "w", place="w1", date="140/1")
    assert _run("advance", folder, "151/1") == 0
    assert _sections(folder)["Here"].startswith(
        "Nobody lives in Wick now. The nearest town is Hollow, 1")


def test_forecast_lists_what_is_to_come(built: Built, tmp_path: Path,
                                        capsys: pytest.CaptureFixture[str]) -> None:
    build, ids = built
    folder = _begin(built, tmp_path / "c", place="n2")
    files, before = _files(folder), _files(build)

    def forecast(*words: object) -> list[str]:
        capsys.readouterr()
        assert _run("forecast", folder, *words) == 0
        return [re.sub(r"  +", "  ", line) for line in capsys.readouterr().out.splitlines()]

    year = forecast()
    assert re.fullmatch(r"To come, from 132, day 81 to 133, day 81: \d+ events\.", year[0])
    dates = [tuple(map(int, re.findall(r"\d+", line)[:2])) for line in year[1:]]
    assert dates == sorted(dates) and len(dates) > 30
    assert ("  132, day 98  conquest  War of Brann on Asterland, until day 104  here  "
            f"{ids['war']}") in year  # a day of the build
    fall, heir = (next(line for line in year if ids[name] in line) for name in ("fall", "heir"))
    assert "(drawn)  house fell  Fall of House Aster in Asterland  222 km" in fall
    assert year.index(heir) == year.index(fall) + 1  # on one day the cause comes first
    near = forecast("--km", 100)
    assert near[0].startswith("To come within 100 km of the party, from 132, day 81 to ")
    assert set(near[1:]) == {line for line in year[1:] if "  here  " in line or "  83 km" in line}
    # Beyond ten years an event reads as the build has it.
    assert forecast("--until", "160/1")[-1] == (
        f"  about 150  abandoned  Abandonment of Wick  193 km  {ids['left']}")
    assert _files(folder) == files and _files(build) == before


@pytest.mark.parametrize(("words", "message"), [
    (("advance", "+0"), "The present only moves forward: it is 132, day 81."),
    (("advance", "132/81"), "The present only moves forward"),
    (("advance", "132/80"), "The present only moves forward"),
    (("advance", "201/1"), "The build ends with the year 200."),
    (("advance", "+30000"), "The build ends with the year 200."),
    (("advance", "21"), "Write +21 for days"),
    (("advance", "133/400"), "Day 400 is not a day of the year."),
    (("advance", "soon"), "A date is written YEAR or YEAR/DAY"),
    (("forecast", "--until", "132/81"), "132/81 is not ahead: it is 132, day 81."),
    (("forecast", "--until", "140"), "A campaign's date has a day: 140/81."),
    (("forecast", "--until", "201/1"), "The build ends with the year 200."),
    (("forecast", "--cancel", "war", "--km", "5"), "--until and --km belong to the list"),
    (("forecast", "--shift", "war", "132/81"), "what is to come begins after 132, day 81"),
    (("forecast", "--shift", "war", "-17"), "what is to come begins after 132, day 81"),
    (("forecast", "--shift", "war", "201/1"), "and ends with 200, day 360."),
    (("forecast", "--shift", "war", "200/358"), "goes with it and would begin on 201, day "),
    (("forecast", "--shift", "war", "20"), "Write +20 or -20 for days"),
    (("forecast", "--shift", "war", "133"), "or a date with its day, such as 133/81."),
    (("forecast", "--shift", "war", "133/400"), "Day 400 is not a day of the year."),
    (("forecast", "--shift", "client", "+20"),
     "began on 110, day "),
    (("forecast", "--cancel", "client"), "what has begun is no longer forecast."),
    (("forecast", "--cancel", "dry"), "began on 95; what has begun is no longer forecast."),
    (("forecast", "--cancel", "event-0000000000zz"),
     "event-0000000000zz is no event of the build from the campaign's century on."),
    (("forecast", "--cancel", "Mill"), "must be"),
    (("forecast", "--restore", "war"), "has not been shifted or cancelled."),
    (("forecast", "--restore", "event-0000000000zz"), "is no event of the build"),
])
def test_a_refused_step_changes_nothing(
        built: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str],
        words: tuple[str, ...], message: str) -> None:
    folder = _begin(built, tmp_path / "c")
    files = _files(folder)
    capsys.readouterr()
    assert _run(words[0], folder, *(built[1].get(word, word) for word in words[1:])) == 1
    said = capsys.readouterr()
    assert message in said.err and said.err.count("\n") == 1 and not said.out
    assert _files(folder) == files


def _forecast(folder: Path, capsys: pytest.CaptureFixture[str], *words: object) -> list[str]:
    """What the forecast lists or a change of it says, without the path of the page."""
    capsys.readouterr()
    assert _run("forecast", folder, *words) == 0
    lines = [re.sub(r"  +", "  ", line) for line in capsys.readouterr().out.splitlines()]
    return [line for line in lines if not line.startswith("The world now: ")]


def test_the_siege_comes_twenty_days_later(built: Built, tmp_path: Path,
                                           capsys: pytest.CaptureFixture[str]) -> None:
    build, ids = built
    before = _files(build)
    folder = _begin(built, tmp_path / "c", date="132/96", place="n2")
    plain, files = tmp_path / "plain", _files(folder)
    shutil.copytree(folder, plain)
    assert _forecast(folder, capsys, "--shift", ids["war"], "+20") == [
        "War of Brann on Asterland: from 132, day 98 to 132, day 118.",
        "Moved with it:",
        f"  132, day 121  sack  Sack of Mill  here  {ids['mill_sack']}",
        f"  132, day 124  court moved  Move of the court of Brann to Mill  here  {ids['court']}",
        "Does not fit: nothing."]
    line, = (folder / "forecast.jsonl").read_text(encoding="utf-8").splitlines()
    Draft202012Validator(SCHEMA).validate(json.loads(line))  # pyright: ignore[reportUnknownMemberType]
    assert line == (f'{{"event":"{ids["war"]}",'
                    '"start":{"day":118,"precision":"day","year":132}}')
    assert _sections(folder)["In the next 30 days"].startswith(
        "- day 118 (shifted): War of Brann on Asterland, until day 124; here.\n"
        "  - day 121: Sack of Mill\n")
    moved = _files(folder)
    # Any command writes the same page of the same campaign, and the way back is whole.
    assert _run("place", folder, ids["n2"]) == 0 and _files(folder) == moved
    assert _forecast(folder, capsys, "--restore", ids["war"])[0] == (
        "War of Brann on Asterland: from 132, day 118 to 132, day 98.")
    assert _files(folder) == files
    assert _forecast(folder, capsys, "--shift", ids["war"], "132/118") and _files(folder) == moved
    # Ten days on the town has fallen in the build and not in the campaign.
    _advance(plain, "+10", capsys)
    _advance(folder, "+10", capsys)
    assert "held by Brann" in _now(plain) and "held by Asterland" in _now(folder)
    ahead = _forecast(folder, capsys)
    assert ("  132, day 118 (shifted)  conquest  War of Brann on Asterland, until day 124  here  "
            f"{ids['war']}") in ahead
    assert "Under way\n\n- War" not in _now(folder)
    passed = _advance(folder, "+12", capsys)
    assert f"  day 118  begins, until day 124  War of Brann on Asterland  here  {ids['war']}" \
        in passed
    assert "- War of Brann on Asterland: day 1; 222 km away.\n" in _sections(folder)["Under way"]
    assert _run("forecast", folder, "--shift", ids["war"], "+20") == 1
    assert "began on 132, day 118; what has begun is no longer forecast." in capsys.readouterr().err
    passed = _advance(folder, "+6", capsys)
    assert f"  day 124  ends  Conquest of Asterland by Brann  here  {ids['war']}" in passed
    assert "held by Brann" in _now(folder)
    assert not any(ids["war"] in line for line in _forecast(folder, capsys))
    assert _files(build) == before


def test_steps_add_up_after_a_change_too(built: Built, tmp_path: Path,
                                         capsys: pytest.CaptureFixture[str]) -> None:
    _, ids = built
    fall = re.search(r"day (\d+) \(drawn\)", next(line for line in _forecast(
        _begin(built, tmp_path / "look"), capsys) if ids["fall"] in line))
    assert fall is not None
    changes: tuple[tuple[object, ...], ...] = (
        ("--shift", ids["war"], "132/86"), ("--shift", ids["fall"], "132/90"),
        ("--shift", ids["mill_sack"], "+4"), ("--cancel", ids["court"]))
    folders = [_begin(built, tmp_path / name, place="n2") for name in ("one", "three")]
    for folder, order in zip(folders, (changes, changes[:2] + changes[:1:-1]), strict=True):
        for change in order:
            _forecast(folder, capsys, *change)
    assert _files(folders[0]) == _files(folders[1])
    _advance(folders[0], "+21", capsys)
    for _ in range(3):
        _advance(folders[1], "+7", capsys)
    assert _files(folders[0]) == _files(folders[1])
    # The house that followed the fallen one on its day still does, by a line of its own.
    assert _kept(folders[0])[ids["heir"]] == {"year": 132, "day": 90, "precision": "day"}


def test_a_cancelled_event_stands_nowhere(built: Built, tmp_path: Path,
                                          capsys: pytest.CaptureFixture[str]) -> None:
    _, ids = built
    folder = _begin(built, tmp_path / "c", place="n2")
    files = _files(folder)
    said = _forecast(folder, capsys, "--cancel", ids["war"])
    misfit = ("day 200: Move of the court of Asterland to Silverford: it follows from War of "
              "Brann on Asterland, which no longer happens.")
    assert said == [
        "War of Brann on Asterland: left out.", "Left out with it:",
        f"  132, day 101  sack  Sack of Mill  here  {ids['mill_sack']}",
        f"  132, day 104  court moved  Move of the court of Brann to Mill  here  {ids['court']}",
        "Does not fit:", f"  {misfit}"]
    cancelled = _files(folder)
    assert (folder / "forecast.jsonl").read_text(encoding="utf-8") == (
        f'{{"cancelled":true,"event":"{ids["war"]}"}}\n')
    assert _now(folder).endswith(f"\n\n## Does not fit (secret)\n\n- {misfit}\n")
    assert "War" not in _now(folder).partition("## Does not fit")[0]
    for change, what in ((("--shift", ids["mill_sack"], "+5"), f"{ids['mill_sack']} is out because "
                          f"{ids['war']} is cancelled; restore that first."),
                         (("--restore", ids["court"]), f"because {ids['war']} is cancelled")):
        capsys.readouterr()
        assert _run("forecast", folder, *change) == 1
        error = capsys.readouterr().err
        assert what in error and error.count("\n") == 1 and _files(folder) == cancelled
    # What was cancelled by itself before goes with the war as well.
    other = _begin(built, tmp_path / "both", place="n2")
    for name in ("court", "war"):
        _forecast(other, capsys, "--cancel", ids[name])
    assert _files(other) == cancelled
    # Each change and each step tells of everything that is still ahead and does not fit.
    said = _forecast(folder, capsys, "--cancel", ids["rise"])
    assert said[0] == "Rise of Gorm: left out." and said[-2:] == ["Does not fit:", f"  {misfit}"]
    assert {line.split()[-1] for line in said[2:-2]} == {
        ids[name] for name in ("first", "parted", "gorm_raid")}
    lines = _advance(folder, "+30", capsys)
    assert lines[-2:] == ["Does not fit:", f"  {misfit}"]
    assert not any("War" in line or "Sack" in line for line in lines[:-2])
    assert "held by Asterland" in _now(folder)
    _forecast(folder, capsys, "--restore", ids["rise"])
    assert _advance(folder, "132/200", capsys)[-1] == "Does not fit: nothing."
    assert "Does not fit" not in _now(folder)
    # On the way the war's day has passed: it cannot be put back there, but on a new day.
    assert _run("forecast", folder, "--restore", ids["war"]) == 1
    assert (f"{ids['war']} would begin on 132, day 98, which has passed; give it a new day with "
            "--shift.\n") in capsys.readouterr().err
    assert _forecast(folder, capsys, "--shift", ids["war"], "+200") == [
        "War of Brann on Asterland: back on 132, day 298.", "Back with it:",
        f"  132, day 301  sack  Sack of Mill  here  {ids['mill_sack']}",
        f"  132, day 304  court moved  Move of the court of Brann to Mill  here  {ids['court']}",
        "Does not fit: nothing."]
    folder = _begin(built, tmp_path / "again", place="n2")
    _forecast(folder, capsys, "--cancel", ids["war"])
    assert _forecast(folder, capsys, "--restore", ids["war"])[:3] == [
        "War of Brann on Asterland: back on 132, day 98.", "Back with it:",
        f"  132, day 101  sack  Sack of Mill  here  {ids['mill_sack']}"]
    assert _files(folder) == files


def test_a_change_reaches_over_the_turn_of_a_century(
        long: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _, ids = long
    folder = _begin(long, tmp_path / "c", date="139/45", place="n1")
    # Fen is founded sixty-two years later, in the next century ...
    assert _forecast(folder, capsys, "--shift", ids["fd_fen"], "201/50")[0] == (
        "Founding of Fen: from 139, day 50 to 201, day 50.")
    # ... and what the next century brings comes in this one.
    _forecast(folder, capsys, "--shift", ids["unrest_201"], "139/50")
    assert "\n- day 50 (shifted): Unrest in Hollow; " in _now(folder)
    assert f"  139, day 50 (shifted)  unrest  Unrest in Hollow  109 km  {ids['unrest_201']}" in \
        _forecast(folder, capsys)
    assert _run("forecast", folder, "--cancel", ids["unrest_200"]) == 0
    assert any(ids["unrest_201"] in line for line in _advance(folder, "+5", capsys))
    _advance(folder, "201/49", capsys)
    assert _run("place", folder, ids["fen"]) == 1
    assert "No town" in capsys.readouterr().err
    assert ids["unrest_200"] not in "".join(_advance(folder, "+1", capsys))
    assert _run("place", folder, ids["fen"]) == 0
    assert "Fen is a town of about 900 people. It is held by Asterland" in _now(folder)


def test_a_day_kept_from_a_step_taken_back_is_no_shift(
        built: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _, ids = built
    folder = _begin(built, tmp_path / "c", place="c1")
    before = _forecast(folder, capsys)
    path, data = folder / "campaign.json", (folder / "campaign.json").read_bytes()
    _advance(folder, "133/81", capsys)
    assert {ids["fall"], ids["heir"]} <= _kept(folder).keys()
    path.write_bytes(data)
    assert _forecast(folder, capsys) == before and any("(drawn)" in line for line in before)
    assert _run("forecast", folder, "--restore", ids["fall"]) == 1
    assert "has not been shifted or cancelled." in capsys.readouterr().err
    # What goes with an event still goes with it.
    said = _forecast(folder, capsys, "--shift", ids["fall"], "134/10")
    assert said[1] == "Moved with it:" and ids["heir"] in said[2] and "134, day 10" in said[2]
    assert ids["heir"] not in _kept(folder)
    marked = [line for line in _forecast(folder, capsys, "--until", "135/1") if "(shifted)" in line]
    assert {line.split()[-1] for line in marked} == {ids["fall"], ids["heir"]}
    # Also back, when the present has passed both days before it is set back.
    _advance(folder, "134/11", capsys)
    path.write_bytes(data)
    _forecast(folder, capsys, "--restore", ids["fall"])
    assert _forecast(folder, capsys) == before


def test_the_order_of_the_rows_in_the_files_is_nothing(
        built: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str],
        monkeypatch: pytest.MonkeyPatch) -> None:
    _, ids = built

    def play(name: str) -> tuple[dict[str, str], list[str]]:
        folder = _begin(built, tmp_path / name, place="n2")
        said = [line for words in (("--shift", ids["war"], "+197"), ("--cancel", ids["rise"]))
                for line in _forecast(folder, capsys, *words)]
        return _files(folder), said + _advance(folder, "+250", capsys)[:-2] + [_now(folder)]

    def mixed[R](rows: tuple[R, ...]) -> tuple[R, ...]:
        return tuple(random.Random(3).sample(rows, len(rows)))

    def rows(build: HistoryBuild, year: int, *, events: bool = True
             ) -> tuple[tuple[Entity, ...], tuple[Event, ...], tuple[Fact, ...]]:
        entities, happened, facts = read_rows(build, year, events=events)
        return mixed(entities), mixed(happened), mixed(facts)

    def lasting(build: HistoryBuild, year: int) -> tuple[Event, ...]:
        return mixed(read_lasting_events(build, year))

    plain = play("plain")
    monkeypatch.setattr(reading, "read_rows", rows)
    monkeypatch.setattr(reading, "read_lasting_events", lasting)
    assert play("mixed") == plain


def test_new_keeps_the_homes_and_the_party(built: Built, tmp_path: Path) -> None:
    _, ids = built
    folder = tmp_path / "c"
    assert _run("new", built[0], "--output", folder, "--date", "165/1", "--lon", 20, "--lat", 33,
                "--home", ids["h"], "--home", ids["n1"], "--kingdom", ids["a"],
                "--faith", ids["way"], "--people", "people-lowlanders",
                "--order", ids["cult"]) == 0
    value = _campaign(folder)
    assert value["home"] == [ids["h"], ids["n1"]]
    assert value["party"] == {"people": "people-lowlanders", "faith": ids["way"],
                              "kingdom": ids["a"], "orders": [ids["cult"]]}
    assert len(value["secret"]) == 64  # drawn when none is given


@pytest.mark.parametrize(("words", "message"), [
    (("--date", "132", "--place", "h"), "A campaign's date has a day: 132/81."),
    (("--date", "132/361", "--place", "h"), "Day 361 is not a day of the year."),
    (("--date", "100/81", "--place", "h"), "plays in the years 101 to 200"),
    (("--date", "201/1", "--place", "h"), "plays in the years 101 to 200"),
    (("--date", "132/81", "--place", "w1"), "stands in 132, on day 81"),
    (("--date", "132/81", "--place", "h", "--home", "w1"), "stands in 132, on day 81"),
    (("--date", "132/81", "--place", "a"), "The party's place is a town, not kingdom-"),
    (("--date", "132/81", "--lon", "10", "--lat", "30"), "needs a home town (--home)"),
    (("--date", "132/81", "--lon", "10", "--home", "h"), "a town or as --lon and --lat"),
    (("--date", "132/81"), "a town or as --lon and --lat"),
    (("--date", "132/81", "--place", "h", "--kingdom", "kingdom-0000000000zz"),
     "kingdom-0000000000zz is not in the build."),
    (("--date", "132/81", "--place", "h", "--secret", "5a"), "at least 32 hexadecimal digits"),
])
def test_new_refuses_with_one_line_and_writes_nothing(
        built: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str],
        words: tuple[str, ...], message: str) -> None:
    build, ids = built
    folder = tmp_path / "c"
    assert _run("new", build, "--output", folder, *(ids.get(word, word) for word in words)) == 1
    said = capsys.readouterr()
    assert message in said.err and said.err.count("\n") == 1 and not said.out
    assert not folder.exists()


def test_a_campaign_is_refused_without_its_folder_or_build(
        built: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    build, ids = built
    folder = _begin(built, tmp_path / "c")
    files = _files(folder)

    def refused(message: str, *words: object) -> None:
        capsys.readouterr()
        assert _run(*words) == 1
        said = capsys.readouterr().err
        assert message in said and said.count("\n") == 1

    refused("already exists", "new", build, "--output", folder, "--date", "132/81", "--place",
            ids["h"])
    refused("is not a campaign: it has no campaign.json", "place", tmp_path, ids["h"])
    refused("stands in 132, on day 81", "place", folder, ids["w1"])
    refused("lies inside the build", "new", build, "--output", build / "camp", "--date", "132/81",
            "--place", ids["h"])
    assert not (build / "camp").exists()
    (folder / "forecast.jsonl").write_text('{"event":"event-1"}\n', encoding="utf-8")
    refused("forecast.jsonl:1: a line needs the keys", "advance", folder, "+7")
    line = {"event": ids["war"], "start": {"year": 132, "day": 361, "precision": "day"}}
    for wrong_line, message in (
            (line, f"forecast.jsonl: {ids['war']} is no event of the build on a day it has."),
            ({**line, "event": "event-0000000000zz"}, "event-0000000000zz is no event"),
            ({"event": ids["war"], "cancelled": False}, "cancelled is true, or the line is"),
            ({**line, "cancelled": True}, "forecast.jsonl:1: a line needs the keys")):
        (folder / "forecast.jsonl").write_text(json.dumps(wrong_line) + "\n", encoding="utf-8")
        refused(message, "advance", folder, "+7")
    (folder / "forecast.jsonl").unlink()
    refused("it has no forecast.jsonl", "place", folder, ids["n2"])
    (folder / "forecast.jsonl").write_bytes(b"")
    assert _files(folder) == files
    path = folder / "campaign.json"
    value = json.loads(path.read_text(encoding="utf-8"))
    wrong: tuple[tuple[dict[str, Any], str], ...] = (
        ({"build_sha256": "0" * 64}, "begin a new campaign"),
        ({"present": {"year": 132, "day": 80, "precision": "day"}},
         "no earlier than the day it began"),
        ({"present": {"year": 201, "day": 1, "precision": "day"}},
         "campaign.json: A campaign on this build plays in the years 101 to 200, after its "
         "first century, on days 1 to 360, not on 201, day 1."),
        ({"present": {"year": 132, "day": 361, "precision": "day"}}, "not on 132, day 361."),
        ({"began": {"year": 100, "day": 1, "precision": "day"}}, "not on 100, day 1."),
        ({"began": {"year": 132, "precision": "year"}}, "began needs the keys"),
        ({"place": {"lon": 10}}, "place needs the keys"),
        ({"frozen": []}, "a campaign needs the keys"),
        ({"schema": "history-campaign-v2"}, "not 'history-campaign-v1'"))
    for change, message in wrong:
        path.write_text(json.dumps({**value, **change}), encoding="utf-8")
        refused(message, "place", folder, ids["h"])
        assert _now(folder) and _files(folder)["now.md"] == files["now.md"]


@pytest.mark.parametrize("held", ["forecast.jsonl", "campaign.json", "now.md"])
def test_a_write_that_fails_leaves_the_folder_as_it_was(
        built: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str],
        monkeypatch: pytest.MonkeyPatch, held: str) -> None:
    build, ids = built
    folder = _begin(built, tmp_path / "c")
    files = _files(folder)
    replace = os.replace

    def refuse(source: Path, target: Path) -> None:
        """As Windows does while another program holds the target open."""
        if target.name == held:
            raise PermissionError(f"Access is denied: {target}")
        replace(source, target)

    commands: tuple[tuple[object, ...], ...] = (
        ("advance", folder, "+30"), ("place", folder, ids["n2"]),
        ("forecast", folder, "--shift", ids["war"], "+20"),
        ("new", build, "--output", tmp_path / "table" / "d", "--date", "132/81", "--place",
         ids["h"]))
    capsys.readouterr()
    monkeypatch.setattr(os, "replace", refuse)
    for words in commands:
        assert _run(*words) == 1
        said = capsys.readouterr()
        assert "Access is denied" in said.err and said.err.count("\n") == 1 and not said.out
        assert [path.name for path in tmp_path.iterdir()] == ["c"] and _files(folder) == files
    monkeypatch.undo()
    assert _run(*commands[0]) == 0 and _files(folder) != files
