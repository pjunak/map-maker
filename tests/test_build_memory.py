"""The memory estimate of planet and regional builds, and refusing to start without it."""

from collections.abc import Callable
from pathlib import Path

import pytest

from map_maker.cli import main
from map_maker.terrain.adapters import available_memory
from map_maker.terrain.application import build_memory, planet
from map_maker.terrain.application.build_memory import (
    GIB,
    NotEnoughMemory,
    fitting_workers,
    planet_memory_bytes,
    planet_need,
    region_memory_bytes,
    require_memory,
)
from map_maker.terrain.domain.planet import PlanetSettings

EXAMPLES = Path(__file__).parents[1] / "examples/world"
WORLD = EXAMPLES / "four-shores.world.json"

# Peak memory of real builds in GiB (see the build_memory docstring).
PLANET_PEAKS = (
    (50_000, 4096, 5.54), (200_000, 4096, 5.69), (800_000, 4096, 6.23),
    (1_600_000, 4096, 6.97), (3_200_000, 4096, 8.43), (50_000, 2048, 1.87),
    (200_000, 2048, 2.01), (800_000, 2048, 2.57),
)
RELIEF_PEAKS = (  # ``--maps relief``
    (200_000, 4096, 3.80), (800_000, 4096, 4.40), (3_200_000, 4096, 6.75), (200_000, 2048, 1.51),
)
REGION_PEAKS = (  # nodes, tiles, tile processes, GiB
    (200_000, 4, 1, 2.29), (200_000, 5, 1, 2.38), (200_000, 11, 1, 2.10),
    (3_200_000, 5, 1, 3.95), (200_000, 5, 2, 2.34), (3_200_000, 5, 2, 4.75),
)


def reader(available: int | None) -> Callable[[], int | None]:
    return lambda: available


@pytest.mark.parametrize(("nodes", "width", "peak"), PLANET_PEAKS)
def test_planet_estimate_covers_measured_peaks_within_its_margin(
    nodes: int, width: int, peak: float
) -> None:
    estimate = planet_memory_bytes(nodes, width) / GIB
    assert peak <= estimate <= 1.3 * peak


@pytest.mark.parametrize(("nodes", "width", "peak"), RELIEF_PEAKS)
def test_relief_only_estimate_covers_measured_peaks_within_its_margin(
    nodes: int, width: int, peak: float
) -> None:
    estimate = planet_memory_bytes(nodes, width, relief_only=True) / GIB
    assert peak <= estimate <= 1.3 * peak


def test_narrow_maps_do_not_lower_the_estimate_below_making_the_planet() -> None:
    narrow = planet_memory_bytes(3_200_000, 1024, relief_only=True)
    assert narrow == planet_memory_bytes(3_200_000, 1024)
    assert 6.0 < narrow / GIB < planet_memory_bytes(3_200_000, 4096, relief_only=True) / GIB
    # Opening a stored planet makes nothing.
    assert build_memory.open_need(3_200_000, 0).needed < narrow


@pytest.mark.parametrize(("nodes", "tiles", "workers", "peak"), REGION_PEAKS)
def test_region_estimate_covers_measured_peaks_within_half_again(
    nodes: int, tiles: int, workers: int, peak: float
) -> None:
    # Windows on one planet size differ by a seventh between worlds and tile counts,
    # so the estimate cannot be as close as a planet build's.
    estimate = region_memory_bytes(nodes, tiles, workers) / GIB
    assert peak <= estimate <= 1.5 * peak


def test_estimates_grow_with_the_size_of_the_build() -> None:
    sizes = [planet_memory_bytes(n, 4096) for n in (50_000, 200_000, 800_000, 3_200_000)]
    assert sizes == sorted(set(sizes))
    assert planet_memory_bytes(200_000, 2048) < planet_memory_bytes(200_000, 4096)
    assert 9.5 < planet_memory_bytes(3_200_000, 4096) / GIB < 10.5  # about 10 GiB
    assert region_memory_bytes(200_000, 6, 1) < region_memory_bytes(200_000, 27, 1)
    assert region_memory_bytes(200_000, 27, 1) < region_memory_bytes(800_000, 27, 1)
    # Tile processes count once they need more than blending the window does, and
    # no more of them than there are tiles.
    assert region_memory_bytes(200_000, 5, 2) == region_memory_bytes(200_000, 5, 1)
    assert region_memory_bytes(3_200_000, 27, 4) > region_memory_bytes(3_200_000, 27, 2)
    assert region_memory_bytes(800_000, 2, 8) == region_memory_bytes(800_000, 2, 2)
    assert 15 < region_memory_bytes(3_200_000, 27, 8) / GIB < 17


def test_a_build_left_to_choose_takes_the_tile_processes_that_fit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fitting(available: float | None) -> int:
        monkeypatch.setattr(
            build_memory, "available_memory_bytes",
            reader(None if available is None else round(available * GIB)),
        )
        return fitting_workers(3_200_000, 27, 8)

    assert fitting(None) == 8  # unknown memory: as many as asked
    assert fitting(32.0) == 8
    assert fitting(10.0) == 4
    assert fitting(6.0) == 2
    assert fitting(3.0) == 1  # not even the window fits: one, which the check refuses
    for available, workers in ((10.0, 4), (6.0, 2)):
        assert region_memory_bytes(3_200_000, 27, workers) <= available * GIB
        assert region_memory_bytes(3_200_000, 27, workers + 1) > available * GIB
    monkeypatch.setattr(build_memory, "available_memory_bytes", reader(64 * GIB))
    assert fitting_workers(3_200_000, 3, 8) == 3  # never more than the tiles


def test_available_memory_is_read_or_unknown() -> None:
    value = available_memory.available_memory_bytes()
    assert value is None or value > 0


def test_unreadable_memory_is_unknown(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(available_memory.sys, "platform", "linux")
    monkeypatch.setattr(available_memory, "MEMINFO", tmp_path / "missing")
    assert available_memory.available_memory_bytes() is None
    (tmp_path / "meminfo").write_text("MemTotal: 10 kB\nMemAvailable: 2048 kB\n", encoding="ascii")
    monkeypatch.setattr(available_memory, "MEMINFO", tmp_path / "meminfo")
    assert available_memory.available_memory_bytes() == 2048 * 1024
    monkeypatch.setattr(available_memory.sys, "platform", "plan9")
    assert available_memory.available_memory_bytes() is None


def test_too_little_memory_refuses_with_a_plain_message(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    need = planet_need(3_200_000, 4096)
    monkeypatch.setattr(build_memory, "available_memory_bytes", reader(3 * GIB))
    with pytest.raises(NotEnoughMemory) as refused:
        require_memory(need)
    message = str(refused.value)
    assert f"{need.needed / GIB:.1f} GiB" in message and "only 3.0 GiB is available" in message
    assert "Close other programs" in message and "smaller" in message and "anyway" in message
    require_memory(need, low_memory_ok=True)  # the override goes ahead


def test_enough_or_unreadable_memory_starts_the_build(monkeypatch: pytest.MonkeyPatch) -> None:
    need = planet_need(200_000, 4096)
    monkeypatch.setattr(build_memory, "available_memory_bytes", reader(need.needed))
    require_memory(need)
    monkeypatch.setattr(build_memory, "available_memory_bytes", reader(None))
    require_memory(need)


class Reached(RuntimeError):
    """Raised by a stand-in for the heavy work, to show it started."""


def test_planet_build_refuses_before_reading_or_writing_anything(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    started: list[bool] = []

    def generate(*_args: object, **kwargs: object) -> object:
        started.append(bool(kwargs["low_memory_ok"]))
        raise Reached

    monkeypatch.setattr(planet, "generate_planet_run", generate)
    monkeypatch.setattr(build_memory, "available_memory_bytes", reader(GIB))
    target = tmp_path / "planet"
    with pytest.raises(NotEnoughMemory):
        planet.build_planet(WORLD, target, settings=PlanetSettings(nodes=3_200_000))
    assert not started and not target.exists() and not list(tmp_path.iterdir())
    with pytest.raises(Reached):
        planet.build_planet(
            WORLD, target, settings=PlanetSettings(nodes=3_200_000), low_memory_ok=True
        )
    assert started == [True] and not target.exists()


@pytest.mark.parametrize(
    ("less", "more"),
    [
        ({"width": 2048}, {"width": 4096}),
        ({"width": 4096, "maps": ("relief",)}, {"width": 4096, "maps": ("atlas",)}),
        ({"width": 4096, "maps": ()}, {"width": 4096}),
    ],
)
def test_planet_build_sizes_its_check_by_what_it_draws(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
    less: dict[str, object], more: dict[str, object],
) -> None:
    # A mesh coarse enough for the app to draw 2,048 px: a build draws at its own width.
    small = PlanetSettings(nodes=50_000)
    relief, every = (
        planet_memory_bytes(small.nodes, 4096, relief_only=only) for only in (True, False)
    )
    narrow = planet_memory_bytes(small.nodes, 2048)
    available = (narrow + relief) // 2 if less["width"] == 2048 else (relief + every) // 2
    monkeypatch.setattr(build_memory, "available_memory_bytes", reader(available))

    def stop(*_args: object, **_kwargs: object) -> object:
        raise Reached

    monkeypatch.setattr(planet, "generate_planet_run", stop)
    with pytest.raises(NotEnoughMemory):
        planet.build_planet(WORLD, tmp_path / "more", settings=small, **more)  # type: ignore[arg-type]
    with pytest.raises(Reached):
        planet.build_planet(WORLD, tmp_path / "less", settings=small, **less)  # type: ignore[arg-type]


def test_cli_planet_refuses_and_the_option_goes_ahead(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    started: list[bool] = []

    def generate(*_args: object, **kwargs: object) -> object:
        started.append(bool(kwargs["low_memory_ok"]))
        raise Reached("stopped here")

    monkeypatch.setattr(planet, "generate_planet_run", generate)
    monkeypatch.setattr(build_memory, "available_memory_bytes", reader(GIB))
    target = tmp_path / "planet"
    command = ["world", "planet", str(WORLD), "--nodes", "800000", "--output", str(target)]
    assert main(command) == 1
    error = capsys.readouterr().err
    assert "needs about" in error and "only 1.0 GiB is available" in error
    assert "--allow-low-memory" in error
    assert not started and not target.exists()
    assert main([*command, "--allow-low-memory"]) == 1  # reached the (stopped) build
    assert started == [True] and "stopped here" in capsys.readouterr().err
    assert not target.exists()
