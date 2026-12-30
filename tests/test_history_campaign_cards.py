"""Local events in a campaign (LW-G6): the page of the world now, on the many small towns of
``history_cards_world.py``."""

import re
from dataclasses import dataclass
from pathlib import Path

import pytest
from history_cards_world import make_cards_world
from history_knowledge_world import World, write_planet, write_world

from map_maker.cli import main

HEADING = "## Local events (secret)"


@dataclass
class Table:
    world: World
    build: Path

    def id(self, name: str) -> str:
        return str(self.world.ids[name])

    def spot(self, name: str) -> tuple[object, ...]:
        """The options that put a party in the wilds where a town lies."""
        place = next(thing.where for rows in self.world.rows.values() for thing in rows[0]
                     if thing.id == self.world.ids[name])
        return "--lon", place.lon, "--lat", place.lat

    def begin(self, folder: Path, date: str = "132/110", *place: object) -> Path:
        """A campaign whose party is in the village ``v88``, or at a place."""
        run("new", self.build, "--output", folder, "--date", date, "--home", self.id("h"),
            "--secret", "5a" * 32, *(place or ("--place", self.id("v88"))))
        return folder


def run(*words: object) -> None:
    assert main(["history", "campaign", *map(str, words)]) == 0


@pytest.fixture(scope="module")
def table(tmp_path_factory: pytest.TempPathFactory) -> Table:
    world, folder = make_cards_world(), tmp_path_factory.mktemp("table")
    return Table(world, write_world(world, folder / "vale.history",
                                    write_planet(world, folder / "planet")))


def local(folder: Path) -> str:
    """What ``now.md`` says of local events."""
    page = (folder / "now.md").read_text(encoding="utf-8")
    assert re.findall(r"^## .*", page, flags=re.MULTILINE)[:3] == [
        "## Here", HEADING, "## Under way"]
    return page.partition(f"{HEADING}\n\n")[2].partition("\n\n## Under way\n")[0]


def titles(events: str) -> list[str]:
    """The headings of the offers told in full."""
    return re.findall(r"^### (.*)", events, flags=re.MULTILINE)


def lines(events: str, heading: str) -> list[str]:
    """The entries under a heading."""
    return events.partition(f"**{heading}**\n\n")[2].partition("\n\n")[0].splitlines()


def also(events: str) -> list[str]:
    found = re.search(r"^\*\*Also fits here:\*\* (.*)\.$", events, flags=re.MULTILINE)
    return [] if found is None else found[1].split("; ")


@pytest.mark.parametrize(("town", "here", "near"), [("n2", 5, 0), ("v26", 2, 8)])
def test_the_page_tells_the_local_events_in_short(
        table: Table, tmp_path: Path, capsys: pytest.CaptureFixture[str], town: str, here: int,
        near: int) -> None:
    """In a town with more offers than the page tells, and in one with more about it."""
    folder = table.begin(tmp_path / "game", "132/20", "--place", table.id(town))
    page = local(folder)
    capsys.readouterr()
    assert main(["history", "cards", str(folder)]) == 0
    whole = capsys.readouterr().out
    assert len(titles(whole)) == here and titles(page) == titles(whole)[:4]
    assert (f"\n\nAnd {here - 4} more here.\n\n" in page) == (here > 4)
    assert "**In truth:**" in page and re.search(r"\*\*If nobody acts:\*\* .*day \d", page)
    # The list for planning has all, with the ends and the identities of the cards.
    fits = [re.sub(r" `card-[a-z-]+`", "", title) for title in also(whole)]
    assert len(also(page)) == 8 < len(fits) and also(page) == fits[:8]
    short, far = lines(page, "Within 30 km"), lines(whole, "Within 30 km")
    if near:
        assert len(far) == near and len(short) == 7 and short[-1] == f"- and {near - 6} more"
        assert all(any(line.startswith(entry) for line in far) for entry in short[:-1])
    else:
        assert short == far == ["Nothing just now."]
    assert not re.search(r"`|\b(card|town|person|kingdom|faith)-[a-z0-9]", page)
    ends = whole.count("- **") - whole.count("- **In truth:**") - whole.count(
        "- **If nobody acts:**") - len(far)
    assert ends >= 2 * len(titles(whole))


def test_the_page_follows_the_party_and_the_day(table: Table, tmp_path: Path) -> None:
    folder = table.begin(tmp_path / "game")
    first = local(folder)
    until = [int(day) for day in re.findall(r"; until day (\d+)", first)]
    assert min(until) > 111
    run("advance", folder, "+1")
    assert titles(local(folder)) == titles(first)  # none of them is over
    run("advance", folder, f"132/{min(until)}")
    assert set(titles(first)) - set(titles(local(folder)))
    run("place", folder, table.id("v72"))
    there = local(folder)
    assert titles(there) and not set(titles(there)) & set(titles(first))
    # In the wilds no town has anything of its own, and the towns about have.
    run("place", folder, *table.spot("v88"))
    wild = local(folder)
    assert wild.startswith("Nothing just now.\n\n**Within 30 km**\n\n- **") and not also(wild)


def test_a_town_the_party_sees_given_up_has_nothing_of_its_own(table: Table, tmp_path: Path
                                                               ) -> None:
    folder = table.begin(tmp_path / "game", "124/300", "--place", table.id("v5"))
    assert also(local(folder))
    run("advance", folder, "126/1")
    page = (folder / "now.md").read_text(encoding="utf-8")
    assert "Nobody lives in" in page and local(folder).startswith("Nothing just now.")
    assert not also(local(folder)) and lines(local(folder), "Within 30 km")[0].startswith("- **")


def test_who_comes_before_a_war_comes_when_the_war_does(table: Table, tmp_path: Path) -> None:
    folder = table.begin(tmp_path / "game", "132/20", "--place", table.id("h"))
    coming = [name for name in table.world.ids if name.startswith("won_")]
    others = [name for name in ("war", "gorm_raid") if name in table.world.ids]
    title = "Strangers who buy oats"
    for name in (*coming, *others):
        run("forecast", folder, "--cancel", table.id(name))
    assert title not in local(folder)
    run("forecast", folder, "--restore", table.id(coming[0]))  # on day 50
    assert title in local(folder)
    run("forecast", folder, "--shift", table.id(coming[0]), "132/200")
    assert title not in local(folder)
    run("advance", folder, "132/150")
    assert title in local(folder)


def test_the_towns_of_the_page_link_to_their_pages(table: Table, tmp_path: Path) -> None:
    folder = table.begin(tmp_path / "game")
    first = local(folder)
    assert "](" not in first
    assert main(["history", "pages", str(folder)]) == 0
    page = local(folder)
    found = re.findall(r"\*\*\[([^\]]+)\]\((pages/town/[a-z0-9]+\.md)\)\*\*, \d", page)
    assert len(found) == len(re.findall(r"^- .* km to the ", first, flags=re.MULTILINE)) > 4
    for name, path in found:
        assert f"\n# {name}\n" in (folder / path).read_text(encoding="utf-8")
    assert re.sub(r"\[([^\]]+)\]\(pages/[^)]+\)", r"\1", page) == first
