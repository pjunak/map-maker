from pathlib import Path

import pytest

from map_maker.cli import main


def test_root_help_is_available(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([]) == 0
    assert "terrain" in capsys.readouterr().out


def test_a_planet_with_an_unknown_map_name_fails_before_it_is_built(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    target = tmp_path / "planet"
    status = main([
        "world", "planet", str(tmp_path / "none.world.json"), "--output", str(target),
        "--maps", "relief,satellite",
    ])
    assert status == 1
    assert "Unknown map: satellite. Choose from atlas, relief" in capsys.readouterr().err
    assert not target.exists()


def test_terrain_help_lists_only_the_app(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["terrain"]) == 0
    output = capsys.readouterr().out
    assert "Open the desktop app" in output
    assert "gui" in output
    for retired in ("build", "water-budget", "sample-region", "sample-parent", "enrich-region"):
        assert retired not in output


def test_terrain_gui_help_is_available(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exit_info:
        main(["terrain", "gui", "--help"])

    assert exit_info.value.code == 0
    output = " ".join(capsys.readouterr().out.split())
    assert "--world" in output and "--project" not in output


def test_gui_accepts_a_startup_world_or_planet(monkeypatch: pytest.MonkeyPatch) -> None:
    from map_maker.history.application.overlays import open_overlays
    from map_maker.terrain import window
    opened: list[tuple[Path | None, Path | None]] = []
    openers: list[object] = []
    def run(
        *, world: Path | None = None, planet: Path | None = None, overlays: object = None
    ) -> None:
        opened.append((world, planet))
        openers.append(overlays)
    monkeypatch.setattr(window, "run", run)
    assert main(["terrain", "gui", "--world", "example.world.json"]) == 0
    assert main(["terrain", "gui", "--planet", "planet"]) == 0
    assert main(["terrain", "gui"]) == 0
    assert opened == [(Path("example.world.json"), None), (None, Path("planet")), (None, None)]
    assert openers == [open_overlays] * 3  # the app opens history builds through history
    with pytest.raises(SystemExit):  # a planet build brings its own world
        main(["terrain", "gui", "--world", "example.world.json", "--planet", "planet"])
