"""Authored sea floors: the ocean default and the sea parts of drawn areas (ADR-0181).

A sea profile names the kind of sea an area is and, optionally, the numbers that
shape its floor. Blank numbers take the setting's default or stay procedural. The
planet does not build authored sea floors yet; it refuses any profile that is not
automatic with every number blank.
"""

from dataclasses import dataclass
from math import isfinite
from typing import Literal

type SeaSetting = Literal[
    "automatic", "shelf-sea", "marginal-basin", "ocean-plateau", "deep-basin"
]
SEA_SETTINGS: tuple[SeaSetting, ...] = (
    "automatic", "shelf-sea", "marginal-basin", "ocean-plateau", "deep-basin"
)
SHELF_SEA_MAX_DEPTH_M = 200.0
# Field, label, unit and inclusive range of each number of a sea profile.
SEA_NUMBERS: tuple[tuple[str, str, str, float, float], ...] = (
    ("floor_depth_m", "Floor depth", "m", 20.0, 7000.0),
    ("shelf_width_km", "Shelf width", "km", 0.0, 1000.0),
    ("slope_length_km", "Slope length", "km", 10.0, 800.0),
    ("relief_m", "Relief", "m", 0.0, 2000.0),
    ("transition_km", "Transition", "km", 10.0, 1000.0),
)


@dataclass(frozen=True, slots=True)
class SeaProfile:
    """Kind of sea and its floor numbers; blank numbers take the setting's default.

    ``floor_depth_m`` is metres below sea level; ``shelf_width_km`` the distance from
    the coast to the shelf edge (0: no shelf); ``slope_length_km`` the e-folding length
    of the continental slope; ``relief_m`` the amplitude of the abyssal hills;
    ``transition_km`` the full width of the blend across the area's edge.
    """

    setting: SeaSetting = "automatic"
    floor_depth_m: float | None = None
    shelf_width_km: float | None = None
    slope_length_km: float | None = None
    relief_m: float | None = None
    transition_km: float | None = None

    def __post_init__(self) -> None:
        if self.setting not in SEA_SETTINGS:
            raise ValueError("Unknown sea setting.")
        for field, label, unit, low, high in SEA_NUMBERS:
            value: object = getattr(self, field)
            if value is None:
                continue
            if (
                isinstance(value, bool) or not isinstance(value, (int, float))
                or not isfinite(value) or not low <= value <= high
            ):
                raise ValueError(f"{label} must be blank or {low:,g}-{high:,g} {unit}.")
        if (
            self.setting == "shelf-sea" and self.floor_depth_m is not None
            and self.floor_depth_m > SHELF_SEA_MAX_DEPTH_M
        ):
            raise ValueError(
                "A shelf sea's floor must be 20-200 m deep; use a marginal basin for deeper "
                "water."
            )

    @property
    def automatic(self) -> bool:
        """Whether the sea floor is left wholly to the generator."""
        return self == SeaProfile()
