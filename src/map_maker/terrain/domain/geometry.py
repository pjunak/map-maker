"""Planar geometry shared by the planet path and the local generator."""

from dataclasses import dataclass
from math import isfinite

type Point2D = tuple[float, float]


def validate_ring(points: tuple[Point2D, ...], label: str) -> None:
    if len(points) < 4:
        raise ValueError(f"{label} needs at least three vertices and a closing vertex.")
    if points[0] != points[-1]:
        raise ValueError(f"{label} must be closed.")
    if any(not isfinite(value) for point in points for value in point):
        raise ValueError(f"{label} coordinates must be finite.")


@dataclass(frozen=True, slots=True)
class LandComponent:
    """One connected land polygon with optional enclosed water holes."""

    exterior: tuple[Point2D, ...]
    holes: tuple[tuple[Point2D, ...], ...] = ()

    def __post_init__(self) -> None:
        validate_ring(self.exterior, "Land-component exterior")
        for index, hole in enumerate(self.holes, start=1):
            validate_ring(hole, f"Land-component hole {index}")
