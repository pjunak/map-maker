"""Open a history build, or a player export of one, as map overlays of the planet shown
in the app (LW-I3, LW-R7).

The command line hands ``open_overlays`` to the desktop app, which knows nothing of
history (``terrain.application.overlay_views.OverlayOpener``).
"""

import json
from pathlib import Path
from typing import cast

from map_maker.history.adapters.overlays import HistoryOverlays, OverlayPlanet, PlayerOverlays
from map_maker.history.adapters.player_export import MANIFEST
from map_maker.history.adapters.player_export import SCHEMA as PLAYER_SCHEMA
from map_maker.terrain.pipeline.planet import PlanetResult


def is_player_export(path: Path) -> bool:
    """Whether the folder ``path`` holds a player export (its manifest says so)."""
    try:
        value: object = json.loads((path / MANIFEST).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    if not isinstance(value, dict):
        return False
    return cast(dict[str, object], value).get("schema") == PLAYER_SCHEMA


def open_overlays(path: Path, result: PlanetResult) -> HistoryOverlays | PlayerOverlays:
    """The history build or player export at ``path`` as overlays of the planet
    ``result``; refused when it was made on another planet."""
    mesh = result.mesh
    planet = OverlayPlanet.of(mesh.xyz, mesh.triangles, mesh.area_m2, result.land,
                              result.world.project.frame.radius_km)
    if is_player_export(path):
        return PlayerOverlays(path, planet)
    return HistoryOverlays(path, planet)
