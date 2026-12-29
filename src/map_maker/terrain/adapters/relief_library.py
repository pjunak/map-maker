"""The library of Earth's relief that ships with the package (ADR-0193)."""

from functools import cache
from pathlib import Path

import numpy as np

from map_maker.terrain.adapters.build_identity import file_sha256
from map_maker.terrain.adapters.earth_ground import EarthGroundRaster
from map_maker.terrain.pipeline.planet_stitch import LIBRARY_SHA256, ReliefLibrary
from map_maker.terrain.pipeline.planet_stitch_levels import EarthRelief

LIBRARY = Path(__file__).with_name("earth_relief.npz")
GROUND = Path(__file__).with_name("earth_ground.tif")  # made on the machine, not in Git


def write_relief_library(path: Path, library: ReliefLibrary) -> None:
    """Heights in whole metres; each row as differences, which compress better."""
    detail = np.clip(np.rint(library.detail_m), -32000, 32000).astype(np.int16)
    np.savez_compressed(
        path, detail=np.diff(detail, axis=2, prepend=np.int16(0)).astype(np.int16),
        base=np.rint(library.base_m).astype(np.int16), rough=library.rough_m.astype(np.float32),
        place=library.place, turn=library.turn, mirror=library.mirror, fall=library.fall,
        roughness=library.roughness,
    )


def read_relief_library(path: Path) -> ReliefLibrary:
    with np.load(path, allow_pickle=False) as z:
        return ReliefLibrary(
            detail_m=np.cumsum(z["detail"].astype(np.int32), axis=2).astype(np.float32),
            base_m=z["base"].astype(np.float32), rough_m=z["rough"], place=z["place"],
            turn=z["turn"], mirror=z["mirror"], fall=z["fall"], roughness=z["roughness"],
        )


@cache
def earth_relief() -> ReliefLibrary:
    """The packaged library, checked against the one this version was made with."""
    if file_sha256(LIBRARY) != LIBRARY_SHA256:
        raise ValueError(f"{LIBRARY.name} is not the relief library of this version.")
    return read_relief_library(LIBRARY)


@cache
def earth_levels() -> EarthRelief:
    """The packaged library with the same ground at regional spacings, read from GROUND."""
    library = earth_relief()
    if not GROUND.is_file():
        raise FileNotFoundError(
            f"Regional detail of a stitched planet reads Earth's relief from {GROUND}, which "
            "is missing. It is too large for Git: docs/world-planet.md says how to make it."
        )
    ground = EarthGroundRaster(GROUND)
    if ground.library_sha256() != LIBRARY_SHA256:
        raise ValueError(f"{GROUND.name} was not made with the relief library of this version.")
    return EarthRelief(library, ground)
