"""The ground: the fields of one planet build that history reads (ADR-0157).

History never changes the planet build; it reads the sphere mesh, the land, heights,
the distance to the coast, rivers and lakes, and the climate, once per build. Values
keep the types the planet build stores them in. A history belongs to one planet
build, named by the hash of its manifest.
"""

import re
from dataclasses import dataclass
from math import isfinite
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray

type B = NDArray[np.bool_]
type I8 = NDArray[np.int8]
type I32 = NDArray[np.int32]
type I64 = NDArray[np.int64]
type F32 = NDArray[np.float32]
type F64 = NDArray[np.float64]

_SHA256 = re.compile(r"[0-9a-f]{64}", re.ASCII)

# The dtype of every array field, as the planet build stores it.
DTYPES: dict[str, np.dtype[Any]] = {
    name: np.dtype(code) for name, code in (
        ("xyz", "<f8"), ("triangles", "<i8"), ("ptr", "<i8"), ("nbr", "<i8"),
        ("length_m", "<f8"), ("area_m2", "<f8"),
        ("land", "|b1"), ("elevation_m", "<f4"), ("coast_distance_m", "<f4"),
        ("basin_depth_m", "<f4"), ("flood_basalt", "<f4"),
        ("receiver", "<i4"), ("lake", "<i4"), ("lake_endorheic", "|b1"),
        ("discharge_m3_s", "<f4"),
        ("temperature_c", "<f4"), ("warm_season_c", "<f4"), ("precipitation_mm", "<f4"),
        ("precipitation_warm_half_mm", "<f4"), ("potential_evapotranspiration_mm", "<f4"),
        ("koppen", "|i1"), ("ice_m", "<f4"),
    )
}


def _read_only(value: NDArray[Any]) -> NDArray[Any]:
    array = np.array(value, copy=True, order="C")
    array.flags.writeable = False
    return array


def _check(holder: object, nodes: int, shapes: dict[str, tuple[int, ...]]) -> None:
    """Every array of ``holder`` gets a read-only copy after its dtype (``DTYPES``) and
    its shape (one row per node, unless ``shapes`` gives another) are checked."""
    attributes: dict[str, object] = vars(holder)
    for name, value in attributes.items():
        if not isinstance(value, np.ndarray):
            continue
        array = cast(NDArray[Any], value)
        shape = shapes.get(name, (nodes,))
        if array.shape != shape:
            raise ValueError(f"Ground field {name} has shape {array.shape}, not {shape}.")
        if array.dtype != DTYPES[name]:
            raise ValueError(f"Ground field {name} has dtype {array.dtype}, not {DTYPES[name]}.")
        if array.dtype.kind == "f" and not np.isfinite(array).all():
            raise ValueError(f"Ground field {name} holds a value that is not finite.")
        object.__setattr__(holder, name, _read_only(array))


@dataclass(frozen=True, eq=False)
class GroundMesh:
    """The planet's sphere mesh: unit vectors, triangles, neighbours by CSR offsets,
    the great-circle length of each neighbour link and the area of each node."""

    radius_m: float
    xyz: F64
    triangles: I64
    ptr: I64
    nbr: I64
    length_m: F64
    area_m2: F64

    def __post_init__(self) -> None:
        if not (isfinite(self.radius_m) and self.radius_m > 0):
            raise ValueError(f"A planet's radius must be positive, not {self.radius_m} m.")
        nodes = len(self.xyz)
        links = len(self.nbr)
        _check(self, nodes, {
            "xyz": (nodes, 3), "triangles": (len(self.triangles), 3), "ptr": (nodes + 1,),
            "nbr": (links,), "length_m": (links,),
        })
        if self.ptr[0] != 0 or self.ptr[-1] != links or (np.diff(self.ptr) < 0).any():
            raise ValueError("Mesh neighbour offsets must rise from 0 to the number of links.")

    @property
    def size(self) -> int:
        return len(self.xyz)


@dataclass(frozen=True, eq=False)
class Water:
    """Rivers and lakes: the node each node drains to (-1 at an outlet), the lake each
    node lies in (-1 outside lakes), whether each lake has no outlet, and discharge."""

    receiver: I32
    lake: I32
    lake_endorheic: B
    discharge_m3_s: F32


@dataclass(frozen=True, eq=False)
class Climate:
    """Annual mean and warmest-season temperature, annual and warm-half-year
    precipitation, potential evapotranspiration, the Köppen class and ice thickness."""

    temperature_c: F32
    warm_season_c: F32
    precipitation_mm: F32
    precipitation_warm_half_mm: F32
    potential_evapotranspiration_mm: F32
    koppen: I8
    ice_m: F32


@dataclass(frozen=True, eq=False)
class Ground:
    """The planet fields history reads, one value per mesh node.

    ``coast_distance_m`` is -1 where no coast is reached. ``basin_depth_m`` and
    ``flood_basalt`` exist only for a planet whose forcing has basins or traps.
    """

    planet_sha256: str
    mesh: GroundMesh
    land: B
    elevation_m: F32
    coast_distance_m: F32
    water: Water
    climate: Climate
    basin_depth_m: F32 | None
    flood_basalt: F32 | None

    def __post_init__(self) -> None:
        if _SHA256.fullmatch(self.planet_sha256) is None:
            raise ValueError("A ground names its planet build by a SHA-256 hash.")
        nodes = self.mesh.size
        _check(self, nodes, {})
        lakes = len(self.water.lake_endorheic)
        _check(self.water, nodes, {"lake_endorheic": (lakes,)})
        _check(self.climate, nodes, {})
        if ((self.water.receiver < -1) | (self.water.receiver >= nodes)).any():
            raise ValueError("Every receiver must be a node or -1.")
        if ((self.water.lake < -1) | (self.water.lake >= lakes)).any():
            raise ValueError(f"Every lake must be one of {lakes} lakes or -1.")

    @property
    def size(self) -> int:
        return self.mesh.size


@dataclass(frozen=True, eq=False)
class Land:
    """The land at some places, a value for each: the river there, the distance to the sea,
    a lake beside it, the height between the lowest and the highest cell about it, the
    distance to an active volcano (inf: there is none), the warmest and the coldest season,
    the rain of a year and of its warm and its cold half, and rain over what could
    evaporate."""

    river_m3_s: F64
    coast_km: F64
    lake: B
    relief_m: F64
    volcano_km: F64
    warm_c: F64
    cold_c: F64
    rain_mm: F64
    rain_warm_mm: F64
    rain_cold_mm: F64
    wet: F64

    @property
    def wetter_half(self) -> F64:
        """The rain of the wetter half of the year over that of the drier."""
        low, high = np.sort([self.rain_warm_mm, self.rain_cold_mm], axis=0)
        return high / np.maximum(low, 1.0)

    @property
    def rains_in_summer(self) -> B:
        return self.rain_warm_mm >= self.rain_cold_mm
