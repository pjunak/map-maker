"""The readable table per build and the JSON record."""

import math
from dataclasses import asdict
from typing import cast

from benchmarks.planet.scorecard.gates import (
    BOUND_BROKEN,
    FAIL,
    NOT_SCORED,
    PASS,
    WITHIN_BOUND,
    Outcome,
)
from benchmarks.planet.scorecard.planet import BuildResult
from benchmarks.planet.scorecard.reference import Gate, Reference

PACKAGE = 1  # the work package this command implements


def number(value: float | None, unit: str) -> str:
    if value is None or math.isnan(value):
        return "-"
    match unit:
        case "m":
            return f"{value:,.0f}"
        case "%":
            return f"{value:.2f}"
        case _:
            return f"{value:.4f}"


def span(band: tuple[float, float] | None, unit: str) -> str:
    return "" if band is None else f"{number(band[0], unit)}-{number(band[1], unit)}"


def bound_text(gate: Gate) -> str:
    b = gate.bound
    if b is None:
        return ""
    sign = ">=" if b.side == "min" else "<="
    text = f"{sign} {number(b.planet, gate.unit)}"
    if gate.land:
        landmass = "none" if b.landmass is None else f"{sign} {number(b.landmass, gate.unit)}"
        text += f"; L {landmass}"
    return text


def _where(lon: float, lat: float) -> str:
    return f"{abs(lon):.0f}{'E' if lon >= 0 else 'W'} {abs(lat):.0f}{'N' if lat >= 0 else 'S'}"


def build_table(build: BuildResult, outcomes: list[Outcome], ref: Reference) -> str:
    ident = build.identity
    algorithms = ident.get("algorithms")
    relief = cast(dict[str, object], algorithms).get("relief") if isinstance(
        algorithms, dict) else None
    lines = [
        f"== {build.path}",
        f"   seed {ident.get('seed')}, relief {relief}, mean node spacing "
        f"{build.spacing_km:.2f} km",
        f"   Landmasses (connected land without ice sheets, at least "
        f"{ref.landmass_cutoff_km2 / 1e6:.1f} M km2):",
    ]
    for i, lm in enumerate(build.landmasses):
        lines.append(f"     L{i + 1}  {lm.area_km2 / 1e6:5.1f} M km2 at {_where(lm.lon, lm.lat)}")
    if not build.landmasses:
        lines.append("     none")
    lines.append(f"     largest below the cut-off: {build.largest_below_km2 / 1e6:.1f} M km2")
    for area in build.near_cutoff:
        lines.append(f"   WARNING: a landmass of {area / 1e6:.2f} M km2 lies within "
                     f"{100 * ref.landmass_warning:.0f} % of the cut-off")
    n = len(build.landmasses)
    head = ["ID", "Gate", "Class", "Earth", "Band (a)", "Build", "Band (b)"]
    head += [f"L{i + 1}" for i in range(n)] + ["Bound", "Result"]
    rows: list[list[str]] = []
    later: list[str] = []
    for o in outcomes:
        g = o.gate
        if o.result == NOT_SCORED:
            later.append(f"{g.id} {g.name} ({g.klass}; package {g.package})")
            continue
        lm = [
            number(v, g.unit) + ("" if i >= len(o.landmass_in_band) or o.landmass_in_band[i]
                                 else "!")
            for i, v in enumerate(o.landmass_values)
        ]
        lm += [""] * (n - len(lm))
        value = number(o.value, g.unit) + ("" if o.in_band else "!")
        unit = "" if g.unit not in ("m", "%") else f" {g.unit}"
        rows.append([g.id, g.name, g.klass, number(g.earth, g.unit) + unit, span(g.band, g.unit),
                     value, span(g.regional_band, g.unit), *lm, bound_text(g),
                     (o.result + (f" {o.detail}" if o.detail else "")).strip()])
    widths = [max(len(r[i]) for r in [head, *rows]) for i in range(len(head))]
    for r in [head, *rows]:
        lines.append("  " + "  ".join(c.ljust(widths[i]) for i, c in enumerate(r)).rstrip())
    lines.append("   ! marks a figure outside its band.")
    if later:
        lines.append(f"   Not yet scored (later work packages; this package {PACKAGE} does not "
                     "fail on them):")
        lines += [f"     {text}" for text in later]
    count = {r: sum(o.result == r for o in outcomes) for r in (PASS, FAIL, WITHIN_BOUND,
                                                               BOUND_BROKEN)}
    lines.append(f"   {count[PASS]} pass, {count[FAIL]} fail, {count[WITHIN_BOUND]} accepted "
                 f"for now within their bound, {count[BOUND_BROKEN]} beyond their bound")
    return "\n".join(lines)


def gate_record(o: Outcome) -> dict[str, object]:
    g = o.gate

    def clean(v: float | None) -> float | None:
        return None if v is None or math.isnan(v) else v

    return {
        "id": g.id, "name": g.name, "group": g.group, "class": g.klass, "unit": g.unit,
        "package": g.package, "earth": g.earth, "band": g.band,
        "regional_band": g.regional_band,
        "bound": None if g.bound is None else asdict(g.bound),
        "value": clean(o.value), "landmass_values": [clean(v) for v in o.landmass_values],
        "in_band": o.in_band, "landmass_in_band": o.landmass_in_band,
        "result": o.result, "detail": o.detail,
    }


def build_record(build: BuildResult, outcomes: list[Outcome], status: int) -> dict[str, object]:
    return {
        "path": build.path,
        "identity": build.identity,
        "spacing_km": build.spacing_km,
        "landmasses": [asdict(lm) for lm in build.landmasses],
        "landmasses_near_cutoff_km2": build.near_cutoff,
        "largest_below_cutoff_km2": build.largest_below_km2,
        "gates": [gate_record(o) for o in outcomes],
        "exit_status": status,
    }
