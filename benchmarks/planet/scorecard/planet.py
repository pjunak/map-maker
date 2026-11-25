# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""A planet build's figures: planet-wide and for each of its large landmasses."""

import json
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from benchmarks.planet.scorecard.fields import Surface, components, lonlat_deg
from benchmarks.planet.scorecard.reference import Gate, InputError, Reference
from benchmarks.planet.scorecard.relief import relief_fields, relief_figure
from benchmarks.planet.scorecard.sea import sea_fields, sea_figure
from map_maker.terrain.pipeline.planet_mesh import mesh_from_triangles

BUILD_FIELDS = ("xyz", "triangles", "land", "elevation_m", "coast_distance_m", "ice_m")


@dataclass(frozen=True)
class Landmass:
    """A connected component of land without ice sheets, over mesh edges."""

    area_km2: float
    lon: float
    lat: float
    figures: dict[str, float] = field(default_factory=dict[str, float])


@dataclass(frozen=True)
class BuildResult:
    path: str
    identity: dict[str, object]
    spacing_km: float
    landmasses: list[Landmass]
    near_cutoff: list[float]
    largest_below_km2: float
    figures: dict[str, float]


def _identity(manifest: dict[str, object]) -> dict[str, object]:
    settings = manifest.get("settings")
    algorithms = manifest.get("algorithms")
    return {
        "seed": settings.get("seed") if isinstance(settings, dict) else None,
        "algorithms": algorithms,
        "build_sha256": manifest.get("build_sha256"),
    }


def read_manifest(build: Path) -> tuple[dict[str, object], float]:
    """The build's manifest and radius (m); InputError when the build is incomplete."""
    manifest_path, planet_path = build / "manifest.json", build / "planet.npz"
    for path in (manifest_path, planet_path):
        if not path.is_file():
            raise InputError(f"{build}: {path.name} is missing; is this a planet build?")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    try:
        radius_m = float(manifest["world_frame"]["radius_km"]) * 1e3
    except (KeyError, TypeError, ValueError):
        raise InputError(f"{manifest_path}: no world_frame.radius_km") from None
    return manifest, radius_m


def check_spacing(build: Path, ref: Reference) -> float:
    """The build's mean node spacing (km); InputError unless it is within the reference
    tolerance of the spacing Earth's figures were made for."""
    _, radius_m = read_manifest(build)
    with np.load(build / "planet.npz", allow_pickle=False) as z:
        if "xyz" not in z.files:
            raise InputError(f"{build}: planet.npz holds no xyz")
        nodes = int(z["xyz"].shape[0])
    # A whole-sphere mesh's node areas sum to the sphere's area.
    spacing_km = math.sqrt(4 * math.pi * radius_m**2 / nodes) / 1e3
    expected = ref.mesh_spacing_km
    if abs(spacing_km / expected - 1) > ref.mesh_tolerance:
        raise InputError(
            f"{build}: mean node spacing {spacing_km:.2f} km is not within "
            f"{100 * ref.mesh_tolerance:.0f} % of the {expected:.2f} km Earth's figures were "
            f"made for ({nodes:,} nodes on a {radius_m / 1e3:,.0f} km radius); the scorecard "
            "only scores builds on that mesh"
        )
    return spacing_km


def load_build(build: Path, ref: Reference) -> tuple[Surface, dict[str, object]]:
    manifest, radius_m = read_manifest(build)
    with np.load(build / "planet.npz", allow_pickle=False) as z:
        missing = [name for name in BUILD_FIELDS if name not in z.files]
        if missing:
            raise InputError(f"{build}: planet.npz lacks {', '.join(missing)}")
        mesh = mesh_from_triangles(z["xyz"].astype(np.float64),
                                   z["triangles"].astype(np.int64), radius_m)
        land = z["land"].astype(bool)
        elevation = z["elevation_m"].astype(np.float64)
        ice = z["ice_m"].astype(np.float64)
        coast = z["coast_distance_m"].astype(np.float64)
    _, lat = lonlat_deg(mesh.xyz)
    sheet = land & (ice > 0) & (np.abs(lat) > ref.fields["ice_sheet_latitude_deg"])
    depth = np.where(land, 0.0, -elevation)
    surface = Surface(mesh, mesh.area_m2, np.where(land, elevation + ice, 0.0), land,
                      land & ~sheet, coast, depth, ~land & np.isfinite(depth) & (depth > 0))
    return surface, _identity(manifest)


def _position(surface: Surface, mask: np.ndarray) -> tuple[float, float]:
    w = surface.area_m2[mask]
    mean = (surface.mesh.xyz[mask] * w[:, None]).sum(axis=0)
    lon, lat = lonlat_deg(mean[None, :])
    return float(lon[0]), float(lat[0])


def build_figures(build: Path, ref: Reference, gates: list[Gate]) -> BuildResult:
    surface, identity = load_build(build, ref)
    w = surface.area_m2
    labels = components(surface.mesh, surface.keep)
    sizes = np.bincount(labels[surface.keep], weights=w[surface.keep]) / 1e6
    cutoff = ref.landmass_cutoff_km2
    order = np.argsort(-sizes, kind="stable")
    large = [int(i) for i in order if sizes[i] >= cutoff]
    below = [float(sizes[i]) for i in order if sizes[i] < cutoff]
    near = [float(a) for a in sizes if abs(a / cutoff - 1) <= ref.landmass_warning]
    masks = [labels == i for i in large]
    landmasses = [Landmass(float(sizes[i]), *_position(surface, m)) for i, m in zip(large, masks,
                                                                                   strict=True)]
    everywhere = np.ones(surface.mesh.size, dtype=bool)
    figures: dict[str, float] = {}
    relief = [g for g in gates if g.scored and g.land]
    sea = [g for g in gates if g.scored and g.group == "sea"]
    if relief:
        fields = relief_fields(surface, ref.fields, any(g.measure == "continuity" for g in relief))
        for gate in relief:
            assert gate.measure is not None
            figures[gate.id] = relief_figure(gate.measure, gate.params, fields, ref.fields,
                                             everywhere, everywhere)
            for landmass, mask in zip(landmasses, masks, strict=True):
                landmass.figures[gate.id] = relief_figure(gate.measure, gate.params, fields,
                                                          ref.fields, mask, everywhere)
        del fields
    if sea:
        fields = sea_fields(surface, ref.fields)
        for gate in sea:
            assert gate.measure is not None
            figures[gate.id] = sea_figure(gate.measure, gate.params, fields, ref.fields,
                                          everywhere)
    return BuildResult(str(build), identity, surface.mesh.spacing_m / 1e3, landmasses, near,
                       below[0] if below else 0.0, figures)
