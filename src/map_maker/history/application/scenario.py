"""Starting a scenario for a planet build (ADR-0159)."""

from pathlib import Path

from map_maker.history.adapters.scenario_files import (
    SCENARIO_EXTENSION,
    relative_planet,
    write_new_scenario,
)
from map_maker.terrain.adapters.planet_load import verified_build


def new_scenario(world: Path, output: Path | None = None) -> Path:
    """Write a scenario that names only the verified planet build ``world``.

    By default it is ``<build>.scenario.json`` beside the build folder; an existing file
    is never overwritten.
    """
    folder, _ = verified_build(world, ())
    target = output if output is not None else folder.parent / f"{folder.name}{SCENARIO_EXTENSION}"
    write_new_scenario(target, relative_planet(folder, target.parent))
    return target
