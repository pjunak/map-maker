"""What the pages, the search, knowledge, the map and the player version of a campaign say
(LW-G0), on the written history of ``history_campaign_world.py``."""

import json
import random
import re
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from random import Random

import numpy as np
import pytest
from history_campaign_world import days as lasting
from history_campaign_world import make_campaign_world, make_long_world, on
from history_knowledge_world import TOWNS, World, write_planet, write_world
from numpy.typing import NDArray

from map_maker.cli import main
from map_maker.history.adapters.build_files import (
    HistoryBuild,
    read_lasting_events,
    read_rows,
)
from map_maker.history.adapters.overlays import CampaignOverlays, OverlayPlanet, PlayerOverlays
from map_maker.history.application import reading
from map_maker.history.application.knowledge import export_campaign, open_played, party_of
from map_maker.history.application.pages import write_build_pages
from map_maker.history.application.reading import play
from map_maker.history.domain.ids import key_number
from map_maker.history.domain.names import NameRow
from map_maker.history.domain.record import Effect, Entity, Event, EventKind, Fact, Lever
from map_maker.history.domain.state import Snapshot, Table
from map_maker.history.pipeline.player import player_map, select
from map_maker.terrain.adapters.map_overlays import Areas, Points

SECRET = "5a" * 32


class Built:
    """A build of a written history, with the commands of a campaign on it."""

    def __init__(self, world: World, folder: Path, years: tuple[int, ...] = (100, 200)) -> None:
        self.world = world
        self.ids = {name: str(identity) for name, identity in world.ids.items()}
        self.path = write_world(world, folder / "vale.history",
                                write_planet(world, folder / "planet"), years)

    def begin(self, folder: Path, date: str, *more: object, place: str = "h") -> Path:
        run("campaign", "new", self.path, "--output", folder, "--date", date, "--place",
            self.ids[place], "--secret", SECRET, *more)
        return folder

    def page(self, folder: Path, name: str) -> str:
        kind, key = self.ids[name].split("-", 1)
        return (folder / "pages" / kind / f"{key}.md").read_text(encoding="utf-8")


def run(*words: object, fails: bool = False) -> None:
    assert main(["history", *map(str, words)]) == int(fails)


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> Built:
    return Built(make_campaign_world(), tmp_path_factory.mktemp("readers"))


@pytest.fixture(scope="module")
def long(tmp_path_factory: pytest.TempPathFactory) -> Built:
    return Built(make_long_world(), tmp_path_factory.mktemp("long"), (100, 200, 300))


def _files(folder: Path) -> dict[str, str]:
    return {path.relative_to(folder).as_posix(): sha256(path.read_bytes()).hexdigest()
            for path in sorted(folder.rglob("*")) if path.is_file()}


def of_the_homes(folder: Path) -> dict[str, bytes]:
    """What a players' version says that its homes know, without what the party was told and saw:
    the files that hold nothing else, the pages before that section and those tables."""
    found: dict[str, bytes] = {}
    for path in sorted(folder.rglob("*")):
        name = path.relative_to(folder).as_posix()
        if name.startswith("centuries/") or name in ("names.jsonl", "calendars.json"):
            found[name] = path.read_bytes() if path.is_file() else b""
        elif path.suffix == ".md" and path.name not in ("index.md", "journal.md", "before.md"):
            page = path.read_bytes().partition(b"\n## What you have learned\n")[0]
            if b"/ [What you have learned](../journal.md)" not in page:
                found[name] = page
    for name, tables in (("present/state.npz", ("place.", "kingdom.")),
                         ("map/known.npz", ("planet.known",))):
        with np.load(folder / name) as data:
            found |= {f"{name}:{table}": data[table].tobytes() for table in data.files
                      if table.startswith(tables)}
    return found


def _holder(page: str) -> str | None:
    """The kingdom a town's page says it belongs to."""
    row = re.search(r"^\| Belongs to \| \[?([^\](|]+)", page, re.MULTILINE)
    return row and row[1].strip()


def _found(capsys: pytest.CaptureFixture[str], *words: object) -> list[list[str]]:
    capsys.readouterr()
    run("find", *words)
    return [line.split("\t") for line in capsys.readouterr().out.splitlines()[:-1]]


def _held(capsys: pytest.CaptureFixture[str], folder: Path, town: str, year: int
          ) -> list[tuple[str, str]]:
    """Who held a town in a year by the search, with the days."""
    return [(row[3].split(": ")[1], row[4])
            for row in _found(capsys, folder, "--at", year, "--linked", town)
            if row[0] == town and row[1] == "belongs_to"]


def test_the_siege_on_pages_and_in_the_search(built: Built, tmp_path: Path,
                                              capsys: pytest.CaptureFixture[str]) -> None:
    folder, mill = built.begin(tmp_path / "game", "132/96"), built.ids["n2"]
    run("campaign", "forecast", folder, "--shift", built.ids["war"], "+20")
    run("campaign", "advance", folder, "+10")
    capsys.readouterr()
    run("campaign", "forecast", folder, "--until", "132/118")  # the war breaks out that day
    line, = (line for line in capsys.readouterr().out.splitlines() if built.ids["war"] in line)
    assert "118" in line and "(shifted)" in line
    run("pages", folder)
    assert _holder(built.page(folder, "n2")) == "Asterland"
    assert _held(capsys, folder, mill, 132) == [("Asterland", "from 32")]
    assert [end for name, end in _held(capsys, built.path, mill, 132) if name == "Brann"] == [
        "from 132, day 104"]
    run("campaign", "advance", folder, "+18")
    run("pages", folder)
    assert _holder(built.page(folder, "n2")) == "Brann"
    assert _held(capsys, folder, mill, 132) == [
        ("Asterland", "from 32 until 132, day 124"), ("Brann", "from 132, day 124")]
    capsys.readouterr()
    run("campaign", "forecast", folder)
    assert built.ids["war"] not in capsys.readouterr().out


@pytest.mark.parametrize("shifted", [False, True])
def test_one_long_step_gives_the_pages_of_three_short_ones(built: Built, tmp_path: Path,
                                                           shifted: bool) -> None:
    folders: list[Path] = []
    for steps in ((21,), (7, 7, 7)):
        folder = built.begin(tmp_path / str(len(steps)) / "game", "132/81")
        if shifted:
            run("campaign", "forecast", folder, "--shift", built.ids["war"], "-10")
        for days in steps:
            run("campaign", "advance", folder, f"+{days}")
            run("pages", folder)
        folders.append(folder)
    first, second = map(_files, folders)
    assert first == second
    assert sum(name.startswith("pages/") for name in first) > 100


def test_nothing_ahead_is_on_a_page_or_found(built: Built, tmp_path: Path,
                                             capsys: pytest.CaptureFixture[str]) -> None:
    folder = built.begin(tmp_path / "game", "132/100")
    run("pages", folder)
    pages = {path: path.read_text(encoding="utf-8") for path in (folder / "pages").rglob("*.md")}
    for word in ("Gorm", "Wick", "135", "day 104", "conquered", "Conquest of", "Fates"):
        assert [path for path, text in pages.items() if word in text] == []
    war = built.page(folder, "war")
    assert 'War of Brann on Asterland' in war and "| Until | still under way |" in war
    assert "| Lasted |" not in war and "| Kind | war |" in war
    assert re.search(r"made war on|War broke out between", war)
    for word in ("Gorm", "Wick", "conquest"):
        assert _found(capsys, folder, word) == []
    (_, _, title, *_rest), = _found(capsys, folder, "--kind", "conquest")
    assert title == "War of Brann on Asterland"
    # What was over before the campaign began has the date of the build, and what the search
    # calls by a year has none of the days drawn for it.
    assert _found(capsys, folder, "--linked", built.ids["client"], "--kind", "kingdom")
    assert "| When | in the 2nd century, about 110" in built.page(folder, "client")
    # Once the war is over its own words come back.
    run("campaign", "advance", folder, "+4")
    run("pages", folder)
    assert "Conquest of Asterland by Brann" in built.page(folder, "war")
    run("find", folder, "--at", 133, fails=True)
    assert "133 is ahead: it is 132, day 104." in capsys.readouterr().err


def test_how_a_war_ends_shows_once_it_is_over(long: Built, tmp_path: Path) -> None:
    """The war of 139 ends with the defender giving in; until then its page has the kind, the
    title and the sentence of any war under way."""
    folder = long.begin(tmp_path / "game", "139/101")
    kinds: list[str] = []
    for step in ("139/102", "140/1"):
        run("campaign", "advance", folder, step)
        run("pages", folder)
        page = long.page(folder, "bent")
        kinds += re.findall(r'^kind: "(.+)"$', page, re.MULTILINE)
        assert ("still under way" in page) == (step == "139/102")
        assert ("War of" in page) == (step == "139/102")
    assert kinds == ["conquest", "yielded"]


def test_a_name_given_later_is_not_found(tmp_path: Path, capsys: pytest.CaptureFixture[str]
                                        ) -> None:
    world = make_campaign_world()
    assert world.scenario is not None
    world.scenario = replace(world.scenario, names=(
        *world.scenario.names, NameRow(world.ids["h"], "Doomhollow", start=140)))
    late = Built(world, tmp_path)
    folder = late.begin(tmp_path / "game", "132/100")
    assert _found(capsys, folder, "Hollow") and not _found(capsys, folder, "Doomhollow")
    run("campaign", "advance", folder, "140/1")
    assert _found(capsys, folder, "Doomhollow")


def test_a_cancelled_kingdom_is_nowhere(built: Built, tmp_path: Path,
                                        capsys: pytest.CaptureFixture[str]) -> None:
    folder = built.begin(tmp_path / "game", "132/100")
    run("campaign", "forecast", folder, "--cancel", built.ids["rise"])
    run("campaign", "advance", folder, "145/1")
    run("pages", folder)
    assert not (folder / "pages/kingdom" / f"{built.ids['g'].split('-', 1)[1]}.md").exists()
    assert "Gorm" not in "".join(path.read_text(encoding="utf-8")
                                 for path in (folder / "pages").rglob("*.md"))
    assert _found(capsys, folder, "Gorm") == []
    assert "Wick" in built.page(folder, "w1")


def test_a_change_without_an_event_is_seen_on_the_last_day(built: Built, tmp_path: Path) -> None:
    folder = built.begin(tmp_path / "game", "199/300")
    for day, holder in ((359, "Asterland"), (360, "Brann")):
        run("campaign", "advance", folder, f"200/{day}")
        run("pages", folder, "--only", built.ids["n1"])
        assert _holder(built.page(folder, "n1")) == holder


def test_a_place_is_told_by_a_town_of_its_day(long: Built, tmp_path: Path,
                                              capsys: pytest.CaptureFixture[str]) -> None:
    folder = long.begin(tmp_path / "game", "139/45")
    run("campaign", "advance", folder, "139/70")
    run("pages", folder, "--only", "earthquake")
    for name, told in (("quake", False), ("again", True)):
        assert ("Fen" in long.page(folder, name)) == told
        title, = (row[2] for row in _found(capsys, folder, "--kind", "earthquake")
                  if row[0] == long.ids[name])
        assert ("Fen" in title) == told


def test_the_index_is_written_when_the_day_or_the_forecast_changes(
        built: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = built.begin(tmp_path / "game", "132/81")

    def written() -> bool:
        capsys.readouterr()
        run("find", folder, "Mill")
        return "index written" in capsys.readouterr().err

    assert [written(), written()] == [True, False]
    run("campaign", "place", folder, built.ids["c1"])
    assert not written()
    run("campaign", "forecast", folder, "--shift", built.ids["war"], "+20")
    assert [written(), written()] == [True, False]
    run("campaign", "advance", folder, "+1")
    assert written()


def test_know_takes_the_homes_and_the_date_of_the_campaign(
        built: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = built.begin(tmp_path / "game", "132/81")
    capsys.readouterr()
    run("know", built.path, built.ids["c1"], "--home", built.ids["h"], "--date", "132/81")
    before, answer = _files(built.path), capsys.readouterr().out
    capsys.readouterr()
    run("know", folder, built.ids["c1"])
    assert capsys.readouterr().out == answer != ""
    run("campaign", "place", folder, built.ids["f2"])  # what it knows comes from its homes
    capsys.readouterr()
    run("know", folder, built.ids["c1"])
    assert capsys.readouterr().out == answer
    for more in (("--home", built.ids["h"]), ("--date", "132/81")):
        run("know", folder, built.ids["c1"], *more, fails=True)
        assert "has its own homes and date" in capsys.readouterr().err
    run("know", folder, built.ids["g"], fails=True)  # it has not begun
    capsys.readouterr()
    run("know", folder / "campaign.json", built.ids["c1"], fails=True)
    assert "give its folder" in capsys.readouterr().err
    run("know", built.path, built.ids["c1"], fails=True)
    run("pages", folder)
    run("find", folder, "Mill")
    assert _files(built.path) == before


def test_pages_agree_over_the_turn_of_a_century(long: Built, tmp_path: Path) -> None:
    """The raid of 198 and the trouble of 200, moved past the last day of the century."""
    folder = long.begin(tmp_path / "game", "198/300")
    run("campaign", "forecast", folder, "--shift", long.ids["held"], "201/5")
    seen: list[bool] = []
    for date in ("200/400", "201/4", "201/5", "201/30"):
        run("campaign", "advance", folder, date)
        run("pages", folder)
        page = folder / "pages/event" / f"{long.ids['held'].split('-', 1)[1]}.md"
        seen.append(page.exists())
        if page.exists():
            assert "century: 300" in page.read_text(encoding="utf-8")
            assert ("turned back" in page.read_text(encoding="utf-8")) == (date == "201/30")
    assert seen == [False, False, True, True]


def test_now_md_links_to_the_pages_there_are(built: Built, tmp_path: Path) -> None:
    folder = built.begin(tmp_path / "game", "132/96")
    run("campaign", "forecast", folder, "--shift", built.ids["rise"], "140/51")
    links = re.compile(r"\[([^\]]+)\]\((pages/[^)]+)\)")
    first = (folder / "now.md").read_text(encoding="utf-8")
    assert links.findall(first) == []
    run("pages", folder)
    page = (folder / "now.md").read_text(encoding="utf-8")
    found = links.findall(page)
    hollow = ("Hollow", f"pages/town/{built.ids['h'].split('-', 1)[1]}.md")
    assert hollow in found and len(set(found)) > 3
    for name, path in found:
        assert f"\n# {name}\n" in (folder / path).read_text(encoding="utf-8")
    assert links.sub(r"\1", page) == first
    assert "it names Gorm, which begins only on" in page  # and has no page yet
    # The pages of another day are not the campaign's any more.
    run("campaign", "advance", folder, "+1")
    assert links.findall((folder / "now.md").read_text(encoding="utf-8")) == []
    run("pages", folder, "--only", built.ids["h"])
    assert set(links.findall((folder / "now.md").read_text(encoding="utf-8"))) == {hollow}


def test_now_md_looks_as_far_ahead_once_pages_are_written(long: Built, tmp_path: Path) -> None:
    folder = long.begin(tmp_path / "game", "198/350")
    first = (folder / "now.md").read_text(encoding="utf-8")
    assert "- 201, day " in first  # what the next century brings
    run("pages", folder, "--only", "deity")
    assert (folder / "now.md").read_text(encoding="utf-8") == first


def test_a_folder_never_holds_the_pages_of_two_days(built: Built, tmp_path: Path) -> None:
    folder = built.begin(tmp_path / "game", "132/100")

    def pages() -> dict[Path, str]:
        return {path: path.read_text(encoding="utf-8")
                for path in (folder / "pages").rglob("*.md")}

    run("pages", folder)
    whole = pages()
    assert all("as it stands on day 100 of 132" in text for text in whole.values())
    run("pages", folder, "--only", "town")
    assert pages() == whole  # the same day: the others stay, and what links to them
    run("campaign", "advance", folder, "+10")
    run("pages", folder, "--only", built.ids["h"], "--only", built.ids["n2"])
    part = pages()
    assert {path.stem for path in part} == {built.ids[name].split("-", 1)[1]
                                            for name in ("h", "n2")}
    assert all("as it stands on day 110 of 132" in text for text in part.values())
    run("pages", folder, "--only", "kingdom")  # the same day: links to the two towns
    for path, text in (more := pages()).items():
        for target in re.findall(r"\]\(([^)]+)\)", text):
            assert (path.parent / target).is_file(), (path, target)
    assert more.items() >= part.items() and f"../town/{built.ids['n2'].split('-', 1)[1]}.md" in \
        built.page(folder, "b")


def test_nothing_is_written_into_a_build_or_a_campaign(
        built: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = built.begin(tmp_path / "game", "132/100")
    other = built.begin(tmp_path / "other", "132/100")
    run("pages", other, "--only", "town")
    before = _files(built.path), _files(folder), _files(other)
    planet = built.world.planet
    for inside, whose in ((built.path / "pages", "build"), (other / "pages", "campaign"),
                          (folder / "party.player", "campaign"), (other, "campaign")):
        with pytest.raises(ValueError, match=f"belongs to the {whose}"):
            write_build_pages(folder, planet=planet, output=inside)
        with pytest.raises(ValueError, match=f"belongs to the {whose}"):
            export_campaign(folder, inside, planet=planet)
    capsys.readouterr()
    run("campaign", "export", folder, "--output", folder, fails=True)
    assert "may be deleted" not in capsys.readouterr().err
    assert (_files(built.path), _files(folder), _files(other)) == before
    assert write_build_pages(folder, planet=planet, output=tmp_path / "aside",
                             only=["town"]).files > 3


# The map


def _mapped(world: World) -> World:
    """The world with the columns the maps read, and with the land about Mill and Nettle
    B's by the end of the century in which both towns pass to B."""
    towns = np.array([node for name, node in world.nodes.items() if name in TOWNS])
    names = [name for name in world.nodes if name in TOWNS]
    nearest = np.argmax(world.planet.xyz @ world.planet.xyz[towns].T, axis=1)
    for year, snapshot in world.snapshots.items():
        tables = {name: dict(table.columns) for name, table in snapshot.tables.items()}
        kingdom, town, place = tables["kingdom"], tables["town"], tables["place"]
        count, size = len(kingdom["identity"]), len(town["identity"])
        kingdom |= {"power": np.arange(count, 0.0, -1.0), "heart": np.full(count, -1),
                    "crown": np.arange(count), "empire": np.zeros(count, bool)}
        town |= {"level": np.ones(size, np.int8), "seat": np.zeros(size, np.int8)}
        # A way that ends at no town, as real roads have: a node after the towns.
        road = tables["road"]
        road |= {"a": np.append(road["a"], [0, size]), "b": np.append(road["b"], [size, size - 1]),
                 "hours": np.append(road["hours"], [500.0, 500.0])}
        if year >= 200:
            passed = np.isin(nearest, [names.index("n1"), names.index("n2")])
            place["kingdom"] = np.where(passed & (place["kingdom"] >= 0), 1,
                                        place["kingdom"]).astype(np.int32)
        world.snapshots[year] = Snapshot(year, {n: Table(c) for n, c in tables.items()})
    return world


@pytest.fixture(scope="module")
def mapped(tmp_path_factory: pytest.TempPathFactory) -> Built:
    return Built(_mapped(make_campaign_world()), tmp_path_factory.mktemp("mapped"))


def _shown(world: World) -> OverlayPlanet:
    count = len(world.planet.land)
    return OverlayPlanet.of(world.planet.xyz, world.triangles, np.ones(count) * 1e9,
                            world.planet.land, world.planet.radius_km)


def _map(built: Built, folder: Path) -> CampaignOverlays:
    played = play(folder)
    return CampaignOverlays(folder, played.build.path, _shown(built.world),
                            present=played.present, rows=played.told()[0], names=played.names,
                            state=lambda: played.state(built.world.planet.xyz))


def _on_map(source: CampaignOverlays | PlayerOverlays, node: int) -> str | None:
    """The kingdom a map names at a node."""
    areas = source.overlays(source.years[0]).layers["kingdoms"]
    assert isinstance(areas, Areas)
    region = int(areas.region[node])
    return areas.names[region] if region >= 0 else None


def test_the_map_shows_the_day_the_town_falls(mapped: Built, tmp_path: Path) -> None:
    folder, world = mapped.begin(tmp_path / "game", "132/96"), mapped.world
    run("campaign", "forecast", folder, "--shift", mapped.ids["war"], "+20")
    before = _map(mapped, folder)
    assert before.years == (132, 132)
    assert "132, day 96" in before.caption(132)
    assert {"relations", "divided"}.isdisjoint(before.overlays(132).layers)
    seen: list[tuple[str | None, NDArray[np.int32], bool]] = []
    for day in (123, 124):
        run("campaign", "advance", folder, f"132/{day}")
        source = _map(mapped, folder)
        areas = source.overlays(132).layers["kingdoms"]
        assert isinstance(areas, Areas)
        towns = source.overlays(132).layers["capitals"]
        assert isinstance(towns, Points)
        seen.append((_on_map(source, world.nodes["n2"]), areas.region.copy(),
                     "Mill" in towns.names))
    assert [name for name, _, _ in seen] == ["Asterland", "Brann"]
    # The land about it passes with it, that about Nettle with Nettle.
    changed = np.flatnonzero(seen[0][1] != seen[1][1])
    assert len(changed) > 1 and set(changed) == _about(mapped, "n2")
    assert _on_map(_map(mapped, folder), world.nodes["n1"]) == "Asterland"


def _regions(built: Built, folder: Path) -> NDArray[np.int64]:
    return play(folder).state(built.world.planet.xyz).table("place")["kingdom"].astype(np.int64)


def _about(built: Built, town: str) -> set[int]:
    """The nodes of the first snapshot's land of A that lie nearest to a town of its towns."""
    world = built.world
    land = world.snapshots[100].table("place")["kingdom"]
    seats = {name: node for name, node in world.nodes.items() if name in TOWNS and land[node] == 0}
    near = np.argmax(world.planet.xyz @ world.planet.xyz[list(seats.values())].T, axis=1)
    return set(np.flatnonzero((land == 0) & (near == list(seats).index(town))).tolist())


def test_land_passes_with_its_town_or_never(mapped: Built, tmp_path: Path) -> None:
    """With the war cancelled no land passes from A to B but that about Nettle, which goes over
    without an event on the last day of the century."""
    folder, world = mapped.begin(tmp_path / "game", "132/96"), mapped.world
    first = _regions(mapped, folder)
    run("campaign", "forecast", folder, "--cancel", mapped.ids["war"])
    run("campaign", "advance", folder, "200/359")
    held = _regions(mapped, folder)
    assert (first[held != first] == 3).all()  # the empire's, which ends in 150
    assert held[world.nodes["n2"]] == first[world.nodes["n2"]] == 0
    run("campaign", "advance", folder, "200/360")
    last = _regions(mapped, folder)
    assert set(np.flatnonzero(last != held).tolist()) == _about(mapped, "n1")


def test_a_town_founded_since_is_on_the_map(mapped: Built, tmp_path: Path) -> None:
    folder = mapped.begin(tmp_path / "game", "132/96")
    seen: list[bool] = []
    for date in ("134/360", "136/1", "149/1", "151/1"):
        run("campaign", "advance", folder, date)
        points = _map(mapped, folder).overlays(0).layers["towns"]
        assert isinstance(points, Points)
        seen.append("Wick" in points.names)
    assert seen == [False, True, True, False]  # founded in 135, left in 150


def test_page_and_map_agree_over_the_turn_of_a_century(tmp_path: Path) -> None:
    """The war put off to the last days of the year 200, so that Mill falls in 201."""
    built = Built(_mapped(make_long_world()), tmp_path, (100, 200, 300))
    folder, node = built.begin(tmp_path / "game", "132/96"), built.world.nodes["n2"]
    run("campaign", "forecast", folder, "--shift", built.ids["war"], "200/398")
    seen: list[tuple[str | None, str | None, int]] = []
    before = _regions(built, folder)
    for date in ("200/397", "200/400", "201/3", "201/4", "202/1"):
        run("campaign", "advance", folder, date)
        run("pages", folder, "--only", built.ids["n2"])
        source = _map(built, folder)
        areas = source.overlays(0).layers["kingdoms"]
        assert isinstance(areas, Areas)
        around = (areas.region == 1) & (before == 0)  # A's land that is B's now
        around[list(_about(built, "n1"))] = False  # Nettle passes on the century's last day
        seen.append((_holder(built.page(folder, "n2")), _on_map(source, node),
                     int(around.sum())))
    assert [page for page, _, _ in seen] == ["Asterland"] * 3 + ["Brann"] * 2
    assert [shown for _, shown, _ in seen] == [page for page, _, _ in seen]
    assert [land > 0 for _, _, land in seen] == [False] * 3 + [True] * 2

def test_the_roads_join_the_same_places(mapped: Built, tmp_path: Path) -> None:
    """A town founded since and one left change the rows of the towns, by which roads name
    their ends."""
    world = mapped.world

    def ends(state: Snapshot) -> list[tuple[object, object, float]]:
        towns, road = state.table("town")["identity"].tolist(), state.table("road")
        a, b = ([towns[n] if n < len(towns) else "no town" for n in road[end].tolist()]
                for end in ("a", "b"))
        return list(zip(a, b, road["hours"].tolist(), strict=True))

    folder = mapped.begin(tmp_path / "game", "140/1")
    state = play(folder).state(world.planet.xyz)
    base = world.snapshots[100]
    assert state.table("town").rows == base.table("town").rows + 1  # Wick
    assert ends(state) == ends(base)
    assert sum(row[1] == "no town" for row in ends(state)) == 1


# One state for every reader


def _holders(source: CampaignOverlays | PlayerOverlays, nodes: dict[str, int]
             ) -> dict[str, str | None]:
    """The kingdom a map names at the node of every town it draws, by the names of both."""
    found = source.overlays(source.years[0])
    areas, towns = found.layers["kingdoms"], found.layers["towns"]
    assert isinstance(areas, Areas) and isinstance(towns, Points)
    return {name: areas.names[region] if (region := int(areas.region[nodes[name]])) >= 0 else None
            for name in towns.names if name}


def _mixed_rows(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every file of the build read in another order of its rows."""
    def mixed[R](rows: tuple[R, ...]) -> tuple[R, ...]:
        return tuple(random.Random(3).sample(rows, len(rows)))

    def rows(build: HistoryBuild, year: int, *, events: bool = True
             ) -> tuple[tuple[Entity, ...], tuple[Event, ...], tuple[Fact, ...]]:
        entities, happened, facts = read_rows(build, year, events=events)
        return mixed(entities), mixed(happened), mixed(facts)

    def lasting(build: HistoryBuild, year: int) -> tuple[Event, ...]:
        return mixed(read_lasting_events(build, year))

    monkeypatch.setattr(reading, "read_rows", rows)
    monkeypatch.setattr(reading, "read_lasting_events", lasting)


def _for_players(built: Built, folder: Path) -> dict[str, str | None]:
    """The holders of the towns on the player version's map, from the functions the export
    writes it with."""
    played = play(folder)
    opened = open_played(played, planet=built.world.planet)
    assessment = opened.knowledge.assess(party_of(played))
    selection = select(assessment, bytes.fromhex(SECRET))
    found = player_map(selection, assessment, opened.record,
                       opened.snapshots(assessment.snapshot), opened.planet, opened.settings)
    names = {key: played.names.lookup(identity, None, played.present.year)
             for identity, key in selection.opaque.items() if identity.kind in ("town", "kingdom")}
    holder = [None if k < 0 else names[found.kingdoms[k]]
              for k in found.node_kingdom[found.town_node].tolist()]
    return {names[town]: of for town, of in zip(found.towns, holder, strict=True)}


@pytest.mark.parametrize("count", [4, pytest.param(70, marks=pytest.mark.slow)])
@pytest.mark.parametrize("change", [(), ("--shift", "war", "+20"), ("--cancel", "war")])
def test_page_map_and_player_version_name_one_holder(
        mapped: Built, tmp_path: Path, change: tuple[str, ...], count: int) -> None:
    """At random dates, over 200 in the slow runs of the three campaigns together, half of them
    in the years about the war, and at its turns. The rows of the build's files come in
    another order at every second date. At few dates the player version is written and read
    back."""
    folder, world, draw = mapped.begin(tmp_path / "game", "101/1"), mapped.world, Random(5)
    if change:
        run("campaign", "forecast", folder, change[0], mapped.ids[change[1]], *change[2:])
    war = 360 * 31  # the days before the year 132
    days = {*draw.sample(range(360 * 30, 360 * 38), count // 2),
            *draw.sample(range(360, 360 * 100), count // 2), war + 102, war + 103, war + 123}
    names = play(folder).names
    keys = {names.lookup(world.ids[name], None, 101): name for name in world.nodes}
    nodes = {shown: world.nodes[name] for shown, name in keys.items()}
    falls = {(): war + 103, "--shift": war + 123, "--cancel": 360 * 100}[
        change[0] if change else ()]
    compared = 0
    for n, day in enumerate(sorted(days)):
        with pytest.MonkeyPatch.context() as patch:
            if n % 2:
                _mixed_rows(patch)
            run("campaign", "advance", folder, f"{101 + day // 360}/{day % 360 + 1}")
            write_build_pages(folder, only=["town"], planet=world.planet)
            shown = _holders(_map(mapped, folder), nodes)
            players = _for_players(mapped, folder)
            if count < 10:
                export_campaign(folder, tmp_path / f"{day}.player", preview=True,
                                planet=world.planet)
                assert players == _holders(
                    PlayerOverlays(tmp_path / f"{day}.player", _shown(world)), nodes)
        for town, holder in shown.items():
            assert _holder(mapped.page(folder, keys[town])) == holder, (day, town)
        for town, holder in players.items():
            if holder is not None:  # players may not know the kingdom
                assert holder == shown[town], (day, town)
                compared += 1
        assert shown["Mill"] == players["Mill"] == (
            "Brann" if day >= falls else "Asterland"), day
    assert len(days) >= count and compared > 2 * len(days)


def test_a_running_war_and_a_cancelled_kingdom_in_the_player_version(
        mapped: Built, tmp_path: Path) -> None:
    folder, world = mapped.begin(tmp_path / "game", "132/96"), mapped.world
    run("campaign", "forecast", folder, "--cancel", mapped.ids["rise"])
    run("campaign", "advance", folder, "132/100")
    export_campaign(folder, tmp_path / "a.player", planet=world.planet)
    text = "".join(path.read_text(encoding="utf-8")
                   for path in (tmp_path / "a.player").rglob("*.md"))
    assert "War of Brann on Asterland" in text and "Conquest of" not in text
    run("campaign", "advance", folder, "145/1")
    export_campaign(folder, tmp_path / "b.player", planet=world.planet)
    text = "".join(path.read_text(encoding="utf-8")
                   for path in (tmp_path / "b.player").rglob("*.md"))
    assert "Conquest of" in text and "Gorm" not in text


def _troubled(ends: bool) -> World:
    """The world with a war of faith, a client's rising and a province's, each of 40 days, and
    what the end of each brings, or the world in which none ends so. The town founded in 135
    has grown to a city by the end of the century in the one and not in the other."""
    world = make_campaign_world()
    ids = world.ids

    def relation(what: str) -> tuple[Effect, ...]:
        return (Effect(Lever.RELATION, ids["a"], {"relation": what, "with": str(ids["b"])}),
                ) if ends else ()

    world.event("holy", EventKind.WAR_OF_FAITH, on(141, 100), "c1",
                (("b", "attacker"), ("a", "defender")), effects=relation("client"),
                lasts=lasting(40))
    world.event("client_up", EventKind.CLIENT_ROSE, on(141, 100), "c1",
                (("a", "client"), ("b", "overlord")), effects=relation("hostile"),
                lasts=lasting(40))
    world.event("up", EventKind.PROVINCE_ROSE, on(141, 100), "n1",
                (("n1", "province"), ("a", "crown"), *((("b", "kingdom"),) if ends else ())),
                effects=relation("hostile"), lasts=lasting(40))
    town = world.snapshots[200].tables["town"].columns
    size = town["size"].copy()
    size[town["identity"] == key_number(ids["w1"])] = 90_000.0 if ends else 90.0
    world.snapshots[200] = Snapshot(200, {**world.snapshots[200].tables,
                                          "town": Table({**town, "size": size})})
    return _mapped(world)


def test_no_reader_tells_how_what_is_under_way_ends(
        tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Two histories that differ in how three events end say the same while they are under
    way, and not once they are over."""
    said: list[list[object]] = []
    for ends in (True, False):
        (tmp_path / str(ends)).mkdir()
        its = Built(_troubled(ends), tmp_path / str(ends))
        folder = its.begin(tmp_path / str(ends) / "game", "141/90")
        for day in (101, 139, 150):
            run("campaign", "advance", folder, f"141/{day}")
            write_build_pages(folder, planet=its.world.planet)
            export_campaign(folder, tmp_path / str(ends) / f"{day}.player",
                            planet=its.world.planet)
            texts = {path.relative_to(folder).as_posix(): path.read_text(encoding="utf-8")
                     for path in (folder / "pages").rglob("*.md")}
            capsys.readouterr()
            for name in ("holy", "client_up", "up", "w1", "b"):
                run("know", folder, its.ids[name])
            found = [_found(capsys, folder, "--linked", its.ids["b"], "--at", 141),
                     *(_found(capsys, folder, word) for word in ("faith", "rising", "Brann"))]
            page = (folder / "now.md").read_text(encoding="utf-8").partition("## To come")[0]
            aloud = [line for line in page.splitlines() if "secret, " not in line]
            said.append([texts, found, _files(tmp_path / str(ends) / f"{day}.player"), aloud])
            if day == 101:
                for name in ("holy", "client_up", "up"):
                    told = its.page(folder, name)
                    assert "still under way" in told and "## Effects" not in told
                assert "Brann" not in its.page(folder, "up")
    first, second = said[:3], said[3:]
    assert first[0] == second[0]
    assert first[1] == second[1]
    assert first[2][0] != second[2][0] and first[2][1] != second[2][1] \
        and first[2][2] != second[2][2]


def test_a_home_nobody_lives_in_knows_what_it_knew(
        mapped: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Wick is left in 150: from then on nothing new reaches the party."""
    folder, planet = mapped.begin(tmp_path / "game", "140/1", place="w1"), mapped.world.planet
    run("campaign", "advance", folder, "160/1")
    found = export_campaign(folder, tmp_path / "late.player", planet=planet)
    assert found.note is not None and "Nobody has lived in Wick" in found.note
    last = re.search(r"ends on 150, day (\d+)\.", found.note)
    assert last is not None
    capsys.readouterr()
    run("know", folder, mapped.ids["h"])
    late = capsys.readouterr().out.splitlines()
    assert "Nobody has lived in Wick" in late[0]
    run("know", folder, mapped.ids["left"], fails=True)
    assert "Nobody has lived in Wick" in capsys.readouterr().err
    then = mapped.begin(tmp_path / "then", "140/1", place="w1")
    run("campaign", "advance", then, f"150/{last[1]}")
    assert export_campaign(then, tmp_path / "then.player", planet=planet).note is None
    assert of_the_homes(tmp_path / "late.player") == of_the_homes(tmp_path / "then.player")
    capsys.readouterr()
    run("know", then, mapped.ids["h"])
    assert capsys.readouterr().out.splitlines() == late[1:]
    # Of two homes the one that stands goes on.
    two = mapped.begin(tmp_path / "two", "140/1", "--home", mapped.ids["w1"], "--home",
                       mapped.ids["h"])
    run("campaign", "advance", two, "160/1")
    run("know", two, mapped.ids["left"])
    assert "Nobody" not in capsys.readouterr().out


def test_the_export_takes_the_party_of_the_campaign(
        mapped: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """The same files as ``history export`` for the same people, day and secret, where the
    build and the campaign tell the same."""
    folder = mapped.begin(tmp_path / "game", "132/81")
    before = _files(mapped.path)
    run("campaign", "export", folder, "--output", tmp_path / "a.player")
    assert "the leak check passed" in capsys.readouterr().out
    assert sorted(path.name for path in (folder / "player-secrets").iterdir()) == [
        "a.player.inputs.json"]
    manifest = json.loads((tmp_path / "a.player/manifest.json").read_text(encoding="utf-8"))
    assert "campaign_sha256" not in manifest
    assert manifest["observer"]["date"] == {"year": 132, "day": 81, "precision": "day"}
    run("campaign", "place", folder, mapped.ids["f2"])  # what they know comes from their home
    run("campaign", "export", folder, "--output", tmp_path / "b.player")
    assert of_the_homes(tmp_path / "a.player") == of_the_homes(tmp_path / "b.player")
    assert _files(mapped.path) == before
    capsys.readouterr()
    run("export", folder, "--home", mapped.ids["h"], "--date", "132/81", "--output",
        tmp_path / "c.player", fails=True)
    assert "history campaign export" in capsys.readouterr().err
    assert not (tmp_path / "c.player").exists()


def test_a_rumour_gives_the_century_it_happened_in(mapped: Built, tmp_path: Path) -> None:
    folder, world = mapped.begin(tmp_path / "game", "150/1"), mapped.world
    export_campaign(folder, tmp_path / "a.player", planet=world.planet)
    rows = [json.loads(line) for path in (tmp_path / "a.player").rglob("events.jsonl")
            for line in path.read_text(encoding="utf-8").splitlines()]
    years = {row["start"]["year"] for row in rows if row["level"] == "rumour"}
    assert years and years <= {1, 101}
    assert max(row["start"]["year"] for row in rows) <= 150  # the drought of 180 is ahead
    told = [(tmp_path / "a.player/pages/event" / f"{row['id'].split('-', 1)[1]}.md").read_text(
        encoding="utf-8") for row in rows if row["level"] == "rumour"]
    assert all(re.search(r"\| When \| in the (1st|2nd) century \|", page) for page in told)
