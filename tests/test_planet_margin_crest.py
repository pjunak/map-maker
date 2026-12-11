# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Active margins carry one crest in Earth's shape; belts follow a smoothed closing rate."""

import hashlib
from dataclasses import replace

import numpy as np
import pytest

from map_maker.terrain.pipeline import planet_forcing as pf
from map_maker.terrain.pipeline.planet_climate import tangent_frame
from map_maker.terrain.pipeline.planet_forcing import (
    coast_distance,
    procedural_forcing,
    smooth_coast,
)
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh
from map_maker.terrain.pipeline.planet_tectonics import (
    BELT_CLOSING_FLOOR,
    Tectonics,
    plate_tectonics,
)

# A small planet, so the mesh (22 km) is fine against the crest's widths.
SMALL_M = 1.5e6
SEAWARD_M, INLAND_M = pf.CREST_HALF_WIDTH_M


@pytest.fixture(scope="module")
def mesh() -> SphereMesh:
    return build_mesh(60_000, SMALL_M, 7)


def _rigid(mesh: SphereMesh, land: np.ndarray, axis: tuple[float, float, float]) -> Tectonics:
    """The forcing's plates, all land moving at 5 cm/yr about ``axis`` (raw gate open)."""
    coast = coast_distance(mesh, land)
    omega = np.asarray(axis, dtype=float) * 0.05 / mesh.radius_m
    velocity = np.cross(omega, mesh.xyz) * mesh.radius_m
    east, north = tangent_frame(mesh.xyz)
    return replace(
        plate_tectonics(mesh, land, coast, 11),
        velocity_east=np.einsum("ij,ij->i", velocity, east),
        velocity_north=np.einsum("ij,ij->i", velocity, north),
        leading=np.ones(mesh.size),
    )


def margin_ranges(
    mesh: SphereMesh, land: np.ndarray, coast: np.ndarray, seed: int, plates: Tectonics
) -> np.ndarray:
    """The crest on the band of these plates, as the forcing places it."""
    band = pf._margin_band(mesh, coast, seed, plates)  # pyright: ignore[reportPrivateUsage]
    return pf.margin_ranges(mesh, land, coast, seed, plates, band)


def _transect(mesh: SphereMesh, start: np.ndarray, toward: np.ndarray) -> np.ndarray:
    """Nodes within 0.6 of a spacing of the great circle from ``start`` towards ``toward``."""
    normal = np.cross(start, toward)
    band = np.abs(mesh.xyz @ normal) < 0.6 * mesh.spacing_m / mesh.radius_m
    return band & (mesh.xyz @ toward > 0)


def _half_height(
    mesh: SphereMesh, margins: np.ndarray, coast_s: np.ndarray, nodes: np.ndarray
) -> tuple[int, float, float]:
    """Runs above half the peak along a transect, and where the first one starts and ends
    (smoothed coast distance, m), from the highest node in each spacing-wide bin, the
    crossings interpolated between the bins that hold a node."""
    bins = np.floor(coast_s[nodes] / mesh.spacing_m).astype(int)
    top = np.zeros(bins.max() + 1)
    np.maximum.at(top, bins, margins[nodes])
    filled = np.bincount(bins, minlength=len(top)) > 0
    # Bins without a node are left out, so a gap is not read as a saddle.
    x = (np.flatnonzero(filled) + 0.5) * mesh.spacing_m
    y = top[filled]
    half = 0.5 * y.max()
    above = y >= half
    runs = int(np.sum(above[1:] & ~above[:-1]) + above[0])
    first = int(np.argmax(above))
    last = first + int(np.argmin(above[first:])) - 1 if not above[first:].all() else len(y) - 1

    def crossing(k: int) -> float:
        return float(x[k] + (half - y[k]) * (x[k + 1] - x[k]) / (y[k + 1] - y[k]))

    start = crossing(first - 1) if first > 0 else float(x[0])
    end = crossing(last) if last < len(y) - 1 else float(x[-1])
    return runs, start, end


def test_a_leading_coast_carries_one_crest_at_the_rules_distance(
    mesh: SphereMesh, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A round continent moving towards +y: its +y coast leads, its -y coast trails.
    land = mesh.xyz[:, 0] > 0.3
    plates = _rigid(mesh, land, (0.0, 0.0, 1.0))
    _, coast_s = smooth_coast(mesh, land, pf.MARGIN_COAST_SMOOTHING_M)
    centre = np.array([1.0, 0.0, 0.0])
    leading = [np.array([0.0, np.cos(t), np.sin(t)]) for t in np.deg2rad((-40, -20, 0, 20, 40))]
    tolerance = 1.5 * mesh.spacing_m

    margins = margin_ranges(mesh, land, coast_distance(mesh, land), 11, plates)
    mean, spread = pf.CREST_DISTANCE_M
    starts = []
    for toward in leading:
        nodes = land & _transect(mesh, centre, toward)
        runs, start, _ = _half_height(mesh, margins, coast_s, nodes)
        assert runs == 1
        starts.append(start)
    # Seaward half height lies one seaward half-width before the crest, which stands no
    # nearer than its floor and within four spreads of the mean.
    assert min(starts) > pf.CREST_DISTANCE_FLOOR_M - SEAWARD_M - tolerance
    assert max(starts) < mean + 4 * spread - SEAWARD_M + tolerance
    # No crest on the trailing coast.
    assert margins[land & (mesh.xyz[:, 1] < -0.1)].max() == 0.0
    assert margins[land & (mesh.xyz[:, 1] > 0.1)].max() > 0.0

    # At one distance along the whole coast, the crest has Earth's half-widths.
    monkeypatch.setattr(pf, "CREST_DISTANCE_M", (150e3, 0.0))
    margins = margin_ranges(mesh, land, coast_distance(mesh, land), 11, plates)
    for toward in leading:
        runs, start, end = _half_height(
            mesh, margins, coast_s, land & _transect(mesh, centre, toward)
        )
        assert runs == 1
        assert abs(start - (150e3 - SEAWARD_M)) < tolerance
        assert abs(end - (150e3 + INLAND_M)) < tolerance


def test_on_narrow_land_the_crest_stands_at_its_share_of_the_width(
    mesh: SphereMesh, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A strip 400 km wide along the equator, moving south: its south coast leads. The
    # crest's own distance (400 km) is wider than the land.
    land = (np.abs(mesh.xyz[:, 2]) < 200e3 / SMALL_M) & (mesh.xyz[:, 0] > 0.5)
    plates = _rigid(mesh, land, (0.0, 1.0, 0.0))
    monkeypatch.setattr(pf, "CREST_DISTANCE_M", (400e3, 0.0))
    margins = margin_ranges(mesh, land, coast_distance(mesh, land), 11, plates)
    land_s, coast_s = smooth_coast(mesh, land, pf.MARGIN_COAST_SMOOTHING_M)
    width = 2 * coast_s[land_s & (mesh.xyz[:, 0] > 0.8)].max()
    assert 350e3 < width < 450e3
    # The trailing north coast carries none (the crest's inland flank reaches past the
    # strip's middle, where the nearest coast changes; the strip's ends are coasts of
    # their own).
    north = land & (mesh.xyz[:, 2] > 100e3 / SMALL_M) & (mesh.xyz[:, 0] > 0.6)
    assert margins[north].max() == 0.0
    south = np.array([0.0, 0.0, -1.0])
    for angle in np.deg2rad((-30, -15, 0, 15, 30)):
        centre = np.array([np.cos(angle), np.sin(angle), 0.0])
        runs, start, _ = _half_height(mesh, margins, coast_s, land & _transect(mesh, centre, south))
        assert runs == 1
        # Seaward half height one seaward half-width before 45 % of the width.
        crest = start + SEAWARD_M
        assert abs(crest / width - pf.CREST_WIDTH_SHARE) < 1.5 * mesh.spacing_m / width


# The land mean of the margin band 60-120 km inland that the margins replaced, as it
# was before (MARGIN_UPLIFT x the band, m/yr), on the continent and plates below.
BAND_LAND_MEAN_M_YR = 7.914121608274678e-07


def test_the_margins_hold_the_uplift_of_the_band_they_replaced(mesh: SphereMesh) -> None:
    land = mesh.xyz[:, 0] > 0.3
    coast = coast_distance(mesh, land)
    plates = plate_tectonics(mesh, land, coast, 11)
    margins = margin_ranges(mesh, land, coast, 11, plates)
    w = mesh.area_m2
    mean = np.average(pf.MARGIN_UPLIFT * margins[land], weights=w[land])
    assert mean == pytest.approx(BAND_LAND_MEAN_M_YR, rel=1e-9)
    # A crest, not the band: its uplift stands further inland (the band's centre of
    # uplift lies about 115 km from the coast), reaching past the band's 250 km.
    band = pf._margin_band(mesh, coast, 11, plates)  # pyright: ignore[reportPrivateUsage]
    crest_m, band_m = (
        float(np.average(coast[land], weights=(u * w)[land])) for u in (margins, band)
    )
    assert crest_m > band_m + 50e3
    assert margins[land & (coast > 260e3)].max() > 0.0


def test_the_crest_leaves_the_rock_of_the_margin_it_stands_in(
    mesh: SphereMesh, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The rock's margin weight is the band's: moving the crest inland or lowering its
    # half-widths moves the uplift, not the texture.
    land = mesh.xyz[:, 0] > 0.3
    coast = coast_distance(mesh, land)
    before = procedural_forcing(mesh, land, coast, 11, 12)
    monkeypatch.setattr(pf, "CREST_DISTANCE_M", (250e3, 0.0))
    monkeypatch.setattr(pf, "CREST_HALF_WIDTH_M", (40e3, 60e3))
    after = procedural_forcing(mesh, land, coast, 11, 12)
    moved = land & (np.abs(after.uplift - before.uplift) > 1e-2 * pf.MARGIN_UPLIFT)
    assert moved.sum() > 100
    assert np.array_equal(after.texture, before.texture)


def test_belts_follow_a_closing_rate_smoothed_along_the_boundary_and_floored() -> None:
    # Earth's radius, so the boundaries run many times the smoothing length.
    mesh = build_mesh(60_000, 6.371e6, 7)
    land = np.ones(mesh.size, dtype=bool)
    land[np.argmin(mesh.xyz[:, 2])] = False
    plates = plate_tectonics(mesh, land, coast_distance(mesh, land), 11)
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    boundary = np.zeros(mesh.size, dtype=bool)
    boundary[src[plates.plate[src] != plates.plate[mesh.nbr]]] = True
    pair = np.minimum(plates.plate, plates.across_plate) * 100 + np.maximum(
        plates.plate, plates.across_plate
    )
    # Neighbours along one plate pair's boundary, on one side of it.
    along = (
        boundary[src] & boundary[mesh.nbr]
        & (plates.plate[src] == plates.plate[mesh.nbr]) & (pair[src] == pair[mesh.nbr])
    )
    assert along.sum() > 500

    def step(rate: np.ndarray) -> float:
        return float(np.mean(np.abs(rate[src[along]] - rate[mesh.nbr[along]])))

    assert step(plates.belt_convergence) < 0.5 * step(plates.convergence)
    # On a convergent stretch the rate stays at the floor's share of the plates'
    # relative speed, where the raw rate falls towards zero along oblique stretches.
    # (The floor holds on the smoothed speed; near where the rate changes sign, the
    # boundaries' 100 km blend mixes in the opening stretch, so a few per cent fall below.)
    r = mesh.xyz * mesh.radius_m
    relative = np.linalg.norm(
        np.cross(plates.rotation[plates.plate], r)
        - np.cross(plates.rotation[plates.across_plate], r),
        axis=1,
    )
    whole = boundary & (plates.side == 1)
    closing = whole & (plates.belt_convergence > 0)
    assert closing.sum() > 200
    share = plates.belt_convergence[closing] / relative[closing]
    assert np.quantile(share, 0.05) > 0.9 * BELT_CLOSING_FLOOR
    raw = whole & (plates.convergence > 0)
    assert np.quantile(plates.convergence[raw] / relative[raw], 0.05) < 0.5 * BELT_CLOSING_FLOOR


# Digests of the raw closing rate and leading edge, which the sea floor, sea features,
# volcanism, the thematic maps and the suggestions read, in 1e-12 units: the belts'
# smoothed rate and the margins' smoothed coast leave them as they were.
CONVERGENCE_SHA256 = "53fe5fc25d306fca981b9972d7c7aa214839957c3a90fc7cbf433e918617a8a6"
LEADING_SHA256 = "295814f25bd4dce7d2c70514d8858ca454155dd5cc0d3cc2fa6d117a58638991"


def test_the_raw_closing_rate_and_leading_edge_stay_as_they_were() -> None:
    mesh = build_mesh(20_000, 6.371e6, 7)
    land = mesh.xyz[:, 0] > 0.3
    plates = plate_tectonics(mesh, land, coast_distance(mesh, land), 11)
    pinned = ((plates.convergence, CONVERGENCE_SHA256), (plates.leading, LEADING_SHA256))
    for values, digest in pinned:
        units = np.round(values * 1e12).astype("<i8")
        assert hashlib.sha256(units.tobytes()).hexdigest() == digest
