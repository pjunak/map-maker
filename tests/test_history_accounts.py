"""What a campaign keeps of what its party was told and saw (LW-G3, ``shown.jsonl``), on the
written history of ``history_campaign_world.py``.

**Nothing of a later day.** An account is compared byte for byte with that of a twin world that
has nothing after its day but other things: a check for words would miss a count, an order or a
place made coarse. **No secret:** the rows that hold them are written into the world, and their
names and opaque identities are looked for in every account.
"""

import json
import re
import shutil
from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
from history_campaign_world import make_campaign_world, on
from history_knowledge_world import World
from jsonschema import Draft202012Validator
from test_history_campaign_readers import Built, run
from test_history_journal import refused, said, write

from map_maker.history.adapters import campaign_files
from map_maker.history.application.campaign import advance
from map_maker.history.application.journal import Days
from map_maker.history.application.reading import play
from map_maker.history.domain import text as wording
from map_maker.history.domain.dates import StandardDate
from map_maker.history.domain.ids import Identity, authored
from map_maker.history.domain.knowledge import opaque, parse_secret
from map_maker.history.domain.names import NameRow
from map_maker.history.domain.persons import Person
from map_maker.history.domain.record import (
    Effect,
    EntityKind,
    EventKind,
    Fact,
    FactOp,
    Lever,
    Origin,
    Predicate,
)
from map_maker.history.domain.scenario import AuthoredEvent, Cause, CauseKind, Where
from map_maker.history.domain.selectors import Point

SCHEMA = json.loads((Path(__file__).resolve().parents[1]
                     / "schemas/history/campaign-v1.schema.json").read_text(encoding="utf-8"))
LAST = StandardDate(132, 97, on(132, 97).precision)  # the day before the war
LADY = Identity("deity", "the-lady")
SECRETS = ("Drowned Choir", "Vessa")


def _world() -> World:
    """The campaign's world with secrets in the town of Mill: a cult seated there to which the
    house of Asterland belongs, a trouble on day 88 that it is behind, a plot of Brann's of day
    89 and, on day 91, an earthquake a deity sent."""
    world = make_campaign_world()
    world.thing("choir", EntityKind.ORDER, 90, "n2", attrs={"sub_kind": "cult"})
    world.fact("n2", Predicate.HIGH_SEAT_OF, "choir", 91)
    world.fact("ha", Predicate.MEMBER_OF, "choir", 95)
    world.event("feud", EventKind.UNREST, on(132, 88), "n2",
                (("n2", "town"), ("choir", "order")))
    world.event("plot", EventKind.CUSTOM, on(132, 89), "n2",
                (("b", "plotter"), ("n2", "town")))
    quake = world.event("quake", EventKind.EARTHQUAKE, on(132, 91), "n2", (("n2", "town"),),
                        effects=(Effect(Lever.TOWN_DAMAGE, world.ids["n2"], {"share": 0.1}),),
                        origin=Origin.AUTHORED, identity=authored("event", "the-shaking"))
    where = world.place("n2")
    assert world.scenario is not None and where.lon is not None and where.lat is not None
    rows = world.scenario.knowledge["rows"]
    assert isinstance(rows, tuple)
    world.scenario = replace(
        world.scenario,
        events=(*world.scenario.events, AuthoredEvent(
            quake, EventKind.EARTHQUAKE, on(132, 91), where=Where(Point(where.lon, where.lat)),
            cause=Cause(CauseKind.DIVINE, by=LADY))),
        names=(*world.scenario.names, NameRow(world.ids["choir"], "the Drowned Choir"),
               NameRow(LADY, "Vessa")),
        knowledge={"rows": (*rows, {"id": str(world.ids["plot"]), "secrecy": 0.99})})
    return world


def _another_later(world: World) -> World:
    """The world as it is up to the last day before the war, and then another history: Mill is
    renamed and given up, and neither the war nor anything else that has a later day comes."""
    late = {event.id for _, events, _ in world.rows.values() for event in events
            if event.start.year > LAST.year
            or (event.start.year == LAST.year and (event.start.day or 0) > (LAST.day or 0))}
    entities, events, facts = world.rows[200]
    gone = {entity.id for entity in entities if entity.born.year > LAST.year}
    entities[:] = [entity for entity in entities if entity.id not in gone]
    events[:] = [event for event in events if event.id not in late]
    facts[:] = [fact for fact in facts if fact.by not in late and not gone & {fact.s, fact.o}
                and fact.at.year <= LAST.year]
    by = world.event("given_up", EventKind.ABANDONED, on(133, 5), "n2", (("n2", "town"),))
    for predicate, value in ((Predicate.NAMED, "Emptymill"), (Predicate.STATE, "deserted")):
        facts.append(Fact(FactOp.SET, world.ids["n2"], predicate, None, value, on(133, 5), by,
                          Origin.GENERATED, 0.0, 0.0))
    return world


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> Built:
    return Built(_world(), tmp_path_factory.mktemp("accounts"))


@pytest.fixture(scope="module")
def stricken(tmp_path_factory: pytest.TempPathFactory) -> Built:
    """The world with a plague that takes half of Hollow in the second year of play, and with a
    second town of Mill far away."""
    world = _world()
    world.event("plague", EventKind.PESTILENCE, on(133, 200), "h", (("h", "town"),),
                effects=(Effect(Lever.PEOPLE, world.ids["h"], {"share": 0.5}),))
    assert world.scenario is not None
    far = world.ids["f3"]
    world.scenario = replace(world.scenario, names=(
        *(row for row in world.scenario.names if row.id != far), NameRow(far, "Mill")))
    return Built(world, tmp_path_factory.mktemp("stricken"))


@pytest.fixture(scope="module")
def twin(tmp_path_factory: pytest.TempPathFactory) -> Built:
    return Built(_another_later(_world()), tmp_path_factory.mktemp("twin"))


def _lines(folder: Path) -> list[dict[str, Any]]:
    """The lines of ``shown.jsonl``, each one the schema takes."""
    path = folder / "shown.jsonl"
    lines = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    check = Draft202012Validator({**SCHEMA, "$ref": "#/$defs/shown"})
    assert all(check.is_valid(line) for line in lines)  # pyright: ignore[reportUnknownMemberType]
    return lines


def _texts(folder: Path) -> dict[tuple[str, ...], str]:
    """The texts of the entries' accounts by the level, the day and what was written there."""
    return {tuple(line["account"][key] for key in ("level", "day", "about")): line["text"]
            for line in _lines(folder) if "about" in line["account"] and "text" in line}


def _plain(text: str) -> str:
    """A text without its links and marks."""
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text).replace("**", "").strip()


def _entries(built: Built, day: str) -> list[str]:
    """Entries of a day about things of every kind at every level."""
    names = ("n2", "h", "c1", "f1", "a", "b", "ha", "way", "feud", "quake", "client",
             "fd_n2", "raid")
    about = json.dumps([*(built.ids[name] for name in names), "people-lowlanders"])
    return [f'day = "{day}"\nabout = {about}\nlevel = "{level}"'
            for level in ("rumour", "known", "detailed")]


# Of its day


def test_an_account_tells_its_day(built: Built, tmp_path: Path) -> None:
    folder, war = built.begin(tmp_path / "c", "132/81"), built.ids["war"]
    write(folder, 'day = "132/90"\nabout = "Mill"', 'day = "132/110"\nabout = "Mill"',
          f'day = "132/99"\nabout = "{war}"', f'day = "132/104"\nabout = "{war}"',
          f'day = "132/104"\nabout = ["{war}", "Mill"]\nlevel = "rumour"')
    run("campaign", "advance", folder, "133/100")
    told = {key: _plain(text) for key, text in _texts(folder).items()}
    assert told["known", "132/90", "Mill"].splitlines()[0] == (
        "Founded in the 30s, about 30 (about 11 AR), Mill is a town. It is held by Asterland. "
        "The court of Asterland sits here. It still stands.")
    assert told["known", "132/110", "Mill"].splitlines()[0] == (
        "Founded in the 30s, about 30, Mill is a town. It is held by Brann. The court of Brann "
        "sits here. It still stands.")
    running, over = (told["known", day, war].splitlines() for day in ("132/99", "132/104"))
    assert running[0] == "War broke out between Brann and Asterland in the 130s, about 130."
    assert "| Until | still under way |" in running
    assert over[0] == "Asterland fell to Brann in the 130s, about 130."
    assert not [line for line in over if line.startswith("| Until")]
    assert told["rumour", "132/104", "Mill"] == "A town."
    assert told["rumour", "132/104", war] \
        == "Land near Silverford changed hands by force in the 2nd century."


def test_nothing_of_a_later_day_is_told(built: Built, twin: Built, tmp_path: Path) -> None:
    """Accounts of a thing, an event and a stay are the same whatever comes after their day,
    whether they were made that day or years later."""
    assert built.ids["n2"] == twin.ids["n2"]
    entries = [entry for day in ("132/81", "132/90", "132/96") for entry in _entries(built, day)]
    kept: list[bytes] = []
    for name, of, on_the_day in (("a", built, True), ("b", twin, True), ("c", built, False),
                                 ("d", twin, False)):
        folder = of.begin(tmp_path / name, "132/81")
        write(folder, *entries) if on_the_day else None
        run("campaign", "place", folder, of.ids["n2"])
        run("campaign", "advance", folder, "132/97")
        run("campaign", "place", folder, of.ids["h"])
        write(folder, *entries)
        if not on_the_day:
            (folder / "shown.jsonl").unlink()  # the stay is told again as well
            run("campaign", "advance", folder, "135/1")
        run("campaign", "journal", folder)
        kept.append((folder / "shown.jsonl").read_bytes())
    assert len(set(kept)) == 1
    assert len(kept[0].splitlines()) == 3 * 3 * 14 + 1


def test_steps_and_commands_that_only_read_keep_the_same(built: Built, tmp_path: Path) -> None:
    entries = [entry for day in ("132/85", "132/99") for entry in _entries(built, day)]
    short, long = (built.begin(tmp_path / name, "132/81") for name in ("short", "long"))
    for folder, steps in ((short, 3), (long, 1)):
        write(folder, *entries)
        for _ in range(steps):
            run("campaign", "advance", folder, f"+{21 // steps}")
    assert (short / "shown.jsonl").read_bytes() == (long / "shown.jsonl").read_bytes()
    before = {path.name: path.read_bytes() for path in short.iterdir() if path.is_file()}
    run("campaign", "journal", short)
    run("campaign", "forecast", short)
    assert {path.name: path.read_bytes() for path in short.iterdir() if path.is_file()} == before


# No secret


def test_an_account_tells_no_secret(built: Built, tmp_path: Path) -> None:
    folder, ids = built.begin(tmp_path / "c", "132/81"), built.ids
    write(folder, *_entries(built, "132/95"))
    run("campaign", "place", folder, ids["n2"])
    run("campaign", "advance", folder, "132/95")
    run("campaign", "place", folder, ids["h"])
    secret = parse_secret(json.loads((folder / "campaign.json").read_text("utf-8"))["secret"])
    hidden = [*SECRETS, *(opaque(Identity.parse(ids[name]), secret).key
                          for name in ("choir", "plot")), opaque(LADY, secret).key]
    lines = _lines(folder)
    assert not [(word, line) for line in lines for word in hidden if word in line["text"]]
    # The trouble has an order in it without its name, of the earthquake are the kind and the day.
    stay, = (_plain(line["text"]) for line in lines if "place" in line["account"])
    assert "- 132, day 88 (88 Thaw 113 AR) · Unrest in Mill: " in stay
    assert "- 132, day 91 (91 Thaw 113 AR) · An earthquake\n" in f"{stay}\n"
    assert "day 89" not in stay
    known = _plain(_texts(folder)["known", "132/95", ids["feud"]])
    assert "- Order: an order" in known.splitlines()


def test_a_secret_an_entry_names_is_told(built: Built, tmp_path: Path) -> None:
    """The game master's word: a cult, a plot and an earthquake that a deity sent."""
    folder, ids = built.begin(tmp_path / "c", "132/81"), built.ids
    about = json.dumps(["the Drowned Choir", ids["plot"], ids["quake"]])
    write(folder, f'day = "132/95"\nabout = {about}\nlevel = "detailed"')
    run("campaign", "advance", folder, "132/95")
    told = {about: _plain(text) for (_, _, about), text in _texts(folder).items()}
    assert told["the Drowned Choir"].startswith(
        "the Drowned Choir is a cult founded in 90. Its high seat is Mill.")
    assert told[ids["plot"]].startswith("An event touched Brann and Mill on day 89 of 132.")
    assert "- Mill lost 10% of its size." in told[ids["quake"]].splitlines()
    assert "Vessa" not in str(told)  # who sent it can only be told in words


# What is kept


def test_what_was_told_stands_still(built: Built, tmp_path: Path,
                                    monkeypatch: pytest.MonkeyPatch,
                                    capsys: pytest.CaptureFixture[str]) -> None:
    """Another wording of the tool, a move of the party and an event taken back change no
    account that is kept, and a new one stands beside them in the new words."""
    folder, ids = built.begin(tmp_path / "c", "132/81"), built.ids
    first = 'day = "132/90"\nabout = ["Mill", "Nowhere"]'
    write(folder, first)
    run("campaign", "advance", folder, "132/95")
    before = _lines(folder)
    sentences = dict(wording.ENTITY_SENTENCES)
    sentences[EntityKind.TOWN] = sentences[EntityKind.PEOPLE]
    monkeypatch.setattr("map_maker.history.pipeline.pages.ENTITY_SENTENCES", sentences)
    run("campaign", "place", folder, "--lon", 58, "--lat", 41)
    run("campaign", "forecast", folder, "--cancel", ids["war"])
    write(folder, first, 'day = "132/95"\nabout = "Mill"')
    run("campaign", "advance", folder, "+30")
    after = _lines(folder)
    assert [line for line in after if line["account"].get("day") == "132/90"] == before
    new, = (line for line in after if line["account"].get("day") == "132/95")
    assert "people" in new["text"] and "people of the world" not in before[0]["text"]
    assert "problem" in next(line for line in before if line["account"]["about"] == "Nowhere")
    # What no entry says any more goes with its account.
    write(folder, 'day = "132/95"\nabout = "Mill"')
    said(capsys, "campaign", "journal", folder)
    assert _lines(folder) == [line for line in after if line["account"].get("day") != "132/90"]


def test_a_day_put_back_drops_what_came_after_it(built: Built, tmp_path: Path) -> None:
    folder, ids = built.begin(tmp_path / "c", "132/81"), built.ids
    write(folder, 'day = "132/85"\nabout = "Mill"', 'day = "132/99"\nabout = "Mill"')
    run("campaign", "advance", folder, "132/90")
    run("campaign", "place", folder, ids["n2"])
    run("campaign", "advance", folder, "132/100")
    run("campaign", "place", folder, ids["h"])
    whole = _lines(folder)
    assert [tuple(line["account"].values()) for line in whole] == [
        ("Mill", "132/85", "known"), (ids["h"], "132/81", "132/90"),
        ("Mill", "132/99", "known"), (ids["n2"], "132/90", "132/100")]
    path = folder / "campaign.json"
    state = json.loads(path.read_text(encoding="utf-8"))
    state["present"]["day"] = 95
    path.write_text(json.dumps(state), encoding="utf-8")
    at_once = tmp_path / "at once"
    shutil.copytree(folder, at_once)
    run("campaign", "journal", folder)
    assert _lines(folder) == whole[:2]
    for of in (folder, at_once):
        run("campaign", "advance", of, "132/99")
        assert _lines(of) == whole[:3]


def test_an_advance_that_was_ended_can_be_made_again(built: Built, tmp_path: Path,
                                                     monkeypatch: pytest.MonkeyPatch) -> None:
    """The accounts are written before the present moves."""
    folder = built.begin(tmp_path / "c", "132/81")
    write(folder, 'day = "132/99"\nabout = "Mill"')
    whole, real = tmp_path / "whole", campaign_files.os.replace
    shutil.copytree(folder, whole)
    run("campaign", "advance", whole, "132/100")

    def stop(source: Path, target: Path) -> None:
        if target.name == "campaign.json":
            raise KeyboardInterrupt
        real(source, target)

    monkeypatch.setattr(campaign_files.os, "replace", stop)
    with pytest.raises(KeyboardInterrupt):
        advance(folder, "132/100")
    assert (folder / "shown.jsonl").exists()
    monkeypatch.setattr(campaign_files.os, "replace", real)
    run("campaign", "advance", folder, "132/100")
    assert _lines(folder) == _lines(whole)


def test_an_evening_is_written_down_before_its_last_move(stricken: Built, tmp_path: Path) -> None:
    """``advance`` reaches the day on which the party arrives before ``place`` says where."""
    ids, there = stricken.ids, tmp_path / "there"
    name, _ = next(iter(_residents(stricken.begin(there, "132/95", place="n2")).values()))
    entry = f'day = "132/95"\nabout = ["Mill", "{name}"]'
    for n, place in enumerate((("--lon", 58, "--lat", 41), (ids["n2"],))):
        before, after = (stricken.begin(tmp_path / f"{n}{x}", "132/81") for x in "ab")
        write(after, entry)
        for folder in (before, after):
            run("campaign", "advance", folder, "132/95")
            run("campaign", "place", folder, *place)
        write(before, entry)
        run("campaign", "journal", before)
        assert (before / "shown.jsonl").read_bytes() == (after / "shown.jsonl").read_bytes()
        told = {line["account"].get("about"): line for line in _lines(after)}
        mill, person = told["Mill"], told[name]
        assert mill["id"] == ids["n2" if n else "f3"] and ("problem" in person) != bool(n)
        # A move on a later day turns nothing to another thing.
        run("campaign", "advance", after, "132/97")
        run("campaign", "place", after, ids["h"])
        assert [line for line in _lines(after) if "about" in line["account"]] == [
            line for line in told.values() if "about" in line["account"]]


def test_a_stay_tells_the_town_and_what_went_on_there(built: Built, tmp_path: Path) -> None:
    folder, ids = built.begin(tmp_path / "c", "132/81"), built.ids
    run("campaign", "place", folder, ids["n2"])
    run("campaign", "advance", folder, "132/103")
    assert not (folder / "shown.jsonl").exists()  # the party is still there
    run("campaign", "place", folder, ids["h"], "--left", "132/102")
    stay, = _lines(folder)
    assert stay["account"] == {"place": ids["n2"], "since": "132/81", "until": "132/102"}
    assert stay["name"] == "Mill" and stay["band"] == 2
    page, _, there = _plain(stay["text"]).partition("**In that time**".replace("*", ""))
    assert "It is held by Asterland." in page  # the war ends two days after they left
    events = [line.partition(" · ")[::2] for line in there.strip().splitlines()]
    assert [(when.split(" (")[0], what.split(":")[0]) for when, what in events] == [
        ("- 132, day 81", "Unrest in Mill"), ("- 132, day 88", "Unrest in Mill"),
        ("- 132, day 91", "An earthquake"), ("- 132, day 101", "Sack of Mill")]


@pytest.mark.parametrize("read", [True, False])
def test_the_words_of_a_card_are_kept(built: Built, tmp_path: Path,
                                      capsys: pytest.CaptureFixture[str], read: bool) -> None:
    folder = built.begin(tmp_path / "c", "132/81")
    offers = said(capsys, "campaign", "cards", folder)
    card = next(found[0] for line in offers if (found := re.search(r"card(-[a-z0-9]+)+", line)))
    run("campaign", "cards", folder, "--pin", card, "--force")
    kept, = (json.loads(line) for line in (folder / "cards.jsonl").read_text(
        encoding="utf-8").splitlines())
    write(folder, f'day = "132/81"\ncard = "{card}"\nabout = "Mill"')
    if read:
        run("campaign", "journal", folder)
    run("campaign", "cards", folder, "--drop", card)
    run("campaign", "advance", folder, "+5")
    line, = (line for line in _lines(folder) if "card" in line["account"])
    assert line == {"account": {"day": "132/81", "card": card}, "title": kept["words"]["title"],
                    "text": kept["words"]["scene"]}
    run("pages", folder)
    told = built.page(folder, "n2").partition("\n## Told to the players\n")[2]
    assert f"> {kept['words']['title']}\n" in told
    # What only the game master knows of it is not kept for the players.
    assert not [key for key in ("asks", "truth", "delay") if str(kept["words"][key]) in str(line)]


def _residents(folder: Path) -> Mapping[Identity, tuple[str, Person]]:
    played = play(folder)
    return Days(played).day(played.present).residents()


def test_what_changes_ahead_changes_no_resident(stricken: Built, tmp_path: Path) -> None:
    folder, other = (stricken.begin(tmp_path / name, "132/81") for name in "ab")
    before, plague = _residents(folder), stricken.ids["plague"]
    run("campaign", "forecast", folder, "--shift", plague, "140/1")
    assert _residents(folder) == before
    run("campaign", "forecast", folder, "--cancel", plague)
    assert _residents(folder) == before
    for of in (folder, other):
        run("campaign", "advance", of, "134/1")
    spared, struck = (before.keys() & _residents(of).keys() for of in (folder, other))
    assert len(struck) < 0.7 * len(spared)
    assert all(_residents(folder)[person][0] == before[person][0] for person in spared)


def test_a_resident_told_of_can_be_told_of_again(
        stricken: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """From another town, and when the plague has taken him."""
    folder = stricken.begin(tmp_path / "c", "132/81")
    people = _residents(folder)
    run("campaign", "advance", (other := stricken.begin(tmp_path / "d", "132/81")), "134/1")
    living = _residents(other)
    lives, dead = (next(person for person in people if (person in living) is lived
                        and sum(people[person][0] == name for name, _ in people.values()) == 1)
                   for lived in (True, False))
    write(folder, *(f'day = "{day}"\nabout = "{about}"\nlevel = "known"\nby = "a smith"'
                    for day in ("132/81", "134/1")
                    for about in (lives, people[lives][0], dead, people[dead][0])))
    run("campaign", "advance", folder, "132/90")
    run("campaign", "place", folder, stricken.ids["n1"])
    run("campaign", "advance", folder, "134/1")
    first, later = ({line["account"]["about"]: line for line in _lines(folder)
                     if line["account"].get("day") == day} for day in ("132/81", "134/1"))
    for person in (lives, dead):
        name = people[person][0]
        for lines in (first, later):
            for about in (str(person), name):
                assert (lines[about]["id"], lines[about]["name"]) == (str(person), name)
                assert " in [Hollow](" in lines[about]["text"] or (
                    lines is later and person == dead
                    and lines[about]["text"] == "A resident.\n")
    # The homes' knowledge counts the rows of the build, and a resident is none.
    told = refused(capsys, "know", folder, str(lives))
    assert "is not a row" in told and "They were told by a smith on 132, day 81: known." in told


def test_a_person_of_the_scenario_is_no_resident(tmp_path: Path,
                                                 capsys: pytest.CaptureFixture[str]) -> None:
    world = _world()
    witch = world.thing("witch", EntityKind.PERSON, 90, "n2", identity=authored("person", "annis"))
    assert world.scenario is not None
    world.scenario = replace(world.scenario, names=(*world.scenario.names,
                                                    NameRow(witch, "Black Annis")))
    folder = Built(world, tmp_path).begin(tmp_path / "c", "132/81")
    write(folder, 'day = "132/81"\nabout = "Black Annis"\nlevel = "rumour"')
    assert any(line.startswith("  - Black Annis: person Black Annis, ")
               for line in said(capsys, "campaign", "journal", folder))
    assert _lines(folder)[0]["text"] == "A person.\n"


def test_a_resident_is_kept(built: Built, tmp_path: Path,
                            capsys: pytest.CaptureFixture[str]) -> None:
    """The file is what keeps a resident: the name found on that day, and what there is to tell."""
    folder = built.begin(tmp_path / "c", "132/81")
    played = play(folder)
    person, (name, who) = next(iter(Days(played).day(played.present).residents().items()))
    write(folder, f'day = "132/81"\nabout = "{name}"', f'day = "132/82"\nabout = "{person}"\n'
                                                       'level = "rumour"')
    run("campaign", "advance", folder, "+1")
    known, heard = _lines(folder)
    assert known["id"] == heard["id"] == str(person) and known["name"] == heard["name"] == name
    assert heard["text"] == "A resident.\n"
    assert f"{132 - who.born} years old" in known["text"] and "Hollow](../town/" in known["text"]


def test_a_fault_in_the_file_is_one_line(built: Built, tmp_path: Path,
                                         capsys: pytest.CaptureFixture[str]) -> None:
    folder = built.begin(tmp_path / "c", "132/81")
    for text, problem in (("{", "shown.jsonl: line 1:"),
                          ('{"account": {"day": "132/81"}}', "about"),
                          ('{"account": {"day": "132", "about": "x", "level": "known"}}',
                           "day needs a day")):
        (folder / "shown.jsonl").write_text(text + "\n", encoding="utf-8")
        assert problem in refused(capsys, "campaign", "journal", folder)


# What the game master reads of it


def test_the_game_masters_pages_say_what_was_told(built: Built, tmp_path: Path) -> None:
    folder, ids = built.begin(tmp_path / "c", "132/81"), built.ids
    write(folder, f'day = "132/90"\nabout = ["Mill", "{ids["war"]}"]\nby = "a sailor"\n'
          'words = "It stands well."\nnote = """He\nlies."""\nlevel = "rumour"')
    run("campaign", "place", folder, ids["n2"])
    run("campaign", "advance", folder, "132/85")
    run("campaign", "place", folder, ids["h"])
    run("campaign", "advance", folder, "132/99")
    run("pages", folder)
    page, _, told = built.page(folder, "n2").partition("\n## Told to the players\n")
    first, second = told.split("\n### ")[1:]
    assert first == ("132, day 90 · a sailor · rumour\n\n> It stands well.\n\nA town.\n\n"
                     "Your note: He lies.\n")
    assert second.startswith("132, day 81 to 132, day 85 · they were there · known\n\n")
    kept = next(line for line in _lines(folder) if "place" in line["account"])
    assert _plain(second.split("\n\n", 1)[1]) == _plain(kept["text"]) and "](" not in second
    # The war has no account: on the day of the entry it was still to come.
    assert "Told to the players" not in built.page(folder, "war") + built.page(folder, "n1")
    # A page says what the journal held when it was written, and the rest of it stays the same.
    write(folder)
    run("pages", folder, "--only", ids["n2"])
    again, _, told = built.page(folder, "n2").partition("\n## Told to the players\n")
    assert again == page and told.split("\n### ")[1:] == [second]


def test_now_md_recalls_the_last_entries(built: Built, tmp_path: Path) -> None:
    folder = built.begin(tmp_path / "c", "132/81")
    write(folder, *(f'day = "132/{day}"\nabout = "Mill"' for day in range(81, 87)),
          'day = "132/87"\nwords = "We *slept* badly."\nnote = "They\\nare watched."',
          'day = "132/95"\nwords = "Later."')

    def recalled() -> list[str]:
        text = (folder / "now.md").read_text(encoding="utf-8")
        head = "## Last told to the players, with your notes (secret)\n\n"
        return text.partition(head)[2].partition("\n\n## ")[0].splitlines()

    assert recalled() == []
    run("campaign", "advance", folder, "132/90")
    lines = recalled()
    assert lines[:2] == [
        '- entry 7, 132, day 87: "We \\*slept\\* badly."', "  - note: They are watched."]
    assert lines[2:4] == ["- entry 6, 132, day 86: Mill", "  - about Mill"]
    assert len(lines) == 2 + 4 * 2
    run("pages", folder)
    kind, key = built.ids["n2"].split("-", 1)
    assert recalled()[3] == f"  - about [Mill](pages/{kind}/{key}.md)"


def test_know_lists_what_was_told(built: Built, tmp_path: Path,
                                  capsys: pytest.CaptureFixture[str]) -> None:
    folder, ids = built.begin(tmp_path / "c", "132/81"), built.ids
    before = said(capsys, "know", folder, ids["n2"])
    write(folder, 'day = "132/81"\nabout = "Mill"\nby = "a sailor"',
          'day = "132/81"\nabout = "Mill"\nlevel = "detailed"',
          'day = "132/81"\nabout = "Hollow"')
    assert said(capsys, "know", folder, ids["n2"]) == [
        *before, "  told by a sailor on 132, day 81: known",
        "  told on 132, day 81: detailed"]
