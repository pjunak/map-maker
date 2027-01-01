# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false, reportMissingTypeStubs=false
"""The player version of a history for one observer (ADR-0166; LW-G1).

From the levels of every row (``pipeline/knowledge.py``) it chooses what the players get
and cuts it: entities and events at rumour or above; a fact when its subject and object
are exported and its subject shows it (known: the facts holding at the date; detailed:
every fact up to the date); every identity an opaque key; names as the observer's people
says them (every exported people's at detailed); the owner's text marked for players, its
tokens written out; the political map at the date and the land the party knows.

It filters first and derives after (LW-R9): everything the export shows is worked out from
the rows players get, at the level they get them, so a row they do not get changes nothing
it shows. The one exception is an entity's formula name, which belongs to the entity: a
known entity keeps the name the game master's record gives it, also when a hidden entity
is the reason it has that name.

What players get is made here as values; ``adapters/player_export.py`` writes and checks
it.
"""

from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass, replace
from math import pi
from types import MappingProxyType
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.dates import Duration, DurationUnit, StandardDate
from map_maker.history.domain.ids import EVENT_KIND, Cell, Identity, cell_of
from map_maker.history.domain.journal import MapKind, PlayersJournal
from map_maker.history.domain.knowledge import (
    PLACED,
    CutContext,
    KnowledgeSettings,
    Level,
    century_of,
    cut_entity,
    cut_event,
    cut_fact,
    cut_scenario_row,
    date_of_json,
    holds_at,
    opaque,
    rumoured_participant,
    shown_date,
)
from map_maker.history.domain.names import NameRow
from map_maker.history.domain.record import (
    Effect,
    Entity,
    EntityKind,
    Event,
    EventKind,
    Fact,
    FactOp,
    Lever,
    Origin,
    Participant,
    Place,
    Predicate,
    Value,
)
from map_maker.history.domain.scenario import Scenario
from map_maker.history.domain.state import Snapshot
from map_maker.history.domain.text import (
    DATE_UNKNOWN,
    DateToken,
    date_words,
    parse_text,
    with_article,
    words,
)
from map_maker.history.pipeline.knowledge import (
    Assessment,
    KnowledgePlanet,
    Record,
    unit,
)
from map_maker.history.pipeline.names import Names, renamings
from map_maker.terrain.pipeline.planet_grid import face_angles

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type Json = dict[str, object]

MASK_LEVEL = 10  # planet cells of the known land: 6 x 1,024 x 1,024, about 9 km
REGION_MAP = 1  # terrain's map level of a region
SEEN_LEVELS = MappingProxyType({MapKind.REGION: REGION_MAP, MapKind.PROVINCE: 2,
                                MapKind.LOCAL: 3})  # terrain's map levels of the maps shown
TOWN_BANDS = (500.0, 2_000.0, 10_000.0, 50_000.0, 200_000.0)
SAMPLE_KM = 3.0  # spacing of the points that mark the cells of a disc
LEFT_OUT = frozenset({Predicate.NAMED})  # renamings reach players as names (``named``)
UNNAMED = "unnamed"  # the key of a stand-in for a participant players do not get


@dataclass(frozen=True, eq=False)
class Selection:
    """What players get: the level of every exported entity and event (scenario rows
    included), the exported facts with theirs, the opaque identity of each row, and the
    renamings (``named`` facts) players get, which reach them as names."""

    levels: Mapping[Identity, Level]
    facts: tuple[tuple[Fact, Level], ...]
    opaque: Mapping[Identity, Identity]
    hidden: frozenset[Identity]
    named: tuple[Fact, ...] = ()

    def exported(self, identity: Identity) -> Identity | None:
        return self.opaque.get(identity)


def select(assessment: Assessment, secret: bytes) -> Selection:
    """The rows at rumour or above, and the facts their subjects show. Which facts still
    hold at the date is worked out from the facts players get alone: a fact they do not
    get (one on a hidden object, say) ends none that they do."""
    levels: dict[Identity, Level] = {}
    for k, identity in enumerate((*assessment.entity_ids, *assessment.event_ids)):
        level = Level(int(assessment.level[k]))
        if level >= Level.RUMOUR:
            levels[identity] = level
    first_fact = assessment.entities + assessment.events
    gotten: list[tuple[Fact, Level, bool]] = []
    named: list[Fact] = []
    for k, fact in enumerate(assessment.facts):
        level = Level(int(assessment.level[first_fact + k]))
        if level < Level.KNOWN or fact.s not in levels \
                or (fact.o is not None and fact.o not in levels):
            continue
        if fact.p in LEFT_OUT:
            named.append(fact)
        else:
            gotten.append((fact, level, bool(assessment.forced[first_fact + k])))
    holding = {id(f) for f in holds_at([fact for fact, _, _ in gotten],
                                       assessment.observer.date)}
    facts: list[tuple[Fact, Level]] = []
    for fact, level, forced in gotten:
        subject = levels[fact.s]
        if subject is Level.DETAILED or forced \
                or (subject is Level.KNOWN and id(fact) in holding and fact.op is FactOp.SET):
            facts.append((fact, level))
    every = {*assessment.entity_ids, *assessment.event_ids}
    return Selection(MappingProxyType(levels), tuple(facts),
                     MappingProxyType({i: opaque(i, secret) for i in levels}),
                     frozenset(every - set(levels)), tuple(named))


# Names


def _name(names: Names, identity: Identity, reader: Identity | None, year: int) -> str | None:
    try:
        return names.lookup(identity, reader, year)
    except (LookupError, ValueError):
        return None


@dataclass(frozen=True, eq=False)
class PlayerNames:
    """The names players get: rows of ``names.jsonl``, and the observer's name of every
    exported row by its opaque identity."""

    rows: tuple[Json, ...]
    shown: Mapping[Identity, str]


def player_names(selection: Selection, names: Names, scenario: Scenario,
                 people: Identity | None, year: int) -> PlayerNames:
    """The observer's people's name of every exported row (``names`` applies only the
    renamings players get); at detailed every exported people's name and the renamings up
    to the year: the owner's, and those inside history that players get."""
    peoples = [p.id for race in scenario.races for p in race.peoples
               if p.id in selection.opaque]
    by_reader = None if people is None else selection.exported(people)
    owner_rows: dict[Identity, list[NameRow]] = {}
    for row in (*scenario.names, *renamings(selection.named)):
        owner_rows.setdefault(row.id, []).append(row)
    rows: list[Json] = []
    shown: dict[Identity, str] = {}
    for identity, level in selection.levels.items():
        me = selection.opaque[identity]
        if identity.kind == EVENT_KIND and identity not in owner_rows:
            continue  # an event without a name row is called by its title
        own = _name(names, identity, people, year)
        if own is None:
            continue
        shown[me] = own
        entry: Json = {"id": str(me), "name": own}
        if by_reader is not None:
            entry["by"] = str(by_reader)
        rows.append(entry)
        if level is not Level.DETAILED:
            continue
        for other in peoples:
            if other == people:
                continue
            found = _name(names, identity, other, year)
            if found is not None and found != own:
                rows.append({"id": str(me), "name": found, "by": str(selection.opaque[other])})
        for row in owner_rows.get(identity, ()):
            if row.start is None and row.until is None:
                continue
            if row.start is not None and row.start > year:
                continue
            reader = row.by if row.by is None or row.by in selection.opaque else None
            if row.by is not None and reader is None:
                continue
            filled = _name(names, identity, reader, row.start if row.start is not None
                           else year)
            if filled is None:
                continue
            renamed: Json = {"id": str(me), "name": filled}
            if reader is not None:
                renamed["by"] = str(selection.opaque[reader])
            if row.start is not None:
                renamed["from"] = row.start
            if row.until is not None and row.until <= year:  # a later end is the future
                renamed["until"] = row.until
            rows.append(renamed)
    unique = {tuple(sorted((k, str(v)) for k, v in row.items())): row for row in rows}
    ordered = sorted(unique.values(), key=lambda r: (str(r["id"]), str(r.get("by", "")),
                                                     str(r.get("from", "")), str(r["name"])))
    return PlayerNames(tuple(ordered), MappingProxyType(shown))


# Text marked for players


def player_texts(selection: Selection, scenario: Scenario, shown_names: Mapping[Identity, str],
                 dates: Mapping[Identity, Mapping[str, StandardDate]]) -> dict[Identity, str]:
    """The owner's text of every exported row marked for players, its tokens written out:
    the observer's name of an exported row, the kind's word for any other ("a kingdom"),
    a date of the row as its level shows it."""
    found: dict[Identity, str] = {}
    for row in scenario.text:
        if not row.players or row.id not in selection.opaque:
            continue
        parts: list[str] = []
        for part in parse_text(row.text):
            if isinstance(part, str):
                parts.append(part)
            elif isinstance(part, DateToken):
                date = dates.get(row.id, {}).get(part.name)
                parts.append(DATE_UNKNOWN if date is None else date_words(date))
            else:
                me = selection.exported(part.id)
                name = None if me is None else shown_names.get(me)
                parts.append(with_article(words(part.id.kind)) if name is None else name)
        found[row.id] = "".join(parts).replace("{", "(").replace("}", ")")
    return found


# The rows players get


@dataclass(frozen=True, eq=False)
class PlayerRows:
    """The exported rows cut to their levels, filed by the century of their shown date;
    for the pages, every exported event's participants in their order, a stand-in of its
    kind (``kind-unnamed``) for one players do not get, so that an event is told of its
    own subject."""

    entities: Mapping[int, tuple[Json, ...]]
    events: Mapping[int, tuple[Json, ...]]
    facts: Mapping[int, tuple[Json, ...]]
    texts: Mapping[Identity, str]
    who: Mapping[Identity, tuple[Participant, ...]]


@dataclass(frozen=True, eq=False)
class Moment:
    """The day rows are told on: the events as they are told then (``telling.so_far``), those
    under way, and how much each row matters, by which a rumour names a participant."""

    date: StandardDate
    told: Mapping[Identity, Event]
    running: Collection[Identity]
    importance: Callable[[Identity], float] = lambda _: 0.0

    @classmethod
    def of(cls, assessment: Assessment) -> Moment:
        return cls(assessment.observer.date, assessment.told, assessment.running,
                   lambda identity: float(assessment.importance[assessment.of(identity)]))


@dataclass(frozen=True, eq=False)
class Positions:
    """The level-12 cells of the places players know (``known_cells``: of a town, village,
    stronghold, site or feature known to them, placed by what they know) and those that
    hold the position of something hidden or only rumoured and nothing placed that players
    know (``hidden_cells``, which the leak check reads). A row's place is shown exactly
    only in a known cell: whether a place is shown exactly depends on what players know
    alone, never on whether something hidden stands there (LW-R9)."""

    hidden_cells: frozenset[str]
    known_cells: frozenset[str]

    def public(self, lon: float, lat: float) -> bool:
        return str(cell_of(lon, lat)) in self.known_cells


def positions(selection: Selection, record: Record) -> Positions:
    """Where the places players know stand, and where something they do not know stands,
    as level-12 cells."""
    hidden: set[str] = set()
    known: set[str] = set()
    for identity, entity in record.entities.items():
        level = selection.levels.get(identity)
        if level is not None and level >= Level.KNOWN and entity.kind in PLACED:
            place = position_of(record, identity, selection.levels)
            if place is not None:
                known.add(str(cell_of(*place)))
        elif level is None or level is Level.RUMOUR:
            place = position_of(record, identity)
            if place is not None:
                hidden.add(str(cell_of(*place)))
    return Positions(frozenset(hidden - known), frozenset(known))


def position_of(record: Record, identity: Identity,
                through: Mapping[Identity, Level] | None = None,
                path: tuple[Identity, ...] = ()) -> tuple[float, float] | None:
    """An entity's position, following ``at``; with ``through`` (the rows players get),
    only over entities among them, so nothing hidden places what players see."""
    entity = record.entities.get(identity)
    if entity is None or identity in path or (through is not None and identity not in through):
        return None
    if entity.where.lon is not None and entity.where.lat is not None:
        return entity.where.lon, entity.where.lat
    if entity.where.at is not None:
        return position_of(record, entity.where.at, through, (*path, identity))
    return None


def stand_in(kind: str) -> Identity:
    """The stand-in of a participant of ``kind`` that players do not get."""
    return Identity(kind, UNNAMED)


def _shown_year(row: Json, key: str) -> int:
    date = row[key]
    assert isinstance(date, dict)
    year = date["year"]  # pyright: ignore[reportUnknownVariableType]
    assert isinstance(year, int)
    return year


def player_rows(selection: Selection, moment: Moment, record: Record,
                scenario: Scenario, names: PlayerNames, places: Positions) -> PlayerRows:
    """Every exported row cut to its level. A known or detailed row's place is shown as a
    rumour's unless it is the row's own place (a town's, a stronghold's) or lies in the
    level-12 cell of a place players know, and when its ``at`` is something only rumoured;
    a place found only through something hidden is not shown at all. A detailed event
    still under way at the date shows no end."""
    year = moment.date.year
    importance = {identity: moment.importance(identity) for identity in selection.levels}
    shown_dates: dict[Identity, dict[str, StandardDate]] = {}
    for identity, level in selection.levels.items():
        entity = record.entities.get(identity)
        if entity is not None:
            shown_dates[identity] = {"born": shown_date(entity.born, level, year)}
        event = record.events.get(identity)
        if event is not None:
            shown_dates[identity] = {"start": shown_date(event.start, level, year)}
    texts = player_texts(selection, scenario, names.shown, shown_dates)

    def position(identity: Identity) -> tuple[float, float] | None:
        entity = record.entities.get(identity)
        if entity is None or identity not in selection.levels or entity.where.lon is None \
                or entity.where.lat is None:
            return None  # a place at something hidden is not shown
        return entity.where.lon, entity.where.lat

    def coarse(row: Identity, place: Place) -> bool:
        entity = record.entities.get(row)
        if entity is not None and entity.kind in PLACED and place is entity.where:
            return False  # its own place
        found = (place.lon, place.lat) if place.lon is not None and place.lat is not None \
            else (None if place.at is None else position_of(record, place.at, selection.levels))
        if found is None:
            return False
        if place.at is not None and place.at != row and \
                selection.levels.get(place.at, Level.UNKNOWN) < Level.KNOWN:
            return True
        return not places.public(found[0], found[1])

    context = CutContext(selection.exported, position, year, MappingProxyType(texts),
                         lambda identity: importance.get(identity, 0.0), coarse,
                         moment.running)
    who: dict[Identity, tuple[Participant, ...]] = {}
    entities: dict[int, list[Json]] = {}
    events: dict[int, list[Json]] = {}
    facts: dict[int, list[Json]] = {}
    for identity, level in selection.levels.items():
        entity = record.entities.get(identity)
        if entity is not None:
            row = cut_entity(entity, level, context)
            entities.setdefault(century_of(_shown_year(row, "born")), []).append(row)
        elif identity.kind == EVENT_KIND:
            event = moment.told[identity]
            row = cut_event(event, level, context)
            events.setdefault(century_of(_shown_year(row, "start")), []).append(row)
            who[selection.opaque[identity]] = _told(event, level, context)
        else:
            row = cut_scenario_row(identity, level, context)
            entities.setdefault(century_of(0), []).append(row)
    for fact, level in selection.facts:
        row = cut_fact(fact, level, context)
        facts.setdefault(century_of(_shown_year(row, "at")), []).append(row)

    def frozen(rows: dict[int, list[Json]]) -> Mapping[int, tuple[Json, ...]]:
        return MappingProxyType({year: tuple(found) for year, found in sorted(rows.items())})

    return PlayerRows(frozen(entities), frozen(events), frozen(facts), MappingProxyType(texts),
                      MappingProxyType(who))


def _told(event: Event, level: Level, context: CutContext) -> tuple[Participant, ...]:
    """An event's participants as its pages tell them: those players get under their
    opaque identities, any other by a stand-in of its kind and its role; a rumour only its
    one participant, after its subject's stand-in when that is another."""
    def shown(participant: Participant) -> Participant | None:
        found = context.exported(participant.id)
        if found is not None:
            return Participant(found, participant.role)
        if participant.id.kind == EVENT_KIND:
            return None
        return Participant(stand_in(participant.id.kind), participant.role)

    if level is Level.RUMOUR:
        named = rumoured_participant(event, context)
        told: list[Participant | None] = []
        subject = event.who[0] if event.who else None
        if subject is not None and subject != named and subject.id.kind != EVENT_KIND:
            told.append(Participant(stand_in(subject.id.kind), subject.role))
        if named is not None:
            told.append(shown(named))
        return tuple(p for p in told if p is not None)
    return tuple(p for p in map(shown, event.who) if p is not None)


# The rows as the pages and the index read them


def _place(value: object) -> Place | None:
    if not isinstance(value, dict):
        return None
    found: dict[str, Any] = value  # pyright: ignore[reportUnknownVariableType]
    cell = found.get("cell")
    at = found.get("at")
    if "lon" not in found and at is None:
        return None
    return Place(found.get("lon"), found.get("lat"),
                 None if cell is None else Cell.parse(cell),
                 None if at is None else Identity.parse(at), found.get("km"),
                 tuple(Cell.parse(c) for c in found.get("cells", ())))


def book_rows(rows: PlayerRows) -> list[tuple[int, list[Entity], list[Event], list[Fact]]]:
    """The exported rows as rows of a record in opaque identities, for the pages and the
    index, in the order of what is shown (date, then opaque identity), never of the
    record: what the cut left out is not there; a participant players do not get is a
    stand-in of its kind; an effect without a target is left out; importance and secrecy
    are 0."""
    centuries = sorted({*rows.entities, *rows.events, *rows.facts})
    found: list[tuple[int, list[Entity], list[Event], list[Fact]]] = []
    for year in centuries:
        entities: list[Entity] = []
        for row in rows.entities.get(year, ()):
            where = _place(row.get("where"))
            if "born" not in row or where is None:
                continue
            sub_kind = row.get("sub_kind")
            attrs: dict[str, Value] = {} if not isinstance(sub_kind, str) \
                else {"sub_kind": sub_kind}
            tags = row.get("tags", [])
            assert isinstance(tags, list)
            entities.append(Entity(Identity.parse(str(row["id"])), EntityKind(row["kind"]),
                                   date_of_json(row["born"]), where, Origin.DERIVED, 0.0, 0.0,
                                   attrs,
                                   tuple(str(t) for t in tags)))  # pyright: ignore[reportUnknownVariableType]
        events: list[Event] = []
        for row in rows.events.get(year, ()):
            where = _place(row.get("where"))
            if where is None:
                continue
            who = rows.who.get(Identity.parse(str(row["id"])), ())
            effects: list[Effect] = []
            for values in cast(list[dict[str, Any]], row.get("effects", [])):
                target_value = values.get("target")
                target: Identity | Place | None
                target = Identity.parse(target_value) if isinstance(target_value, str) \
                    else _place(target_value)
                if target is None:
                    continue
                numbers = {k: v for k, v in values.items() if k not in ("lever", "target")}
                effects.append(Effect(Lever(values["lever"]), target, numbers))
            lasts_value = row.get("lasts")
            lasts = None
            if isinstance(lasts_value, dict):
                (unit_name, amount), = cast(dict[str, int], lasts_value).items()
                lasts = Duration(int(amount), DurationUnit(unit_name))
            causes = row.get("caused_by", [])
            assert isinstance(causes, list)
            part_of = row.get("part_of")
            events.append(Event(Identity.parse(str(row["id"])), EventKind(row["kind"]),
                                date_of_json(row["start"]), lasts, where, who,
                                tuple(Identity.parse(str(c)) for c in causes),  # pyright: ignore[reportUnknownVariableType]
                                None if part_of is None else Identity.parse(str(part_of)),
                                tuple(effects), Origin.DERIVED, 0.0, 0.0))
        facts: list[Fact] = []
        for row in rows.facts.get(year, ()):
            by = row.get("by")
            o = row.get("o")
            v = row.get("v")
            facts.append(Fact(FactOp(row["op"]), Identity.parse(str(row["s"])),
                              Predicate(row["p"]), None if o is None else Identity.parse(str(o)),
                              None if o is not None else v,  # pyright: ignore[reportArgumentType]
                              date_of_json(row["at"]),
                              None if by is None else Identity.parse(str(by)),
                              Origin.DERIVED, 0.0, 0.0))
        entities.sort(key=lambda e: (e.born.sort_key(), str(e.id)))
        events.sort(key=lambda e: (e.start.sort_key(), str(e.id)))
        facts.sort(key=lambda f: (f.at.sort_key(), str(f.s), f.p.value, f.op is FactOp.SET,
                                  str(f.o) if f.o is not None else repr(f.v)))
        found.append((year, entities, events, facts))
    return found


def book_names(names: PlayerNames, rows: PlayerRows) -> tuple[NameRow, ...]:
    """The observer's name of every exported row as a name row for every reader, in
    opaque identities, and a stand-in's kind ("a kingdom"), for the pages and the
    index."""
    stand_ins = {p.id for told in rows.who.values() for p in told if p.id.key == UNNAMED}
    return (*(NameRow(identity, name) for identity, name in sorted(
        names.shown.items(), key=lambda item: str(item[0]))),
        *(NameRow(identity, with_article(words(identity.kind)))
          for identity in sorted(stand_ins, key=str)))


# The map players get


def cells_of(xyz: F64, level: int) -> tuple[I64, I64, I64]:
    """The cube face and the cell indices at ``level`` of unit vectors."""
    face, a, b = face_angles(xyz)
    edge = 2**level
    width = pi / 2 / edge
    i = np.clip(np.floor((a + pi / 4) / width), 0, edge - 1).astype(np.int64)
    j = np.clip(np.floor((b + pi / 4) / width), 0, edge - 1).astype(np.int64)
    return face, i, j


def _disc_offsets(km: float, radius_km: float) -> F64:
    """Offsets (east, north, in radians) of points that fill a disc of ``km``."""
    steps = int(np.ceil(km / SAMPLE_KM))
    grid = np.arange(-steps, steps + 1) * (km / max(steps, 1))
    east, north = np.meshgrid(grid, grid)
    inside = east**2 + north**2 <= km**2
    return np.asarray(np.stack((east[inside], north[inside]), axis=1) / radius_km,
                      dtype=np.float64)


_ON_THE_MAP = (EntityKind.TOWN, EntityKind.VILLAGE, EntityKind.STRONGHOLD, EntityKind.SITE)
"""The things about which the land is known when they are."""


def mark_discs(known: NDArray[np.uint8], centres: F64, km: float, radius_km: float) -> None:
    """Mark the planet cells within ``km`` of every centre."""
    if not len(centres):
        return
    offsets = _disc_offsets(km, radius_km)
    pole = np.array([0.0, 0.0, 1.0])
    for start in range(0, len(centres), 2048):
        chunk = centres[start:start + 2048]
        east = np.cross(pole, chunk)
        norm = np.linalg.norm(east, axis=1, keepdims=True)
        east = np.where(norm > 1e-9, east / np.maximum(norm, 1e-12), [1.0, 0.0, 0.0])
        north = np.cross(chunk, east)
        dx, dy = offsets[:, 0], offsets[:, 1]
        angle = np.hypot(dx, dy)
        points = (chunk[:, None, :] * np.cos(angle)[None, :, None]
                  + (east[:, None, :] * dx[None, :, None] + north[:, None, :] * dy[None, :, None])
                  * np.sinc(angle / pi)[None, :, None])
        points = points.reshape(-1, 3)
        points /= np.linalg.norm(points, axis=1, keepdims=True)
        face, i, j = cells_of(points, MASK_LEVEL)
        known[face, i, j] = 1


def mark_nodes(known: NDArray[np.uint8], planet: KnowledgePlanet, nodes: I64) -> None:
    """Mark the planet cells whose centre lies nearest one of ``nodes``: the cells of the
    nodes and of points about them, kept where their centre's nearest node is one of
    them."""
    if not len(nodes):
        return
    from scipy.spatial import KDTree

    spacing = float(np.sqrt(4 * pi / len(planet.xyz))) * planet.radius_km
    tree = KDTree(planet.xyz)
    chosen = np.zeros(len(planet.xyz), dtype=bool)
    chosen[nodes] = True
    candidates: set[tuple[int, int, int]] = set()
    offsets = _disc_offsets(spacing, planet.radius_km)
    pole = np.array([0.0, 0.0, 1.0])
    for start in range(0, len(nodes), 4096):
        chunk = planet.xyz[nodes[start:start + 4096]]
        east = np.cross(pole, chunk)
        norm = np.linalg.norm(east, axis=1, keepdims=True)
        east = np.where(norm > 1e-9, east / np.maximum(norm, 1e-12), [1.0, 0.0, 0.0])
        north = np.cross(chunk, east)
        points = (chunk[:, None, :] + east[:, None, :] * offsets[None, :, 0, None]
                  + north[:, None, :] * offsets[None, :, 1, None]).reshape(-1, 3)
        points /= np.linalg.norm(points, axis=1, keepdims=True)
        face, i, j = cells_of(points, MASK_LEVEL)
        candidates.update(zip(face.tolist(), i.tolist(), j.tolist(), strict=True))
    if not candidates:
        return
    cells = np.array(sorted(candidates), dtype=np.int64)
    width = pi / 2 / 2**MASK_LEVEL
    from map_maker.terrain.pipeline.planet_grid import face_points

    centres = face_points(cells[:, 0],
                          np.asarray(-pi / 4 + (cells[:, 1] + 0.5) * width, dtype=np.float64),
                          np.asarray(-pi / 4 + (cells[:, 2] + 0.5) * width, dtype=np.float64))
    nearest = np.asarray(tree.query(centres)[1], dtype=np.int64)
    keep = chosen[nearest]
    known[cells[keep, 0], cells[keep, 1], cells[keep, 2]] = 1


@dataclass(frozen=True, eq=False)
class PlayerMap:
    """The known land (``planet`` cells, ``areas`` of lon, lat, km and map level) and the
    political map at the date cut to it. ``told`` are the cells known by accounts, and the last
    ``told_areas`` of the areas are the maps the party has seen."""

    planet: NDArray[np.uint8]
    areas: F64
    node_kingdom: NDArray[np.int32]
    kingdoms: tuple[Identity, ...]
    towns: tuple[Identity, ...]
    town_node: I64
    town_band: NDArray[np.int8]
    told: NDArray[np.uint8]
    told_areas: int = 0


def player_map(selection: Selection, assessment: Assessment, record: Record,
               snapshot: Snapshot, planet: KnowledgePlanet, settings: KnowledgeSettings
               ) -> PlayerMap:
    """The land the party knows and the kingdoms and towns on it at the date."""
    known = np.zeros((6, 2**MASK_LEVEL, 2**MASK_LEVEL), dtype=np.uint8)

    def points(identity: Identity) -> F64 | None:  # placed by what players get alone
        found = position_of(record, identity, selection.levels)
        return None if found is None else unit(*found)

    placed: list[F64] = []
    for identity, level in selection.levels.items():
        if level < Level.KNOWN or identity.kind not in _ON_THE_MAP:
            continue
        point = points(identity)
        if point is not None:
            placed.append(point)
    mark_discs(known, np.array(placed).reshape(-1, 3), settings.known_km, planet.radius_km)
    place = snapshot.tables.get("place")
    kingdom_table = snapshot.tables.get("kingdom")
    node_kingdom = np.full(len(planet.xyz), -1, dtype=np.int32)
    kingdoms: list[Identity] = []
    if place is not None and kingdom_table is not None and "kingdom" in place.columns:
        from map_maker.history.domain.ids import generated_of

        held = np.asarray(place.columns["kingdom"], dtype=np.int64)
        numbers = np.asarray(kingdom_table.columns["identity"], dtype=np.uint64).tolist()
        snapshot_ids = [generated_of(EntityKind.KINGDOM, int(n)) for n in numbers]
        shown_index = np.full(len(snapshot_ids) + 1, -1, dtype=np.int32)
        known_nodes: list[I64] = []
        shown_kingdoms = sorted((str(selection.opaque[identity]), k)
                                for k, identity in enumerate(snapshot_ids)
                                if identity in selection.levels)
        for k, identity in enumerate(snapshot_ids):  # by opaque identity, never by age
            level = selection.levels.get(identity)
            if level is None:
                continue
            shown_index[k] = shown_kingdoms.index((str(selection.opaque[identity]), k))
            if level >= Level.KNOWN:
                known_nodes.append(np.flatnonzero((held == k) & planet.land))
        kingdoms = [Identity.parse(name) for name, _ in shown_kingdoms]
        mark_nodes(known, planet, np.concatenate(known_nodes) if known_nodes
                   else np.zeros(0, np.int64))
        face, i, j = cells_of(planet.xyz, MASK_LEVEL)
        land_known = known[face, i, j] == 1
        safe = np.where(held >= 0, held, len(snapshot_ids))
        node_kingdom = np.where(land_known, shown_index[safe], -1).astype(np.int32)
    towns: list[Identity] = []
    town_node: list[int] = []
    town_band: list[int] = []
    table = snapshot.tables.get("town")
    if table is not None and "identity" in table.columns:
        from map_maker.history.domain.ids import generated_of

        for number, node, size in zip(np.asarray(table.columns["identity"]).tolist(),
                                      np.asarray(table.columns["node"]).tolist(),
                                      np.asarray(table.columns["size"]).tolist(), strict=True):
            identity = generated_of(EntityKind.TOWN, int(number))
            level = selection.levels.get(identity)
            if level is None or level < Level.KNOWN:
                continue
            towns.append(selection.opaque[identity])
            town_node.append(int(node))
            town_band.append(int(np.searchsorted(TOWN_BANDS, size, side="right")))
    order = sorted(range(len(towns)), key=lambda n: str(towns[n]))  # never by age
    towns = [towns[n] for n in order]
    town_node = [town_node[n] for n in order]
    town_band = [town_band[n] for n in order]
    homes = np.array([points(home.town) for home in assessment.homes]).reshape(-1, 3)
    lon = np.degrees(np.arctan2(homes[:, 1], homes[:, 0]))
    lat = np.degrees(np.arcsin(np.clip(homes[:, 2], -1, 1)))
    areas = np.stack((lon, lat, np.full(len(homes), settings.home_km),
                      np.full(len(homes), float(REGION_MAP))), axis=1)
    return PlayerMap(known, areas.astype(np.float64), node_kingdom, tuple(kingdoms),
                     tuple(towns), np.array(town_node, dtype=np.int64),
                     np.array(town_band, dtype=np.int8), np.zeros_like(known))


def with_land(found: PlayerMap, known: NDArray[np.uint8], areas: F64) -> PlayerMap:
    """The map of a version with the land that the homes knew at an earlier one."""
    more = [area for area in areas.tolist() if area not in found.areas.tolist()]
    return replace(found, planet=np.maximum(found.planet, known),
                   areas=np.concatenate((found.areas, np.array(more).reshape(-1, 4))))


def told_map(found: PlayerMap, journal: PlayersJournal, planet: KnowledgePlanet,
             settings: KnowledgeSettings) -> PlayerMap:
    """The map of a version with what its journal adds: the land about each place the party has
    an account of at known or above, the maps it has seen, and the towns among those places that
    the version does not know. Borders stay as they are."""
    told, bands = np.zeros_like(found.planet), dict[Identity, int]()
    placed: dict[Identity, F64] = {}
    for account in journal.accounts:  # by day, so the latest band of a town counts
        at = journal.places.get(account.id)
        if at is None or account.level < Level.KNOWN or account.id.kind not in _ON_THE_MAP:
            continue
        placed[account.id] = np.array(at.unit())
        if account.band is not None and account.id not in found.towns:
            bands[account.id] = account.band
    mark_discs(told, np.array(list(placed.values())).reshape(-1, 3), settings.known_km,
               planet.radius_km)
    towns = {**dict(zip(found.towns, zip(found.town_node.tolist(), found.town_band.tolist(),
                                         strict=True), strict=True)),
             **{town: (int(np.argmax(planet.xyz @ placed[town])), band)
                for town, band in bands.items()}}
    order = sorted(towns, key=str)
    seen = list(dict.fromkeys(
        (shown.at.lon, shown.at.lat, shown.km, float(SEEN_LEVELS[shown.kind]))
        for passage in journal.passages for shown in passage.maps))
    return replace(
        found, areas=np.concatenate((found.areas, np.array(seen, dtype=np.float64).reshape(-1, 4))),
        towns=tuple(order), town_node=np.array([towns[t][0] for t in order], dtype=np.int64),
        town_band=np.array([towns[t][1] for t in order], dtype=np.int8), told=told,
        told_areas=len(seen))
