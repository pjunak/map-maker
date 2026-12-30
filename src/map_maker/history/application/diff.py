"""What changed between two history builds of one world (LW-K2).

The builds are compared century by century through their manifests: a file with the same
hash in both is the same and is not read. Entities and events are matched by identity,
facts, which have none, by subject, predicate, operation and object or value, and only
the rows of one century of each build are in memory at a time. Names and places come from
each build's search index, written when rows have to be shown and it is missing.
"""

import json
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, cast

from map_maker.history.adapters.build_files import (
    ENTITIES,
    EVENTS,
    FACTS,
    FATES,
    ROADS,
    SCENARIO,
    STATE,
    CenturyRecord,
    HistoryBuild,
    read_build,
    read_resolved,
    read_row_file,
)
from map_maker.history.adapters.index import SearchIndex, distance_km
from map_maker.history.adapters.record_files import encode_rows
from map_maker.history.adapters.scenario_files import scenario_from_bytes
from map_maker.history.application.find import ensure_index, parse_near, value_words
from map_maker.history.application.reading import planet_radius
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import Entity, Event, Fact, Row
from map_maker.history.domain.state import CENTURY_YEARS
from map_maker.history.domain.text import SUBJECT_LABELS

CHANGES = ("added", "removed", "changed")
BANDS = ((100.0, "within 100 km"), (500.0, "100 to 500 km"), (2000.0, "500 to 2,000 km"))
FURTHER, NOWHERE = "further", "no place"
_SHAPES = (("entity", ENTITIES), ("event", EVENTS), ("fact", FACTS))

type Point = tuple[float, float]  # longitude, latitude
type Say = Callable[[str], None]


@dataclass(frozen=True)
class Difference:
    """A row that is in one build only or differs between them: ``old`` is build A's row
    and ``new`` build B's."""

    shape: str
    old: Row | None
    new: Row | None
    fields: tuple[str, ...]

    @property
    def change(self) -> str:
        return "added" if self.old is None else "removed" if self.new is None else "changed"

    @property
    def row(self) -> Row:
        row = self.new if self.new is not None else self.old
        assert row is not None
        return row

    @property
    def kind(self) -> str:
        row = self.row
        return row.p.value if isinstance(row, Fact) else row.kind.value

    @property
    def place_of(self) -> Identity:
        """The thing whose place in the index is the row's: a fact's subject."""
        row = self.row
        return row.s if isinstance(row, Fact) else row.id


# Rows


def _line(row: Row) -> bytes:
    return encode_rows((row,))


def _fields(old: Row, new: Row) -> tuple[str, ...]:
    """The serialized fields that differ between two rows."""
    a, b = (cast(dict[str, object], json.loads(_line(row))) for row in (old, new))
    return tuple(sorted(key for key in a.keys() | b.keys()
                        if json.dumps(a.get(key), sort_keys=True)
                        != json.dumps(b.get(key), sort_keys=True)))


def _key(row: Row) -> tuple[str, ...]:
    if isinstance(row, Entity | Event):
        return (str(row.id),)
    value = str(row.o) if row.o is not None else json.dumps(row.v)
    return (str(row.s), row.p.value, row.op.value, value)


def _matched(shape: str, old: Sequence[Row], new: Sequence[Row]) -> Iterator[Difference]:
    """The differences of one file of a century, by key. A key held more than once (a fact
    set, ended and set again) pairs its rows that are not equal in the file's order."""
    before: dict[tuple[str, ...], list[Row]] = {}
    for row in old:
        before.setdefault(_key(row), []).append(row)
    after: dict[tuple[str, ...], list[Row]] = {}
    for row in new:
        after.setdefault(_key(row), []).append(row)
    for key in sorted(before.keys() | after.keys()):
        a, b = before.get(key, []), after.get(key, [])
        same = Counter(map(_line, a)) & Counter(map(_line, b))
        rest: list[list[Row]] = []
        for rows in (a, b):
            left, kept = same.copy(), list[Row]()
            for row in rows:
                line = _line(row)
                if left[line]:
                    left[line] -= 1
                else:
                    kept.append(row)
            rest.append(kept)
        gone, come = rest
        for n in range(max(len(gone), len(come))):
            x = gone[n] if n < len(gone) else None
            y = come[n] if n < len(come) else None
            yield Difference(shape, x, y, () if x is None or y is None else _fields(x, y))


def century_differences(a: HistoryBuild, b: HistoryBuild, year: int) -> list[Difference]:
    """The rows of century ``year`` that differ, by shape, kind and key; only the files
    whose hashes differ are read."""
    first, second = a.century(year), b.century(year)
    found: list[Difference] = []
    for shape, name in _SHAPES:
        if first.files[name] != second.files[name]:
            found += _matched(shape, read_row_file(a, year, name), read_row_file(b, year, name))
    order = {shape: n for n, (shape, _) in enumerate(_SHAPES)}
    found.sort(key=lambda d: (order[d.shape], d.kind))  # stable: by key within a kind
    return found


# The scenario


@dataclass(frozen=True)
class Entry:
    """An entry of the resolved scenario that differs: what to call it and its values."""

    change: str
    label: str
    values: tuple[object, ...]


def _canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _keyed(section: object) -> dict[str, object] | None:
    """A section of the scenario as entries by name: a mapping by its keys, a list by its
    entries' ids; None for anything else."""
    if isinstance(section, dict):
        return cast(dict[str, object], section)
    if not isinstance(section, list):
        return None
    entries = cast(list[object], section)
    out: dict[str, object] = {}
    for entry in entries:
        if not isinstance(entry, dict) or "id" not in entry:
            return None
        out[str(cast(dict[str, object], entry)["id"])] = entry
    return out if len(out) == len(entries) else None


def scenario_entries(a: dict[str, object], b: dict[str, object]) -> list[Entry]:
    """The entries that differ between two resolved scenarios. The planet's path is left
    out: the builds are of one planet wherever it lies."""
    found: list[Entry] = []
    for section in sorted((a.keys() | b.keys()) - {"planet"}):
        old, new = a.get(section), b.get(section)
        pair: tuple[object, ...] = (old, new)
        if _canonical(old) == _canonical(new):
            continue
        before, after = _keyed(old), _keyed(new)
        if before is not None and after is not None:
            for name in sorted(before.keys() | after.keys()):
                if name not in before:
                    found.append(Entry("added", f"{section} {name}", (after[name],)))
                elif name not in after:
                    found.append(Entry("removed", f"{section} {name}", (before[name],)))
                elif _canonical(before[name]) != _canonical(after[name]):
                    found.append(Entry("changed", f"{section} {name}",
                                       (before[name], after[name])))
        elif isinstance(old, list) and isinstance(new, list):  # entries without ids
            was = Counter(map(_canonical, cast(list[object], old)))
            now = Counter(map(_canonical, cast(list[object], new)))
            for change, extra in (("removed", was - now), ("added", now - was)):
                for text in sorted(extra.elements()):
                    found.append(Entry(change, f"{section} {text}", (json.loads(text),)))
        else:
            said = " to ".join(map(_canonical, pair))
            found.append(Entry("changed", f"{section}: {said}", pair))
    return found


def _named_places(value: object) -> Iterator[Point | Identity]:
    """Every position and identity written anywhere in a scenario entry."""
    if isinstance(value, dict):
        item = cast(dict[str, object], value)
        lon, lat = item.get("lon"), item.get("lat")
        if isinstance(lon, int | float) and isinstance(lat, int | float):
            yield float(lon), float(lat)
        for inner in item.values():
            yield from _named_places(inner)
    elif isinstance(value, list):
        for inner in cast(list[object], value):
            yield from _named_places(inner)
    elif isinstance(value, str):
        try:
            yield Identity.parse(value)
        except ValueError:
            return


# Names and places


class _Side(AbstractContextManager["_Side"]):
    """A build's names and places, from its search index, opened when first asked for."""

    def __init__(self, build: HistoryBuild, radius_km: float) -> None:
        self._build = build
        self._radius_km = radius_km
        self._index: SearchIndex | None = None
        self.written: Path | None = None

    def _open(self) -> SearchIndex:
        if self._index is None:
            path, written = ensure_index(self._build.path, radius_km=self._radius_km)
            self.written = path if written else None
            self._index = SearchIndex(path)
        return self._index

    def name(self, identity: Identity) -> str | None:
        return self._open().name(identity)

    def position(self, identity: Identity) -> Point | None:
        return self._open().position(identity)

    def __exit__(self, *_: object) -> None:
        if self._index is not None:
            self._index.close()


def _title(difference: Difference, side: _Side) -> str:
    row = difference.row
    if not isinstance(row, Fact):
        return f"{row.id}	{side.name(row.id) or row.id}"
    subject = side.name(row.s) or str(row.s)
    target = None if row.o is None else side.name(row.o) or str(row.o)
    op = "" if row.op.value == "set" else " (ends)"
    return f"{subject} — {SUBJECT_LABELS[row.p]}: {value_words(row.p, target, row.v)}{op}"


def _json_line(difference: Difference, century: int, km: float | None) -> bytes:
    row = difference.row
    value: dict[str, object] = {
        "change": difference.change, "century": century, "shape": difference.shape,
        "kind": difference.kind, "fields": list(difference.fields),
        "km": None if km is None else round(km, 1),
    }
    if isinstance(row, Fact):
        value |= {"s": str(row.s), "p": row.p.value, "op": row.op.value}
        value |= {"v": row.v} if row.o is None else {"o": str(row.o)}
    else:
        value["id"] = str(row.id)
    return (_canonical(value) + "\n").encode("utf-8")


# The comparison


def _counted(counts: Counter[str]) -> str:
    return ", ".join(f"{counts[change]:,} {change}" for change in CHANGES if counts[change])


def _band(km: float | None) -> str:
    if km is None:
        return NOWHERE
    return next((label for limit, label in BANDS if km <= limit), FURTHER)


def _years(years: Iterable[int]) -> str:
    return ", ".join(str(year) for year in years)


def _other_files(first: CenturyRecord, second: CenturyRecord) -> str:
    """The files of a century that differ and hold no rows, named and not compared."""
    said: list[str] = []
    snapshot = [name.removesuffix(".npz") for name in (STATE, ROADS)
                if first.files[name] != second.files[name]]
    if snapshot:
        said.append(f"snapshot differs: {', '.join(snapshot)}")
    if first.files[FATES] != second.files[FATES]:
        said.append("fates of the entries differ")
    return "; ".join(said)


def _resolved(build: HistoryBuild) -> dict[str, object]:
    raw = read_resolved(build)
    scenario_from_bytes(raw, str(build.path / SCENARIO))  # a scenario, or an explicit error
    return cast(dict[str, object], json.loads(raw.decode("utf-8")))


def _parse_place(near: str) -> tuple[Point | Identity, float]:
    """A place written ``lon,lat,km`` or ``ID,km``."""
    parts = near.split(",")
    if len(parts) != 2 or "-" not in parts[0]:
        found = parse_near(near)
        return (found.lon, found.lat), found.km
    try:
        km = float(parts[1])
    except ValueError:
        raise ValueError(f"A distance is a number of km, not {parts[1]!r}.") from None
    if not km > 0:
        raise ValueError(f"A distance must be positive, not {km}.")
    return Identity.parse(parts[0].strip()), km


def diff(first: Path, second: Path, say: Say, *, near: str | None = None,
         since: int | None = None, until: int | None = None, output: Path | None = None,
         radius_km: float | None = None) -> tuple[Path, ...]:
    """Tell through ``say``, line by line, what changed from the build at ``first`` to the
    build at ``second`` (folders or manifests): the scenario's entries that differ, then
    per century and kind the rows added, removed and changed, then their counts by
    distance. ``near`` (``lon,lat,km`` or ``ID,km``) keeps the rows within that distance
    and measures from there; otherwise distances are from the places of the differing
    entries. ``since`` and ``until`` keep the centuries that hold those years. ``output``
    takes the differing rows as JSON Lines. Nothing is said of builds that do not
    differ. Returns the search indexes it wrote."""
    a, b = read_build(first), read_build(second)
    if a.planet_sha256 != b.planet_sha256:
        raise ValueError(f"{a.path} and {b.path} are builds of different planet builds.")
    if since is not None and until is not None and since > until:
        raise ValueError(f"The years run from {since} to {until}: the first is later.")
    place = None if near is None else _parse_place(near)
    if output is not None and (output.exists() or output.is_symlink()):
        raise FileExistsError(f"Output already exists: {output}")

    def wanted(year: int) -> bool:
        return ((since is None or year >= since)
                and (until is None or year - CENTURY_YEARS < until))

    years_a, years_b = ({c.year for c in build.centuries if wanted(c.year)} for build in (a, b))
    common = sorted(years_a & years_b)
    changed = [year for year in common if a.century(year).files != b.century(year).files]
    other_scenario = a.scenario != b.scenario

    differ = bool(changed) or other_scenario or years_a != years_b
    if not differ and (place is None or not isinstance(place[0], Identity)):
        if output is not None:
            output.open("xb").close()
        return ()
    if radius_km is None:
        radius_km = planet_radius(b, scenario_from_bytes(read_resolved(b),
                                                         str(b.path / SCENARIO)))
    distance = distance_km(radius_km)

    stream: BinaryIO | None = None
    with _Side(a, radius_km) as old, _Side(b, radius_km) as new:

        def position(identity: Identity) -> Point | None:
            return new.position(identity) or old.position(identity)

        within: float | None = None
        points: list[Point] = []
        start = ""
        if place is not None:
            centre, within = place
            if isinstance(centre, Identity):
                found_at = position(centre)
                if found_at is None:
                    raise ValueError(f"{centre} is not a row of either build with a place.")
                start = new.name(centre) or old.name(centre) or str(centre)
                points = [found_at]
            else:
                start = f"{centre[0]:g},{centre[1]:g}"
                points = [centre]

        try:
            if output is not None:
                stream = output.open("xb")
            if other_scenario:
                entries = scenario_entries(_resolved(a), _resolved(b))
                if entries:
                    say("Scenario entries that differ:")
                for entry in entries:
                    say(f"  {entry.change}	{entry.label}")
                if place is None:
                    named = dict.fromkeys(
                        item for entry in entries for value in entry.values
                        for item in _named_places(value))
                    for item in named:
                        point = position(item) if isinstance(item, Identity) else item
                        if point is not None:
                            points.append(point)
                    points = list(dict.fromkeys(points))
                    start = "the places of the differing entries"
            for side, years, others in (("A", years_a, years_b), ("B", years_b, years_a)):
                if alone := sorted(years - others):
                    say(f"Centuries only in build {side}, not compared: {_years(alone)}")

            bands: dict[str, Counter[str]] = {}
            for year in changed:
                lines: list[str] = []
                told: dict[tuple[str, str], Counter[str]] = {}
                rows: dict[tuple[str, str], list[str]] = {}
                for difference in century_differences(a, b, year):
                    side = old if difference.new is None else new
                    at = side.position(difference.place_of)
                    km = min((cast(float, distance(*at, *point)) for point in points),
                             default=None) if at is not None else None
                    if within is not None and (km is None or km > within):
                        continue
                    if stream is not None:
                        stream.write(_json_line(difference, year, km))
                    group = difference.shape, difference.kind
                    told.setdefault(group, Counter())[difference.change] += 1
                    bands.setdefault(_band(km), Counter())[difference.change] += 1
                    fields = f"	[{', '.join(difference.fields)}]" if difference.fields else ""
                    far = "" if km is None else f"	{km:,.0f} km"
                    rows.setdefault(group, []).append(
                        f"    {difference.change}	{_title(difference, side)}{fields}{far}")
                for group, counts in told.items():
                    lines.append(f"  {group[0]} {group[1]}: {_counted(counts)}")
                    lines += rows[group]
                if other := _other_files(a.century(year), b.century(year)):
                    lines.append(f"  {other}")
                if lines:
                    say(f"Century {year}")
                    for line in lines:
                        say(line)

            if bands and points:
                say(f"By distance from {start}:")
                for label in (*(label for _, label in BANDS), FURTHER, NOWHERE):
                    if label in bands:
                        say(f"  {label}: {_counted(bands[label])}")
            elif bands:
                say("No differing entry has a place, so the rows are not told by distance.")
        except BaseException:
            if stream is not None and output is not None:
                stream.close()
                output.unlink()  # this run made it; half a list of rows is none
            raise
        if stream is not None:
            stream.close()
        return tuple(path for path in (old.written, new.written) if path is not None)
