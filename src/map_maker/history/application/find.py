"""Find things in a history build (data model, search; LW-C3).

A search runs on the build's index, ``index.sqlite`` in the build folder, which is
written first when it is missing, of another version or made from another build. Names
told apart by distance and distances near a place need the planet's radius, which is
read from the planet build the scenario names unless it is given.

A campaign has an index of its own in its folder, of what has happened by its present; it is
written again when the present or the forecast has changed.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from map_maker.history.adapters.build_files import (
    read_build,
)
from map_maker.history.adapters.campaign_files import read_campaign
from map_maker.history.adapters.index import (
    INDEX,
    FactHit,
    Near,
    Question,
    RowHit,
    SearchIndex,
    index_fits,
    write_index,
    write_rows_index,
)
from map_maker.history.application.reading import (
    campaign_key,
    is_campaign,
    planet_radius,
    play,
    scenario_of,
)
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import (
    EVENT_KIND,
    EntityKind,
    EventKind,
    Predicate,
    Value,
)
from map_maker.history.domain.text import STATE_WORDS, SUBJECT_LABELS, number_words, short_date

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


def ensure_index(path: Path, *, radius_km: float | None = None) -> tuple[Path, bool]:
    """The index of the build at ``path`` (its folder or manifest), written first unless
    one made from this build (on a planet of ``radius_km``, when given) is there; whether
    it was written. That of a campaign lies in its folder."""
    if is_campaign(path):
        return _campaign_index(path)
    build = read_build(path)
    index = build.path / INDEX
    if index_fits(index, build.build_sha256, radius_km):
        return index, False
    scenario = scenario_of(build)
    if radius_km is None:
        radius_km = planet_radius(build, scenario)
    return write_index(build, scenario, radius_km), True


def _campaign_index(folder: Path) -> tuple[Path, bool]:
    key = campaign_key(folder)
    if index_fits(folder / INDEX, key):
        return folder / INDEX, False
    played = play(folder)
    told, running = played.told()
    return write_rows_index(
        folder, ((c.year, c.entities, c.events, c.facts) for c in told), played.names,
        name_rows=played.scenario.names, texts=played.texts, days_per_year=played.days_per_year,
        year=played.present.year, seed=played.pages_seed, radius_km=played.radius_km,
        meta={"build_sha256": key}, where=str(folder), running=running), True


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
    entities and events by date, or, for a year ``at``, the facts that held then. Of a
    campaign it is what holds up to its present."""
    asked = question(words, kind=kind, since=since, until=until, near=near, linked=linked,
                     at=at)
    if asked.at is not None and is_campaign(path):
        present = read_campaign(path).present
        if asked.at > present.year:
            raise ValueError(f"{asked.at} is ahead: it is {short_date(present)}.")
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
