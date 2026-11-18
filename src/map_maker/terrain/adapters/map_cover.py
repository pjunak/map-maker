"""The land-cover theme: cover classes (``planet_cover``) in flat colours on soft relief.

Closed forests are dark greens, open woodland and savanna lighter and olive greens,
grassland and steppe pale yellow, deserts tan to cream, tundra, alpine and polar
barren ground grey, ice white; wetlands tint any of them dark teal.
"""

import numpy as np
from numpy.typing import NDArray

from map_maker.terrain.pipeline.planet_cover import COVER_CLASSES

type F64 = NDArray[np.float64]
type I8 = NDArray[np.int8]
type RGB = tuple[int, int, int]

CLASS_COLOURS: dict[str, RGB] = {
    "none": (0, 0, 0),
    "ice": (245, 248, 252),
    "polar barren": (190, 190, 185),
    "tundra": (178, 186, 150),
    "alpine": (205, 200, 190),
    "taiga": (40, 92, 70),
    "boreal woodland": (104, 134, 100),
    "cold steppe": (190, 190, 130),
    "cold desert": (214, 200, 160),
    "temperate rainforest": (20, 100, 60),
    "temperate broadleaf forest": (60, 130, 60),
    "cold-temperate mixed forest": (50, 110, 80),
    "mediterranean woodland and scrub": (150, 150, 70),
    "forest-steppe and open woodland": (130, 165, 85),
    "steppe": (200, 200, 110),
    "shrub semi-desert": (220, 200, 140),
    "desert": (238, 220, 170),
    "tropical rainforest": (0, 90, 30),
    "tropical seasonal forest": (50, 125, 40),
    "savanna": (165, 175, 70),
    "dry grassland and thorn scrub": (205, 190, 100),
    "xeric shrubland": (228, 205, 150),
}
WETLAND_TINT: RGB = (60, 110, 110)
SHADE = 0.22  # share of the colour that hillshade varies


def cover_colour(classes: I8, wetland: F64, light: F64) -> F64:
    """Land colour of each pixel's class, tinted where it is wet and softly shaded."""
    table = np.array([CLASS_COLOURS[name] for name in COVER_CLASSES], dtype=np.float64)
    rgb = table[classes]
    wet = (0.8 * np.clip((wetland - 0.1) / 0.3, 0.0, 1.0))[..., None]
    rgb = rgb * (1 - wet) + np.asarray(WETLAND_TINT, dtype=np.float64) * wet
    return rgb * (1 - SHADE + SHADE * np.clip(light, 0.0, 1.5))[..., None]
