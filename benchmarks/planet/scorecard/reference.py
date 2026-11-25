"""The tracked reference file: Earth's figures, bands, bounds, classes and provenance.

``reference.toml`` beside this module is the single place for every threshold. Loading
it checks that it is complete and consistent: each band follows the rule from the
stored Earth figures, and each bound follows from the stored worst value.
"""

import math
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal, cast

REFERENCE = Path(__file__).with_name("reference.toml")

GATE, ACCEPTED, INFORMATIONAL, BLOCKED = "gate", "accepted for now", "informational", "blocked"
CLASSES = (GATE, ACCEPTED, INFORMATIONAL, BLOCKED)
GROUPS = ("relief", "sea", "water", "climate", "regional")

RELIEF_KINDS: dict[str, frozenset[str]] = {
    "height_quantile": frozenset({"q"}),
    "share_above": frozenset({"height_m"}),
    "flat_share": frozenset(),
    "slope_quantile": frozenset({"q", "relief_min_m", "relief_max_m"}),
    "share_where": frozenset({"relief_min_m", "relief_max_m", "height_min_m", "height_max_m"}),
    "coastal_flat": frozenset({"coast_min_km", "coast_max_km"}),
    "continuity": frozenset({"step_km", "relief_min_m"}),
}
SEA_KINDS: dict[str, frozenset[str]] = {
    "sea_share": frozenset({"depth_min_m", "depth_max_m", "far_km"}),
    "depth_quantile": frozenset({"q", "past_min_km", "past_max_km"}),
}

type Side = Literal["min", "max"]


class ReferenceFileError(ValueError):
    """The reference file is incomplete or inconsistent."""


class InputError(Exception):
    """A missing or unusable input: a build, a cache, or a mesh that is refused."""


@dataclass(frozen=True)
class Bound:
    """A limit accepted for now: the planet-wide and per-landmass figures may not cross it.

    ``side`` "min" is a lower bound, "max" an upper one. ``landmass`` is None when the
    construction would put a lower bound below zero (no bound on landmasses).
    """

    side: Side
    planet: float
    landmass: float | None
    worst_planet: float
    worst_landmass: float | None


@dataclass(frozen=True)
class Gate:
    id: str
    name: str
    group: str
    klass: str
    unit: str
    measure: str | None
    params: dict[str, float]
    package: int
    earth: float | None = None
    without: dict[str, float] = field(default_factory=dict[str, float])
    regions: dict[str, float] = field(default_factory=dict[str, float])
    band: tuple[float, float] | None = None
    regional_band: tuple[float, float] | None = None
    bound: Bound | None = None
    note: str = ""

    @property
    def scored(self) -> bool:
        return self.measure is not None

    @property
    def land(self) -> bool:
        return self.group == "relief"


@dataclass(frozen=True)
class Cache:
    name: str
    path: str
    dataset: str
    made_by: str
    sha256: str


@dataclass(frozen=True)
class Reference:
    allowance: float
    landmass_cutoff_km2: float
    landmass_warning: float
    mesh_spacing_km: float
    mesh_tolerance: float
    drift_tolerance: float
    bound_digits: int
    bounds_measured_on: list[str]
    fields: dict[str, float]
    earth: dict[str, Any]
    caches: dict[str, Cache]
    gates: list[Gate]

    def gate(self, gate_id: str) -> Gate:
        for gate in self.gates:
            if gate.id == gate_id:
                return gate
        raise KeyError(gate_id)

    @property
    def large_continents(self) -> list[str]:
        return list(self.earth["large_continents"])

    @property
    def large_oceans(self) -> list[str]:
        return list(self.earth["large_oceans"])

    def large_regions(self, gate: Gate) -> list[str]:
        return self.large_continents if gate.land else self.large_oceans


def band_from(whole: float, values: list[float], allowance: float) -> tuple[float, float]:
    """Lowest to highest of ``values``, widened at both ends by ``allowance`` times |whole|."""
    widen = allowance * abs(whole)
    return min(values) - widen, max(values) + widen


def round_stricter(value: float, side: Side, digits: int) -> float:
    """``value`` to ``digits`` significant figures, rounded toward the stricter side:
    up for a lower bound, down for an upper one."""
    if value == 0:
        return 0.0
    exponent = math.floor(math.log10(abs(value))) - (digits - 1)
    scaled = value / 10.0**exponent
    steps = math.ceil(scaled - 1e-9) if side == "min" else math.floor(scaled + 1e-9)
    return round(steps * 10.0**exponent, max(0, -exponent))


def bound_from(
    worst: float, earth: float, side: Side, allowance: float, digits: int
) -> float | None:
    """Today's worst value made ``allowance`` times |Earth| worse, rounded toward the stricter
    side; a lower bound that would fall below zero is no bound."""
    if side == "min":
        value = worst - allowance * abs(earth)
        return None if value < 0 else round_stricter(value, side, digits)
    return round_stricter(worst + allowance * abs(earth), side, digits)


def close(a: float, b: float, tolerance: float) -> bool:
    return abs(a - b) <= tolerance * max(abs(a), abs(b)) + 1e-12


def _pair(value: object, where: str) -> tuple[float, float]:
    items = cast(list[float], value) if isinstance(value, list) else []
    if len(items) != 2:
        raise ReferenceFileError(f"{where}: expected [low, high]")
    return float(items[0]), float(items[1])


def _numbers(value: object, where: str) -> dict[str, float]:
    if not isinstance(value, dict):
        raise ReferenceFileError(f"{where}: expected a table of numbers")
    return {str(k): float(v) for k, v in cast(dict[str, float], value).items()}


def _gate(raw: dict[str, Any]) -> Gate:
    where = f"gate {raw.get('id', '?')}"
    try:
        bound = None
        if "bound" in raw:
            b = raw["bound"]
            bound = Bound(
                side=b["side"],
                planet=float(b["planet"]),
                landmass=None if "landmass" not in b else float(b["landmass"]),
                worst_planet=float(b["worst_planet"]),
                worst_landmass=None if "worst_landmass" not in b else float(b["worst_landmass"]),
            )
        return Gate(
            id=str(raw["id"]),
            name=str(raw["name"]),
            group=str(raw["group"]),
            klass=str(raw["class"]),
            unit=str(raw.get("unit", "")),
            measure=None if "measure" not in raw else str(raw["measure"]),
            params=_numbers(raw.get("params", {}), where),
            package=int(raw["package"]),
            earth=None if "earth" not in raw else float(raw["earth"]),
            without=_numbers(raw.get("without", {}), where),
            regions=_numbers(raw.get("regions", {}), where),
            band=None if "band" not in raw else _pair(raw["band"], where),
            regional_band=(
                None if "regional_band" not in raw else _pair(raw["regional_band"], where)
            ),
            bound=bound,
            note=str(raw.get("note", "")),
        )
    except KeyError as missing:
        raise ReferenceFileError(f"{where}: missing {missing}") from None


def load_reference(path: Path = REFERENCE) -> Reference:
    """Read and check the reference file; raise ReferenceFileError when it is inconsistent."""
    with path.open("rb") as handle:
        raw = tomllib.load(handle)
    try:
        card = raw["scorecard"]
        reference = Reference(
            allowance=float(card["allowance"]),
            landmass_cutoff_km2=float(card["landmass_cutoff_km2"]),
            landmass_warning=float(card["landmass_warning"]),
            mesh_spacing_km=float(card["mesh_spacing_km"]),
            mesh_tolerance=float(card["mesh_tolerance"]),
            drift_tolerance=float(card["drift_tolerance"]),
            bound_digits=int(card["bound_significant_figures"]),
            bounds_measured_on=[str(b) for b in card["bounds_measured_on"]],
            fields=_numbers(raw["fields"], "fields"),
            earth=dict(raw["earth"]),
            caches={
                name: Cache(name, str(c["path"]), str(c["dataset"]), str(c["made_by"]),
                            str(c["sha256"]))
                for name, c in raw["caches"].items()
            },
            gates=[_gate(g) for g in raw["gate"]],
        )
    except KeyError as missing:
        raise ReferenceFileError(f"reference file: missing {missing}") from None
    check_reference(reference)
    return reference


def check_reference(ref: Reference) -> None:
    """Completeness and consistency of every gate; raises ReferenceFileError on the first
    problem."""
    seen: set[str] = set()
    for gate in ref.gates:
        where = f"gate {gate.id}"
        if gate.id in seen:
            raise ReferenceFileError(f"{where}: duplicate id")
        seen.add(gate.id)
        if gate.klass not in CLASSES:
            raise ReferenceFileError(f"{where}: unknown class {gate.klass!r}")
        if gate.group not in GROUPS:
            raise ReferenceFileError(f"{where}: unknown group {gate.group!r}")
        if (gate.bound is not None) != (gate.klass == ACCEPTED and gate.scored):
            raise ReferenceFileError(f"{where}: a scored item accepted for now needs a bound, "
                                 "and only such an item has one")
        if not gate.scored:
            if gate.klass == INFORMATIONAL:
                raise ReferenceFileError(f"{where}: an informational item must be scored")
            continue
        _check_scored(ref, gate, where)


def _check_scored(ref: Reference, gate: Gate, where: str) -> None:
    kinds = RELIEF_KINDS if gate.land else SEA_KINDS if gate.group == "sea" else {}
    if gate.measure not in kinds:
        raise ReferenceFileError(
            f"{where}: measure {gate.measure!r} does not belong to {gate.group}"
        )
    unknown = set(gate.params) - kinds[gate.measure]
    if unknown:
        raise ReferenceFileError(f"{where}: unknown parameters {sorted(unknown)}")
    if gate.earth is None or gate.band is None:
        raise ReferenceFileError(f"{where}: a scored item needs Earth's figure and its band")
    large = ref.large_regions(gate)
    if sorted(gate.without) != sorted(large):
        raise ReferenceFileError(f"{where}: leave-one-out figures must cover {large}")
    tolerance = ref.drift_tolerance
    low, high = band_from(gate.earth, list(gate.without.values()), ref.allowance)
    if not (close(low, gate.band[0], tolerance) and close(high, gate.band[1], tolerance)):
        raise ReferenceFileError(
            f"{where}: band {gate.band} is not the rule's ({low:.6g}, {high:.6g})"
        )
    if gate.land:
        if sorted(gate.regions) != sorted(large) or gate.regional_band is None:
            raise ReferenceFileError(
                f"{where}: a land gate needs each large continent and its band"
            )
        low, high = band_from(gate.earth, list(gate.regions.values()), ref.allowance)
        if not (close(low, gate.regional_band[0], tolerance)
                and close(high, gate.regional_band[1], tolerance)):
            raise ReferenceFileError(f"{where}: regional band {gate.regional_band} is not the "
                                 f"rule's ({low:.6g}, {high:.6g})")
    elif gate.regions or gate.regional_band is not None:
        raise ReferenceFileError(f"{where}: sea gates have no regional part")
    bound = gate.bound
    if bound is None:
        return
    if bound.side not in ("min", "max"):
        raise ReferenceFileError(f"{where}: bound side must be min or max")
    expected = bound_from(bound.worst_planet, gate.earth, bound.side, ref.allowance,
                          ref.bound_digits)
    if expected is None or not close(expected, bound.planet, 1e-9):
        raise ReferenceFileError(f"{where}: planet bound {bound.planet} is not {expected}")
    if gate.land:
        if bound.worst_landmass is None:
            raise ReferenceFileError(f"{where}: a land bound needs today's worst landmass")
        expected = bound_from(bound.worst_landmass, gate.earth, bound.side, ref.allowance,
                              ref.bound_digits)
        if expected != bound.landmass and not (
            expected is not None and bound.landmass is not None
            and close(expected, bound.landmass, 1e-9)
        ):
            raise ReferenceFileError(f"{where}: landmass bound {bound.landmass} is not {expected}")
