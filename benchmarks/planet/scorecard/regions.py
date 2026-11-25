"""Earth's large continents and oceans as longitude/latitude boxes (degrees).

Continents hold at least 10 M km² of ice-free land, oceans at least 50 M km² of sea.
Land and sea outside these regions (Australia, New Zealand, small islands, the Southern
Ocean, the Arctic with Hudson Bay) stay in every leave-one-out composite.
"""

import numpy as np
from numpy.typing import NDArray

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]


def continents(lon: F64, lat: F64) -> dict[str, B]:
    """Eurasia (with New Guinea), Africa, North America and South America."""
    africa = (
        (lat > -36) & (lat < 37.5) & (lon > -20) & (lon < 52) & ~((lon >= 33) & (lat >= 12))
    )
    australia = (lon > 112) & (lon < 155) & (lat < -10.5) & (lat > -45)
    north = (lon < -25) & ((lat >= 8.5) | ((lon < -82) & (lat > 7)))
    south = (lon < -30) & (lon > -82) & (lat < 12.5) & ~north
    eurasia = (lon > -25) & (lat > -11) & ~africa & ~australia
    return {"Eurasia": eurasia, "Africa": africa, "North America": north, "South America": south}


def oceans(lon: F64, lat: F64) -> dict[str, B]:
    """Atlantic (with the Gulf of Mexico and the Caribbean), Indian and Pacific."""
    arctic = (lat >= 66) | ((lon > -96) & (lon < -64) & (lat > 50) & (lat < 66))
    gulf = ((lon > -98) & (lon < -80) & (lat > 18) & (lat < 31)) | (
        (lon > -89) & (lon < -60) & (lat > 9) & (lat < 22) & ~((lon < -83) & (lat < 15))
    )
    atlantic = (((lon > -70) & (lon < 20)) | gulf) & (lat > -60) & ~arctic
    indian = (lon >= 20) & (lon < 120) & (lat < 25) & (lat > -60) & ~atlantic
    pacific = ~atlantic & ~indian & ~arctic & (lat > -60)
    return {"Atlantic": atlantic, "Indian": indian, "Pacific": pacific}
