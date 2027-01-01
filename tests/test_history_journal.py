"""The journal of a campaign and where its party was (LW-G3), on the written history of
``history_campaign_world.py``: what an entry is taken for, what is refused, and the stays."""

import json
import re
import shutil
import tomllib
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
from history_campaign_world import make_campaign_world, on
from history_knowledge_world import World
from jsonschema import Draft202012Validator
from test_history_campaign_readers import Built, run

from map_maker.history.application.cards import ResidentNames, townsfolk
from map_maker.history.application.journal import RESIDENTS, Days
from map_maker.history.application.people import first_century
from map_maker.history.application.reading import play
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import opaque, parse_secret
from map_maker.history.domain.names import NAMES_STAGE, NameRow
from map_maker.history.domain.record import EventKind, Fact, FactOp, Origin, Predicate
from map_maker.terrain.domain.seeds import stage_seed

ROOT = Path(__file__).resolve().parents[1]
JOURNAL = json.loads((ROOT / "schemas/history/journal-v1.schema.json").read_text(encoding="utf-8"))
CAMPAIGN = json.loads((ROOT / "schemas/history/campaign-v1.schema.json").read_text(
    encoding="utf-8"))


def _world() -> World:
    """The campaign's world with a second town Mill far in the east, a town called Brann as the
    kingdom is, and the great city f2 renamed Cinderhold on the first day of 133."""
    world = make_campaign_world()
    assert world.scenario is not None
    named = {world.ids["f3"]: "Mill", world.ids["f1"]: "Brann"}
    world.scenario = replace(world.scenario, names=(
        *(row for row in world.scenario.names if row.id not in named),
        *(NameRow(identity, name) for identity, name in named.items())))
    by = world.event("renamed", EventKind.UNREST, on(133, 1), "f2", (("f2", "town"),))
    world.rows[200][2].append(Fact(FactOp.SET, world.ids["f2"], Predicate.NAMED, None,
                                   "Cinderhold", on(133, 1), by, Origin.GENERATED, 0.0, 0.0))
    return world


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> Built:
    return Built(_world(), tmp_path_factory.mktemp("journal"))


def _valid(schema: dict[str, Any], value: Any) -> bool:
    return Draft202012Validator(schema).is_valid(value)  # pyright: ignore[reportUnknownMemberType]


def write(folder: Path, *entries: str) -> None:
    """A journal of entries, each the lines of its table; one the schema takes."""
    text = "".join(f"[[entry]]\n{entry}\n\n" for entry in entries)
    assert _valid(JOURNAL, tomllib.loads(text))
    (folder / "journal.toml").write_text(text, encoding="utf-8")


def said(capsys: pytest.CaptureFixture[str], *words: object) -> list[str]:
    """The lines a command prints."""
    capsys.readouterr()
    run(*words)
    return capsys.readouterr().out.splitlines()


def refused(capsys: pytest.CaptureFixture[str], *words: object) -> str:
    """The one line a refused command says."""
    capsys.readouterr()
    run(*words, fails=True)
    out = capsys.readouterr()
    assert not out.out and out.err.count("\n") == 1
    return out.err


def _meant(lines: Sequence[str]) -> dict[str, str]:
    """The identity each name of a journal was taken for."""
    return {found[1]: found[2] for line in lines
            if (found := re.fullmatch(r"  - (.+?): .+\((\S+)\)", line))}


def _wrong(lines: Sequence[str]) -> list[str]:
    return list(lines[lines.index("**Not understood**") + 2:]) \
        if "**Not understood**" in lines else []


def _state(folder: Path) -> dict[str, Any]:
    value = json.loads((folder / "campaign.json").read_text(encoding="utf-8"))
    assert _valid(CAMPAIGN, value)
    return value


def _day(year: int, day: int) -> dict[str, object]:
    return {"year": year, "day": day, "precision": "day"}


def test_a_name_means_what_had_it_on_its_day(built: Built, tmp_path: Path,
                                             capsys: pytest.CaptureFixture[str]) -> None:
    folder, ids = built.begin(tmp_path / "c", "132/81"), built.ids
    old = play(folder).names.lookup(Identity.parse(ids["f2"]), None, 132)
    write(folder,
          'day = "132/90"\nabout = ["mill", "town Brann", "kingdom brann", "HOUSE ASTER"]',
          f'day = "132/91"\nabout = ["{old}", "Cinderhold", "Brann"]',
          f'day = "133/1"\nabout = ["Cinderhold", "{old}", "{ids["war"]}"]',
          'day = "134/1"\nabout = ["House Corvin", "Wick"]\nwords = "So they say."')
    run("campaign", "advance", folder, "134/100")
    lines = said(capsys, "campaign", "journal", folder)
    assert lines[0] == "# Journal up to 134, day 100"
    assert lines[2:7] == [
        "- entry 1, 132, day 90: mill, town Brann, kingdom brann, HOUSE ASTER",
        f"  - mill: town Mill, 192 km away; known ({ids['n2']})",
        f"  - town Brann: town Brann, 1,462 km away; known ({ids['f1']})",
        f"  - kingdom brann: kingdom Brann, {lines[5].split(', ')[1].split(';')[0]}; known "
        f"({ids['b']})",
        f"  - HOUSE ASTER: house House Aster, 413 km away; known ({ids['ha']})"]
    meant = _meant(lines)
    assert meant[old] == meant["Cinderhold"] == ids["f2"]
    assert meant[ids["war"]] == ids["war"]
    assert f"  - House Corvin: house House Corvin, 413 km away; rumour ({ids['hc']})" in lines
    # A name of a later day, of an earlier one, of two kinds, and of a town not yet founded.
    assert _wrong(lines) == [
        '- entry 2, 132, day 91, "Cinderhold": nothing had this name then',
        '- entry 2, 132, day 91, "Brann": it was the name of a kingdom and of a town: write '
        f'"kingdom Brann" or an identity, {" or ".join(sorted((ids["b"], ids["f1"])))}',
        f'- entry 3, 133, day 1, "{old}": nothing had this name then',
        '- entry 4, 134, day 1, "Wick": nothing had this name then']


def test_the_nearest_of_two_is_meant(built: Built, tmp_path: Path,
                                     capsys: pytest.CaptureFixture[str]) -> None:
    folder, ids = built.begin(tmp_path / "c", "132/81"), built.ids
    write(folder, 'day = "132/81"\nabout = "Mill"', 'day = "132/110"\nabout = "Mill"')
    run("campaign", "advance", folder, "+20")
    run("campaign", "place", folder, "--lon", 58, "--lat", 41)
    run("campaign", "advance", folder, "+20")
    lines = said(capsys, "campaign", "journal", folder)
    first, second = (line for line in lines if line.startswith("  - Mill: "))
    assert ids["n2"] in first and ids["f3"] in second  # each by where the party was that day


def test_an_identity_of_the_players_and_a_resident(built: Built, tmp_path: Path,
                                                   capsys: pytest.CaptureFixture[str]) -> None:
    folder, ids = built.begin(tmp_path / "c", "132/81"), built.ids
    played = play(folder)
    town, year = Identity.parse(ids["h"]), 132
    folk = townsfolk(played.reading, played.scenario, first_century(played.scenario, year))
    called = ResidentNames(played.scenario, stage_seed(played.build.seed, NAMES_STAGE)).of
    persons = folk.listing(town, year, RESIDENTS).persons
    names = [" ".join(called(person)) for person in persons]
    name = next(name for name in names if names.count(name) == 1)
    seen = opaque(Identity.parse(ids["i1"]), parse_secret(played.campaign.secret))
    write(folder, f'day = "132/81"\nabout = ["{name.upper()}", "resident {name}", "{seen}"]',
          'day = "132/82"\nabout = ["town-0000000000zz", "event-0000000000zz", "Sea-Gate"]',
          f'day = "132/83"\nabout = "{ids["w1"]}"')
    run("campaign", "advance", folder, "+3")
    lines = said(capsys, "campaign", "journal", folder)
    meant = _meant(lines)
    assert meant[name.upper()] == meant[f"resident {name}"] \
        == str(persons[names.index(name)].id)
    assert any(line.startswith(f"  - {name.upper()}: resident {name}; known (person-")
               for line in lines)
    assert meant[str(seen)] == ids["i1"]
    assert [line.split('": ')[1] for line in _wrong(lines)] == [
        "nothing had this identity then", "nothing had this identity then",
        "nothing had this name then", "nothing had this identity then"]


def test_entries_wait_and_change_nothing(built: Built, tmp_path: Path,
                                         capsys: pytest.CaptureFixture[str]) -> None:
    folder = built.begin(tmp_path / "c", "132/81")
    plain = tmp_path / "plain"
    shutil.copytree(folder, plain)
    text = ('# The second evening\n[[entry]]\nday = "132/95"\nwords = """\nThe mill burns.\n'
            'Nobody saw who."""\nby = "a carter"\nnote = "We did."\n\n'
            '[[entry]]\nday = "132/85"\nmap = "province"\nat = [12, 31.5]\n')
    (folder / "journal.toml").write_text(text, encoding="utf-8")
    lines = said(capsys, "campaign", "journal", folder)
    assert lines == [
        "# Journal up to 132, day 81", "", "No entry of journal.toml has been reached yet.", "",
        "**Where the party was**", "", "- Hollow, since 132, day 81", "", "**Still to come**", "",
        "- entry 2, 132, day 85: a province map",
        '- entry 1, 132, day 95: a carter, "The mill burns."']
    assert "In the journal:" in said(capsys, "campaign", "advance", folder, "132/90")
    lines = said(capsys, "campaign", "advance", folder, "132/95")
    assert lines[lines.index("In the journal:") + 1] == (
        '  entry 1, 132, day 95: a carter, "The mill burns."')
    lines = said(capsys, "campaign", "journal", folder)
    assert lines[2:6] == ["- entry 2, 132, day 85: a province map",
                          "  - province map of 100 km about 12, 31.5",
                          '- entry 1, 132, day 95: a carter, "The mill burns."',
                          "  - note: We did."]
    assert (folder / "journal.toml").read_text(encoding="utf-8") == text
    assert "In the journal:" not in said(capsys, "campaign", "advance", folder, "+1")
    run("campaign", "advance", plain, "+15")
    for name in ("campaign.json", "forecast.jsonl"):
        assert (folder / name).read_bytes() == (plain / name).read_bytes()


@pytest.mark.parametrize(("text", "message"), [
    ("[[entry]\n", "journal.toml: not TOML ("),
    ('day = "132/81"\n', "journal.toml: a journal holds tables [[entry]] and nothing else."),
    ('[[entry]]\nwords = "A."', "entry 1: it needs the day it was told, such as day = "
                                '"132/81".'),
    ('[[entry]]\nday = "132/90"\nwords = "A."\n[[entry]]\nday = "132/90"\nword = "B."',
     "entry 2 (132/90): 'word' is none of its keys, which are day, about, level, words, by, "),
    ('[[entry]]\nday = "132/361"\nwords = "A."',
     "entry 1 (132/361): Day 361 is not a day of the year."),
    ('[[entry]]\nday = "132"\nwords = "A."',
     "entry 1 (132): 'day' has a day, such as 132/81."),
    ('[[entry]]\nday = 132\nwords = "A."', "entry 1 (132): 'day' is a text."),
    ('[[entry]]\nday = "132/80"\nwords = "A."',
     "entry 1 (132/80): the campaign began on 132, day 81; what the party knew before is told on "
     "that day."),
    ('[[entry]]\nday = "132/90"\nnote = "A."',
     "it needs one of 'about', 'words', 'card' and 'map'."),
    ('[[entry]]\nday = "132/90"\nwords = " "', "'words' is a text."),
    ('[[entry]]\nday = "132/90"\nabout = ["Mill", 3]', "'about' is a name or an identity, or "),
    ('[[entry]]\nday = "132/90"\nabout = ["Mill", "Mill"]', "'about' names a thing twice."),
    ('[[entry]]\nday = "132/90"\nabout = "Mill"\nlevel = "unknown"',
     "'level' is one of rumour, known, detailed."),
    ('[[entry]]\nday = "132/90"\nwords = "A."\nlevel = "known"',
     "'level' says how much is told of what 'about' names."),
    ('[[entry]]\nday = "132/90"\nwords = "A."\nkm = 5', "'km' goes with 'map'."),
    ('[[entry]]\nday = "132/90"\nmap = "world"\nat = [0, 0]',
     "'map' is one of local, province, region."),
    ('[[entry]]\nday = "132/90"\nmap = "local"', "a map lies about the position 'at' or what "),
    ('[[entry]]\nday = "132/90"\nmap = "local"\nabout = "Mill"\nkm = 61',
     "A local map reaches up to 60 km, not 61."),
    ('[[entry]]\nday = "132/90"\nmap = "local"\nat = [200, 0]', "entry 1 (132/90): "),
    ('[[entry]]\nday = "132/90"\nmap = "local"\nat = [20]', "'at' is a longitude and a "),
])
def test_a_fault_is_refused_by_every_command(
        built: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str], text: str, message: str
        ) -> None:
    folder = built.begin(tmp_path / "c", "132/81")
    (folder / "journal.toml").write_text(text, encoding="utf-8")
    before = {path.name: path.read_bytes() for path in folder.iterdir()}
    for words in (("campaign", "journal", folder), ("campaign", "advance", folder, "+1"),
                  ("campaign", "place", folder, built.ids["n1"]),
                  ("campaign", "forecast", folder, "--cancel", built.ids["war"]),
                  ("campaign", "export", folder, "--output", tmp_path / "x.player"),
                  ("know", folder, built.ids["h"])):
        assert message in refused(capsys, *words)
    run("pages", folder, fails=True)  # it says how far it has read before
    assert message in capsys.readouterr().err.splitlines()[-1]
    assert not (tmp_path / "x.player").exists()
    assert {path.name: path.read_bytes() for path in folder.iterdir()} == before


def test_the_stays_of_the_party(built: Built, tmp_path: Path,
                                capsys: pytest.CaptureFixture[str]) -> None:
    folder, ids = built.begin(tmp_path / "c", "132/81"), built.ids
    run("campaign", "advance", folder, "+20")
    lines = said(capsys, "campaign", "place", folder, ids["n2"], "--left", "132/93")
    assert "The party was in Hollow, from 132, day 81 to 132, day 93." in lines
    assert _state(folder)["been"] == [
        {"place": {"town": ids["h"]}, "since": _day(132, 81), "until": _day(132, 93)}]
    assert _state(folder)["since"] == _day(132, 101)
    # Said again on the same day: the place left at once does not count.
    lines = said(capsys, "campaign", "place", folder, ids["n1"])
    assert "Mill does not count: the party came there today." in lines
    assert _state(folder)["place"] == {"town": ids["n1"]}
    assert [stay["place"]["town"] for stay in _state(folder)["been"]] == [ids["h"]]
    # A place the party is at already is no news.
    run("campaign", "advance", folder, "+5")
    same = (folder / "campaign.json").read_bytes()
    run("campaign", "place", folder, ids["n1"])
    assert (folder / "campaign.json").read_bytes() == same
    assert "The party has been there since 132, day 101" in refused(
        capsys, "campaign", "place", folder, ids["n1"], "--left", "132/103")
    for left in ("132/100", "132/107"):
        assert "The party was at its last place from 132, day 101 on, so it did not leave it on " \
            f"{left.replace('/', ', day ')}; the present is 132, day 106." in refused(
                capsys, "campaign", "place", folder, ids["c1"], "--left", left)
    assert (folder / "campaign.json").read_bytes() == same
    lines = said(capsys, "campaign", "place", folder, "--lon", 13, "--lat", 32)
    assert ("The party was in Nettle, from 132, day 101 to 132, day 106. If it set out earlier, "
            "say when with --left YEAR/DAY.") in lines
    assert said(capsys, "campaign", "journal", folder)[-3:] == [
        "- Hollow, from 132, day 81 to 132, day 93", "- Nettle, from 132, day 101 to 132, day 106",
        "- 13, 32, since 132, day 106"]


def test_the_last_stay_goes_on_when_the_party_never_left(built: Built, tmp_path: Path) -> None:
    folder, ids = built.begin(tmp_path / "c", "132/81"), built.ids
    began = (folder / "campaign.json").read_bytes()
    run("campaign", "place", folder, ids["n1"])
    run("campaign", "place", folder, ids["h"])
    assert (folder / "campaign.json").read_bytes() == began
    run("campaign", "advance", folder, "+3")
    before = (folder / "campaign.json").read_bytes()
    run("campaign", "place", folder, ids["n1"])
    # A second word on the day the party left puts that right as well.
    run("campaign", "place", folder, ids["n2"], "--left", "132/82")
    assert _state(folder)["been"][0]["until"] == _day(132, 82)
    run("campaign", "place", folder, ids["h"])
    assert (folder / "campaign.json").read_bytes() == before


def test_a_present_put_back_forgets_the_stays_after_it(built: Built, tmp_path: Path,
                                                       capsys: pytest.CaptureFixture[str]
                                                       ) -> None:
    folder, ids = built.begin(tmp_path / "c", "132/81"), built.ids
    for town in ("n1", "n2"):
        run("campaign", "advance", folder, "+10")
        run("campaign", "place", folder, ids[town])
    path = folder / "campaign.json"
    state = _state(folder)
    state["present"] = _day(132, 95)
    path.write_text(json.dumps(state), encoding="utf-8")
    assert said(capsys, "campaign", "journal", folder)[-2:] == [
        "- Hollow, from 132, day 81 to 132, day 91", "- Nettle, since 132, day 91"]
    # Everything that is written of the campaign says so.
    lines = said(capsys, "campaign", "advance", folder, "+1")
    assert lines[0].endswith("The party is at Nettle.")
    assert (folder / "now.md").read_text(encoding="utf-8").startswith("# Nettle: 132, day 96")
    assert _state(folder)["place"] == {"town": ids["n1"]}
    path.write_text(json.dumps(_state(folder) | {"present": _day(132, 95)}), encoding="utf-8")
    run("campaign", "place", folder, ids["c1"])
    state = _state(folder)
    assert [stay["until"]["day"] for stay in state["been"]] == [91, 95]
    assert state["place"] == {"town": ids["c1"]} and state["since"] == _day(132, 95)


@pytest.mark.parametrize(("change", "message"), [
    ({"since": _day(132, 80)}, "at its first place since the day the campaign began"),
    ({"since": _day(132, 90)}, "at its first place since the day the campaign began"),
    ({"been": [{"since": _day(132, 81), "until": _day(132, 85)}]},
     "The party came to a place on 132, day 81, before it left the last one."),
    ({"been": [{"since": _day(132, 85), "until": _day(132, 81)}]},
     "The party left a place on 132, day 81, before it came there on 132, day 85."),
    ({"been": [{"since": _day(132, 81)}]}, "a place in been"),
    ({"been": {}}, "been is a list"),
])
def test_stays_that_cannot_be_are_refused(
        built: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str],
        change: dict[str, Any], message: str) -> None:
    folder = built.begin(tmp_path / "c", "132/81")
    state = _state(folder)
    if isinstance(change.get("been"), list):
        change = {"been": [{"place": state["place"], **stay} for stay in change["been"]]}
    (folder / "campaign.json").write_text(json.dumps(state | change), encoding="utf-8")
    assert message in refused(capsys, "campaign", "journal", folder)


def test_a_card_is_the_one_kept_where_the_party_was(built: Built, tmp_path: Path,
                                                    capsys: pytest.CaptureFixture[str]) -> None:
    folder, ids = built.begin(tmp_path / "c", "132/81"), built.ids
    offers = said(capsys, "campaign", "cards", folder)
    card = next(found[0] for line in offers if (found := re.search(r"card(-[a-z0-9]+)+", line)))
    write(folder, f'day = "132/81"\ncard = "{card}"', f'day = "132/85"\ncard = "{card}"')
    run("campaign", "advance", folder, "+2")
    assert _wrong(said(capsys, "campaign", "journal", folder)) == [
        f"- entry 1, 132, day 81, the card {card}: cards.jsonl keeps no such card in Hollow"]
    run("campaign", "cards", folder, "--pin", card, "--force")
    run("campaign", "place", folder, ids["n2"])
    run("campaign", "advance", folder, "+2")
    lines = said(capsys, "campaign", "journal", folder)
    kept, = (json.loads(line) for line in (folder / "cards.jsonl").read_text(
        encoding="utf-8").splitlines())
    assert f"  - the card {card}: {kept['words']['title']}" in lines
    assert _wrong(lines) == [
        f"- entry 2, 132, day 85, the card {card}: cards.jsonl keeps no such card in Mill"]


def test_an_earlier_day_is_read_as_it_was(built: Built, tmp_path: Path) -> None:
    """The world of a day since the campaign began is that of a campaign whose present it is."""
    early, late = (built.begin(tmp_path / name, "132/81") for name in ("early", "late"))
    run("campaign", "advance", early, "+20")
    run("campaign", "advance", late, "+21")
    run("campaign", "place", late, built.ids["n2"])
    run("campaign", "advance", late, "+300")
    then, now = play(early), play(late).on(play(early).present)
    assert now.rows == then.rows and now.texts == then.texts and now.begun == then.begun
    assert now.campaign == replace(then.campaign, secret=now.campaign.secret)
    assert Days(now).name(Identity.parse(built.ids["f2"]), now.present) \
        == Days(then).name(Identity.parse(built.ids["f2"]), then.present) != "Cinderhold"
