"""Files of cards and what reading one refuses (LW-G6), and the cards that come with the
tool."""

import json
import tomllib
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from map_maker.history.adapters.card_files import (
    LIBRARY,
    CardFileError,
    decode_cards,
    read_cards,
)
from map_maker.history.domain.cards import OFFICES, SUBJECTS, Card, Reach, slots
from map_maker.history.pipeline.places import TESTS, binds, in_kingdom

SCHEMAS = Path(__file__).resolve().parents[1] / "schemas" / "history"
CARD = """
[[card]]
id = "card-a-stone"
title = "The stone at {next}"
about = ["land"]
tests = {next = 20, border = 30}
who.old = {as = ["farmer", "any"], age = [40, 80]}
who.child = {as = ["child"], age = [6, 14], kin = "old", younger = true}
who.reeve = {as = ["reeve"], not_kin = "old"}
pick.sign = ["a cross", "a hand"]
scene = "{old} of {town} has moved it {next.km} km. {sign} is cut in it, and {over} looks on."
asks = "{child.They} asks {old.them} to put it back, {old.age} or not."
truth = ["{neighbour} did it.", "{old.first} did."]
delay = "On {end} the stone falls on {reeve}."
ends = [{when = "It is put back", then = "nobody thanks {kingdom}", truth = 2}]
"""


def _schema(name: str) -> Any:
    return json.loads((SCHEMAS / f"{name}-v1.schema.json").read_text(encoding="utf-8"))


def _faults(text: str) -> list[str]:
    """What the schema finds wrong with a file of cards."""
    record, cards = _schema("record"), _schema("cards")
    registry = Registry[Any]().with_resources(
        [(schema["$id"], Resource[Any].from_contents(schema)) for schema in (record, cards)])
    checker: Any = Draft202012Validator(cards, registry=registry)
    return [error.message for error in checker.iter_errors(tomllib.loads(text))]


def test_a_card_is_read_whole() -> None:
    card, = decode_cards(CARD.encode(), "a.toml")
    assert (card.id, card.about, card.lasts, card.rest, card.apart, card.stops) == (
        "card-a-stone", ("land",), 90, 1.0, 20.0, 0)
    assert card.who["child"].younger and card.who["child"].kin == "old"
    assert card.who["reeve"].office and not card.who["old"].office
    assert card.ends[0].truth == 2 and card.on is None
    assert {"over", "neighbour", "next", "old", "sign", "kingdom"} <= slots(
        card, binds(card.tests), in_kingdom(card.tests))
    # A number of its own, the same on every machine: the draws hang on it.
    assert card.number == 15734430883738748246


@pytest.mark.parametrize(("old", "new", "said"), [
    ("card-a-stone", "stone", "an id is"),
    ('["land"]', '["soil"]', "'about' is one to three"),
    ('["land"]', '["land", "land"]', "'about' is one to three"),
    ("tests = {next = 20,", "tests = {nxt = 20,", "tests.nxt is no test"),
    ("tests = {next = 20,", "tests = {next = [20],", "60 km"),
    ("tests = {next = 20,", "tests = {next = 20, not = {},", "holds everywhere"),
    ("tests = {next = 20,", "tests = {next = 20, under = [['drought']],", "tests.under"),
    ("tests = {next = 20,", "tests = {next = 20, size = [inf],", "tests.size"),
    ("tests = {next = 20, border = 30}", "tests = {next = 20}", "nothing binds {over}"),
    ("border = 30}", "any = [{border = 30}, {size = [90]}]}", "nothing binds {over}"),
    ("border = 30}", "ruin = 30}", "nothing binds {over}"),
    ("{town} has", "{city} has", "nothing binds {city}"),
    ("{next.km}", "{next.miles}", "{next} has no part 'miles'"),
    ("{old.them}", "{old.him}", "{old} has no part 'him'"),
    ("{old.age} or not", "{old.age or not", "a brace that belongs to no {name}"),
    ("{town} has", "{town.} has", "a brace that belongs to no {name}"),
    ("{town} has", "{Old} has", "a brace that belongs to no {name}"),
    ("who.old = ", "who.Old = ", "who.Old: a name is small letters"),
    ("pick.sign", 'pick."my-sign"', "pick.my-sign: a name is small letters"),
    ('"farmer", "any"', '"ploughman"', "'ploughman' is no trade"),
    ('["reeve"]', '["reeve", "farmer"]', "an office stands alone"),
    ('kin = "old", ', 'kin = "older", ', "'older', which is no other part"),
    ('kin = "old", ', "", "only kin of another part"),
    ("age = [40, 80]", "age = [80, 40]", "an age from a year"),
    ("age = [40, 80]", "age = 40", "is two numbers"),
    ("age = [40, 80]", "age = [40, inf]", "is a number"),
    ('pick.sign = ["a cross", "a hand"]', "pick.sign = []", "pick.sign is a list"),
    ("pick.sign", "pick.town", "['town'] names two things"),
    ("a hand", "a hand of {sign}", "names another pick"),
    ("On {end} the", "One day the", "names no {end}"),
    ("truth = 2", "truth = 3", "truth 3, which is not there"),
    ("truth = 2", "truth = 2, effects = [{lever = 'route'}]", "lever is one of"),
    ("truth = 2", "truth = 2, effects = [{lever = ['people']}]", "lever is one of"),
    ("truth = 2", "truth = 2, effects = [{lever = 'people', shaer = 0.1}]", "no field 'shaer'"),
    ("truth = 2", "truth = 2, effects = [{lever = 'people', target = 'x'}]", "no target"),
    ("truth = 2", "truth = 2, effects = [{lever = 'people', km = [3]}]", "km is a number"),
    ("truth = 2", "truth = 2, effects = [{lever = 'belief', faith = '{creed}'}]", "{creed}"),
    ('about = ["land"]', 'about = ["land"]\nweight = 3', "no field 'weight'"),
    ('about = ["land"]', "", "needs 'about'"),
    ('about = ["land"]', 'about = ["land"]\nlasts = 0', "are above 0"),
    ('about = ["land"]', 'about = ["land"]\nlasts = 2.5', "a whole number"),
    ('about = ["land"]', 'about = ["land"]\nrest = inf', "rest is a number"),
    ('about = ["land"]', 'about = ["land"]\nstops = 2', "three stops or more"),
    ('about = ["land"]', 'about = ["land"]\nstops = 3\napart = 39', "'apart' of 40 km"),
    ('"The stone at {next}"', '"The stone\\nat {next}"', "title is one line"),
    ('about = ["land"]', 'about = ["land"]\nseason = ["spring"]', "'season' is"),
    ('about = ["land"]', 'about = ["land"]\nseason = ["late spring", "late summer"]',
     "neighbouring ones"),
    ('about = ["land"]', 'about = ["land"]\nseason = ["dry"]\nstops = 3', "one of 'on'"),
    ('about = ["land"]', 'about = ["land"]\non = {kinds = ["feast"], of = "town", days = [1, 9]}',
     "'feast' is no kind"),
    ('about = ["land"]', 'about = ["land"]\non = {kinds = ["sack"], days = [1, 9]}',
     "either 'km' or 'of'"),
    ('about = ["land"]', 'about = ["land"]\non = {kinds = ["sack"], km = [9, 1], days = [1, 9]}',
     "to a greater one"),
    ('about = ["land"]', 'about = ["land"]\non = {kinds = ["sack"], km = [0, 9], days = [9, 1]}',
     "to a later one"),
    ('about = ["land"]', 'about = ["land"]\non = {kinds = ["conquest"], of = "town", '
                         'days = [-9, 0]}', "needs days after it"),
    ("[[card]]", "of = 3\n[[card]]", "'off' above them, and nothing else"),
    ("[[card]]", "off = 3\n[[card]]", "off is a list of texts"),
    ("[[card]]", "[[card]", "not TOML"),
])
def test_a_card_that_cannot_be_offered_is_refused(old: str, new: str, said: str) -> None:
    assert old in CARD
    with pytest.raises(CardFileError) as error:
        decode_cards(CARD.replace(old, new, 1).encode(), "a.toml")
    text = str(error.value)
    assert said in text and text.startswith("a.toml: ")
    if "nothing binds" in said:
        assert text.startswith("a.toml: card-a-stone: ")


def test_the_same_id_twice_and_the_order_of_files(tmp_path: Path) -> None:
    (tmp_path / "b.toml").write_text(CARD, encoding="utf-8")
    (tmp_path / "a.toml").write_text(CARD.replace("a-stone", "b-stone"), encoding="utf-8")
    assert [card.id for card in read_cards([tmp_path])] == ["card-a-stone", "card-b-stone"]
    (tmp_path / "c.toml").write_text(CARD, encoding="utf-8")
    with pytest.raises(CardFileError, match="another card has this id"):
        read_cards([tmp_path])


def test_the_owners_cards_replace_those_of_the_tool_and_switch_them_off(tmp_path: Path) -> None:
    tool = {card.id: card for card in read_cards()}

    def read(text: str) -> dict[str, Card]:
        (tmp_path / "mine.toml").write_text(text, encoding="utf-8")
        assert not _faults(text)
        return {card.id: card for card in read_cards([LIBRARY, tmp_path])}

    both = read(CARD.replace("card-a-stone", "card-failing-well"))
    assert set(both) == set(tool)
    assert both["card-failing-well"].title == "The stone at {next}"
    assert all(both[name] == tool[name] for name in tool if name != "card-failing-well")
    # A subject takes with it every card that names it, the owner's too, a card itself only.
    found = read('off = ["uncanny", "card-late-pedlar"]\n')
    assert set(tool) - set(found) == {"card-late-pedlar", *(
        card.id for card in tool.values() if "uncanny" in card.about)}
    assert len(tool) - len(found) >= 10
    assert "card-a-stone" not in read('off = ["land"]\n' + CARD)
    with pytest.raises(CardFileError, match=r"mine\.toml: off: 'card-late-pedlars' is no card"):
        read('off = ["card-late-pedlars"]\n')


def test_a_trade_of_the_scenario(tmp_path: Path) -> None:
    (tmp_path / "a.toml").write_text(CARD.replace('"farmer"', '"beekeeper"'), encoding="utf-8")
    assert read_cards([tmp_path], ["beekeeper"])[0].who["old"].trades == ("beekeeper", "any")
    with pytest.raises(CardFileError, match="beekeeper"):
        read_cards([tmp_path])


def test_the_cards_that_come_with_the_tool() -> None:
    cards = read_cards()
    assert len(cards) >= 60
    assert {card.about[0] for card in cards} == set(SUBJECTS)
    for card in cards:
        assert card.who and len(card.truth) == 3 and 3 <= len(card.ends) <= 5
        # Everybody the card names is met, and everything it draws is used.
        text = " ".join(text for _, text in card.texts())
        for name in (*card.who, *card.pick):
            assert f"{{{name}}}" in text or f"{{{name}." in text, (card.id, name)
        assert "  " not in text and "--" not in text and "—" not in text, card.id
    kinds = {part.trades[0] for card in cards for part in card.who.values() if part.office}
    assert len(kinds) >= 5 and kinds <= set(OFFICES)
    assert {card.on.of for card in cards if card.on} >= {Reach.KM, Reach.TOWN}
    for path in LIBRARY.glob("*.toml"):
        assert not _faults(path.read_text(encoding="utf-8")), path


def test_the_schema_knows_every_test_and_refuses_what_reading_does() -> None:
    assert set(_schema("cards")["$defs"]["tests"]["properties"]) == {*TESTS, "any", "not"}
    assert not _faults(CARD)
    for old, new in (("tests = {next = 20,", "tests = {next = 90,"), ('["land"]', '["soil"]'),
                     ("card-a-stone", "stone"), ("truth = 2", "truth = 0"),
                     ("tests = {next = 20,", "tests = {next = 20, not = {},"),
                     ("truth = 2", "truth = 2, effects = [{lever = 'people', shaer = 0.1}]")):
        assert _faults(CARD.replace(old, new, 1))


def test_the_card_of_the_guide_is_one() -> None:
    guide = (SCHEMAS.parents[1] / "docs" / "world-history.md").read_text(encoding="utf-8")
    written = guide.partition("\n## Local events\n")[2].partition("```toml\n")[2].partition(
        "```")[0]
    assert decode_cards(written.encode(), "the guide")[0].id == "card-water-held-back"
    rows = guide.partition("### The tests")[2].partition("## See a build")[0]
    assert all(f"`{name} = " in rows or f"`{name}`" in rows for name in TESTS)
