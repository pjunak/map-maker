"""Local events in a campaign (LW-G6): the page of the world now and what the game master
keeps of them, on the many small towns of ``history_cards_world.py``."""

import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
from history_cards_world import make_cards_world
from history_knowledge_world import World, write_planet, write_world
from jsonschema import Draft202012Validator

from map_maker.cli import main
from map_maker.history.adapters.card_files import read_cards

HEADING = "## Local events (secret)"
SCHEMA = Path(__file__).resolve().parents[1] / "schemas/history/campaign-v1.schema.json"
CARD = """
[[card]]
id = "card-{id}"
title = "{title}"
about = ["law"]
{more}
apart = 1
scene = "{scene} at {{town}}. Few look on."
asks = "Somebody asks."
truth = ["So it is."]
delay = "On {{end}} it is too late."
ends = [{{when = "It is found", then = "all is well"}}, {{when = "It is lost", then = "a pity"}}]
"""
QUIET = f"off = {json.dumps([card.id for card in read_cards()])}\n"  # none of the tool's cards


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
    ends = [len(re.findall(r"^\d\. \*\*.+:\*\* .+\.$", text, flags=re.MULTILINE))
            for text in (page, whole)]
    assert ends[0] == 0 and ends[1] >= 2 * len(titles(whole))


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


# What the game master keeps


def card(id: str, scene: str = "A stone lies", more: str = "", title: str = "") -> str:
    return CARD.format(id=id, title=title or f"The {id}", scene=scene, more=more)


def own(folder: Path, *cards: str, off: str = QUIET) -> None:
    """The owner's cards of a campaign, in place of the tool's."""
    (folder / "cards").mkdir(exist_ok=True)
    (folder / "cards" / "mine.toml").write_text(off + "".join(cards), encoding="utf-8")


def keeps(folder: Path, *words: object) -> None:
    run("cards", folder, *words)


def kept(folder: Path) -> list[dict[str, Any]]:
    """The lines of ``cards.jsonl``, each checked by the schema."""
    text = (folder / "cards.jsonl").read_text(encoding="utf-8")
    found = [json.loads(line) for line in text.splitlines()]
    checker: Any = Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")))
    for line in found:
        checker.validate(line)
    assert [json.dumps(line, sort_keys=True, separators=(",", ":")) for line in found] \
        == text.splitlines()
    return found


def files(folder: Path) -> dict[str, bytes]:
    return {path.relative_to(folder).as_posix(): path.read_bytes()
            for path in folder.rglob("*") if path.is_file()}


def shown(folder: Path, capsys: pytest.CaptureFixture[str], *words: object) -> str:
    """What ``campaign cards`` or, with words, ``history cards`` prints."""
    capsys.readouterr()
    if words:
        assert main(["history", "cards", str(folder), *map(str, words)]) == 0
    else:
        keeps(folder)
    return capsys.readouterr().out


def day(number: int, year: int = 132) -> dict[str, object]:
    return {"year": year, "day": number, "precision": "day"}


def test_a_pinned_offer_keeps_its_words_and_its_days(table: Table, tmp_path: Path,
                                                     capsys: pytest.CaptureFixture[str]) -> None:
    folder = table.begin(tmp_path / "game")
    own(folder, card("stone", more="lasts = 30"), card("well", more="lasts = 30"))
    keeps(folder, "--pin", "card-stone")
    line, = kept(folder)
    assert (line["card"], line["state"], line["at"], line["town"], line["about"]) == (
        "card-stone", "pinned", day(110), table.id("v88"), ["law"])
    last = line["ends"]["day"]
    assert 110 < last <= 140 and line["words"]["delay"] == f"On day {last} it is too late."
    assert "note" not in line and "end" not in line
    page = local(folder)
    # It stands first, with its ends and their numbers, and no identity.
    assert page.startswith(f"### The stone\n\n*law; pinned, until day {last}*\n\nA stone lies at ")
    assert "\n\n1. **It is found:** all is well.\n2. **It is lost:** a pity.\n" in page
    assert page.count("1. **") == 1 and "`" not in page
    # The card is edited, and then gone: what was told stays, and the file with it.
    before = files(folder)["cards.jsonl"]
    own(folder, card("stone", "A tree lies"), card("well", "A tree lies"))
    run("advance", folder, "+1")
    assert "A stone lies" in local(folder) and "The stone" not in "".join(also(local(folder)))
    assert "A tree lies" in shown(folder, capsys, "--card", "card-stone")
    own(folder, card("well", "A tree lies"))
    run("advance", folder, "+1")
    assert "### The stone" in local(folder) and files(folder)["cards.jsonl"] == before
    # After its last day it says so, until it is dropped.
    run("advance", folder, f"132/{last - 1}")
    assert f"*law; pinned, until day {last}*" in local(folder)
    run("advance", folder, "+1")
    assert local(folder).startswith(
        f"### The stone\n\n*law; pinned, ran out on day {last}: nobody acted*\n")
    run("advance", folder, "+400")
    assert f"ran out on day {last} of 132: nobody acted" in local(folder)
    keeps(folder, "--drop", "card-stone")
    assert kept(folder) == [] and "The stone" not in local(folder)


def test_a_card_that_fits_is_offered_from_the_day_it_is_pinned(
        table: Table, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = table.begin(tmp_path / "game")
    own(folder, card("stone", more="lasts = 20\nrest = 30"),
        card("crown", more="tests = {capital = true}"),
        card("raid", more='on = {kinds = ["raid"], km = [0, 5], days = [1, 9]}'))
    run("place", folder, table.id("v88"))  # the page with these cards
    assert also(local(folder)) == ["The stone"]  # once in thirty years by itself
    keeps(folder, "--pin", "card-stone")
    assert kept(folder)[0]["ends"] == day(130)
    before = files(folder)
    for name, said in (("card-crown", "does not fit"), ("card-raid", "No event brings"),
                       ("card-none", "There is no card card-none"),
                       ("card-stone", "is pinned there already; --drop it first")):
        capsys.readouterr()
        assert main(["history", "campaign", "cards", str(folder), "--pin", name]) == 1
        assert said in capsys.readouterr().err and files(folder) == before
    assert main(["history", "campaign", "cards", str(folder), "--pin", "card-raid",
                 "--force"]) == 1
    keeps(folder, "--pin", "card-crown", "--force")
    assert titles(local(folder))[:2] == ["The crown", "The stone"]


def test_an_offer_of_another_town_is_pinned_there(table: Table, tmp_path: Path) -> None:
    folder = table.begin(tmp_path / "game")
    own(folder, card("stone", more="lasts = 20"))
    keeps(folder, "--pin", "card-stone", "--at", table.id("v32"))
    line, = kept(folder)
    assert line["town"] == table.id("v32")
    page = local(folder)
    name = re.escape(line["words"]["scene"].removeprefix("A stone lies at ").partition(".")[0])
    last = line["ends"]["day"]
    assert re.fullmatch(rf"- \*\*{name}\*\*, \d+ km to the [a-z-]+, until day {last}: "
                        rf"\*The stone\.\* A stone lies at {name}\.",
                        lines(page, "Pinned elsewhere")[0])
    assert "The stone" not in "".join(lines(page, "Within 30 km"))
    run("place", folder, table.id("v32"))
    assert local(folder).startswith("### The stone\n\n*law; pinned, ")
    assert "Pinned elsewhere" not in local(folder)


def test_an_offer_that_is_dismissed_is_left_out(table: Table, tmp_path: Path) -> None:
    folder = table.begin(tmp_path / "game")
    first = local(folder)
    whole = titles(first)
    capped = also(first)
    names = {card.title: card.id for card in read_cards()}
    title = next(title for title in whole if title in names)
    keeps(folder, "--dismiss", names[title])
    page = local(folder)
    assert title not in titles(page) + also(page)
    assert [name for name in whole if name != title] == [
        name for name in titles(page) if name in whole] and capped == also(page)
    keeps(folder, "--drop", names[title])
    assert local(folder) == first
    # The card itself: gone from every town.
    near = re.findall(r": \*(.+?)\.\*", "\n".join(lines(first, "Within 30 km")))
    other = next(name for name in near if name in names)
    for name in (title, other):
        keeps(folder, "--dismiss", names[name], "--anywhere")
    assert [(line["card"], line["state"], "town" in line) for line in kept(folder)] == sorted(
        (names[name], "dismissed", False) for name in (title, other))
    page = local(folder)
    assert title not in page and other not in page


def test_a_card_that_was_played_rests_for_ten_years(table: Table, tmp_path: Path,
                                                    capsys: pytest.CaptureFixture[str]) -> None:
    folder = table.begin(tmp_path / "game")
    own(folder, card("stone", more="lasts = 360\nrest = 1"))
    keeps(folder, "--pin", "card-stone")
    words = kept(folder)[0]["words"]
    own(folder, card("stone", "A tree lies", more="lasts = 360\nrest = 1"))
    run("advance", folder, "+5")
    capsys.readouterr()
    keeps(folder, "--played", "card-stone", "--end", 2, "--note", "Žofie cried twice")
    assert "`card-stone` played in " in (out := capsys.readouterr().out)
    assert "The stone; It is lost; Žofie cried twice\n" in out
    line, = kept(folder)
    assert (line["state"], line["end"], line["note"], line["at"], line["words"]) == (
        "played", 2, "Žofie cried twice", day(115), words)
    keeps(folder, "--played", "card-stone", "--end", 1)  # put right; the note stays
    assert kept(folder) == [{**line, "end": 1}]
    assert "The stone" not in local(folder)
    run("advance", folder, "142/114")
    assert "The stone" not in local(folder)
    assert "The stone" not in shown(folder, capsys).partition("**Kept**")[0]
    run("advance", folder, "142/115")
    assert "The stone" in local(folder)


def test_a_card_waits_for_a_place(table: Table, tmp_path: Path,
                                  capsys: pytest.CaptureFixture[str]) -> None:
    folder = table.begin(tmp_path / "game")
    own(folder, card("stone"),
        card("crown", more="tests = {capital = true}\nrest = 50", title="{town} wakes"),
        card("raid", more='on = {kinds = ["raid"], km = [0, 5], days = [1, 9]}'))
    for name in ("card-crown", "card-raid"):
        keeps(folder, "--pin", name, "--anywhere")
    assert "waits for a place since day 110" in capsys.readouterr().out
    assert kept(folder) == [{"at": day(110), "card": name, "state": "pinned"}
                            for name in ("card-crown", "card-raid")]
    waiting = lines(local(folder), "Waiting for a place")
    assert re.fullmatch(r"- \*… wakes\*, nearest Mill, \d+ km to the [a-z-]+", waiting[0])
    assert waiting[1:] == ["- *The raid*"]
    run("place", folder, table.id("h"))
    assert len(kept(folder)) == 2 and "town" not in kept(folder)[0]
    run("advance", folder, "+3")
    capsys.readouterr()
    run("place", folder, table.id("n2"))  # where two courts are
    assert "`card-crown` pinned in Mill on day 113, until day 203: Mill wakes" in \
        capsys.readouterr().out
    line = next(line for line in kept(folder) if line["card"] == "card-crown")
    assert (line["town"], line["at"], line["ends"]) == (table.id("n2"), day(113), day(203))
    assert local(folder).startswith("### Mill wakes\n\n*law; pinned, until day 203*")

    def towns(name: str) -> set[object]:
        return {line.get("town") for line in kept(folder) if line["card"] == name}

    # A second waits for another town than this one. What fits here is pinned at once.
    keeps(folder, "--pin", "card-crown", "--anywhere")
    assert towns("card-crown") == {table.id("n2"), None}
    keeps(folder, "--pin", "card-stone", "--anywhere")
    assert towns("card-stone") == {table.id("n2")}
    # What waits and is in no file any more says so.
    own(folder, card("raid"))
    run("advance", folder, "+1")
    assert "- a card that no file holds any more, or that is switched off" in lines(
        local(folder), "Waiting for a place")
    keeps(folder, "--drop", "card-crown", "--anywhere")
    assert "no file holds" not in local(folder)


def test_the_list_for_planning_tells_what_is_kept(table: Table, tmp_path: Path,
                                                  capsys: pytest.CaptureFixture[str]) -> None:
    folder = table.begin(tmp_path / "game")
    own(folder, card("stone"), card("tree"), card("well"))
    keeps(folder, "--pin", "card-stone")
    keeps(folder, "--dismiss", "card-tree", "--anywhere")
    keeps(folder, "--played", "card-well", "--at", table.id("v32"), "--note", "wet")
    before = files(folder)
    out = shown(folder, capsys)
    assert files(folder) == before  # it only reads
    events, _, listed = out.partition("\n**Kept**\n\n")
    assert "### The stone\n\n*law; pinned, until day " in events and "`card-stone`" in events
    assert "The tree" not in events and "The well" not in events
    found = listed.splitlines()
    assert len(found) == 3
    assert re.fullmatch(r"- `card-stone` pinned in \w+ on day 110, until day \d+: The stone",
                        found[0])
    assert found[1] == "- `card-tree` is dismissed from the campaign since day 110"
    assert re.fullmatch(r"- `card-well` played in \w+ on day 110: The well; wet", found[2])
    # ``history cards`` tells the same events, there and elsewhere.
    assert shown(folder, capsys, "--date", "132/110").splitlines()[4:] == events.splitlines()[2:]
    there = shown(folder, capsys, "--near", f"{table.id('v32')},30")
    assert "The tree" not in there and "**Pinned elsewhere**" in there


@pytest.mark.parametrize(("words", "said"), [
    (("--pin", "card-stone", "--at", "town-000000000000"), "No town town-000000000000 stands"),
    (("--pin", "card-stone", "--at", "v5"), "stands in 132, on day 110"),  # given up in 125
    (("--drop", "card-stone"), "cards.jsonl has no line of card-stone there"),
    (("--played", "card-stone", "--end", "3"), "card-stone has the ends 1 to 2, not 3"),
    (("--played", "card-stone", "--note", " "), "A note says something"),
    (("--played", "card-stone", "--force"), "--force goes with --pin alone"),
    (("--played", "card-stone", "--anywhere"), "--anywhere goes with --pin or --dismiss or --drop"),
    (("--pin", "card-stone", "--end", "1"), "--end goes with --played alone"),
    (("--pin", "card-stone", "--force", "--anywhere"), "--force pins a card in one town"),
    (("--at", "v32"), "--at goes with"),
    (("--pin", "card-nothing", "--anywhere"), "There is no card card-nothing"),
])
def test_a_refused_card_changes_nothing(table: Table, tmp_path: Path,
                                        capsys: pytest.CaptureFixture[str], words: tuple[str, ...],
                                        said: str) -> None:
    folder = table.begin(tmp_path / "game")
    own(folder, card("stone"))
    before = files(folder)
    capsys.readouterr()
    given = [table.id(word) if word in table.world.ids else word for word in words]
    assert main(["history", "campaign", "cards", str(folder), *given]) == 1
    out = capsys.readouterr()
    assert said in out.err and out.err.count("\n") == 1 and not out.out
    assert files(folder) == before


def test_no_card_is_pinned_in_the_wilds(table: Table, tmp_path: Path,
                                        capsys: pytest.CaptureFixture[str]) -> None:
    folder = table.begin(tmp_path / "game", "132/110", *table.spot("v88"))
    own(folder, card("stone"))
    assert main(["history", "campaign", "cards", str(folder), "--pin", "card-stone"]) == 1
    assert "The party is in no town: name one with --at" in capsys.readouterr().err
    keeps(folder, "--pin", "card-stone", "--at", table.id("v88"))
    assert "**Pinned elsewhere**" in local(folder)


def test_a_file_that_is_wrong_is_refused_with_its_place(
        table: Table, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = table.begin(tmp_path / "game")
    own(folder, card("stone"))
    keeps(folder, "--pin", "card-stone")
    line = kept(folder)[0]
    good = files(folder)

    def refused(said: str) -> None:
        before = files(folder)
        for command in (["campaign", "advance", str(folder), "+1"], ["cards", str(folder)],
                        ["campaign", "cards", str(folder), "--dismiss", "card-stone",
                         "--anywhere"],
                        ["pages", str(folder), "--only", "deity"]):
            capsys.readouterr()
            assert main(["history", *command]) == 1
            assert said in capsys.readouterr().err
        assert files(folder) == before

    own(folder, card("stone"), card("well").replace("{town}", "{twon}"))
    refused("mine.toml: card-well: scene: nothing binds {twon}")
    own(folder, "[[card]\n")
    refused("mine.toml: not TOML")
    own(folder, card("stone"))
    path = folder / "cards.jsonl"
    for wrong, said in (
            ({**line, "card": 3}, "cards.jsonl:1: card is a string"),
            ({**line, "state": "kept"}, "cards.jsonl:1: state is one of pinned, dismissed, played"),
            ({**line, "end": 1}, "cards.jsonl:1: Only a card that was played has an end"),
            ({**line, "town": table.id("a")}, "cards.jsonl:1: A card is kept in a town"),
            ({key: line[key] for key in line if key != "words"}, "cards.jsonl:1: a line needs"),
            ({key: line[key] for key in line if key != "town"}, "cards.jsonl:1: a line needs"),
            ({**line, "town": "town-000000000000"}, "There is no town town-000000000000")):
        path.write_text(json.dumps(wrong) + "\n", encoding="utf-8")
        refused(said)
    path.write_text(2 * (json.dumps(line) + "\n"), encoding="utf-8")
    refused("cards.jsonl:2: card-stone has two lines in one place")
    path.write_bytes(good["cards.jsonl"])
    run("advance", folder, "+1")


def test_campaigns_share_a_folder_of_cards(table: Table, tmp_path: Path,
                                           capsys: pytest.CaptureFixture[str]) -> None:
    folder = table.begin(tmp_path / "game")
    own(tmp_path, card("stone"))
    path = folder / "campaign.json"
    value = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps({**value, "cards": "../cards"}), encoding="utf-8")
    run("advance", folder, "+1")
    after = json.loads(path.read_text(encoding="utf-8"))
    assert after == {**value, "cards": "../cards", "present": day(111)}
    checker: Any = Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")))
    checker.validate(after)
    assert "The stone" in local(folder) and "Strangers" not in local(folder)
    path.write_text(json.dumps({**value, "cards": "../none"}), encoding="utf-8")
    capsys.readouterr()
    assert main(["history", "campaign", "advance", str(folder), "+1"]) == 1
    assert "none is no folder of cards" in capsys.readouterr().err


def test_a_card_that_cannot_be_written_is_not_kept(
        table: Table, tmp_path: Path, capsys: pytest.CaptureFixture[str],
        monkeypatch: pytest.MonkeyPatch) -> None:
    folder = table.begin(tmp_path / "game")
    own(folder, card("stone"), card("well"))
    keeps(folder, "--pin", "card-well")
    before, replace = files(folder), os.replace

    def refuse(source: Path, target: Path) -> None:
        if target.name == "now.md":
            raise PermissionError(f"Access is denied: {target}")
        replace(source, target)

    monkeypatch.setattr(os, "replace", refuse)
    capsys.readouterr()
    assert main(["history", "campaign", "cards", str(folder), "--pin", "card-stone"]) == 1
    assert "Access is denied" in capsys.readouterr().err and files(folder) == before


def test_the_players_version_tells_nothing_of_cards(table: Table, tmp_path: Path) -> None:
    folder = table.begin(tmp_path / "game")
    run("export", folder, "--output", tmp_path / "before")
    own(folder, card("stone"), card("well"))
    keeps(folder, "--pin", "card-stone")
    keeps(folder, "--played", "card-well", "--end", 1, "--note", "the reeve paid")
    run("export", folder, "--output", tmp_path / "after")
    # It does not even read them: files that are wrong stop it in nothing.
    (folder / "cards" / "mine.toml").write_text("[[card]\n", encoding="utf-8")
    (folder / "cards.jsonl").write_text("{", encoding="utf-8")
    run("export", folder, "--output", tmp_path / "broken")
    assert files(tmp_path / "before") == files(tmp_path / "after") == files(tmp_path / "broken")
