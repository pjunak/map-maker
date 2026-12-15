"""Preview a completed planet's proposed shore, then explicitly save a new drawing."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

from map_maker.terrain.adapters.coast_step import coast_picture, coast_svg, read_coast_source
from map_maker.terrain.adapters.planet_load import verified_build
from map_maker.terrain.adapters.world_svg import drawn_coast_detail_km, parse_world_svg
from map_maker.terrain.application.build_memory import MemoryNeed, require_memory
from map_maker.terrain.application.world import propose_group_assignments
from map_maker.terrain.domain.world import WorldProject
from map_maker.terrain.pipeline.coast_step import CoastSettings as CoastSettings
from map_maker.terrain.pipeline.coast_step import improve_coast, measure_change
from map_maker.terrain.pipeline.control import CancellationToken, ProgressCallback, check_cancelled
from map_maker.terrain.pipeline.planet_forcing import land_on_mesh
from map_maker.terrain.pipeline.planet_poles import planet_world
from map_maker.terrain.pipeline.world import prepare_world_map


@dataclass(frozen=True, slots=True)
class CoastPreview:
    build: Path
    summary: str
    svg: str
    picture: Image.Image
    conflicts: tuple[str, ...]


def preview_coast(
    build: Path,
    settings: CoastSettings,
    progress: ProgressCallback | None = None,
    cancellation: CancellationToken | None = None,
) -> CoastPreview:
    def report(fraction: float, message: str) -> None:
        if progress is not None:
            progress(fraction, message)
        check_cancelled(cancellation)

    report(0.01, "Checking the planet build")
    folder, manifest = verified_build(build, ())
    nodes = int(manifest["settings"]["nodes"])
    require_memory(MemoryNeed("Coast preview", 600_000_000 + 1100 * nodes, "use a smaller build"))
    source = read_coast_source(folder)
    report(0.2, "Measuring existing detail and tracing rivers")
    change = improve_coast(source.data, settings, cancellation)
    report(0.6, "Joining new bays and islands to the drawing")
    svg, conflicts = coast_svg(source, change.land, settings)
    if svg != source.project.source.svg:
        report(0.8, "Checking the proposed SVG as a new world")
        proposed = parse_world_svg(svg, "coast.svg")
        continents, assignments = propose_group_assignments(proposed)
        if len(assignments) != len(proposed.features):
            raise ValueError("A proposed shape did not import. Try a lower strength.")
        imported = prepare_world_map(
            WorldProject(
                source.project.name,
                proposed,
                source.project.frame,
                continents,
                assignments,
                drawn_coast_detail_km(svg),
            )
        )
        report(0.9, "Checking the imported coast on the original mesh")
        world = planet_world(imported, source.data.master_seed)
        land = land_on_mesh(world, source.data.mesh)
        if not land.any() or land.all():
            raise ValueError("The proposal needs both land and sea. Try a lower strength.")
        if not np.array_equal(change.land, land):
            change = measure_change(source.data, land, change.before_km, change.bodies_before)
    summary = (
        f"Coast {change.before_km:,.0f} to {change.after_km:,.0f} km "
        f"({change.after_km - change.before_km:+,.0f} km)\n"
        f"New sea {change.drowned_km2:,.0f} km²   New land {change.raised_km2:,.0f} km²\n"
        f"Land bodies >=150 km²   {change.bodies_before} to {change.bodies_after} "
        f"({change.bodies_after - change.bodies_before:+d})"
    )
    if settings.ice and source.data.former_ice is None:
        summary += "\nNo former ice mask in this build. Ice weighting is off."
    if conflicts:
        summary += "\nNew sea intersects " + ", ".join(conflicts)
    picture = coast_picture(source, change.land)
    report(1.0, "Coast preview ready")
    return CoastPreview(folder.resolve(), summary, svg, picture, conflicts)


def save_coast(preview: CoastPreview, destination: Path) -> None:
    """Save exactly the reviewed bytes. An existing file or build cannot be a target."""
    if destination.suffix.lower() != ".svg":
        raise ValueError("Choose a new .svg file.")
    if destination.resolve().is_relative_to(preview.build):
        raise ValueError("Save the map outside the completed planet build.")
    with destination.open("xb") as stream:
        stream.write(preview.svg.encode("utf-8"))
