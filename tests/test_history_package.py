"""The history package beside terrain (ADR-0157): import direction and its tool."""

import ast
from pathlib import Path

import pytest

from map_maker.cli import main

SRC = Path(__file__).resolve().parents[1] / "src"


def imported_modules(path: Path, module: str) -> set[str]:
    """Every module a source file names in an import, relative imports resolved."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    package = module.split(".") if path.name == "__init__.py" else module.split(".")[:-1]
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = ".".join(package[: len(package) - node.level + 1])
                target = f"{base}.{node.module}" if node.module else base
            else:
                target = node.module or ""
            names.add(target)
            names.update(f"{target}.{alias.name}" for alias in node.names)
    return names


def history_imports(src: Path, package: str) -> dict[str, set[str]]:
    """Modules of ``package``, found under the source root ``src``, that import history."""
    found: dict[str, set[str]] = {}
    for path in sorted(src.joinpath(*package.split(".")).rglob("*.py")):
        parts = path.relative_to(src).with_suffix("").parts
        module = ".".join(parts[:-1] if parts[-1] == "__init__" else parts)
        hits = {
            name for name in imported_modules(path, module)
            if name == "map_maker.history" or name.startswith("map_maker.history.")
        }
        if hits:
            found[module] = hits
    return found


def test_terrain_imports_nothing_from_history() -> None:
    assert len(list((SRC / "map_maker" / "terrain").rglob("*.py"))) > 100
    assert history_imports(SRC, "map_maker.terrain") == {}


def test_the_import_walk_finds_every_form_of_history_import(tmp_path: Path) -> None:
    package = tmp_path / "map_maker" / "terrain"
    (package / "pipeline").mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "plain.py").write_text("import map_maker.history.domain\n", encoding="utf-8")
    (package / "from_parent.py").write_text("from map_maker import history\n", encoding="utf-8")
    (package / "pipeline" / "relative.py").write_text(
        "from ...history.domain import ids\n", encoding="utf-8")
    (package / "clean.py").write_text("from map_maker.terrain.domain import seeds\n",
                                      encoding="utf-8")
    assert set(history_imports(tmp_path, "map_maker.terrain")) == {
        "map_maker.terrain.plain", "map_maker.terrain.from_parent",
        "map_maker.terrain.pipeline.relative",
    }


def test_history_tool_has_help(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([]) == 0
    assert "history" in capsys.readouterr().out
    assert main(["history"]) == 0
    assert "No commands exist yet" in " ".join(capsys.readouterr().out.split())
    with pytest.raises(SystemExit) as exit_info:
        main(["history", "--help"])
    assert exit_info.value.code == 0
    assert "on a planet build" in " ".join(capsys.readouterr().out.split())
