"""The player export and its leak check (LW-G1), on the small written history of the
knowledge tests."""

import json
import re
import shutil
import sqlite3
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from typing import Any, cast

import numpy as np
import pytest
from history_knowledge_world import World, make_world, write_planet, write_world
from jsonschema import Draft202012Validator

from map_maker.cli import main
from map_maker.history.adapters.player_export import (
    INDEX,
    MANIFEST,
    LeakError,
    check_leaks,
    read_manifest,
)
from map_maker.history.application import knowledge
from map_maker.history.application.knowledge import Exported, export_player
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import opaque
from map_maker.history.domain.names import NameRow
from map_maker.history.domain.scenario import TextRow
from map_maker.history.pipeline import player

ROOT = Path(__file__).resolve().parents[1]
SCHEMA: dict[str, Any] = json.loads(
    (ROOT / "schemas/history/player-v1.schema.json").read_text(encoding="utf-8"))
SECRET = "5e" * 32
OTHER = "a7" * 32
LINK = re.compile(r"\]\(([^)]+\.md)\)")


@pytest.fixture(scope="module")
def world() -> World:
    """The written history; the owner calls its hidden cult Veilward."""
    found = make_world()
    assert found.scenario is not None
    found.scenario = replace(found.scenario, names=(
        *found.scenario.names, NameRow(found.ids["cult"], "Veilward")))
    return found


@pytest.fixture(scope="module")
def build(world: World, tmp_path_factory: pytest.TempPathFactory) -> Path:
    folder = tmp_path_factory.mktemp("player")
    return write_world(world, folder / "world.history", write_planet(world, folder / "planet"))


def _export(world: World, build: Path, folder: Path, home: str = "h", secret: str = SECRET,
            year: str = "200") -> Exported:
    return export_player(build, [str(world.ids[home])], year, folder, secret=secret,
                         planet=world.planet)


@pytest.fixture(scope="module")
def home(world: World, build: Path, tmp_path_factory: pytest.TempPathFactory) -> Exported:
    return _export(world, build, tmp_path_factory.mktemp("exports") / "home.player")


def _rows(folder: Path, name: str) -> list[dict[str, Any]]:
    return [json.loads(line) for path in sorted((folder / "centuries").glob(f"*/{name}"))
            for line in path.read_text(encoding="utf-8").splitlines()]


def _by_id(folder: Path) -> dict[str, dict[str, Any]]:
    return {row["id"]: row for name in ("entities.jsonl", "events.jsonl")
            for row in _rows(folder, name)}


def _manifest(folder: Path) -> dict[str, Any]:
    return cast(dict[str, Any], read_manifest(folder))


def _shown(world: World, name: str, secret: str = SECRET) -> str:
    return str(opaque(world.ids[name], bytes.fromhex(secret)))


def test_the_export_holds_what_the_home_knows(world: World, home: Exported) -> None:
    folder = home.folder
    validator = Draft202012Validator(SCHEMA)
    manifest = _manifest(folder)
    validator.validate(manifest)  # pyright: ignore[reportUnknownMemberType]
    for path in sorted(folder.rglob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            validator.validate(json.loads(line))  # pyright: ignore[reportUnknownMemberType]
    rows = _by_id(folder)
    level = {name: rows[_shown(world, name)]["level"] if _shown(world, name) in rows else None
             for name in world.ids}
    assert level["h"] == "detailed" and level["n1"] == "known" and level["c1"] == "known"
    assert level["e"] == "rumour" and level["raid"] == "detailed"
    assert level["burned"] == "known"  # the owner's custom event, 26 hours away
    for hidden in ("f1", "f3", "i1", "cult", "ward", "sack"):
        assert level[hidden] is None, hidden
    # A rumour's place is the centre of a coarse cell and its date a century.
    empire = rows[_shown(world, "e")]
    assert set(empire["where"]) == {"lon", "lat", "cell"} and empire["where"]["cell"][:2] == "8/"
    assert empire["born"] == {"year": 0, "precision": "century"}
    # The owner's text marked for players, its hidden town written as a kind's word.
    assert rows[_shown(world, "c1")]["text"] == ("Silverford keeps the river tolls; the toll "
                                                 "road runs to a town.")
    assert "text" not in rows[_shown(world, "h")]
    names = [json.loads(line) for line in
             (folder / "names.jsonl").read_text(encoding="utf-8").splitlines()]
    assert {"id": _shown(world, "c1"), "name": "Silverford",
            "by": str(opaque(Identity("people", "lowlanders"), bytes.fromhex(SECRET)))} in names
    assert not list(folder.rglob("fates.jsonl"))  # the fates are the game master's (LW-R5)
    facts = _rows(folder, "facts.jsonl")
    assert {"s": _shown(world, "n1"), "p": "belongs_to", "o": _shown(world, "a")}.items() <= \
        next(f for f in facts if f["s"] == _shown(world, "n1") and f["p"] == "belongs_to").items()
    assert all(f["at"]["year"] <= 200 for f in facts)
    # The map: the home's region, the land near known towns, the kingdoms on it.
    with np.load(folder / "map/known.npz") as known:
        planet = known["planet.known.npy"]
        assert planet.shape == (6, 1024, 1024) and 0 < planet.mean() < 0.2
        assert known["area.km.npy"].tolist() == [300.0]
        assert known["area.map.npy"].tolist() == [1]
    with np.load(folder / "present/state.npz") as present:
        kingdoms = [str(k) for k in present["kingdom.id.npy"]]
        assert _shown(world, "a") in kingdoms and _shown(world, "c") not in kingdoms
        assert (present["place.kingdom.npy"] == kingdoms.index(_shown(world, "a"))).any()
    assert manifest["observer"]["homes"] == [_shown(world, "h")]
    assert INDEX not in manifest["files"] and home.pages > 20


def test_what_hidden_things_would_give_away_is_held_back(world: World,
                                                         home: Exported) -> None:
    folder = home.folder
    rows = _by_id(folder)
    # A known raid at the gate of a town the home does not know shows a coarse place.
    gate = rows[_shown(world, "gate")]
    assert gate["level"] == "known" and gate["where"]["cell"].startswith("8/")
    assert rows[_shown(world, "n1")]["where"]["cell"].startswith("12/")  # its own place
    # A drought still under way in 200 shows no end, in the row, the index and the page.
    drought = rows[_shown(world, "drought")]
    assert drought["level"] == "detailed" and drought["under_way"] is True
    assert "lasts" not in drought  # nor its effect's length, which would end in 230
    assert drought["effects"] == [{"lever": "harvest", "target": _shown(world, "a"),
                                   "factor": 0.8}]
    with closing(sqlite3.connect(folder / INDEX)) as db:
        assert db.execute('SELECT "end" FROM event WHERE id = ?',
                          (_shown(world, "drought"),)).fetchone() == (None,)
        assert db.execute("SELECT ended FROM entity WHERE id = ?",
                          (_shown(world, "a"),)).fetchone() == (None,)
    # The end of a kingdom the home may not know is not told of the kingdom that took it.
    ended = rows[_shown(world, "end_d")]
    assert ended["who"] == [{"role": "kingdom"}, {"id": _shown(world, "a"), "role": "taker"}]
    kingdom_page = (folder / "pages/kingdom" / f"{_shown(world, 'a').partition('-')[2]}.md")
    assert "ended:" not in kingdom_page.read_text(encoding="utf-8").split("\n---\n")[0]
    event_page = (folder / "pages/event" / f"{_shown(world, 'end_d').partition('-')[2]}.md")
    assert "a kingdom" in event_page.read_text(encoding="utf-8").lower()
    # A renaming's end after the date is not told.
    names = [json.loads(line) for line in
             (folder / "names.jsonl").read_text(encoding="utf-8").splitlines()]
    assert {"id": _shown(world, "a"), "name": "Asterland", "from": 150} in names
    # A calendar players get is shown as written, though its names are those of hidden
    # towns: the people count their years from Ashgrove, the crown's first month is Thaw
    # and its feast is of Ashgrove.
    calendar = json.loads((folder / "calendars.json").read_text(encoding="utf-8"))
    local = {tuple(found["used_by"]): found for found in calendar["local"]}
    people = str(opaque(Identity("people", "lowlanders"), bytes.fromhex(SECRET)))
    assert sorted(local) == sorted([(_shown(world, "a"),), (people,)])
    crown = local[(_shown(world, "a"),)]
    assert crown["epoch_year"] == 20
    assert [m["name"] for m in crown["months"]] == ["Thaw", "Harvest"]
    assert crown["festivals"] == [{"name": "Feast of Ashgrove", "month": 2, "day": 1}]
    assert crown["era"] == "AR" and crown["week"] == ["First", "Second"]
    assert local[(people,)]["era"] == "Ashgrove"
    assert [m["name"] for m in local[(people,)]["months"]] == ["Spring", "Autumn"]
    assert " AR" in kingdom_page.read_text(encoding="utf-8")
    town_page = (folder / "pages/town" / f"{_shown(world, 'n1').partition('-')[2]}.md")
    assert " AR" in town_page.read_text(encoding="utf-8")  # a town of A: the crown's
    people_page = (folder / "pages/kingdom" / f"{_shown(world, 'b').partition('-')[2]}.md")
    text = people_page.read_text(encoding="utf-8")
    assert "Spring" not in text and "Autumn" not in text and " AR" not in text
    # The map's kingdoms and towns are listed by their keys, never by their age.
    with np.load(folder / "present/state.npz") as present:
        for name in ("kingdom.id.npy", "town.id.npy"):
            listed = [str(k) for k in present[name]]
            assert listed == sorted(listed)


def test_bounded_lists_count_only_what_the_players_get(
        world: World, build: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A bounded row of a box and a bounded timeline name and count the rows of the
    export, never those of the record (bounds lowered so this small history meets them):
    B holds three towns, of which the home knows one; the sack by A is hidden."""
    from map_maker.history.pipeline import pages

    monkeypatch.setattr(pages, "MAX_LISTED", 1)
    monkeypatch.setattr(pages, "MAX_TIMELINE", 2)
    folder = _export(world, build, tmp_path / "bounded.player").folder  # the check passed
    rows = _by_id(folder)
    facts = _rows(folder, "facts.jsonl")

    def page(name: str) -> str:
        key = _shown(world, name).partition("-")[2]
        return (folder / "pages/kingdom" / f"{key}.md").read_text(encoding="utf-8")

    def holds(text: str) -> str:
        (line,) = [line for line in text.splitlines() if line.startswith("| Holds |")]
        return line

    assert sum(_shown(world, town) in rows for town in ("f1", "f2", "f3")) == 1
    b = page("b")
    assert "more" not in holds(b) and "It holds 1 town." in b
    a_id = _shown(world, "a")
    a_towns = {_shown(world, t).partition("-")[2] for t in ("h", "n1", "n2", "c1")
               if _shown(world, t) in rows}
    a = page("a")
    listed = f"_list/kingdom/{a_id.partition('-')[2]}-belongs_to.md"
    assert f"and [{len(a_towns) - 1} more](../{listed})" in holds(a)
    every = (folder / "pages" / listed).read_text(encoding="utf-8")
    assert set(re.findall(r"\(\.\./\.\./town/([^)]+)\.md\)", every)) == a_towns
    touching = {row["id"] for row in rows.values() if row["id"].startswith("event-") and (
        any(who.get("id") == a_id for who in row.get("who", []))
        or row["where"].get("at") == a_id
        or any(effect.get("target") == a_id for effect in row.get("effects", [])))}
    touching |= {fact["by"] for fact in facts if "by" in fact and a_id in (fact["s"],
                                                                            fact.get("o"))}
    assert _shown(world, "sack") not in rows
    more = re.search(r"\nAnd \[(\d+) more events\]\(\.\./(_list/[^)]+)\), by century", a)
    assert more is not None and int(more[1]) == len(touching) - 2
    whole = (folder / "pages" / more[2]).read_text(encoding="utf-8")
    assert set(re.findall(r"\(\.\./\.\./(event-[^)]+)\.md\)",
                          whole.replace("event/", "event-"))) == touching
    # The order is the export's own: a row's level, then a town's size band on its map,
    # then the events it holds of the town, then the opaque key.
    with np.load(folder / "present/state.npz") as present:
        band = dict(zip((str(k) for k in present["town.id.npy"]),
                        present["town.band.npy"].tolist(), strict=True))
    level = {"rumour": 1, "known": 2, "detailed": 3}

    def held(town: str) -> int:
        return sum(town in {w.get("id") for w in row.get("who", [])}
                   or row["where"].get("at") == town for row in rows.values()
                   if row["id"].startswith("event-")) + sum(
            "by" in fact and town in (fact["s"], fact.get("o")) for fact in facts)

    greatest = min((f"town-{t}" for t in a_towns), key=lambda t: (
        -(level[rows[t]["level"]] + band.get(t, 0) / 10), -held(t), t))
    assert f"(../town/{greatest.partition('-')[2]}.md)" in holds(a)


def test_two_observers_know_different_rows(world: World, build: Path, home: Exported,
                                           tmp_path: Path) -> None:
    east = _export(world, build, tmp_path / "east.player", home="f2")
    near, far = _by_id(home.folder), _by_id(east.folder)
    assert _shown(world, "n1") in near and _shown(world, "n1") not in far
    assert _shown(world, "f1") in far and _shown(world, "f1") not in near
    assert far[_shown(world, "f2")]["level"] == "detailed"
    assert near[_shown(world, "f2")]["level"] == "known"
    other = _export(world, build, tmp_path / "other.player", secret=OTHER)
    assert set(_by_id(other.folder)).isdisjoint(near)  # another secret, other keys
    assert len(_by_id(other.folder)) == len(near)


def test_the_same_inputs_give_the_same_bytes(world: World, build: Path, home: Exported,
                                             tmp_path: Path) -> None:
    again = _export(world, build, tmp_path / "again.player")
    first, second = _manifest(home.folder), _manifest(again.folder)
    assert first == second
    for name in first["files"]:
        assert (home.folder / name).read_bytes() == (again.folder / name).read_bytes(), name
    assert (home.folder / MANIFEST).read_bytes() == (again.folder / MANIFEST).read_bytes()


def test_every_identity_resolves_inside_the_export(home: Exported) -> None:
    folder = home.folder
    exported = set(_by_id(folder))
    for row in _rows(folder, "facts.jsonl"):
        assert {row["s"], row.get("o", row["s"]), row.get("by", row["s"])} <= exported
    for row in _by_id(folder).values():
        for who in row.get("who", []):
            assert "id" not in who or who["id"] in exported
        assert row.get("where", {}).get("at", next(iter(exported))) in exported
    for path in sorted((folder / "pages").rglob("*.md")):
        for target in LINK.findall(path.read_text(encoding="utf-8")):
            assert path.parent.joinpath(target).resolve().is_file(), (path, target)


def test_an_existing_folder_is_refused(world: World, build: Path, home: Exported) -> None:
    with pytest.raises(FileExistsError):
        _export(world, build, home.folder)


# The leak check


def _planted(home: Exported, tmp_path: Path) -> Path:
    copy = tmp_path / "planted.player"
    shutil.copytree(home.folder, copy)
    (copy / MANIFEST).unlink()
    return copy


def _refused(home: Exported, folder: Path, problem: str) -> None:
    with pytest.raises(LeakError, match=problem):
        check_leaks(folder, home.secrets)


def test_the_check_passes_a_correct_export(home: Exported, tmp_path: Path) -> None:
    # Every file but the manifest, the index in its place.
    assert check_leaks(_planted(home, tmp_path), home.secrets) == home.files


def test_a_hidden_name_in_a_page(world: World, home: Exported, tmp_path: Path) -> None:
    copy = _planted(home, tmp_path)
    page = next((copy / "pages" / "town").glob("*.md"))
    page.write_text(page.read_text(encoding="utf-8") + "\nThey trade with Veilward.\n",
                    encoding="utf-8")
    # The game master is told the text and the row whose name it holds.
    _refused(home, copy, re.escape(f"name of a hidden row: 'veilward' (the name of "
                                   f"{world.ids['cult']}), in 'They trade with Veilward.'"))


def test_a_hidden_name_in_a_json_string(world: World, home: Exported, tmp_path: Path) -> None:
    copy = _planted(home, tmp_path)
    with (copy / "names.jsonl").open("a", encoding="utf-8") as stream:
        stream.write(json.dumps({"id": _shown(world, "h"), "name": "Veilward"}) + "\n")
    _refused(home, copy, "names.jsonl line .*'veilward'")


def test_a_hidden_name_in_an_archive(world: World, home: Exported, tmp_path: Path) -> None:
    copy = _planted(home, tmp_path)
    path = copy / "present/state.npz"
    with np.load(path) as data:
        arrays = {name.removesuffix(".npy"): data[name] for name in data.files}
    arrays["kingdom.id"] = np.append(arrays["kingdom.id"], "the road to Veilward")
    path.unlink()
    with path.open("xb") as stream:
        np.savez(stream, allow_pickle=False, **arrays)
    _refused(home, copy, "state.npz:kingdom.id.*'veilward'")


def test_a_hidden_name_in_the_index(world: World, home: Exported, tmp_path: Path) -> None:
    copy = _planted(home, tmp_path)
    with closing(sqlite3.connect(copy / INDEX)) as db:
        db.execute("UPDATE text SET body = body || ' Veilward' WHERE n = 1")
        db.commit()
    _refused(home, copy, "index.sqlite:text row 1.*'veilward'")
    copy = _planted(home, tmp_path / "fts")
    with closing(sqlite3.connect(copy / INDEX)) as db:  # in the full-text index alone
        db.execute("INSERT INTO text_fts (rowid, name, body) VALUES (9999, 'x', 'Veilward')")
        db.commit()
    _refused(home, copy, "full-text index text_fts holds words its text does not have")


def test_a_true_identity(world: World, home: Exported, tmp_path: Path) -> None:
    copy = _planted(home, tmp_path)
    page = copy / "pages" / "index.md"
    page.write_text(page.read_text(encoding="utf-8") + f"\nSee {world.ids['n1']}.\n",
                    encoding="utf-8")
    _refused(home, copy, f"true identity {world.ids['n1']}")


# An error in what the export makes is caught: the names it may hold are taken from the
# inputs, never from what it wrote.


def test_a_text_that_names_a_hidden_row(world: World, build: Path, tmp_path: Path,
                                        monkeypatch: pytest.MonkeyPatch) -> None:
    true_texts = player.player_texts

    def leaking(*args: Any) -> dict[Identity, str]:
        # The hidden town's token written out as a hidden row's name (the cult's: the
        # town's own, Ashgrove, is also a calendar's name that players get).
        return {i: text.replace("to a town", "to Veilward")
                for i, text in true_texts(*args).items()}

    monkeypatch.setattr(player, "player_texts", leaking)
    with pytest.raises(LeakError, match="'veilward'"):
        _export(world, build, tmp_path / "text.player")


def test_a_name_row_that_bears_a_hidden_name(world: World, build: Path, tmp_path: Path,
                                             monkeypatch: pytest.MonkeyPatch) -> None:
    true_names = knowledge.player_names

    def leaking(*args: Any) -> player.PlayerNames:
        shown = true_names(*args)
        rows = shown.rows[0]
        return player.PlayerNames((*shown.rows, {"id": rows["id"], "name": "Veilward"}),
                                  shown.shown)

    monkeypatch.setattr(knowledge, "player_names", leaking)
    with pytest.raises(LeakError, match="'veilward'"):
        _export(world, build, tmp_path / "names.player")


def test_a_calendar_that_bears_a_hidden_name(world: World, build: Path, tmp_path: Path,
                                             monkeypatch: pytest.MonkeyPatch) -> None:
    true_calendars = knowledge._calendars  # pyright: ignore[reportPrivateUsage]

    def leaking(*args: Any) -> Any:
        written, shown, users = true_calendars(*args)
        local = cast(list[dict[str, Any]], written["local"])
        written = {**written, "local": [{**local[0], "era": "Veilward"}, *local[1:]]}
        return written, shown, {user: replace(calendar, era="Veilward")
                                for user, calendar in users.items()}

    monkeypatch.setattr(knowledge, "_calendars", leaking)
    with pytest.raises(LeakError, match="'veilward'"):
        _export(world, build, tmp_path / "calendar.player")


def test_a_date_unknown_beside_a_hidden_row_called_time(tmp_path: Path) -> None:
    # The words written for a date that shows none are those of every export, so a hidden
    # row called Time does not refuse it.
    found = make_world()
    assert found.scenario is not None
    found.scenario = replace(
        found.scenario,
        names=(*found.scenario.names, NameRow(found.ids["cult"], "Time")),
        text=(TextRow(found.ids["c1"], "The tolls end {date:end}.", players=True),))
    built = write_world(found, tmp_path / "world.history",
                        write_planet(found, tmp_path / "planet"))
    exported = _export(found, built, tmp_path / "time.player")
    assert _by_id(exported.folder)[_shown(found, "c1")]["text"] == \
        "The tolls end at a time unknown."


def _rewrite(copy: Path, name: str, change: Any) -> None:
    for path in sorted((copy / "centuries").glob(f"*/{name}")):
        lines = path.read_text(encoding="utf-8").splitlines()
        rows = [json.loads(line) for line in lines]
        for row in rows:
            if change(row):
                path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows),
                                encoding="utf-8")
                return
    raise AssertionError("no row to change")


def test_an_exact_year_in_a_known_row(world: World, home: Exported, tmp_path: Path) -> None:
    copy = _planted(home, tmp_path)

    def exact(row: dict[str, Any]) -> bool:
        if row["level"] != "known":
            return False
        row["born"] = {"year": 33, "precision": "year"}
        return True

    _rewrite(copy, "entities.jsonl", exact)
    _refused(home, copy, "finer than known allows")


def test_an_at_in_a_rumour_row(world: World, home: Exported, tmp_path: Path) -> None:
    copy = _planted(home, tmp_path)

    def located(row: dict[str, Any]) -> bool:
        if row["level"] != "rumour" or "where" not in row:
            return False
        row["where"]["at"] = _shown(world, "h")
        return True

    _rewrite(copy, "entities.jsonl", located)
    _refused(home, copy, "a rumour's place shows")


def test_a_fact_dated_after_the_date(world: World, home: Exported, tmp_path: Path) -> None:
    copy = _planted(home, tmp_path)

    def later(row: dict[str, Any]) -> bool:
        row["at"] = {"year": 250, "precision": "decade"} if row["level"] == "known" \
            else {"year": 250, "precision": "year"}
        return True

    _rewrite(copy, "facts.jsonl", later)
    _refused(home, copy, "dated after the date of the export")


def test_a_refused_export_has_no_manifest(world: World, build: Path, tmp_path: Path,
                                          monkeypatch: pytest.MonkeyPatch) -> None:
    from map_maker.history.application import knowledge

    real = knowledge.write_files

    def leaky(folder: Path, files: Any) -> None:
        real(folder, files)
        (folder / "pages.md").write_text(str(world.ids["f3"]), encoding="utf-8")

    monkeypatch.setattr(knowledge, "write_files", leaky)
    with pytest.raises(LeakError, match=r"pages.md"):
        _export(world, build, tmp_path / "leaky.player")
    assert not (tmp_path / "leaky.player" / MANIFEST).exists()
    assert (tmp_path / "leaky.player" / "pages").is_dir()  # left for the game master to see


def test_a_secret_drawn_for_an_export_is_kept_with_the_build(world: World, build: Path,
                                                              tmp_path: Path) -> None:
    drawn = export_player(build, [str(world.ids["h"])], "200", tmp_path / "keyed.player",
                          planet=world.planet)
    kept = build / "player-secrets" / "keyed.player.secret"
    assert drawn.secret_file == kept and not drawn.secret_reused
    assert sorted(p.name for p in tmp_path.iterdir()) == ["keyed.player"]  # nothing beside
    secret = kept.read_text(encoding="ascii").strip()
    assert len(secret) == 64
    # The hashes of the game master's inputs are kept beside it, not in the export.
    inputs = json.loads((build / "player-secrets" / "keyed.player.inputs.json").read_bytes())
    assert drawn.inputs_file == build / "player-secrets" / "keyed.player.inputs.json"
    assert sorted(inputs) == ["build_sha256", "knowledge_sha256"]
    assert inputs["build_sha256"] == json.loads((build / MANIFEST).read_bytes())["build_sha256"]
    assert sorted(_manifest(drawn.folder)) == ["algorithm", "campaign_sha256", "files",
                                               "observer", "schema"]
    for path in drawn.folder.rglob("*"):
        assert not path.is_file() or secret.encode() not in path.read_bytes().lower(), path
    # An export of the same name uses the kept secret again: the same keys, the same files.
    again = export_player(build, [str(world.ids["h"])], "200",
                          tmp_path / "later" / "keyed.player", planet=world.planet)
    assert again.secret_reused and again.secret_file == kept
    assert _manifest(again.folder)["files"] == _manifest(drawn.folder)["files"]
    given = _export(world, build, tmp_path / "given" / "keyed.player")  # --secret wins
    assert given.secret_file is None
    assert _manifest(given.folder)["files"] != _manifest(drawn.folder)["files"]
    # An export that holds the secret of its keys would undo them.
    copy = _planted(drawn, tmp_path / "planted")
    page = copy / "pages" / "index.md"
    page.write_text(page.read_text(encoding="utf-8") + f"\n{secret}\n", encoding="utf-8")
    _refused(drawn, copy, "secret of the export's keys")


def test_rows_out_of_their_shown_order_in_the_index(home: Exported, tmp_path: Path) -> None:
    copy = _planted(home, tmp_path)
    with closing(sqlite3.connect(copy / INDEX)) as db:
        db.execute("CREATE TEMP TABLE moved AS SELECT * FROM entity WHERE rowid = 1")
        db.execute("DELETE FROM entity WHERE rowid = 1")
        db.execute("INSERT INTO entity SELECT * FROM moved")
        db.commit()
    _refused(home, copy, "index.sqlite:entity: holds its rows in another order")
    copy = _planted(home, tmp_path / "map")
    path = copy / "present/state.npz"
    with np.load(path) as data:
        arrays = {name.removesuffix(".npy"): data[name] for name in data.files}
    arrays["town.id"] = arrays["town.id"][::-1]
    path.unlink()
    with path.open("xb") as stream:
        np.savez(stream, allow_pickle=False, **arrays)
    _refused(home, copy, "town.id: lists its rows in another order")


def test_an_exact_place_on_a_hidden_town(world: World, home: Exported, tmp_path: Path) -> None:
    copy = _planted(home, tmp_path)
    town = next(e for e in world.rows[100][0] if e.id == world.ids["f1"]).where

    def pinned(row: dict[str, Any]) -> bool:
        if row["id"] != _shown(world, "gate"):
            return False
        row["where"] = {"lon": town.lon, "lat": town.lat, "cell": str(town.cell)}
        return True

    _rewrite(copy, "events.jsonl", pinned)
    _refused(home, copy, "exact place of something hidden")


def test_the_end_of_an_event_under_way(world: World, home: Exported, tmp_path: Path) -> None:
    copy = _planted(home, tmp_path)

    def effect_length(row: dict[str, Any]) -> bool:
        if row["id"] != _shown(world, "drought"):
            return False
        row["effects"][0]["years"] = 50
        return True

    _rewrite(copy, "events.jsonl", effect_length)
    _refused(home, copy, r"shows a length \(years\) that reaches past the date")
    copy = _planted(home, tmp_path / "lasts")

    def ending(row: dict[str, Any]) -> bool:
        if row["id"] != _shown(world, "drought"):
            return False
        del row["under_way"]
        row["lasts"] = {"years": 50}
        return True

    _rewrite(copy, "events.jsonl", ending)
    _refused(home, copy, "end of an event after the date")


def test_a_future_renaming_and_a_hidden_name_in_a_calendar(world: World, home: Exported,
                                                           tmp_path: Path) -> None:
    copy = _planted(home, tmp_path)
    path = copy / "names.jsonl"
    path.write_text(path.read_text(encoding="utf-8").replace(
        '"from":150,', '"from":150,"until":300,'), encoding="utf-8")
    _refused(home, copy, "a name's 'until' is after the date")
    copy = _planted(home, tmp_path / "calendar")
    path = copy / "calendars.json"
    calendar = json.loads(path.read_text(encoding="utf-8"))
    calendar["local"][0]["era"] = "Veilward"
    path.write_text(json.dumps(calendar), encoding="utf-8")
    _refused(home, copy, "calendars.json.*'veilward'")


def test_an_end_told_of_another_kingdom(world: World, home: Exported, tmp_path: Path) -> None:
    copy = _planted(home, tmp_path)
    page = copy / "pages/kingdom" / f"{_shown(world, 'a').partition('-')[2]}.md"
    text = page.read_text(encoding="utf-8")
    page.write_text(text.replace("\nborn:", "\nended: {year: 150, precision: year}\nborn:", 1),
                    encoding="utf-8")
    _refused(home, copy, f"{_shown(world, 'a')} ends by no event of its own")
    copy = _planted(home, tmp_path / "index")
    with closing(sqlite3.connect(copy / INDEX)) as db:
        db.execute("UPDATE entity SET ended = 150, ended_precision = 'year' WHERE id = ?",
                   (_shown(world, "a"),))
        db.commit()
    _refused(home, copy, f"{_shown(world, 'a')} ends by no event of its own")


# The commands


def test_know_prints_a_level_and_its_terms(world: World, build: Path,
                                           capsys: pytest.CaptureFixture[str]) -> None:
    home = str(world.ids["h"])
    assert main(["history", "know", str(build), str(world.ids["n1"]), "--home", home,
                 "--date", "200"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[0].startswith(f"{world.ids['n1']}: known (score 2.7")
    assert out[1:5] == ["  importance 0.097, as it is now", f"  hours 3 from {home}",
                        "  age 0 years", "  bonds 2 (2 count at most)"]
    assert main(["history", "know", str(build), str(world.ids["i1"]), "--home", home,
                 "--date", "200"]) == 0
    assert "no road joins it to a home" in capsys.readouterr().out
    assert main(["history", "know", str(build), "town-nowhere", "--home", home,
                 "--date", "200"]) == 1
    assert "is not a row" in capsys.readouterr().err


def test_export_writes_a_player_version(world: World, build: Path, tmp_path: Path,
                                        capsys: pytest.CaptureFixture[str]) -> None:
    home = str(world.ids["h"])
    output = tmp_path / "party.player"
    assert main(["history", "export", str(build), "--home", home, "--date", "200",
                 "--output", str(output), "--secret", SECRET]) == 0
    captured = capsys.readouterr()
    assert captured.out.startswith(f"Player export complete: {output} (22 rows, 13 facts")
    assert "secret" not in captured.out
    assert _manifest(output)["observer"]["homes"] == [_shown(world, "h")]
    assert main(["history", "export", str(build), "--home", home, "--date", "200",
                 "--output", str(tmp_path / "drawn.player")]) == 0
    assert f"{build / 'player-secrets' / 'drawn.player.secret'}" in capsys.readouterr().out
    for words, problem in (
            (["--home", str(world.ids["a"])], "A home is a town"),
            (["--home", home, "--secret", "abc"], "hexadecimal"),
            (["--home", str(world.ids["f3"]), "--date", "20"], "does not stand")):
        args = ["history", "export", str(build), "--date", "200",
                "--output", str(tmp_path / "refused.player"), *words]
        assert main(args) == 1, words
        assert problem in capsys.readouterr().err
    assert main(["history", "export", str(build), "--home", home, "--date", "200",
                 "--output", str(output)]) == 1
    assert "exists" in capsys.readouterr().err
