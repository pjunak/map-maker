"""The source fingerprint of a build covers the code that can run in it, and no more."""

import ast
from pathlib import Path

import map_maker
from map_maker.history.application.build import HISTORY_SOURCES
from map_maker.terrain.adapters.build_identity import (
    TERRAIN_SOURCES,
    runtime_identity,
    source_sha256,
)
from map_maker.terrain.pipeline.planet_ground import GROUND_SOURCES

PACKAGE = Path(map_maker.__file__).parent


def _tree(root: Path) -> Path:
    for name in (
        "__init__.py", "cli.py", "terrain/__init__.py", "terrain/window.py",
        "terrain/application/map_probes.py",
        "terrain/adapters/viewport.py", "terrain/pipeline/planet.py", "terrain/adapters/files.py",
        "terrain/pipeline/planet_ground.py", "terrain/pipeline/planet_sea_floor.py",
        "terrain/domain/planet.py", "history/pipeline/step.py",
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
    for inside in (
        "terrain/pipeline/planet.py", "terrain/adapters/viewport.py",
        "terrain/application/map_probes.py", "__init__.py",
    ):
        before = source_sha256(package, TERRAIN_SOURCES)
        (package / inside).write_text("# edited\n", encoding="utf-8")
        assert source_sha256(package, TERRAIN_SOURCES) != before
    assert source_sha256(package, HISTORY_SOURCES) != history


def test_a_ground_follows_only_the_sources_that_make_it(tmp_path: Path) -> None:
    package = _tree(tmp_path)
    ground = source_sha256(package, GROUND_SOURCES)
    terrain = source_sha256(package, TERRAIN_SOURCES)
    for outside in (
        "terrain/pipeline/planet.py", "terrain/pipeline/planet_sea_floor.py",
        "terrain/adapters/files.py", "terrain/adapters/viewport.py", "cli.py",
    ):
        (package / outside).write_text("# changed", encoding="utf-8")
    assert source_sha256(package, GROUND_SOURCES) == ground
    assert source_sha256(package, TERRAIN_SOURCES) != terrain
    for inside in ("terrain/pipeline/planet_ground.py", "terrain/domain/planet.py"):
        before = source_sha256(package, GROUND_SOURCES)
        (package / inside).write_text("# changed", encoding="utf-8")
        assert source_sha256(package, GROUND_SOURCES) != before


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


def _reached(start: str) -> set[str]:
    """``start`` and every package file it imports, directly or through others."""
    seen = {start}
    todo = [start]
    while todo:
        for target in _imported(PACKAGE / todo.pop()):
            if target not in seen:
                seen.add(target)
                todo.append(target)
    return seen


def test_the_grounds_sources_are_what_its_module_reaches() -> None:
    reached = _reached("terrain/pipeline/planet_ground.py")
    assert sorted(name for name in reached if not name.startswith(GROUND_SOURCES)) == []
    # No module is listed for nothing: each entry costs kept grounds on every edit of it.
    modules = {name for name in GROUND_SOURCES if name.endswith(".py") and "/pipeline/" in name}
    assert modules - {"terrain/pipeline/__init__.py"} == {
        name for name in reached if name.startswith("terrain/pipeline/")
    }
    # What the split is for: the finishing pass and what only it uses stay outside.
    for finishing in ("planet", "planet_sea_floor", "planet_wonders", "planet_waters"):
        assert f"terrain/pipeline/{finishing}.py" not in reached
