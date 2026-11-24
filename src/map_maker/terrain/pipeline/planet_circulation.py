"""Surface pressure, winds and rising air of the planet climate (ADR-0176).

* **Pressure.** Latitude belts (equatorial trough, subtropical highs, subpolar
  lows) placed by distance from the season's thermal equator, plus a thermal
  part: lower over ground warmer than the mean of its latitude, higher over
  colder ground, smoothed over about a thousand kilometres (summer heat lows,
  winter continental highs).
* **Wind.** Surface wind in balance between the pressure gradient, the Coriolis
  force and friction, so it crosses the isobars towards low pressure.
* **Rising air.** Rain needs rising air. Air rises under low pressure and sinks
  under high pressure. A heat low over land deepens into rising air only where
  the monsoon feeds it, with westerly or poleward inflow (South Asia, the Sahel).
  Under trade-wind inflow, easterly and equatorward, it stays shallow and dry
  under the sinking air above it (Sahara, Arabia; Rodwell and Hoskins 1996).
  In the subtropics air flowing poleward rises and air flowing equatorward
  sinks, on the western and eastern flanks of the subtropical highs (humid east
  coasts, dry west coasts).
"""

import numpy as np
from numpy.typing import NDArray

from map_maker.terrain.pipeline.planet_kernels import neighbour_mix
from map_maker.terrain.pipeline.planet_mesh import SphereMesh

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]

OMEGA = 7.292e-5  # planetary rotation (rad/s)
AIR_DENSITY = 1.2  # kg/m^3
# Zonal sea-level pressure departure (hPa) by distance (deg) from the season's
# thermal equator: equatorial trough, subtropical highs, subpolar lows, polar highs.
ZONAL_PRESSURE = (
    (0, 10, 20, 30, 40, 50, 60, 70, 90),
    (-4.0, -2.0, 4.0, 7.0, 3.0, -3.0, -8.0, -4.0, 2.0),
)
# Pressure fall (hPa) per °C that a region's sea-level temperature exceeds the
# mean of its latitude, and the reach over which the departure is smoothed.
THERMAL_HPA_PER_C = 3.6
THERMAL_REACH_M = 955e3
# Rayleigh friction of the surface layer (1/s): above the Coriolis parameter the
# wind blows mostly down the pressure gradient, below it along the isobars.
FRICTION_PER_S = 2.06e-4
# Inflow (m/s, westerly or poleward) at which a heat low rises in full.
MONSOON_INFLOW_M_S = 3.2
# Within this band of latitudes (deg) the equatorial trough rises whatever its inflow.
DEEP_TROPICS_DEG = (5.0, 15.0)
# Ascent pressure (hPa) per m/s that the wind flows poleward of its latitude's mean,
# faded in and out across these latitudes (deg).
POLEWARD_ASCENT_HPA_PER_M_S = 0.167
POLEWARD_ASCENT_LAT_DEG = ((8.0, 15.0), (40.0, 50.0))


def _smoothstep(x: F64, a: float, b: float) -> F64:
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def zonal_mean(lat_deg: F64, x: F64, width_deg: float = 2.0) -> F64:
    """Mean of ``x`` in latitude bands of ``width_deg``, interpolated to every node."""
    n = int(180 / width_deg)
    bands = np.clip(((lat_deg + 90) / width_deg).astype(np.int64), 0, n - 1)
    total = np.bincount(bands, x, n)
    count = np.bincount(bands, None, n)
    centres = -90 + width_deg * (np.arange(n) + 0.5)
    ok = count > 0
    return np.interp(lat_deg, centres[ok], total[ok] / count[ok])


def smooth(mesh: SphereMesh, x: F64, reach_m: float) -> F64:
    passes = max(1, round((reach_m / mesh.spacing_m) ** 2))
    return neighbour_mix(x, mesh.ptr, mesh.nbr, np.full(mesh.size, 0.5), passes)


def belt_pressure(mesh: SphereMesh, shift_deg: float) -> F64:
    """Zonal belts (hPa) with the thermal equator at ``shift_deg`` latitude."""
    return np.interp(np.abs(np.rad2deg(mesh.lat) - shift_deg), *ZONAL_PRESSURE)


def sea_level_pressure(
    mesh: SphereMesh, land: B, elevation: F64, temp_c: F64, shift_deg: float, lapse_c_per_km: float
) -> F64:
    """Sea-level pressure departure (hPa): belts, minus heat lows, plus cold highs.

    ``temp_c`` is the season's surface temperature; land is brought to sea level
    by the lapse rate before it is compared with the mean of its latitude.
    """
    lat = np.rad2deg(mesh.lat)
    sea_level = temp_c + np.where(land, lapse_c_per_km * np.maximum(elevation, 0.0) / 1000, 0.0)
    departure = sea_level - zonal_mean(lat, sea_level)
    thermal = THERMAL_HPA_PER_C * smooth(mesh, departure, THERMAL_REACH_M)
    return belt_pressure(mesh, shift_deg) - thermal


def frictional_winds(
    lat: F64, gradient_east: F64, gradient_north: F64, prograde: bool = True
) -> tuple[F64, F64]:
    """Surface wind (m/s) from the pressure gradient (hPa/m).

    Steady balance of the pressure-gradient force, the Coriolis force and linear
    friction: u = -(r G + f k x G) / (r^2 + f^2), G = grad p / rho.
    """
    ge = gradient_east * 100.0 / AIR_DENSITY
    gn = gradient_north * 100.0 / AIR_DENSITY
    f = 2 * OMEGA * np.sin(lat) * (1 if prograde else -1)
    r = FRICTION_PER_S
    denom = r * r + f * f
    return (-r * ge - f * gn) / denom, (-r * gn + f * ge) / denom


def ascent_pressure(lat: F64, pressure: F64, belts: F64, east: F64, north: F64) -> F64:
    """Pressure (hPa) that sets rising (below 0) and sinking (above 0) air.

    The belts count in full. A heat low below them counts by its inflow: in
    full under westerly or poleward wind of MONSOON_INFLOW_M_S, not at all under
    easterly, equatorward trades. The equatorial trough rises in the deep tropics
    whatever its inflow.
    """
    inflow = np.maximum(east, north * np.sign(lat))
    feeds = np.clip(inflow / MONSOON_INFLOW_M_S, 0, 1)
    feeds = np.maximum(feeds, 1 - _smoothstep(np.abs(np.rad2deg(lat)), *DEEP_TROPICS_DEG))
    thermal = pressure - belts
    return belts + np.where(thermal < 0, thermal * feeds, thermal)


def poleward_ascent(lat: F64, north: F64) -> F64:
    """Ascent pressure (hPa) from the wind's flow poleward of its latitude's mean.

    Below the subtropical highs the vorticity balance beta v = f dw/dz holds:
    air flowing poleward rises and air flowing equatorward sinks (Rodwell and
    Hoskins 2001). The relation does not depend on the direction of rotation.
    """
    lat_deg = np.rad2deg(lat)
    a = np.abs(lat_deg)
    (in_from, in_to), (out_from, out_to) = POLEWARD_ASCENT_LAT_DEG
    band = _smoothstep(a, in_from, in_to) * (1 - _smoothstep(a, out_from, out_to))
    poleward = (north - zonal_mean(lat_deg, north, 5.0)) * np.sign(lat_deg)
    return -POLEWARD_ASCENT_HPA_PER_M_S * poleward * band
