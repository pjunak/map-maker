"""A planet's kept ground: taken only for the same inputs, settings and pipeline code."""

import json
import os
import pickle
import shutil
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from benchmarks.planet.synthetic_world import WorldSpec, build_world
from map_maker.cli import main
from map_maker.terrain.adapters.planet_ground import KEPT_GROUNDS, SUFFIX, GroundStore
from map_maker.terrain.application import planet as application
from map_maker.terrain.application.world import open_world
from map_maker.terrain.domain.planet import PlanetSettings
from map_maker.terrain.domain.wonders import WonderSettings
from map_maker.terrain.domain.world import WorldProject
from map_maker.terrain.pipeline.planet_ground import PlanetGround

FAST = PlanetSettings(
    nodes=12_000, duration_myr=6.0, step_kyr=250.0, calibration_iterations=1, climate_passes=1
)


class Eroded(Exception):
    """Raised in place of an erosion that should not have been asked for."""


def _no_erosion(*_: object, **__: object) -> None:
    raise Eroded


@pytest.fixture(scope="module")
def world_path(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return build_world(WorldSpec(seed=7, columns=512), tmp_path_factory.mktemp("w"), "w")


@pytest.fixture(scope="module")
def kept(
    world_path: Path, tmp_path_factory: pytest.TempPathFactory
) -> tuple[WorldProject, Path, application.PlanetRun]:
    """A world, a cache and the run that made the cache's one ground."""
    project = open_world(world_path).project
    cache = tmp_path_factory.mktemp("grounds")
    run = application.generate_planet_run(project, None, FAST, ground_cache=cache)
    return project, cache, run


def _same_planet(one: application.PlanetRun, other: application.PlanetRun) -> bool:
    a, b = one.result, other.result
    return (
        np.array_equal(a.elevation_m, b.elevation_m)
        and np.array_equal(a.lakes.level_m, b.lakes.level_m)
        and np.array_equal(a.ice.thickness_m, b.ice.thickness_m)
        and a.metrics == b.metrics
        and one.base_sha256 == other.base_sha256
    )


def test_a_second_run_starts_from_the_kept_ground(
    kept: tuple[WorldProject, Path, application.PlanetRun], monkeypatch: pytest.MonkeyPatch
) -> None:
    project, cache, first = kept
    assert len(list(cache.glob(f"*{SUFFIX}"))) == 1
    monkeypatch.setattr(application, "generate_base", _no_erosion)
    said: list[str] = []
    second = application.generate_planet_run(
        project, None, FAST, lambda _, message: said.append(message), ground_cache=cache
    )
    assert said[0] == "Starting from the kept ground"
    assert _same_planet(first, second)

    # Wonders are added to a kept ground as to a fresh one.
    wonders = WonderSettings(("crater",), 0.0)
    with_wonders = application.generate_planet_run(
        project, None, FAST, wonder_settings=wonders, ground_cache=cache
    )
    assert len(with_wonders.result.wonders.craters) >= 1
    assert with_wonders.base_sha256 == first.base_sha256


def test_other_inputs_settings_or_no_cache_erode_again(
    kept: tuple[WorldProject, Path, application.PlanetRun],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    project, cache, _ = kept
    assert application.ground_identity(project, None, FAST) == application.ground_identity(
        project, None, FAST
    )
    other_world = open_world(build_world(WorldSpec(seed=8, columns=512), tmp_path, "v")).project
    monkeypatch.setattr(application, "generate_base", _no_erosion)
    for world, settings, grounds in (
        (project, replace(FAST, seed=FAST.seed + 1), cache),
        (project, replace(FAST, duration_myr=7.0), cache),
        (other_world, FAST, cache),
        (project, FAST, None),
    ):
        with pytest.raises(Eroded):
            application.generate_planet_run(world, None, settings, ground_cache=grounds)
    assert len(list(cache.glob(f"*{SUFFIX}"))) == 1


def test_a_damaged_ground_is_reported_and_made_again(
    kept: tuple[WorldProject, Path, application.PlanetRun], tmp_path: Path
) -> None:
    project, cache, first = kept
    copy = tmp_path / "grounds"
    shutil.copytree(cache, copy)
    (file,) = copy.glob(f"*{SUFFIX}")
    file.write_bytes(file.read_bytes()[:4096])
    said: list[str] = []
    again = application.generate_planet_run(
        project, None, FAST, lambda _, message: said.append(message), ground_cache=copy
    )
    assert "cannot be read" in said[0] and said[0].endswith("Eroding again")
    assert _same_planet(first, again)
    assert isinstance(GroundStore(copy).load(file.name.removesuffix(SUFFIX)), PlanetGround)


def test_the_store_keeps_only_the_newest_grounds(
    kept: tuple[WorldProject, Path, application.PlanetRun], tmp_path: Path
) -> None:
    ground = kept[2].generated_base().ground
    store = GroundStore(tmp_path / "new" / "grounds")
    assert store.load("none") is None
    for age, key in enumerate(("a", "b", "c", "d", "e")):
        store.save(key, ground)
        stamp = 1_000_000 + age  # one second apart, oldest first
        os.utime(store.directory / f"{key}{SUFFIX}", (stamp, stamp))
    store.save("f", ground)
    names = {path.name for path in store.directory.iterdir()}
    assert len(names) == KEPT_GROUNDS and f"f{SUFFIX}" in names and f"e{SUFFIX}" in names
    assert f"a{SUFFIX}" not in names

    other = store.directory / f"g{SUFFIX}"
    other.write_bytes(pickle.dumps({"not": "a ground"}))
    with pytest.raises(ValueError, match="holds something else"):
        store.load("g")


def test_the_command_line_reuses_the_ground_it_kept(
    world_path: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "cache"))
    arguments = [
        "world", "planet", str(world_path), "--nodes", "12000", "--duration-myr", "6",
        "--calibrate", "1", "--width", "128", "--reuse-ground",
    ]
    assert main([*arguments, "--maps", "relief", "--output", str(tmp_path / "one")]) == 0
    assert "kept ground" not in capsys.readouterr().err
    assert main([*arguments, "--maps", "atlas", "--output", str(tmp_path / "two")]) == 0
    assert "Starting from the kept ground" in capsys.readouterr().err
    assert len(list(application.user_ground_cache().glob(f"*{SUFFIX}"))) == 1
    one, two = (
        json.loads((tmp_path / name / "manifest.json").read_text(encoding="utf-8"))
        for name in ("one", "two")
    )
    assert one["base_sha256"] == two["base_sha256"]
    assert one["outputs"]["elevation.tif"] == two["outputs"]["elevation.tif"]
    assert "atlas.png" in two["outputs"] and "atlas.png" not in one["outputs"]
