"""Find things in a history build (data model, search; LW-C3).

A search runs on the build's index, ``index.sqlite`` in the build folder, which is
written first when it is missing, of another version or made from another build. Names
told apart by distance and distances near a place need the planet's radius, which is
read from the planet build the scenario names unless it is given.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from map_maker.history.adapters.build_files import (
    SCENARIO,
    HistoryBuild,
    read_build,
    read_resolved,
)
from map_maker.history.adapters.index import (
    INDEX,
    FactHit,
    Near,
    Question,
    RowHit,
    SearchIndex,
    index_fits,
    write_index,
)
from map_maker.history.adapters.scenario_files import planet_path, scenario_from_bytes
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import (
    EVENT_KIND,
    EntityKind,
    EventKind,
    Predicate,
    Value,
)
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.text import STATE_WORDS, SUBJECT_LABELS, number_words, short_date
from map_maker.terrain.adapters.planet_load import verified_build

KINDS = frozenset({*(kind.value for kind in EntityKind), *(kind.value for kind in EventKind),
                   EVENT_KIND})
"""What ``kind`` may name: an entity kind, an event kind, or ``event`` for every event."""

_WORD = re.compile(r"\w+")


@dataclass(frozen=True)
class Found:
    """The answer to a question: entities and events, or facts for a date; the index it
    came from and whether the index was written for it."""

    rows: tuple[RowHit, ...]
    facts: tuple[FactHit, ...]
    index: Path
    written: bool


def planet_radius(build: HistoryBuild, scenario: Scenario) -> float:
    """The radius of the planet build a history was built on, in km."""
    planet = planet_path(scenario, build.path / SCENARIO)
    _, manifest = verified_build(planet, ())
    if manifest["build_sha256"] != build.planet_sha256:
        raise ValueError(f"The planet build at {planet} is not the one this history was "
                         "built on.")
    return float(manifest["world_frame"]["radius_km"])


def ensure_index(path: Path, *, radius_km: float | None = None) -> tuple[Path, bool]:
    """The index of the build at ``path`` (its folder or manifest), written first unless
    one made from this build (on a planet of ``radius_km``, when given) is there; whether
    it was written."""
    build = read_build(path)
    index = build.path / INDEX
    if index_fits(index, build.build_sha256, radius_km):
        return index, False
    scenario = scenario_from_bytes(read_resolved(build), str(build.path / SCENARIO))
    if radius_km is None:
        radius_km = planet_radius(build, scenario)
    return write_index(build, scenario, radius_km), True


def parse_near(text: str) -> Near:
    """A place written ``lon,lat,km``."""
    parts = text.split(",")
    try:
        if len(parts) != 3:
            raise ValueError
        lon, lat, km = (float(part) for part in parts)
    except ValueError:
        raise ValueError(f"A place is written lon,lat,km in degrees and km, not {text!r}.") \
            from None
    return Near(lon, lat, km)


def question(words: str = "", *, kind: str | None = None, since: int | None = None,
             until: int | None = None, near: Near | None = None,
             linked: Identity | None = None, at: int | None = None) -> Question:
    """A question from its parts, checked: words to find, a kind, years (``since`` to
    ``until``), a place, an identity the rows are linked to, or a year at which facts
    held. At least one part is needed."""
    terms = tuple(_WORD.findall(words))
    if words.strip() and not terms:
        raise ValueError(f"{words!r} holds no word to find.")
    if kind is not None and kind not in KINDS:
        raise ValueError(f"{kind!r} is not a kind; a kind is an entity kind, an event kind "
                         f"or {EVENT_KIND!r}.")
    if since is not None and until is not None and since > until:
        raise ValueError(f"The years run from {since} to {until}: the first is later.")
    if at is not None and (since is not None or until is not None):
        raise ValueError("A year at which facts held does not go with a span of years.")
    found = Question(terms, kind, since, until, near, linked, at)
    if found == Question():
        raise ValueError("Give words, or a kind, years, a place, an identity or a year.")
    return found


def find(path: Path, words: str = "", *, kind: str | None = None, since: int | None = None,
         until: int | None = None, near: Near | None = None, linked: Identity | None = None,
         at: int | None = None, radius_km: float | None = None) -> Found:
    """What the build at ``path`` holds that answers the question (see ``question``):
    entities and events by date, or, for a year ``at``, the facts that held then."""
    asked = question(words, kind=kind, since=since, until=until, near=near, linked=linked,
                     at=at)
    index, written = ensure_index(path, radius_km=radius_km)
    with SearchIndex(index) as search:
        if asked.at is not None:
            return Found((), search.facts(asked), index, written)
        return Found(search.rows(asked), (), index, written)


def row_line(hit: RowHit) -> str:
    """An entity or event as a line: identity, kind, name and date, by tabs."""
    date = short_date(hit.date)
    if hit.ended is not None:
        date += f" to {short_date(hit.ended)}"
    return "	".join((str(hit.id), hit.kind, hit.name, date))


def value_words(predicate: Predicate, object_name: str | None, value: Value | None) -> str:
    """What a fact states of its subject, in words: the object's name, or the value."""
    if object_name is not None:
        return object_name
    if predicate is Predicate.STATE and isinstance(value, str):
        return STATE_WORDS.get(value, value)
    return "" if value is None else number_words(predicate.value, value)


def fact_line(hit: FactHit) -> str:
    """A fact as a line: subject, predicate, object or value, the fact in words and the
    span in which it held, by tabs."""
    value = value_words(hit.p, None if hit.o is None else hit.o_name or str(hit.o), hit.v)
    shown = str(hit.o) if hit.o is not None else value
    span = f"from {short_date(hit.since)}"
    if hit.until is not None:
        span += f" until {short_date(hit.until)}"
    words = f"{hit.s_name or hit.s} — {SUBJECT_LABELS[hit.p]}: {value}"
    return "	".join((str(hit.s), hit.p.value, shown, words, span))
