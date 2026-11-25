"""Soft regional landform composition controls and their presets."""

from dataclasses import dataclass
from math import isfinite
from typing import Literal

type LandformKind = Literal["plain", "hills", "plateau", "mountains"]


@dataclass(frozen=True, slots=True)
class LandformSettings:
    """Soft regional composition controls in physical units."""

    character: LandformKind = "plain"
    elevation_m: float = 250.0
    relief_m: float = 100.0
    transition_km: float = 50.0

    def __post_init__(self) -> None:
        if self.character not in ("plain", "hills", "plateau", "mountains"):
            raise ValueError("Unknown landform character.")
        for value in (self.elevation_m, self.relief_m):
            if not isfinite(value) or value < 0:
                raise ValueError("Regional elevation and relief must be finite and nonnegative.")
        if not isfinite(self.transition_km) or self.transition_km <= 0:
            raise ValueError("Regional transition must be positive and finite.")


def landform_preset(character: LandformKind) -> LandformSettings:
    """Starting points for editing, not biome or geological classifications."""
    values = {
        "plain": (250., 100., 50.),
        "hills": (700., 900., 70.),
        "plateau": (2200., 200., 40.),
        "mountains": (1000., 3500., 100.),
    }
    return LandformSettings(character, *values[character])
