"""What the players' version holds of what their party was told and saw (LW-G3): the accounts
beside what the homes know, on pages, in the journal, on the map and in the search. On the
written history of ``test_history_accounts.py``, whose island city of Thaw has not heard of the
town of Mill."""

import json
import re
import sqlite3
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from history_knowledge_world import RADIUS_KM
from jsonschema import Draft202012Validator
from test_history_accounts import SECRETS, _entries, _world  # pyright: ignore[reportPrivateUsage]
from test_history_campaign_readers import (
    Built,
    _mapped,  # pyright: ignore[reportPrivateUsage]
    _shown,  # pyright: ignore[reportPrivateUsage]
    of_the_homes,
    run,
)
from test_history_journal import said, write

from map_maker.history.adapters.overlays import PlayerOverlays
from map_maker.history.application import knowledge
from map_maker.history.domain.names import NameRow
from map_maker.terrain.adapters.known_mask import KnownMask, known_level
from map_maker.terrain.adapters.map_overlays import Labels, Points

SCHEMA = json.loads((Path(__file__).resolve().parents[1]
                     / "schemas/history/player-v1.schema.json").read_text(encoding="utf-8"))
SAILOR = """day = "132/110"
about = ["Mill", "{war}"]
by = "an old sailor"
words = '''The mill grinds bones.

Ask the miller.'''"""


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> Built:
    return Built(_mapped(_world()), tmp_path_factory.mktemp("learned"))


def _export(built: Built, folder: Path, output: Path) -> Path:
    knowledge.export_campaign(folder, output, planet=built.world.planet)
    return output


def _rows(output: Path) -> list[dict[str, Any]]:
    """The lines of ``accounts.jsonl``, each one the schema takes."""
    rows = [json.loads(line)
            for line in (output / "accounts.jsonl").read_bytes().splitlines()]
    check = Draft202012Validator({**SCHEMA, "$ref": "#/$defs/account"})
    assert all(check.is_valid(row) for row in rows)  # pyright: ignore[reportUnknownMemberType]
    return rows


def _page(output: Path, name: str) -> str:
    """The page of the thing whose accounts have a name."""
    kind, key = next(row["id"] for row in _rows(output) if row["name"] == name).split("-", 1)
    return (output / "pages" / kind / f"{key}.md").read_text(encoding="utf-8")


def _bytes(output: Path) -> dict[str, bytes]:
    return {path.relative_to(output).as_posix(): path.read_bytes()
            for path in output.rglob("*") if path.is_file()}


# Beside what the homes know


def test_what_the_homes_know_is_untouched(built: Built, tmp_path: Path) -> None:
    told, plain = (built.begin(tmp_path / name, "132/81", place="i1")
                   for name in ("told", "plain"))
    write(told, *(entry for day in (81, 85, 90, 95, 99, 104, 120)
                  for entry in _entries(built, f"132/{day}")))
    for folder in (told, plain):
        run("campaign", "advance", folder, "133/100")
    a, b = (_export(built, folder, tmp_path / f"{folder.name}.player") for folder in (told, plain))
    homes = of_the_homes(b)
    assert of_the_homes(a) == homes and len(homes) > 40
    assert len(_rows(a)) > 200 and len(_rows(b)) == 1  # of the one the stay in Thaw alone


def test_a_thing_known_by_accounts_alone_has_a_page(built: Built, tmp_path: Path) -> None:
    folder = built.begin(tmp_path / "c", "132/81", place="i1")
    write(folder, 'day = "132/90"\nabout = "Mill"', SAILOR.format(war=built.ids["war"]))
    run("campaign", "advance", folder, "133/100")
    output = _export(built, folder, tmp_path / "a.player")
    head, sailor, before = re.split("\n### ", _page(output, "Mill"))
    assert head.split("---\n", 2)[2] == (
        "\n[History](../index.md) / [What you have learned](../journal.md)\n\n# Mill\n\n"
        "A town.\n\n## What you have learned\n")
    assert sailor == ("132, day 110 · an old sailor\n\n> The mill grinds bones.\n>\n"
                      "> Ask the miller.\n")
    # Of the kingdom, which Thaw knows, there is a page to follow; the town near it is a name.
    kept = next(row for row in _rows(output) if row["name"] == "Mill" and "words" not in row)
    assert before == f"132, day 90\n\n{kept['text']}"
    assert "held by [Asterland](../kingdom/" in before and "near Nettle |" in before
    for path in re.findall(r"\]\((\S+?)\)", _page(output, "Mill")):
        assert (output / "pages/town" / path).is_file()
    # The war has a page by what Thaw heard; what the sailor said of it stands below that.
    war = _page(output, "Conquest by Brann")
    assert war.index("## Participants") < war.index("## What you have learned") \
        < war.index("> The mill grinds bones.") < war.index("changed hands by force")


def test_the_journal_of_the_players(built: Built, tmp_path: Path) -> None:
    folder = built.begin(tmp_path / "c", "132/81", place="i1")
    write(folder, 'day = "132/90"\nabout = ["Mill", "Nowhere"]\nmap = "province"\nnote = "a lie"',
          'day = "132/90"\nwords = "We slept badly."', 'day = "132/91"\nabout = "Nowhere"',
          'day = "132/92"\nmap = "region"\nat = [-20.5, 24.98]\nkm = 250')
    run("campaign", "advance", folder, "132/95")
    run("campaign", "place", folder, "--lon", 58, "--lat", 41)
    run("campaign", "advance", folder, "132/99")
    text = (_export(built, folder, tmp_path / "a.player") / "pages/journal.md").read_text(
        encoding="utf-8")
    text = re.sub(r"\]\([a-z]+/[a-z0-9]+\.md\)", "](page)", text)
    assert text == """---
kind: "journal"
---

[History](index.md) · up to 132, day 99

# What you have learned

## Since 132, day 95

You are at 58.00° E, 41.00° N.

## 132, day 81 to 132, day 95

You were in [Thaw](page).

## 132, day 92

You saw a region map: 250 km about 20.50° W, 24.98° N.

## 132, day 90

> We slept badly.

## 132, day 90

About [Mill](page).

You saw a province map: 100 km about Mill.

## All you were told of

**Towns**

- [Mill](page)
- [Thaw](page)
"""
    index = (tmp_path / "a.player/pages/index.md").read_text(encoding="utf-8")
    assert "\n[What you have learned](journal.md), by day.\n" in index
    page = _page(tmp_path / "a.player", "Thaw")
    assert "\n### 132, day 81 to 132, day 95 · you were there\n" in page


def test_a_thing_is_called_as_it_was_last_told_of(tmp_path: Path) -> None:
    """Mill is renamed in 133; Thaw does not hear of it, and the party only when it is told of
    the town again."""
    world = _world()
    assert world.scenario is not None
    mill = world.ids["n2"]
    world.scenario = replace(world.scenario, names=(
        *(row for row in world.scenario.names if row.id != mill),
        NameRow(mill, "Mill", until=133), NameRow(mill, "Emptymill", start=133)))
    built = Built(_mapped(world), tmp_path)
    folder = built.begin(tmp_path / "c", "132/81", place="i1")
    entries = [f'day = "{day}"\nabout = "{mill}"' for day in ("132/90", "134/1")]
    write(folder, entries[0])
    run("campaign", "advance", folder, "134/1")
    first = _export(built, folder, tmp_path / "a.player")
    assert "\n# Mill\n" in _page(first, "Mill")
    assert not [name for name, data in _bytes(first).items() if b"Emptymill" in data]
    write(folder, *entries)
    second = _export(built, folder, tmp_path / "b.player")
    assert "\n# Emptymill\n" in _page(second, "Mill")
    towns = PlayerOverlays(second, _shown(built.world)).overlays(134).layers["towns"]
    assert isinstance(towns, Points) and "Emptymill" in towns.names


# On the map and in the search


def test_what_was_told_is_on_the_map(built: Built, tmp_path: Path) -> None:
    folder, world = built.begin(tmp_path / "c", "132/81", place="i1"), built.world
    entries = ('day = "132/90"\nabout = "Mill"', 'day = "132/91"\nabout = "Nettle"\n'
               'level = "rumour"', 'day = "132/92"\nmap = "province"\nat = [58, 41]')

    def of(name: str) -> tuple[float, float]:
        place = world.place(name)
        assert place.lon is not None and place.lat is not None
        return place.lon, place.lat

    # At Mill, 30 km from it, at the middle of the map, 90 km from that, and in Thaw.
    lon, lat = of("n2")
    at = np.array([(lon, lat), (lon, lat + 0.28), (58, 41), (58, 41.8), of("i1")])

    def seen(name: str, *entries: str) -> tuple[set[str], list[int]]:
        write(folder, *entries)
        run("campaign", "journal", folder)
        shown = PlayerOverlays(_export(built, folder, tmp_path / name), _shown(world))
        layers = shown.overlays(133).layers
        towns, labels = layers["towns"], layers["names"]
        assert isinstance(towns, Points) and isinstance(labels, Labels)
        assert set(towns.names) <= set(labels.text)
        assert shown.town_ids == sorted(shown.town_ids)
        for town, node in zip(shown.town_ids, shown.town_node.tolist(), strict=True):
            if shown.names[town] == "Mill":
                assert node == world.nodes["n2"]
        return set(towns.names), shown.known_levels(at[:, 0], at[:, 1]).tolist()

    run("campaign", "advance", folder, "133/100")
    before, heard = seen("a.player")
    assert "Mill" not in before and heard == [0, 0, 0, 0, 3]
    after, known = seen("b.player", *entries)
    assert after == before | {"Mill"} and known == [0, 0, 2, 2, 3]
    # The land about Mill stands apart from what the homes know; of a rumour there is no place.
    with np.load(tmp_path / "b.player/map/known.npz") as data:
        told = KnownMask(data["planet.told"], np.zeros((0, 4)))
        north = np.array([0.0, 0.28, 0.65])  # 30 and 70 km
        assert known_level(told, lon + 0 * north, lat + north, RADIUS_KM).tolist() == [0, 0, -1]
        assert data["area.told"].sum() == 2  # the province map, and the town they stay in
    assert seen("c.player") == (before, heard)  # what an entry gave goes with it


def test_a_thing_is_found_by_what_was_told_of_it(built: Built, tmp_path: Path) -> None:
    folder = built.begin(tmp_path / "c", "132/81", place="i1")
    write(folder, 'day = "132/90"\nabout = "Mill"', SAILOR.format(war=built.ids["war"]))
    run("campaign", "advance", folder, "133/100")
    output = _export(built, folder, tmp_path / "a.player")
    ids = {row["name"]: row["id"] for row in _rows(output)}
    with sqlite3.connect(output / "index.sqlite") as db:
        def found(words: str) -> set[str]:
            return {row[0] for row in db.execute(
                "SELECT t.id FROM text_fts JOIN text t ON t.n = text_fts.rowid "
                "WHERE text_fts MATCH ?", (words,))}

        assert found("bones") == {ids["Mill"], ids["Conquest by Brann"]}
        assert found('"capital of" AND asterland') == {ids["Mill"]}
        body, = db.execute("SELECT body FROM text WHERE id = ?", (ids["Mill"],)).fetchone()
        assert "Belongs to: Asterland (since 30s (about 11 AR))" in body.splitlines()
        assert not db.execute("SELECT 1 FROM entity WHERE id = ?", (ids["Mill"],)).fetchall()


# What stays with the game master


def test_the_version_tells_no_secret(built: Built, tmp_path: Path,
                                     capsys: pytest.CaptureFixture[str]) -> None:
    """The party lives in Mill with its cult; of an entry its note and of a card all but its
    title and scene stay behind."""
    folder = built.begin(tmp_path / "c", "132/81")
    run("campaign", "place", folder, built.ids["n2"])
    offers = said(capsys, "campaign", "cards", folder)
    card = next(found[0] for line in offers if (found := re.search(r"card(-[a-z0-9]+)+", line)))
    run("campaign", "cards", folder, "--pin", card, "--force")
    kept, = map(json.loads, (folder / "cards.jsonl").read_text(encoding="utf-8").splitlines())
    write(folder, *_entries(built, "132/95"), f'day = "132/95"\ncard = "{card}"',
          'day = "132/95"\nabout = "Mill"\nwords = "All is well."\nnote = "The reeve lies."')
    run("campaign", "advance", folder, "132/95")
    output = _export(built, folder, tmp_path / "a.player")
    texts = {name: data.decode("utf-8", "replace") for name, data in _bytes(output).items()}
    journal = texts["pages/journal.md"]
    assert kept["words"]["title"] in journal and "> All is well." in journal
    words = kept["words"]
    behind = [*SECRETS, "The reeve lies", words["truth"], words["delay"],
              *(end for end in words["ends"])]
    assert len(behind) > 5
    assert not [(name, secret) for name, text in texts.items() for secret in behind
                if str(secret) in text]


def test_a_secret_that_was_told_is_there(built: Built, tmp_path: Path,
                                         monkeypatch: pytest.MonkeyPatch) -> None:
    folder = built.begin(tmp_path / "c", "132/81", place="i1")
    write(folder, 'day = "132/90"\nabout = "the Drowned Choir"')
    run("campaign", "advance", folder, "132/95")
    output = _export(built, folder, tmp_path / "a.player")
    assert "Its high seat is Mill" in _page(output, "the Drowned Choir")
    # The leak check reads the accounts as well: without its leave the name is refused.
    def none(_: object) -> list[str]:
        return []

    monkeypatch.setattr(knowledge, "given_words", none)
    with pytest.raises(ValueError, match="holds the name of a hidden row: 'the drowned choir'"):
        _export(built, folder, tmp_path / "b.player")


def test_an_identity_of_the_build_in_an_entry_is_refused(
        built: Built, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = built.begin(tmp_path / "c", "132/81", place="i1")
    write(folder, f'day = "132/81"\nwords = "Look for {built.ids["n2"]}."\nabout = "Mill"')
    before = _bytes(folder)
    run("campaign", "export", folder, "--output", tmp_path / "a.player", fails=True)
    assert "accounts.jsonl line 1.words: holds the true identity" in capsys.readouterr().err
    assert not (tmp_path / "a.player/manifest.json").exists() and _bytes(folder) == before


def test_words_pasted_from_elsewhere(built: Built, tmp_path: Path) -> None:
    """With line ends that JSON does not know, and a speaker of two lines."""
    folder = built.begin(tmp_path / "c", "132/81", place="i1")
    write(folder, 'day = "132/81"\nabout = "Mill\\u2028"\nwords = "One.\\u2028Two.\\u0085Three."\n'
                  'by = "a smith\\n---"')
    for name in ("a", "b"):
        output = _export(built, folder, tmp_path / f"{name}.player")
        told = next(row for row in _rows(output) if row["source"] == "entry")
        assert told["words"] == "One.\u2028Two.\x85Three." and told["by"] == "a smith ---"
        assert "### 132, day 81 · a smith ---\n\n> One.\n> Two.\n> Three.\n" in _page(
            output, "Mill")


# Over time


def test_one_step_gives_the_version_of_three(built: Built, tmp_path: Path) -> None:
    found: list[dict[str, bytes]] = []
    for name, steps in (("three", 3), ("one", 1)):
        folder = built.begin(tmp_path / name, "132/81")
        write(folder, *(entry for day in (85, 99) for entry in _entries(built, f"132/{day}")))
        for _ in range(steps):
            run("campaign", "advance", folder, f"+{21 // steps}")
        for again in ("a", "b"):
            found.append(_bytes(_export(built, folder, tmp_path / f"{name}-{again}.player")))
    assert found[0] == found[1] == found[2] == found[3]


def test_accounts_go_on_when_nobody_is_left_at_home(built: Built, tmp_path: Path) -> None:
    """Wick is left in 150; what the party is told after that is in the version all the same."""
    folder = built.begin(tmp_path / "c", "140/1", place="w1")
    write(folder, 'day = "155/7"\nabout = "Hollow"')
    run("campaign", "advance", folder, "160/1")
    output = _export(built, folder, tmp_path / "a.player")
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["observer"]["date"]["year"] == 150
    hollow, = (row for row in _rows(output) if row["name"] == "Hollow")
    assert hollow["day"] == {"year": 155, "day": 7, "precision": "day"}
    assert "· up to 160, day 1\n" in (output / "pages/journal.md").read_text(encoding="utf-8")
