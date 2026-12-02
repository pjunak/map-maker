"""The source fingerprint of a build covers the code that can run in it, and no more."""

import ast
from pathlib import Path

import map_maker
from map_maker.history.application.build import HISTORY_SOURCES
from map_maker.terrain.adapters.build_identity import (
    GROUND_SOURCES,
    TERRAIN_SOURCES,
    runtime_identity,
    source_sha256,
)

PACKAGE = Path(map_maker.__file__).parent


def _tree(root: Path) -> Path:
    for name in (
        "__init__.py", "cli.py", "terrain/__init__.py", "terrain/window.py",
        "terrain/viewport.py", "terrain/pipeline/planet.py", "terrain/adapters/files.py",
        "history/pipeline/step.py",
    ):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"# {name}\n", encoding="utf-8")
    return root


def test_only_sources_inside_the_scope_change_the_hash(tmp_path: Path) -> None:
    package = _tree(tmp_path)
    terrain = source_sha256(package, TERRAIN_SOURCES)
    history = source_sha256(package, HISTORY_SOURCES)
    assert terrain != history

    for outside in ("cli.py", "terrain/window.py"):
        (package / outside).write_text("# edited\n", encoding="utf-8")
    assert source_sha256(package, TERRAIN_SOURCES) == terrain
    assert source_sha256(package, HISTORY_SOURCES) == history

    (package / "history/pipeline/step.py").write_text("# edited\n", encoding="utf-8")
    assert source_sha256(package, TERRAIN_SOURCES) == terrain
    assert source_sha256(package, HISTORY_SOURCES) != history

    history = source_sha256(package, HISTORY_SOURCES)
    for inside in ("terrain/pipeline/planet.py", "terrain/viewport.py", "__init__.py"):
        before = source_sha256(package, TERRAIN_SOURCES)
        (package / inside).write_text("# edited\n", encoding="utf-8")
        assert source_sha256(package, TERRAIN_SOURCES) != before
    assert source_sha256(package, HISTORY_SOURCES) != history


def test_a_ground_follows_the_pipeline_and_not_the_adapters(tmp_path: Path) -> None:
    package = _tree(tmp_path)
    ground = source_sha256(package, GROUND_SOURCES)
    terrain = source_sha256(package, TERRAIN_SOURCES)
    for outside in ("terrain/adapters/files.py", "terrain/viewport.py", "cli.py"):
        (package / outside).write_text("# changed", encoding="utf-8")
    assert source_sha256(package, GROUND_SOURCES) == ground
    assert source_sha256(package, TERRAIN_SOURCES) != terrain
    (package / "terrain/pipeline/planet.py").write_text("# changed", encoding="utf-8")
    assert source_sha256(package, GROUND_SOURCES) != ground


def test_a_new_file_inside_the_scope_changes_the_hash(tmp_path: Path) -> None:
    package = _tree(tmp_path)
    before = source_sha256(package, TERRAIN_SOURCES)
    (package / "terrain/window_extra.py").write_text("\n", encoding="utf-8")
    assert source_sha256(package, TERRAIN_SOURCES) == before
    (package / "terrain/pipeline/extra.py").write_text("\n", encoding="utf-8")
    assert source_sha256(package, TERRAIN_SOURCES) != before


def test_terrain_and_history_builds_carry_different_fingerprints() -> None:
    terrain = runtime_identity()
    history = runtime_identity(HISTORY_SOURCES)
    assert terrain == runtime_identity()
    assert terrain["package_source_sha256"] != history["package_source_sha256"]
    assert {**terrain, "package_source_sha256": ""} == {**history, "package_source_sha256": ""}


def _imported(path: Path) -> set[str]:
    """The package files ``path`` imports, as paths relative to the package."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, f"{path}: the package uses absolute imports"
            base = node.module or ""
            names = [f"{base}.{alias.name}" for alias in node.names] + [base]
        else:
            continue
        for name in names:
            parts = name.split(".")
            if parts[0] != "map_maker":
                continue
            while parts:
                stem = PACKAGE.joinpath(*parts[1:])
                module, package = stem.with_suffix(".py"), stem / "__init__.py"
                if len(parts) > 1 and module.is_file():
                    found.add(module.relative_to(PACKAGE).as_posix())
                    break
                if package.is_file():
                    found.add(package.relative_to(PACKAGE).as_posix())
                    break
                parts.pop()
    return found


def _leaks(sources: tuple[str, ...]) -> list[str]:
    """Imports that lead from files under ``sources`` to package files outside them."""
    leaks: list[str] = []
    for path in sorted(PACKAGE.rglob("*.py")):
        name = path.relative_to(PACKAGE).as_posix()
        if name.startswith(sources):
            leaks += [
                f"{name} imports {target}"
                for target in sorted(_imported(path))
                if not target.startswith(sources)
            ]
    return leaks


def test_code_under_a_fingerprint_imports_nothing_outside_it() -> None:
    assert _leaks(TERRAIN_SOURCES) == []
    assert _leaks(HISTORY_SOURCES) == []
    assert _leaks(GROUND_SOURCES) == []
