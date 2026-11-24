"""Dependency-light terrain concepts and validation rules."""

from map_maker.terrain.domain.geometry import LandComponent
from map_maker.terrain.domain.landforms import LandformKind, LandformSettings, landform_preset

__all__ = [
    "LandComponent",
    "LandformKind",
    "LandformSettings",
    "landform_preset",
]
