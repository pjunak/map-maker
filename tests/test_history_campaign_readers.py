"""What the pages, the search, knowledge, the map and the player version of a campaign say
(LW-G0), on the written history of ``history_campaign_world.py``."""

import re
from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest
from history_campaign_world import make_campaign_world, make_long_world
from history_knowledge_world import TOWNS, World, write_planet, write_world
from numpy.typing import NDArray

from map_maker.cli import main
from map_maker.history.adapters.overlays import CampaignOverlays, OverlayPlanet, PlayerOverlays
from map_maker.history.application.reading import play
from map_maker.history.domain.state import Snapshot, Table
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


def _holder(page: str) -> str | None:
    """The kingdom a town's page says it belongs to."""
    row = re.search(r"^\| Belongs to \| \[([^\]]+)\]", page, re.MULTILINE)
    return row and row[1]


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
    assert ("Hollow", f"pages/town/{built.ids['h'].split('-', 1)[1]}.md") in found
    assert all((folder / path).is_file() for _, path in found)
    assert links.sub(r"\1", page) == first
    assert "it names Gorm, which begins only on" in page  # and has no page yet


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
    # The land about it passes with it, that about Nettle with the century.
    changed = np.flatnonzero(seen[0][1] != seen[1][1])
    end = world.snapshots[200].table("place")["kingdom"]
    assert len(changed) > 1 and (end[changed] == 1).all()
    assert _on_map(_map(mapped, folder), world.nodes["n1"]) == "Asterland"
    run("campaign", "advance", folder, "200/360")
    assert np.array_equal(_regions(mapped, folder), end)


def _regions(built: Built, folder: Path) -> NDArray[np.int64]:
    return play(folder).state(built.world.planet.xyz).table("place")["kingdom"].astype(np.int64)


def test_land_passes_with_its_event_or_never(mapped: Built, tmp_path: Path) -> None:
    """With the war cancelled no land passes from A to B but Nettle's, whose town goes over
    without an event at the end of the century: the first town that passes gives the day."""
    folder, world = mapped.begin(tmp_path / "game", "132/96"), mapped.world
    first = _regions(mapped, folder)
    run("campaign", "forecast", folder, "--cancel", mapped.ids["war"])
    run("campaign", "advance", folder, "200/359")
    held = _regions(mapped, folder)
    assert (first[held != first] == 3).all()  # the empire's, which ends in 150
    assert held[world.nodes["n2"]] == first[world.nodes["n2"]] == 0
    run("campaign", "advance", folder, "200/360")
    last = _regions(mapped, folder)
    assert np.flatnonzero(last != held).tolist() == [world.nodes["n1"]]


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
        around[built.world.nodes["n1"]] = False  # Nettle passes on the century's last day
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
