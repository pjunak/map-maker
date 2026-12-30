"""The persons and the words of offers (LW-G6), and what ``history cards`` prints, on the many
small towns of ``history_cards_world.py``."""

import re
import shutil
from collections.abc import Sequence
from dataclasses import dataclass, replace
from pathlib import Path

import pytest
from history_cards_world import make_cards_world
from history_knowledge_world import World, write_planet, write_world

from map_maker.cli import main
from map_maker.history.adapters.card_files import LIBRARY, decode_cards, read_cards
from map_maker.history.adapters.card_pages import event_lines
from map_maker.history.application.campaign import new_campaign
from map_maker.history.application.cards import RESIDENTS, Locals, open_local
from map_maker.history.application.people import town_list
from map_maker.history.application.reading import Reading, open_campaign, read
from map_maker.history.domain.cards import Card
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.persons import Person
from map_maker.history.domain.scenario import Scenario
from map_maker.history.pipeline.card_words import Words
from map_maker.history.pipeline.local_events import Local
from map_maker.history.pipeline.offers import Offer

CARD = """
[[card]]
id = "card-kin"
title = "A {old.child} of {old.family}"
about = ["family"]
tests = {size = [40], held = true}
apart = 5
who.young = {as = ["any"], age = [0, 40], kin = "old", younger = true}
who.old = {as = ["miller", "farmer", "any"], age = [40, 90], woman = true}
who.reeve = {as = ["reeve"], not_kin = "stranger"}
who.priest = {as = ["priest"]}
who.stranger = {as = ["any"], not_kin = "old"}
pick.what2 = ["an ox of {old.first}", "a debt"]
scene = "{old} is a {old.trade}. {young}, {young.age}, a {young.person}, owes {reeve} a {town} coin and {what2}. {stranger.they} saw it."
asks = "{old.They} asks {reeve} and {priest}. {stranger} looks at {stranger.their} feet."
truth = ["One.", "Two."]
delay = "On {end} it is {next.km} km to {next}, to the {next.way}, for 1 days."
ends = [
    {when = "{old} pays", then = "{young.they} thanks {old.them}. {next} hears"},
    {when = "First", then = "a", truth = 1},
    {when = "Second", then = "b", truth = 2},
]
"""  # noqa: E501


@dataclass
class Opened:
    world: World
    build: Path
    folder: Path

    def reading(self, day: int = 110) -> tuple[Reading, Scenario]:
        campaign, build, scenario = open_campaign(self.folder)
        return read(replace(campaign, present=StandardDate(132, day, Precision.DAY)), {}, build,
                    scenario), scenario

    def local(self, cards: Sequence[Card], day: int = 110) -> Local:
        return Locals(*self.reading(day), cards).about()


@pytest.fixture(scope="module")
def there(tmp_path_factory: pytest.TempPathFactory) -> Opened:
    world, folder = make_cards_world(), tmp_path_factory.mktemp("words")
    build = write_world(world, folder / "vale.history", write_planet(world, folder / "planet"))
    new_campaign(build, folder / "game", "132/10", world.ids["h"])
    return Opened(world, build, folder / "game")


def _told(found: Local) -> list[tuple[Offer, Words]]:
    return [(offer, words) for offer in found.offers.all
            if (words := found.teller.tell(offer)) is not None]


def test_the_persons_are_residents_and_fit_their_parts(there: Opened) -> None:
    found = there.local(decode_cards(CARD.encode(), "test"))
    told = _told(found)
    assert len(told) >= 5
    young = 0
    for offer, words in told:
        town, year = found.places.towns[offer.town], offer.start // 360
        # The same residents, with the same trades, as ``history people`` lists.
        people: dict[object, Person] = {
            person.id: person for person in town_list(there.build, town, year).persons}
        who = {part: people[person] for part, person in words.who.items()}
        assert len(set(words.who.values())) == 5
        old, child = who["old"], who["young"]
        assert old.sex == "woman" and 40 <= year - old.born <= 90
        assert child.family == old.family and 18 <= child.born - old.born <= 45
        assert old.family != who["stranger"].family != who["reeve"].family
        for office in ("reeve", "priest"):
            assert who[office].trade not in ("child", "servant")
            assert 30 <= year - who[office].born <= 67 + 8
        # The first trade of the list that one of the first residents without an office has.
        first = town_list(there.build, town, year, RESIDENTS).persons
        trades = {person.trade for person in first
                  if person.sex == "woman" and 40 <= year - person.born <= 90
                  and person not in (who["reeve"], who["priest"])}
        assert old.trade == next((trade for trade in ("miller", "farmer") if trade in trades),
                                 old.trade)
        young += year - child.born < 18
    assert young


def test_the_words(there: Opened) -> None:
    found = there.local(decode_cards(CARD.encode(), "test"))
    ends: set[str] = set()
    for offer, words in _told(found):
        text = " ".join((words.title, words.scene, words.asks, words.truth, words.delay,
                         *(part for end in words.ends for part in end)))
        assert not re.search(r"[{}]|  ", text)
        assert words.title.startswith("A daughter of ")
        first = words.scene.split()[0]
        assert words.scene.count(first) >= 1 and words.asks.startswith("She asks ")
        # A holder of an office is named with it once, then by the first name.
        reeve = re.search(r"owes the reeve (\S+) (\S+) an? ", words.scene)
        assert reeve is not None
        assert f"asks {reeve[1]} and the priest " in words.asks
        assert not re.search(r"\b[Aa] [AEIOUaeiou]|\b[Aa]n [^AEIOUaeiou]", text)
        assert re.search(r"\. S?[Hh]e saw it\.$", words.scene)
        assert words.delay.endswith("for 1 day.") and " km to " in words.delay
        end = offer.end
        assert f"On day {end % 360 + 1}" in words.delay
        assert ("of 133" in words.delay) == (end // 360 == 133)
        # The ends of the other truth are left out; what follows begins as it was written.
        assert [when for when, _ in words.ends[1:]] == [
            {"One.": "First", "Two.": "Second"}[words.truth]]
        assert words.ends[0][1].split()[0] in ("she", "he")
        ends.add(words.truth)
    assert ends == {"One.", "Two."}


def test_a_town_saved_from_being_given_up_keeps_its_people(
        there: Opened, tmp_path: Path) -> None:
    town, left = there.world.ids["v5"], there.world.ids["left_v5"]  # given up in 125
    new_campaign(there.build, tmp_path / "game", "124/10", there.world.ids["h"])
    campaign, build, scenario = open_campaign(tmp_path / "game")
    campaign = replace(campaign, present=StandardDate(132, 110, Precision.DAY))
    for lines, stands in (({}, False), ({left: None}, True)):
        found = Locals(read(campaign, lines, build, scenario), scenario, read_cards()).about()
        places = found.places
        index = places.towns.index(town)
        assert (index in places.on.tolist()) == stands
        if stands:
            fit = found.offers.also(index)
            told = [offer for offer in fit if found.teller.tell(offer) is not None]
            assert len(told) > len(fit) / 2 > 2


def test_an_office_has_one_holder_in_every_card_of_a_town(there: Opened) -> None:
    cards = [card for card in read_cards() if {"reeve", "priest"} & {
        trade for part in card.who.values() for trade in part.trades}]
    holders: dict[tuple[int, int, str], set[object]] = {}
    met: dict[tuple[int, int, str], set[str]] = {}
    for day in (30, 130, 230, 330):
        for offer, words in _told(there.local(cards, day)):
            for name, part in offer.card.who.items():
                if part.office:
                    office = offer.town, offer.start // 360, part.trades[0]
                    holders.setdefault(office, set()).add(words.who[name])
                    met.setdefault(office, set()).add(offer.card.id)
    assert all(len(persons) == 1 for persons in holders.values())
    assert sum(len(found) > 1 for found in met.values()) >= 3  # in more than one card


def test_every_card_of_the_library_is_told_wherever_it_is_offered(there: Opened) -> None:
    cards = read_cards()
    offered: set[str] = set()
    for day in (30, 80, 130, 180, 230, 280, 330):
        found = there.local(cards, day)
        told = 0
        for offer in (*found.offers.all, *found.offers.coming):
            words = found.teller.tell(offer)
            if words is None:
                continue
            told += 1
            offered.add(offer.card.id)
            text = " ".join((words.title, words.scene, words.asks, words.truth, words.delay,
                             *(part for end in words.ends for part in end)))
            assert not re.search(r"[{}]|  |\bNone\b|\bnan\b", text), (offer.card.id, text)
            assert re.match(r"[A-Z\d]", words.scene) and re.search(r"[Dd]ay \d", words.delay)
            assert 1 <= len(words.ends) <= 5
        assert told > 0.6 * len(found.offers.all)  # hamlets lack people for many parts
    # The small world has no court without people, no volcano beside a town and so on.
    assert len(offered) >= 40, sorted({card.id for card in cards} - offered)


def test_the_same_words_twice_and_from_files_in_another_order(
        there: Opened, tmp_path: Path) -> None:
    for n, path in enumerate(sorted(LIBRARY.glob("*.toml"), reverse=True)):
        shutil.copy(path, tmp_path / f"{n}.toml")
    pages = [event_lines(open_local(there.folder, date="132/110", cards=folder).events(),
                         whole=True) for folder in (None, None, tmp_path)]
    assert pages[0] == pages[1] == pages[2] and len(pages[0]) > 20


def test_history_cards(there: Opened, capsys: pytest.CaptureFixture[str]) -> None:
    hollow = there.world.ids["h"]
    assert main(["history", "cards", str(there.folder), "--date", "132/110"]) == 0
    campaign = capsys.readouterr().out
    assert main(["history", "cards", str(there.build), "--near", f"{hollow},30", "--date",
                 "132/110"]) == 0
    # A build is read as a campaign begun on the day, which knows towns by the same snapshot.
    assert capsys.readouterr().out == campaign
    assert "**In truth:**" in campaign and "**Within 30 km**" in campaign
    assert re.search(r"`card-[a-z-]+`", campaign)
    assert str(hollow) not in campaign

    at = there.world.place("h")
    assert main(["history", "cards", str(there.folder), "--near", f"{at.lon},{at.lat},30"]) == 0
    assert "**Also fits here:**" not in capsys.readouterr().out  # no town is asked about
    assert main(["history", "cards", str(there.folder), "--card", "card-failing-well"]) == 0
    assert re.match(r"`card-failing-well` fits \d+ of \d+ towns; \d+ have it now",
                    capsys.readouterr().out)
    for arguments, said in (
            ([str(there.build)], "--near"),
            ([str(there.folder), "--card", "card-none"], "no card card-none"),
            ([str(there.folder), "--near", "5"], "town,km or lon,lat,km"),
            ([str(there.folder), "--date", "131/9"], "no earlier"),
            ([str(there.folder), "--cards", str(there.folder / "none")], "is no folder of cards"),
            ([str(there.folder), "--near", f"{there.world.ids['n1']},-4"], "no distance")):
        assert main(["history", "cards", *arguments]) == 1
        assert said in capsys.readouterr().err
