# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Earth's figures recomputed from the caches, and the check against the reference file.

The caches hold ETOPO 2022 on Earth's 3.6M-node mesh (``build_mesh`` with the seed and
radius in the reference file). The mesh is rebuilt here, so Earth and the builds go
through the same measuring code.
"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from benchmarks.planet.scorecard.fields import Surface, lonlat_deg
from benchmarks.planet.scorecard.reference import Gate, InputError, Reference, close
from benchmarks.planet.scorecard.regions import continents, oceans
from benchmarks.planet.scorecard.relief import relief_fields, relief_figure
from benchmarks.planet.scorecard.sea import sea_fields, sea_figure
from map_maker.terrain.pipeline.planet_mesh import build_mesh


@dataclass(frozen=True)
class EarthResult:
    """Recomputed figures per gate: scope ("Earth", "without X", "X") to value."""

    figures: dict[str, dict[str, float]]
    continent_land_Mkm2: dict[str, float]
    ocean_sea_Mkm2: dict[str, float]
    spacing_km: float
    caches: dict[str, str]


def cache_path(earth_dir: Path, ref: Reference, name: str) -> Path:
    path = earth_dir / ref.caches[name].path
    if not path.is_file():
        raise InputError(f"Earth cache {name!r} not found at {path} (set --earth to the folder "
                         "that holds the caches; see benchmarks/README.md)")
    return path


def load_earth(earth_dir: Path, ref: Reference, with_sea: bool) -> Surface:
    relief_path = cache_path(earth_dir, ref, "relief")
    with np.load(relief_path, allow_pickle=False) as z:
        xyz = z["xyz"].astype(np.float64)
        land = z["land"].astype(bool)
        height = z["elevation_m"].astype(np.float64)
        area = z["area_m2"].astype(np.float64)
        coast = z["coast_distance_m"].astype(np.float64)
        ice = z["ice"].astype(bool)
    mesh = build_mesh(len(xyz), float(ref.earth["radius_km"]) * 1e3, int(ref.earth["mesh_seed"]))
    if not np.allclose(mesh.xyz, xyz / np.linalg.norm(xyz, axis=1, keepdims=True), atol=1e-6):
        raise InputError(f"{relief_path}: its nodes are not the mesh the reference names")
    depth = np.zeros(len(xyz))
    if with_sea:
        with np.load(cache_path(earth_dir, ref, "sea"), allow_pickle=False) as z:
            depth = z["depth_m"].astype(np.float64)
    sea = ~land & np.isfinite(depth) & (depth > 0)
    return Surface(mesh, area, np.where(land, height, 0.0), land, land & ~ice, coast,
                   np.where(land, 0.0, depth), sea)


def earth_figures(earth_dir: Path, ref: Reference, gates: list[Gate]) -> EarthResult:
    relief = [g for g in gates if g.scored and g.land]
    sea = [g for g in gates if g.scored and g.group == "sea"]
    surface = load_earth(earth_dir, ref, bool(sea))
    lon, lat = lonlat_deg(surface.mesh.xyz)
    everywhere = np.ones(surface.mesh.size, dtype=bool)
    figures: dict[str, dict[str, float]] = {}
    regions = continents(lon, lat)
    if relief:
        fields = relief_fields(surface, ref.fields, any(g.measure == "continuity" for g in relief))
        for gate in relief:
            assert gate.measure is not None
            row = {"Earth": relief_figure(gate.measure, gate.params, fields, ref.fields,
                                          everywhere, everywhere)}
            for name in ref.large_continents:
                rest = ~regions[name]
                row[f"without {name}"] = relief_figure(gate.measure, gate.params, fields,
                                                       ref.fields, rest, rest)
                row[name] = relief_figure(gate.measure, gate.params, fields, ref.fields,
                                          regions[name], everywhere)
            figures[gate.id] = row
        del fields
    basins = oceans(lon, lat)
    if sea:
        fields = sea_fields(surface, ref.fields)
        for gate in sea:
            assert gate.measure is not None
            row = {"Earth": sea_figure(gate.measure, gate.params, fields, ref.fields, everywhere)}
            for name in ref.large_oceans:
                row[f"without {name}"] = sea_figure(gate.measure, gate.params, fields,
                                                    ref.fields, ~basins[name])
            figures[gate.id] = row
    w = surface.area_m2
    return EarthResult(
        figures,
        {n: float(w[surface.keep & regions[n]].sum()) / 1e12 for n in ref.large_continents},
        {n: float(w[surface.sea & basins[n]].sum()) / 1e12 for n in ref.large_oceans}
        if sea else {},
        surface.mesh.spacing_m / 1e3,
        {name: str(earth_dir / c.path) for name, c in ref.caches.items()},
    )


def drift(result: EarthResult, ref: Reference, gates: list[Gate]) -> list[str]:
    """Every stored Earth figure that the caches no longer give, as readable lines."""
    tol = ref.drift_tolerance
    lines: list[str] = []

    def compare(label: str, stored: float, computed: float) -> None:
        if not close(stored, computed, tol):
            lines.append(f"{label}: reference {stored:.6g}, caches give {computed:.6g}")

    compare("mesh spacing (km)", ref.mesh_spacing_km, result.spacing_km)
    for name, value in result.continent_land_Mkm2.items():
        compare(f"{name} ice-free land (M km2)", float(ref.earth["continent_land_Mkm2"][name]),
                value)
    for name, value in result.ocean_sea_Mkm2.items():
        compare(f"{name} sea (M km2)", float(ref.earth["ocean_sea_Mkm2"][name]), value)
    for gate in gates:
        if gate.id not in result.figures:
            continue
        assert gate.earth is not None
        row = result.figures[gate.id]
        stored = {"Earth": gate.earth} | {f"without {k}": v for k, v in gate.without.items()}
        stored |= gate.regions
        for scope, value in stored.items():
            compare(f"{gate.id} {scope}", value, row[scope])
    return lines
