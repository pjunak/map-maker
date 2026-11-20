"""The figures to keep of a generated history, as the research prototype measured them.

    python -m benchmarks.history_reference.figures FOLDER... [--json OUT] [--planet BUILD]

Each ``FOLDER`` is a product history build (a folder with a ``manifest.json``, read by
``product_history`` on the planet build its scenario names) or a history of the
prototype (``out/t/towns-NAME``) on the planet build ``BUILD`` (default
``artifacts/aethelara/planet-3200k-v32``). The command prints every figure beside
Earth's and the mean and error of the three reference histories in
``docs/strategy/living-world/rules.md``, and each value's distance from that mean in
errors when it lies beyond ``MARK``. A history is one of the references' process when no
value lies beyond ``FAIL`` errors (marked ``OUT``) and every value can be measured; the
command ends with status 1 when a history is not. ``--json`` also writes the figures and
the distances to a new file.

Every figure follows the prototype's measure script named in its function, with the same
rule of inclusion. Figures of towns count, as Earth's city table does, the towns that
reached ``REACH`` people in the last 1,000 years (the ends of the last ``WINDOW``
centuries), in each century they began with ``FLOOR`` people or more. Percentages are
0 to 100; a figure with no cases is NaN.
"""

import argparse
import json
import math
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.spatial import KDTree  # pyright: ignore[reportMissingTypeStubs]

from benchmarks.history_reference import product_history, prototype_history
from benchmarks.history_reference.history_view import Flags, Floats, HistoryView, Ints

FLOOR = 5000.0  # people a town begins a century with to be counted in it
REACH = 10000.0  # people a town must reach in the window to be counted at all
WINDOW = 11  # ends of centuries in the last 1,000 years
LARGE = 10e6  # people of a large state (a crown) and of a large kingdom
SMALL = 2500.0  # people a town under FLOOR counts as when the cost of a plunder is measured
COST_CASES = 5  # plundered towns needed for a cost after a given number of centuries
FRONTIER_KM = 300.0  # a town this near a town under a court of another faith is at a frontier
LAST = 10  # centuries averaged for raids and risings
LATE = 3  # ends of centuries averaged for the kingdoms and leagues of the end
MARK = 2.0  # errors beyond which a value's distance is printed
FAIL = 3.0  # errors beyond which a value is out and the history fails
# A new history against the mean of the three references: its own scatter and the mean's.
ERROR_FACTOR = math.sqrt(1.0 + 1.0 / 3.0)
PLANET = Path("artifacts/aethelara/planet-3200k-v32")


@dataclass(frozen=True)
class Towns:
    """The counted towns, one row per town and one column per end of a century in the
    window; zero, false or -1 where the town did not stand."""

    people: Floats
    capital: Flags
    plundered: Flags
    kingdom_people: Floats  # people of the kingdom over the town; 0 under none
    crown_people: Floats  # people of the crown (the kingdom with its clients) over it
    creed: Ints  # faith of the court over the town; 0 the old ways or under none
    xyz_km: Floats  # position of each town, shape (towns, 3)


def counted_towns(view: HistoryView) -> Towns:
    """The towns that reached ``REACH`` people at the end of a century in the window."""
    window = view.centuries[-WINDOW:]
    places = np.unique(np.concatenate([century.town_place for century in window]))
    shape = (len(places), len(window))
    people, kingdom_people, crown_people = np.zeros(shape), np.zeros(shape), np.zeros(shape)
    capital, hit = np.zeros(shape, dtype=bool), np.zeros(shape, dtype=bool)
    creed = np.zeros(shape, dtype=np.int64)
    for j, century in enumerate(window):
        row = np.searchsorted(places, century.town_place)
        people[row, j] = century.town_people
        capital[row, j] = century.town_capital
        hit[row, j] = century.town_plundered
        crowns = np.bincount(century.kingdom_crown, weights=century.kingdom_people,
                             minlength=len(century.kingdom_people))
        kingdom = century.town_kingdom
        under = kingdom >= 0
        row, kingdom = row[under], kingdom[under]
        kingdom_people[row, j] = century.kingdom_people[kingdom]
        crown_people[row, j] = crowns[century.kingdom_crown[kingdom]]
        creed[row, j] = century.kingdom_creed[kingdom]
    late = people.max(axis=1) >= REACH
    return Towns(people=people[late], capital=capital[late], plundered=hit[late],
                 kingdom_people=kingdom_people[late], crown_people=crown_people[late],
                 creed=creed[late], xyz_km=view.place_xyz_km[places[late]])


def _percent(hits: Flags, cases: Flags) -> float:
    """Share of the cases that are hits, in %; NaN without cases."""
    count = int(cases.sum())
    return 100.0 * int((hits & cases).sum()) / count if count else math.nan


def plundered(view: HistoryView) -> tuple[float]:
    """Towns plundered in a century, % (``t14_plunder.py``)."""
    towns = counted_towns(view)
    return (_percent(towns.plundered[:, 1:], towns.people[:, :-1] >= FLOOR),)


def plunder_cost(view: HistoryView) -> tuple[float, float, float]:
    """A plundered town's size against the growth of the time, 1, 2 and 3 centuries after
    the start of the century it was plundered in, median (``t14_plunder.py``). Towns that
    were no capital at the start or end of that century; a town under ``FLOOR`` counts as
    ``SMALL``; the growth of the time is the median growth of towns of ``FLOOR`` and more."""
    towns = counted_towns(view)
    people = towns.people
    columns = people.shape[1]
    path = np.ones(columns)
    for j in range(columns - 1):
        both = (people[:, j] >= FLOOR) & (people[:, j + 1] >= FLOOR)
        growth = float(np.median(people[both, j + 1] / people[both, j])) if both.any() else math.nan
        path[j + 1] = path[j] * growth
    size = np.where(people >= FLOOR, people, SMALL) / path
    plain = (people[:, :-1] >= FLOOR) & ~towns.capital[:, :-1] & ~towns.capital[:, 1:]
    town, start = np.nonzero(plain & towns.plundered[:, 1:])
    costs: list[float] = []
    for lag in (1, 2, 3):
        ok = start + lag < columns
        if ok.sum() < COST_CASES:
            costs.append(math.nan)
            continue
        ratio = size[town[ok], start[ok] + lag] / size[town[ok], start[ok]]
        costs.append(float(np.median(ratio)))
    return costs[0], costs[1], costs[2]


def plundered_by_state(view: HistoryView) -> tuple[float, float]:
    """Towns plundered in a century: under a large state, under another, %
    (``t41_large_states.py``). A large state is a crown of ``LARGE`` people and more at
    the start of the century."""
    towns = counted_towns(view)
    big = towns.people[:, :-1] >= FLOOR
    large = towns.crown_people[:, :-1] >= LARGE
    hit = towns.plundered[:, 1:]
    return _percent(hit, big & large), _percent(hit, big & ~large)


def under_large_state(view: HistoryView) -> tuple[float]:
    """Towns under a large state at the start of a century, % (``t41_large_states.py``)."""
    towns = counted_towns(view)
    return (_percent(towns.crown_people[:, :-1] >= LARGE, towns.people[:, :-1] >= FLOOR),)


def left_large_state(view: HistoryView) -> tuple[float]:
    """Towns under a large state that are under none a century later, %
    (``t44_land_lost.py``). Towns of ``FLOOR`` and more at both ends that were no capital
    at the start."""
    towns = counted_towns(view)
    people, crown = towns.people, towns.crown_people
    under = (people[:, :-1] >= FLOOR) & (people[:, 1:] >= FLOOR) & (crown[:, :-1] >= LARGE)
    return (_percent(crown[:, 1:] < LARGE, under & ~towns.capital[:, :-1]),)


def capitals_lose_court(view: HistoryView) -> tuple[float]:
    """Capitals at the start of a century that hold no court at its end, %
    (``t31_courts_won.py``)."""
    towns = counted_towns(view)
    was = (towns.people[:, :-1] >= FLOOR) & towns.capital[:, :-1]
    return (_percent(~towns.capital[:, 1:], was),)


def _kingdom_change(view: HistoryView) -> Floats:
    """People of the kingdom over a town a century later against now, for towns under a
    kingdom of ``LARGE`` people and more that are under a kingdom a century later
    (``t44_land_lost.py``)."""
    towns = counted_towns(view)
    now, then = towns.kingdom_people[:, :-1], towns.kingdom_people[:, 1:]
    cases = (towns.people[:, :-1] >= FLOOR) & (now >= LARGE) & (then > 0)
    return then[cases] / now[cases]


def large_kingdoms_grew(view: HistoryView) -> tuple[float]:
    """A kingdom of ``LARGE`` people and more over a town grew by a tenth and more in a
    century, % (``t44_land_lost.py``)."""
    ratio = _kingdom_change(view)
    return (_percent(ratio >= 1.1, np.ones(len(ratio), dtype=bool)),)


def large_kingdoms_lost_half(view: HistoryView) -> tuple[float]:
    """The same kingdom lost a half to four fifths of its people, %
    (``t44_land_lost.py``)."""
    ratio = _kingdom_change(view)
    return (_percent((ratio >= 0.2) & (ratio < 0.5), np.ones(len(ratio), dtype=bool)),)


def unions_break_up(view: HistoryView) -> tuple[float]:
    """Unions that break up in a century, % of the unions standing at its end or broken
    in it, over the whole history (``t39_unions.py``)."""
    broken = sum(century.unions_broken for century in view.centuries)
    lived = broken + sum(century.unions_standing for century in view.centuries)
    return (100.0 * broken / lived if lived else math.nan,)


def rule_changes_faith(view: HistoryView) -> tuple[float]:
    """Towns whose court is of another faith a century later, % (``t36_faith.py``). Towns
    of ``FLOOR`` and more at both ends, under a court of a faith at both."""
    towns = counted_towns(view)
    before, after = towns.creed[:, :-1], towns.creed[:, 1:]
    cases = (towns.people[:, :-1] >= FLOOR) & (towns.people[:, 1:] >= FLOOR)
    return (_percent(before != after, cases & (before > 0) & (after > 0)),)


def near_faith_frontier(view: HistoryView) -> tuple[float]:
    """Towns within ``FRONTIER_KM`` of a town under a court of another faith at the start
    of a century, % of the towns under a court of a faith that has another faith
    somewhere (``t36_faith.py``). Both towns of ``FLOOR`` and more."""
    towns = counted_towns(view)
    columns = towns.people.shape[1] - 1
    front = np.full((len(towns.people), columns), math.nan)
    for j in range(columns):
        big = towns.people[:, j] >= FLOOR
        creed = towns.creed[:, j]
        for faith in np.unique(creed[big & (creed > 0)]):
            mine = big & (creed == faith)
            other = big & (creed > 0) & (creed != faith)
            if other.any():
                front[mine, j] = _nearest_km(towns.xyz_km[other], towns.xyz_km[mine],
                                             view.radius_km)
    known = (towns.people[:, :-1] >= FLOOR) & np.isfinite(front)
    return (_percent(front < FRONTIER_KM, known),)


def _nearest_km(points: Floats, targets: Floats, radius_km: float) -> Floats:
    """Distance over the sphere from every target to the nearest of ``points``."""
    found = KDTree(points).query(targets)  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType]
    chord: Floats = np.asarray(found[0], dtype=np.float64)  # pyright: ignore[reportUnknownArgumentType]
    return 2 * radius_km * np.arcsin(np.clip(chord / (2 * radius_km), 0.0, 1.0))


def kingdoms_late(view: HistoryView) -> tuple[float]:
    """Kingdoms at the last ``LATE`` ends of centuries, mean (``sum_annex.py``, the log)."""
    late = view.centuries[-LATE:]
    return (sum(len(century.kingdom_people) for century in late) / len(late),)


def raids(view: HistoryView) -> tuple[float]:
    """Raids a century over the last ``LAST`` centuries (``sum_annex.py``, the log)."""
    last = view.centuries[-LAST:]
    return (sum(century.raids for century in last) / len(last),)


def leagues(view: HistoryView) -> tuple[float, float]:
    """Leagues, and the share of the world's people in their kingdoms, %, at the last
    ``LATE`` ends of centuries, mean (``t30_notes.py``). Kingdoms with people only."""
    late = view.centuries[-LATE:]
    counts: list[float] = []
    shares: list[float] = []
    for century in late:
        member = (century.kingdom_people > 0) & (century.kingdom_league >= 0)
        counts.append(float(len(np.unique(century.kingdom_league[member]))))
        shares.append(100.0 * float(century.kingdom_people[member].sum()) / century.people)
    return sum(counts) / len(late), sum(shares) / len(late)


def provinces(view: HistoryView) -> tuple[float, float]:
    """Provinces of a union that rise, and that break away, a century over the last
    ``LAST`` centuries (``sum_annex.py``, the log)."""
    last = view.centuries[-LAST:]
    risen = sum(century.provinces_risen for century in last)
    freed = sum(century.provinces_freed for century in last)
    return risen / len(last), freed / len(last)


@dataclass(frozen=True)
class Figure:
    """One figure to keep, with Earth's value, the three reference histories' and their
    spread per value: the larger of the sample standard deviation of the three and their
    root-mean-square bootstrap error over the window (for the means of the last
    centuries, the standard deviation alone)."""

    label: str
    measure: Callable[[HistoryView], tuple[float, ...]]
    digits: tuple[int, ...]  # decimals each value is given with
    earth: tuple[float, ...] | None
    reference: tuple[tuple[float, ...], tuple[float, ...], tuple[float, ...]]
    spread: tuple[float, ...]

    def mean(self) -> tuple[float, ...]:
        """Per value: the mean of the three references."""
        return tuple(sum(values) / len(values) for values in zip(*self.reference, strict=True))

    def error(self) -> tuple[float, ...]:
        """Per value: the error of a history of the references' process about their mean."""
        return tuple(s * ERROR_FACTOR for s in self.spread)

    def distance(self, values: Sequence[float]) -> tuple[float, ...]:
        """Per value: how many errors it lies from the references' mean (NaN unmeasured)."""
        return tuple((v - m) / e for v, m, e in zip(values, self.mean(), self.error(),
                                                    strict=True))

    def kept(self, values: Sequence[float]) -> bool:
        """Every value measured and within ``FAIL`` errors."""
        return all(abs(d) <= FAIL for d in self.distance(values))


# The table "Figures to keep" in docs/strategy/living-world/rules.md: Earth, then the three
# reference histories r1, r2 and r3 of the prototype at the source of 2026-11-20 (the
# product's homelands, seeds of their own), then the spread of each value. The spreads were
# worked out once from a bootstrap of the window's centuries
# (docs/research/2026-11-20-the-whole-history.md, section 11).
FIGURES = (
    Figure("Towns plundered, %", plundered, (1,), (4.8,),
           ((4.757,), (4.962,), (5.126,)), (0.223,)),
    Figure("Cost of a plunder after 1, 2, 3 centuries", plunder_cost, (2, 2, 2),
           (0.79, 0.64, 0.56),
           ((0.832, 0.665, 0.549), (0.789, 0.61, 0.528), (0.808, 0.655, 0.58)),
           (0.022, 0.03, 0.026)),
    Figure("Plundered under a large state; under another, %", plundered_by_state, (1, 1),
           (5.2, 4.0), ((4.967, 4.263), (5.162, 4.458), (5.296, 4.734)), (0.275, 0.354)),
    Figure("Towns under a large state, %", under_large_state, (1,), (64.9,),
           ((70.123,), (71.515,), (69.757,)), (1.498,)),
    Figure("No longer under a large state a century later, %", left_large_state, (1,),
           (11.3,), ((12.707,), (12.41,), (12.418,)), (1.326,)),
    Figure("Capitals that lose the court, %", capitals_lose_court, (1,), (17.0,),
           ((20.074,), (20.23,), (21.545,)), (1.073,)),
    Figure("A kingdom of 10 million and more grew, %", large_kingdoms_grew, (1,), (26.1,),
           ((23.133,), (19.889,), (26.879,)), (5.3,)),
    Figure("It lost a half to four fifths, %", large_kingdoms_lost_half, (1,), (6.5,),
           ((10.792,), (10.647,), (11.253,)), (2.807,)),
    Figure("Unions that break up, %", unions_break_up, (1,), (15.0,),
           ((11.438,), (13.665,), (13.125,)), (1.68,)),
    Figure("Rule changes faith, %", rule_changes_faith, (1,), (2.7,),
           ((3.679,), (4.067,), (3.973,)), (0.654,)),
    Figure("Towns within 300 km of a frontier of faith, %", near_faith_frontier, (1,), (12.5,),
           ((9.901,), (8.886,), (7.091,)), (1.423,)),
    Figure("Kingdoms, mean of the last three centuries", kingdoms_late, (0,), None,
           ((475.333,), (493.667,), (440.333,)), (27.097,)),
    Figure("Raids a century", raids, (1,), None, ((105.4,), (114.7,), (118.3,)), (6.657,)),
    Figure("Leagues; their share of people, %, mean of the last three centuries", leagues,
           (1, 1), None, ((41.0, 19.037), (42.667, 19.659), (35.667, 17.103)),
           (3.657, 1.333)),
    Figure("Risings of provinces; that break away, a century", provinces, (1, 1), None,
           ((7.4, 4.1), (8.5, 3.9), (7.4, 4.3)), (0.893, 0.626)),
)


def _text(values: Sequence[float], digits: Sequence[int]) -> str:
    return "; ".join(f"{v:.{d}f}" for v, d in zip(values, digits, strict=True))


def _marked(values: Sequence[float], distances: Sequence[float], digits: Sequence[int]) -> str:
    """The values, each with its distance in errors beyond ``MARK`` and ``OUT`` beyond
    ``FAIL`` or when it cannot be measured."""
    cells: list[str] = []
    for v, d, n in zip(values, distances, digits, strict=True):
        cell = f"{v:.{n}f}"
        if math.isnan(d):
            cell += "  OUT"
        elif abs(d) > MARK:
            cell += f" ({d:+.1f})" + ("  OUT" if abs(d) > FAIL else "")
        cells.append(cell)
    return "; ".join(cells)


def read(folder: Path, planet: Path) -> HistoryView:
    """A product history build when ``folder`` has a manifest, else a prototype history on
    the planet build ``planet``."""
    if (folder / "manifest.json").is_file():
        return product_history.read(folder)
    return prototype_history.read(folder, planet)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0] if __doc__ else None)
    parser.add_argument("folders", nargs="+", type=Path,
                        help="history build or prototype history folders")
    parser.add_argument("--planet", type=Path, default=PLANET,
                        help="planet build of the prototype histories")
    parser.add_argument("--json", type=Path, help="write the figures to this new file")
    args = parser.parse_args(argv)
    json_path: Path | None = args.json
    if json_path is not None and json_path.exists():
        parser.error(f"{json_path} exists; give a new file")
    folders: list[Path] = args.folders
    measured: dict[str, list[tuple[float, ...]]] = {}
    for folder in folders:
        view = read(folder, args.planet)
        measured[folder.name] = [figure.measure(view) for figure in FIGURES]
        del view
    rows = [["Figure", "Earth", "References: mean ± error", *measured]]
    failed: set[str] = set()
    for i, figure in enumerate(FIGURES):
        reference = "; ".join(f"{m:.{d}f} ± {e:.{d}f}" for m, e, d in zip(
            figure.mean(), figure.error(), figure.digits, strict=True))
        earth = _text(figure.earth, figure.digits) if figure.earth else ""
        cells = [figure.label, earth, reference]
        for name, values in measured.items():
            if not figure.kept(values[i]):
                failed.add(name)
            cells.append(_marked(values[i], figure.distance(values[i]), figure.digits))
        rows.append(cells)
    widths = [max(len(row[c]) for row in rows) for c in range(len(rows[0]))]
    for row in rows:
        print("  ".join(cell.ljust(width) for cell, width in zip(row, widths, strict=True)))
    for name in measured:
        verdict = "is not" if name in failed else "is"
        print(f"{name} {verdict} a history of the references' process")
    if json_path is not None:
        def finite(values: Sequence[float]) -> list[float | None]:
            return [None if math.isnan(v) else v for v in values]

        report = {
            "figures": [{"label": f.label, "key": f.measure.__name__, "earth": f.earth,
                         "mean": f.mean(), "error": f.error()} for f in FIGURES],
            "histories": {name: {
                "passes": name not in failed,
                "figures": {f.measure.__name__: {
                    "values": finite(values[i]), "distance": finite(f.distance(values[i])),
                    "kept": f.kept(values[i])} for i, f in enumerate(FIGURES)}}
                for name, values in measured.items()},
        }
        with json_path.open("x", encoding="utf-8") as out:
            json.dump(report, out, indent=1)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
