"""Two measures of a history build's record for the figures report (LW-R10).

Both read the events of the century files whose end lies after ``first`` and up to
``last`` (both ends of centuries), one century at a time, and count only rows of origin
``generated``: an authored row is the owner's, and its date and town are what the owner
wrote. A row is dated when its start has the precision of a year or a day; a generated
row that is not keeps the first year of its century, which would invent gaps and years.

- ``sacks``: the sacks of one town, their number and the years between two of them.
- ``dated``: the dated rows by year of the century (1 the first year, 100 the last, the
  snapshot's), and the share of rows dated only to their century.

Percentages are 0 to 100; a value with no cases is NaN.
"""

import itertools
import math
from collections.abc import Iterator
from dataclasses import dataclass

import numpy as np

from map_maker.history.adapters.build_files import HistoryBuild, read_rows
from map_maker.history.domain.dates import Precision
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import Event, EventKind, Origin

DATED = frozenset({Precision.YEAR, Precision.DAY})
MIN_GAPS = 20  # gaps needed for their percentiles
WITHIN = 100  # years: a gap under this is a sack within a century of the town's last
YEARS = 100  # years of a century


@dataclass(frozen=True)
class Sacks:
    """The dated generated sacks in the years read."""

    sacks: int
    towns: int  # towns sacked at least once
    once: float  # of those, sacked once, %
    gaps: int  # gaps between two successive sacks of one town
    years: tuple[float, float, float]  # 10th, 50th and 90th percentile of the gaps
    within: float  # gaps under ``WITHIN`` years, %


@dataclass(frozen=True)
class Dated:
    """The dated generated rows by year of the century."""

    rows: int  # generated events in the years read
    dated: int
    first: float  # share in the first year of a century, %
    last: float  # in its last year, %
    busiest: float  # in its busiest year, %
    busiest_year: int  # 1 to 100; 0 without dated rows
    century: float  # generated events dated only to their century, % of ``rows``
    shares: tuple[float, ...]  # the hundred shares, years 1 to 100, %


def _events(build: HistoryBuild, first: int, last: int) -> Iterator[Event]:
    """The generated events of the centuries ending after ``first`` and up to ``last``."""
    for record in build.centuries:
        if first < record.year <= last:
            _, events, _ = read_rows(build, record.year)
            yield from (event for event in events if event.origin is Origin.GENERATED)


def _percent(hits: int, cases: int) -> float:
    return 100.0 * hits / cases if cases else math.nan


def sacks(build: HistoryBuild, first: int, last: int) -> Sacks:
    """The sacks of one town in the centuries ending after ``first`` up to ``last``."""
    dates: dict[Identity, list[tuple[int, int]]] = {}
    for event in _events(build, first, last):
        if event.kind is not EventKind.SACK:
            continue
        towns = [p.id for p in event.who if p.role == "town"]
        if len(towns) != 1:
            raise ValueError(f"Generated sack {event.id} names {len(towns)} towns, not one.")
        if event.start.precision in DATED:
            dates.setdefault(towns[0], []).append((event.start.year, event.start.day or 0))
    gaps: list[int] = []
    for town in dates.values():
        town.sort()
        gaps += [b[0] - a[0] for a, b in itertools.pairwise(town)]
    counts = [len(town) for town in dates.values()]
    if len(gaps) >= MIN_GAPS:
        p10, p50, p90 = (float(v) for v in np.percentile(np.array(gaps), (10, 50, 90)))
        years = (p10, p50, p90)
    else:
        years = (math.nan, math.nan, math.nan)
    return Sacks(
        sacks=sum(counts),
        towns=len(counts),
        once=_percent(sum(count == 1 for count in counts), len(counts)),
        gaps=len(gaps),
        years=years,
        within=_percent(sum(gap < WITHIN for gap in gaps), len(gaps)),
    )


def dated(build: HistoryBuild, first: int, last: int) -> Dated:
    """The generated rows of the centuries ending after ``first`` up to ``last`` by year
    of the century."""
    counts = np.zeros(YEARS, dtype=np.int64)  # index 0 is year 1, index 99 year 100
    rows = century = 0
    for event in _events(build, first, last):
        rows += 1
        if event.start.precision in DATED:
            counts[(event.start.year - 1) % YEARS] += 1
        elif event.start.precision is Precision.CENTURY:
            century += 1
    total = int(counts.sum())
    shares = tuple(_percent(int(c), total) for c in counts)
    busiest = int(np.argmax(counts)) if total else -1
    return Dated(
        rows=rows,
        dated=total,
        first=shares[0],
        last=shares[-1],
        busiest=shares[busiest] if total else math.nan,
        busiest_year=busiest + 1,
        century=_percent(century, rows),
        shares=shares,
    )
