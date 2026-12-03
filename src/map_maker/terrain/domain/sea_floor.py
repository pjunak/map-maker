"""Authored sea floors: the ocean default and the sea parts of drawn areas.

A sea profile (ADR-0181) names the kind of sea an area is and, optionally, the numbers
that shape its floor. Blank numbers take the setting's default or stay procedural. The
planet's sea floor meets them (ADR-0182); ``pipeline.planet_sea_floor`` applies them.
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
# Names and one-line meanings shown in the app.
SEA_SETTING_TEXT: dict[SeaSetting, tuple[str, str]] = {
    "automatic": ("Automatic", "The generator's own floor, from the coasts and plate age."),
    "shelf-sea": ("Shelf sea", "Shallow water over continental crust, like the North Sea."),
    "marginal-basin": (
        "Marginal basin", "A deep sea between land and ocean, like the Sea of Japan."
    ),
    "ocean-plateau": ("Ocean plateau", "A broad rise of the ocean floor, like Ontong Java."),
    "deep-basin": ("Deep basin", "Flat abyssal plains of old, deep ocean floor."),
}
SHELF_SEA_MAX_DEPTH_M = 200.0
# Field, label, unit and inclusive range of each number of a sea profile.
SEA_NUMBERS: tuple[tuple[str, str, str, float, float], ...] = (
    ("floor_depth_m", "Floor depth", "m", 20.0, 7000.0),
    ("shelf_width_km", "Shelf width", "km", 0.0, 1000.0),
    ("slope_length_km", "Slope length", "km", 10.0, 800.0),
    ("relief_m", "Relief", "m", 0.0, 2000.0),
    ("transition_km", "Transition", "km", 10.0, 1000.0),
)
# A drawn sea area with a floor target must hold at least this much water (km²).
MIN_TARGET_WATER_KM2 = 10_000.0


@dataclass(frozen=True, slots=True)
class SeaSettingDefaults:
    """What a sea setting asks of the floor when its numbers are blank.

    ``floor_depth_m`` is the floor target (None: no target); ``relief_m`` the rms
    of the sea-floor fabric (None: the procedural rms by spreading rate);
    ``transition_km`` the blend across the area's edge. The three factors are fixed:
    the share of the plate floor's structure kept about the area's median, and the
    strength of fracture-zone troughs and of trenches.
    """

    floor_depth_m: float | None
    relief_m: float | None
    transition_km: float
    structure_kept: float
    fracture_zones: float
    trenches: float


# Earth examples, not fits: North Sea, Sea of Japan, Ontong Java, abyssal plains.
SEA_SETTING_DEFAULTS: dict[SeaSetting, SeaSettingDefaults] = {
    "automatic": SeaSettingDefaults(None, None, 200.0, 1.0, 1.0, 1.0),
    "shelf-sea": SeaSettingDefaults(80.0, 30.0, 100.0, 0.0, 0.0, 0.0),
    "marginal-basin": SeaSettingDefaults(2500.0, 300.0, 200.0, 0.3, 0.0, 1.0),
    "ocean-plateau": SeaSettingDefaults(2000.0, 250.0, 150.0, 0.1, 0.0, 0.0),
    "deep-basin": SeaSettingDefaults(5000.0, 150.0, 300.0, 0.3, 1.0, 1.0),
}


@dataclass(frozen=True, slots=True)
class SeaProfile:
    """Kind of sea and its floor numbers; blank numbers take the setting's default.

    ``floor_depth_m`` is metres below sea level; ``shelf_width_km`` the distance from
    the coast to the shelf edge (0: no shelf); ``slope_length_km`` the length of the
    continental slope (its fall from the shelf edge, ``1 - exp(-(d/L)^1.4)``, reaches
    63 % there, and the rise starts there, at its foot); ``relief_m`` the rms of the
    sea-floor fabric; ``transition_km`` the full width of the blend across the area's
    edge.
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

    @property
    def defaults(self) -> SeaSettingDefaults:
        return SEA_SETTING_DEFAULTS[self.setting]

    @property
    def target_m(self) -> float | None:
        """The floor depth the area's median meets (m below sea level); None: no target."""
        return self.defaults.floor_depth_m if self.floor_depth_m is None else self.floor_depth_m

    @property
    def hill_relief_m(self) -> float | None:
        """Rms of the sea-floor fabric (m); None: the procedural rms by spreading rate."""
        return self.defaults.relief_m if self.relief_m is None else self.relief_m

    @property
    def transition_m(self) -> float:
        """Full width of the blend across the area's edge (m)."""
        km = self.defaults.transition_km if self.transition_km is None else self.transition_km
        return km * 1e3
