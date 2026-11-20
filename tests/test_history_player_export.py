"""The player export (LW-G1), on the small written history of the knowledge tests."""

import json
import re
from pathlib import Path
from typing import Any, cast

import numpy as np
import pytest
from history_knowledge_world import World, make_world, write_planet, write_world
from jsonschema import Draft202012Validator

from map_maker.history.adapters.player_export import INDEX, MANIFEST, read_manifest
from map_maker.history.application.knowledge import Exported, export_player
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import opaque

ROOT = Path(__file__).resolve().parents[1]
SCHEMA: dict[str, Any] = json.loads(
    (ROOT / "schemas/history/player-v1.schema.json").read_text(encoding="utf-8"))
SECRET = "5e" * 32
OTHER = "a7" * 32
LINK = re.compile(r"\]\(([^)]+\.md)\)")


@pytest.fixture(scope="module")
def world() -> World:
    return make_world()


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
