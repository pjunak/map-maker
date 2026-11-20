"""Open a history build as map overlays of the planet shown in the app (LW-I3).

The command line hands ``open_overlays`` to the desktop app, which knows nothing of
history (``terrain.application.overlay_views.OverlayOpener``).
"""

from pathlib import Path

from map_maker.history.adapters.overlays import HistoryOverlays, OverlayPlanet
from map_maker.terrain.pipeline.planet import PlanetResult


def open_overlays(path: Path, result: PlanetResult) -> HistoryOverlays:
    """The history build at ``path`` as overlays of the planet ``result``; refused when it
    was built on another planet."""
    mesh = result.mesh
    planet = OverlayPlanet.of(mesh.xyz, mesh.triangles, mesh.area_m2, result.land,
                              result.world.project.frame.radius_km)
    return HistoryOverlays(path, planet)
