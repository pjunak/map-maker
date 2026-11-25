"""The player version on the map (LW-R7): the overlays of a player export of the
synthetic knowledge world show only what the export holds, under its opaque keys, and
blank the land the party does not know."""

import hashlib
import json
import shutil
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from history_knowledge_world import (
    PEOPLE,
    RADIUS_KM,
    World,
    make_world,
    write_planet,
    write_world,
)
from numpy.typing import NDArray
from PIL import Image

from map_maker.history.adapters.build_files import read_build, read_century, read_resolved
from map_maker.history.adapters.overlays import OverlayPlanet, PlayerOverlays
from map_maker.history.adapters.scenario_files import scenario_from_bytes
from map_maker.history.application.knowledge import export_player, open_knowledge
from map_maker.history.application.overlays import is_player_export
from map_maker.history.domain.dates import Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.knowledge import Level, opaque
from map_maker.history.domain.names import NAMES_STAGE
from map_maker.history.pipeline.knowledge import Observer
from map_maker.history.pipeline.pages import naming
from map_maker.terrain.adapters.archives import decode_archive
from map_maker.terrain.adapters.known_mask import UNKNOWN_GREY, known_level, read_mask
from map_maker.terrain.adapters.map_overlays import Areas, Labels, OverlaySet, Points
from map_maker.terrain.adapters.mesh_regions import NodeLookup
from map_maker.terrain.application.overlay_views import OverlayChoice, OverlayScene
from map_maker.terrain.domain.seeds import stage_seed
from map_maker.terrain.pipeline.planet_mesh import build_mesh, mesh_from_triangles
from map_maker.terrain.pipeline.planet_patch import inverse_aeqd

SECRET = "5e" * 32


@pytest.fixture(scope="module")
def world() -> World:
    return make_world()


@pytest.fixture(scope="module")
def build(world: World, tmp_path_factory: pytest.TempPathFactory) -> Path:
    folder = tmp_path_factory.mktemp("player-map")
    return write_world(world, folder / "world.history", write_planet(world, folder / "planet"))


@pytest.fixture(scope="module")
def export(world: World, build: Path) -> Path:
    folder = build.parent / "home.player"
    export_player(build, [str(world.ids["h"])], "200", folder, secret=SECRET,
                  planet=world.planet)
    return folder


@pytest.fixture(scope="module")
def planet(world: World) -> OverlayPlanet:
    mesh = mesh_from_triangles(world.planet.xyz, world.triangles, RADIUS_KM * 1000)
    return OverlayPlanet.of(mesh.xyz, mesh.triangles, mesh.area_m2, world.planet.land,
                            RADIUS_KM)


@pytest.fixture(scope="module")
def player(export: Path, planet: OverlayPlanet) -> PlayerOverlays:
    return PlayerOverlays(export, planet)


def exported_ids(export: Path) -> set[str]:
    """Every identity the export's rows and archives hold."""
    found: set[str] = set()
    for path in (export / "centuries").glob("*/*.jsonl"):
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            found.update(str(row[k]) for k in ("id", "s", "o") if row.get(k))
    present = decode_archive((export / "present/state.npz").read_bytes(), "present")
    found.update(str(i) for i in present["kingdom"]["id"].tolist())
    found.update(str(i) for i in present["town"]["id"].tolist())
    return found


def shown_ids(found: OverlaySet) -> set[str]:
    ids: set[str] = set()
    for overlay in found.layers.values():
        if isinstance(overlay, (Areas, Points, Labels)):
            ids.update(i for i in overlay.ids if i)
    return ids


def shown_texts(found: OverlaySet) -> set[str]:
    texts: set[str] = set()
    for overlay in found.layers.values():
        if isinstance(overlay, Labels):
            texts.update(t.lower() for t in overlay.text)
        if isinstance(overlay, (Areas, Points)):
            texts.update(t.lower() for t in overlay.names if t)
    return texts


def test_a_player_export_opens_in_place_of_a_build(build: Path, export: Path,
                                                   player: PlayerOverlays) -> None:
    assert is_player_export(export) and not is_player_export(build)
    assert player.years == (200, 200)
    assert player.layer_ids == ("kingdoms", "towns", "capitals", "names", "unknown")
    assert "what the party knows in year 200" in player.caption(200)


def test_the_map_holds_only_what_the_export_holds(world: World, export: Path,
                                                  player: PlayerOverlays) -> None:
    found = player.overlays(200)
    present = decode_archive((export / "present/state.npz").read_bytes(), "present")
    kingdoms, towns = found.layers["kingdoms"], found.layers["towns"]
    assert isinstance(kingdoms, Areas) and isinstance(towns, Points)
    assert np.array_equal(kingdoms.region, present["place"]["kingdom"])
    assert list(kingdoms.ids) == [str(i) for i in present["kingdom"]["id"].tolist()]
    assert list(towns.ids) == [str(i) for i in present["town"]["id"].tolist()]
    # Every identity shown is one the export holds, and none is a true identity.
    held = exported_ids(export)
    shown = shown_ids(found)
    assert shown and shown <= held
    true = {str(i) for i in world.ids.values()}
    assert not shown & true
    # No hidden kingdom or town: the opaque key of everything not exported is absent.
    secret = bytes.fromhex(SECRET)
    hidden = {str(opaque(i, secret)) for i in world.ids.values()} - held
    assert hidden and not shown & hidden
    assert len(kingdoms.ids) < 4  # the party does not know every kingdom of the world


def test_no_name_is_shown_that_the_export_does_not_give(
        world: World, build: Path, export: Path, player: PlayerOverlays) -> None:
    found = player.overlays(200)
    given = {json.loads(line)["name"].lower()
             for line in (export / "names.jsonl").read_text(encoding="utf-8").splitlines()}
    texts = shown_texts(found)
    assert texts and texts <= given | {t.upper().lower() for t in given}
    # Every name of a thing the export does not hold stays off the map.
    history = read_build(build)
    scenario = scenario_from_bytes(read_resolved(history))
    entities = [e for record in history.centuries
                for e in read_century(history, record.year).entities]
    names = naming(scenario, entities, (), stage_seed(history.seed, NAMES_STAGE), RADIUS_KM)
    secret = bytes.fromhex(SECRET)
    held = exported_ids(export)
    for entity in entities:
        if str(opaque(entity.id, secret)) in held:
            continue
        name = names.lookup(entity.id, None, 200).lower()
        assert name not in texts or name in given, name


def test_capitals_are_the_capital_facts_the_export_holds(export: Path,
                                                         player: PlayerOverlays) -> None:
    holding: dict[tuple[str, str], bool] = {}
    for path in sorted((export / "centuries").glob("*/facts.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            row: dict[str, Any] = json.loads(line)
            if row["p"] == "capital_of" and row["at"]["year"] <= 200:
                holding[(row["s"], row["o"])] = row["op"] == "set"
    capitals = player.overlays(200).layers["capitals"]
    assert isinstance(capitals, Points)
    towns = set(player.town_ids)
    expected = {town for (town, _), on in holding.items() if on and town in towns}
    assert set(capitals.ids) == expected
    assert capitals.keep.all()


def test_unknown_land_is_blank_on_the_world_and_on_regional_maps(
        world: World, player: PlayerOverlays) -> None:
    scene = OverlayScene(player, world.planet.land, NodeLookup(world.planet.xyz))
    choice = OverlayChoice(200, frozenset({"unknown"}))
    base = Image.new("RGB", (360, 180), (40, 90, 160))
    drawn = np.asarray(scene.world(base, 0.0, choice, shown="atlas"))
    lon = -180 + (np.arange(360) + 0.5)
    lat = 90 - (np.arange(180) + 0.5)
    grid = np.meshgrid(lon, lat)
    glon: NDArray[np.float64] = grid[0].astype(np.float64)
    glat: NDArray[np.float64] = grid[1].astype(np.float64)
    mask = read_mask(player.path)
    unknown = known_level(mask, glon, glat, RADIUS_KM) < 0
    assert unknown.any() and (~unknown).any()
    grey: NDArray[np.bool_] = (drawn == np.array(UNKNOWN_GREY, np.uint8)).all(axis=2)
    assert np.array_equal(grey, unknown)
    off = np.asarray(scene.world(base, 0.0, OverlayChoice(200, frozenset())))
    assert np.array_equal(off, np.asarray(base))  # the layer switches off alone
    # A regional window about the home: level 1 is known only inside its home area.
    home = world.planet.xyz[world.nodes["h"]]
    lon0 = float(np.degrees(np.arctan2(home[1], home[0])))
    lat0 = float(np.degrees(np.arcsin(home[2])))
    pixels, radius_m = 64, 900_000.0
    cols = (np.arange(pixels) + 0.5) / pixels * 2 * radius_m - radius_m
    gx, gy = np.meshgrid(cols, -cols)
    points = inverse_aeqd(gx.ravel(), gy.ravel(), lon0, lat0, RADIUS_KM * 1000)
    window = scene.window(Image.new("RGB", (pixels, pixels), (40, 90, 160)), "w", points,
                          np.ones((pixels, pixels), bool), choice, level=1, shown="atlas")
    plon = np.degrees(np.arctan2(points[:, 1], points[:, 0]))
    plat = np.degrees(np.arcsin(np.clip(points[:, 2], -1, 1)))
    below = (known_level(mask, plon, plat, RADIUS_KM) < 1).reshape(pixels, pixels)
    assert below.any() and (~below).any()
    blank = (np.asarray(window) == np.array(UNKNOWN_GREY, np.uint8)).all(axis=2)
    assert np.array_equal(blank, below)


def test_a_planet_the_export_was_not_made_on_is_refused(export: Path, world: World) -> None:
    other = build_mesh(len(world.planet.land), RADIUS_KM * 1000, seed=99)
    with pytest.raises(ValueError, match="another planet"):
        PlayerOverlays(export, OverlayPlanet.of(other.xyz, other.triangles, other.area_m2,
                                                world.planet.land, RADIUS_KM))
    smaller = build_mesh(3000, RADIUS_KM * 1000, seed=11)
    with pytest.raises(ValueError, match="mesh nodes"):
        PlayerOverlays(export, OverlayPlanet.of(smaller.xyz, smaller.triangles,
                                                smaller.area_m2, np.ones(3000, bool),
                                                RADIUS_KM))


def test_the_manifest_names_the_reader_without_being_asked(export: Path,
                                                            player: PlayerOverlays) -> None:
    manifest = json.loads((export / "manifest.json").read_text(encoding="utf-8"))
    reader = str(opaque(PEOPLE, bytes.fromhex(SECRET)))  # the home's people
    assert manifest["observer"]["people"] == reader == player.people


def test_the_party_knows_its_own_people_however_high_the_levels(tmp_path: Path) -> None:
    """Under levels so high that only the home's common knowledge is held (once refused:
    the people fell below rumour), the party's own people is known, as its home's
    kingdom, ruler and capital are, and the export names it."""
    world = make_world()
    assert world.scenario is not None
    world.scenario = replace(world.scenario, knowledge={
        **world.scenario.knowledge, "levels": {"rumour": 50.0, "known": 60.0, "detailed": 70.0}})
    build = write_world(world, tmp_path / "world.history",
                        write_planet(world, tmp_path / "planet"))
    opened = open_knowledge(build, planet=world.planet)
    found = opened.knowledge.assess(Observer((world.ids["h"],), StandardDate(200, None,
                                                                             Precision.YEAR)))
    assert found.level_of(world.ids["h"]) == Level.DETAILED
    for name in ("a", "ha", "c1"):  # the kingdom, its ruling house and its capital
        assert found.level_of(world.ids[name]) == Level.KNOWN
    assert found.level_of(PEOPLE) == Level.KNOWN
    assert found.level_of(world.ids["n1"]) == Level.UNKNOWN  # nothing else is held
    folder = tmp_path / "home.player"
    export_player(build, [str(world.ids["h"])], "200", folder, secret=SECRET,
                  planet=world.planet)
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["observer"]["people"] == str(opaque(PEOPLE, bytes.fromhex(SECRET)))


def test_the_map_names_things_as_the_reader_does(export: Path, planet: OverlayPlanet,
                                                 tmp_path: Path) -> None:
    """A second people names every row the reader does, and one more, so a guess by the
    count of rows each people names would pick it; the map keeps the reader's names.
    (While only the reference people holds land, no export carries a second people's
    names, so they are added to a copy and the copy's manifest signs them.)"""
    copy = tmp_path / "two-peoples.player"
    shutil.copytree(export, copy)
    manifest = json.loads((copy / "manifest.json").read_text(encoding="utf-8"))
    reader = manifest["observer"]["people"]
    rival = str(opaque(Identity("people", "highlanders"), bytes.fromhex(SECRET)))
    names = copy / "names.jsonl"
    rows = [json.loads(line) for line in names.read_text(encoding="utf-8").splitlines()]
    mine = {row["id"]: row["name"] for row in rows
            if row.get("by") == reader and "from" not in row and "until" not in row}
    assert mine
    added = [{"id": i, "name": f"Hill {name}", "by": rival} for i, name in mine.items()]
    added.append({"id": "town-0000000000ff", "name": "Hill Nowhere", "by": rival})
    data = "".join(json.dumps(row) + "\n" for row in (*rows, *added)).encode("utf-8")
    names.write_bytes(data)
    manifest["files"]["names.jsonl"] = {"bytes": len(data),
                                        "sha256": hashlib.sha256(data).hexdigest()}
    (copy / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    found = PlayerOverlays(copy, planet).overlays(200)
    named: dict[str, str] = {}
    for overlay in found.layers.values():
        if isinstance(overlay, Labels):
            named.update(zip(overlay.ids, overlay.text, strict=True))
        elif isinstance(overlay, (Areas, Points)):
            named.update((i, t) for i, t in zip(overlay.ids, overlay.names, strict=True) if t)
    named = {i: t for i, t in named.items() if i}
    assert named and set(named) <= set(mine)
    for identity, text in named.items():
        assert text.lower() == mine[identity].lower()


def test_an_export_that_names_no_reader_is_refused(export: Path, planet: OverlayPlanet,
                                                   tmp_path: Path) -> None:
    copy = tmp_path / "unnamed.player"
    shutil.copytree(export, copy)
    manifest = json.loads((copy / "manifest.json").read_text(encoding="utf-8"))
    manifest["observer"]["people"] = None
    (copy / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="does not name the people"):
        PlayerOverlays(copy, planet)


def test_a_changed_export_file_is_refused(export: Path, planet: OverlayPlanet,
                                          tmp_path: Path) -> None:
    copy = tmp_path / "changed.player"
    shutil.copytree(export, copy)
    names = copy / "names.jsonl"
    names.write_text(names.read_text(encoding="utf-8") + '{"id":"town-x","name":"Y"}\n',
                     encoding="utf-8")
    with pytest.raises(ValueError, match="does not match"):
        PlayerOverlays(copy, planet)
