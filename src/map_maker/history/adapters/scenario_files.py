"""Scenario documents (ADR-0159, ``schemas/history/scenario-v1.schema.json``).

A scenario is read with bounds: at most 64 MiB, strict JSON without repeated keys or
non-finite numbers, and every entry checked. An entry that cannot be honoured stops
the reading with its path in the document, for example ``events[2].who[0].select``.
Reading fills every default in; the writer writes the resolved scenario, every key
present, in canonical form. Files are created, never overwritten.
"""

import json
import os
from collections.abc import Callable, Mapping
from dataclasses import replace
from hashlib import sha256
from math import isfinite
from pathlib import Path
from types import MappingProxyType
from typing import cast

from map_maker.history.domain.calendars import Festival, LocalCalendar, Month
from map_maker.history.domain.dates import (
    Duration,
    DurationUnit,
    Precision,
    StandardDate,
)
from map_maker.history.domain.ids import Cell, Identity
from map_maker.history.domain.names import NameRow, SoundSet
from map_maker.history.domain.overrides import Circle, Override, Scope, ScopeKind
from map_maker.history.domain.record import (
    EntityKind,
    EventKind,
    Fact,
    FactOp,
    Fit,
    Lever,
    Origin,
    Predicate,
    Value,
)
from map_maker.history.domain.scenario import (
    DEFAULT_SEED,
    SCHEMA,
    Actor,
    AllOf,
    AnyOf,
    AuthoredEffect,
    AuthoredEntity,
    AuthoredEvent,
    Calendar,
    Cause,
    CauseKind,
    Condition,
    Deity,
    FaithEntry,
    FieldRow,
    Habitat,
    Json,
    LeadUp,
    Local,
    Need,
    Number,
    Office,
    PeopleEntry,
    Race,
    Scenario,
    ScenarioError,
    SizeAtLeast,
    Span,
    Strength,
    TextRow,
    Where,
    faith_defaults,
)
from map_maker.history.domain.selectors import (
    CapitalOf,
    CrownOver,
    Holds,
    HouseOf,
    Nearest,
    Point,
    Role,
    Selector,
    Spot,
    StrongestNeighbourOf,
)
from map_maker.history.domain.settings import GROUPS, SETTINGS, Settings, SettingValue, check
from map_maker.terrain.adapters.build_identity import canonical_json

MAX_SCENARIO_BYTES = 64 * 1024 * 1024
SCENARIO_EXTENSION = ".scenario.json"
RESOLVED_NAME = "scenario.resolved.json"
AUTO_PARENT = "auto"  # a faith's parent: the faith held at its place when it is founded


class ScenarioFileError(ValueError):
    """A scenario file that cannot be read, with the file and the entry at fault."""


# Reading: values with their path in the document


class _Repeated(dict[str, object]):
    """A JSON object in which a key was repeated; the reader refuses it at its path."""

    repeated: str = ""


def _pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    value = dict(pairs)
    if len(value) == len(pairs):
        return value
    marked = _Repeated(value)
    seen: set[str] = set()
    for key, _ in pairs:
        if key in seen:
            marked.repeated = key
            break
        seen.add(key)
    return marked


def _no_constant(name: str) -> object:
    raise ValueError(f"{name} is not a number")


def _join(path: str, key: str | int) -> str:
    if isinstance(key, int):
        return f"{path}[{key}]"
    return f"{path}.{key}" if path else key


def _fail(path: str, problem: str) -> ScenarioError:
    return ScenarioError(path or "document", problem)


def _checked[T](path: str, make: Callable[[], T]) -> T:
    try:
        return make()
    except ScenarioError:
        raise
    except ValueError as error:
        raise _fail(path, str(error)) from None


def _object(
    value: object, path: str, required: frozenset[str] = frozenset(),
    optional: frozenset[str] | None = frozenset(),
) -> dict[str, object]:
    """``value`` as an object with the required keys and no keys outside ``required``
    and ``optional`` (any keys when ``optional`` is None)."""
    if not isinstance(value, dict):
        raise _fail(path, "expected an object.")
    item = cast(dict[str, object], value)
    if isinstance(item, _Repeated):
        raise _fail(path, f"repeats the key {item.repeated!r}.")
    missing = sorted(required - set(item))
    if missing:
        raise _fail(_join(path, missing[0]), "is missing.")
    if optional is not None:
        unknown = sorted(set(item) - required - optional)
        if unknown:
            raise _fail(_join(path, unknown[0]), "is not a known key here.")
    return item


def _list(value: object, path: str) -> list[object]:
    if not isinstance(value, list):
        raise _fail(path, "expected a list.")
    return cast(list[object], value)


def _items[T](value: object, path: str, read: Callable[[object, str], T]) -> tuple[T, ...]:
    return tuple(read(item, _join(path, n)) for n, item in enumerate(_list(value, path)))


def _text(value: object, path: str) -> str:
    if not isinstance(value, str):
        raise _fail(path, "expected a string.")
    return value


def _integer(value: object, path: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise _fail(path, "expected a whole number.")
    return value


def _number(value: object, path: str) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise _fail(path, "expected a number.")
    if not isfinite(value):
        raise _fail(path, "expected a finite number.")
    return float(value)


def _flag(value: object, path: str) -> bool:
    if not isinstance(value, bool):
        raise _fail(path, "expected true or false.")
    return value


def _scalar(value: object, path: str) -> Value:
    if not isinstance(value, str | int | float | bool):
        raise _fail(path, "expected a string, number or boolean.")
    if isinstance(value, float) and not isfinite(value):
        raise _fail(path, "expected a finite number.")
    return value


def _optional[T](
    item: dict[str, object], key: str, path: str, read: Callable[[object, str], T]
) -> T | None:
    value = item.get(key)
    return None if value is None else read(value, _join(path, key))


def _pair(value: object, path: str) -> tuple[float, float]:
    items = _list(value, path)
    if len(items) != 2:
        raise _fail(path, "expected two numbers.")
    return _number(items[0], _join(path, 0)), _number(items[1], _join(path, 1))


def _names(value: object, path: str) -> tuple[str, ...]:
    return _items(value, path, _text)


def _identity(value: object, path: str) -> Identity:
    return _checked(path, lambda: Identity.parse(_text(value, path)))


def _enum[E: (EntityKind, EventKind, Predicate, Lever, FactOp, Precision, ScopeKind, Strength,
              CauseKind, Need)](kind: type[E], value: object, path: str) -> E:
    return _checked(path, lambda: kind(_text(value, path)))


def _point(value: object, path: str) -> Point:
    item = _object(value, path, frozenset({"lon", "lat"}))
    return _checked(path, lambda: Point(_number(item["lon"], _join(path, "lon")),
                                        _number(item["lat"], _join(path, "lat"))))


def _cell(value: object, path: str) -> Cell:
    return _checked(path, lambda: Cell.parse(_text(value, path)))


def _where(value: object, path: str) -> Where:
    item = _object(value, path, optional=frozenset({"lon", "lat", "at", "km", "cells"}))
    if ("lon" in item) != ("lat" in item):
        raise _fail(path, "a position needs lon and lat together.")
    point = _point({"lon": item["lon"], "lat": item["lat"]}, path) if "lon" in item else None
    return _checked(path, lambda: Where(
        point,
        _optional(item, "at", path, _identity),
        _optional(item, "km", path, _number),
        _items(item.get("cells", []), _join(path, "cells"), _cell),
    ))


def _spot(value: object, path: str) -> Spot:
    return _identity(value, path) if isinstance(value, str) else _point(value, path)


_SELECTORS = frozenset({"holds", "crown_over", "strongest_neighbour_of", "capital_of", "house_of",
                        "nearest", "role"})


def _is_selector(value: object) -> bool:
    return isinstance(value, dict) and bool(_SELECTORS & set(cast(dict[str, object], value)))


def _selector(value: object, path: str) -> Selector:
    item = _object(value, path, optional=_SELECTORS | {"to"})
    keys = sorted(_SELECTORS & set(item))
    if len(keys) != 1:
        raise _fail(path, f"a selector is one of {sorted(_SELECTORS)}.")
    [key] = keys
    if ("to" in item) != (key == "nearest"):
        raise _fail(path, "'to' goes with 'nearest' and only with it.")
    inner = _join(path, key)
    match key:
        case "holds":
            return Holds(_spot(item[key], inner))
        case "crown_over":
            return CrownOver(_spot(item[key], inner))
        case "strongest_neighbour_of":
            return StrongestNeighbourOf(_named(item[key], inner))
        case "capital_of":
            return CapitalOf(_named(item[key], inner))
        case "house_of":
            return HouseOf(_named(item[key], inner))
        case "nearest":
            to = _spot(item["to"], _join(path, "to"))
            return Nearest(_enum(EntityKind, item[key], inner), to)
        case _:
            return _checked(inner, lambda: Role(_text(item[key], inner)))


def _named(value: object, path: str) -> Selector | Identity:
    """An identity or a selector."""
    return _identity(value, path) if isinstance(value, str) else _selector(value, path)


def _date(value: object, path: str) -> StandardDate:
    item = _object(value, path, frozenset({"year"}), frozenset({"day", "precision"}))
    day = _optional(item, "day", path, _integer)
    precision = Precision.YEAR if day is None else Precision.DAY
    if item.get("precision") is not None:
        precision = _enum(Precision, item["precision"], _join(path, "precision"))
    return _checked(path, lambda: StandardDate(_integer(item["year"], _join(path, "year")), day,
                                               precision))


def _lasts(value: object, path: str) -> Duration:
    item = _object(value, path, optional=frozenset({"years", "days"}))
    if len(item) != 1:
        raise _fail(path, "a duration is one of {'years': n} or {'days': n}.")
    [(unit, amount)] = item.items()
    return _checked(path, lambda: Duration(_integer(amount, _join(path, unit)), DurationUnit(unit)))


def _json(value: object, path: str) -> Json:
    """Carried data, frozen; objects and lists are checked all the way down."""
    if value is None or isinstance(value, str | bool | int):
        return value
    if isinstance(value, float):
        return _number(value, path)
    if isinstance(value, list):
        items = cast(list[object], value)
        return tuple(_json(item, _join(path, n)) for n, item in enumerate(items))
    item = _object(value, path, optional=None)
    return MappingProxyType({key: _json(member, _join(path, key)) for key, member in item.items()})


def _carried(value: object, path: str) -> Mapping[str, Json]:
    _object(value, path, optional=None)
    return cast(Mapping[str, Json], _json(value, path))


# Reading the entries


def _span(value: object, path: str) -> Span:
    item = _object(value, path, optional=frozenset({"first", "last", "population", "age"}))
    default = Span()
    return _checked(path, lambda: Span(
        _integer(item.get("first", default.first), _join(path, "first")),
        _integer(item.get("last", default.last), _join(path, "last")),
        _optional(item, "population", path, _number),
        _optional(item, "age", path, _integer),
    ))


def _festival(value: object, path: str) -> Festival:
    item = _object(value, path, frozenset({"name", "month", "day"}))
    return _checked(path, lambda: Festival(_text(item["name"], _join(path, "name")),
                                           _integer(item["month"], _join(path, "month")),
                                           _integer(item["day"], _join(path, "day"))))


def _month(value: object, path: str) -> Month:
    item = _object(value, path, frozenset({"name", "days"}))
    return _checked(path, lambda: Month(_text(item["name"], _join(path, "name")),
                                        _integer(item["days"], _join(path, "days"))))


def _local(value: object, path: str) -> Local:
    item = _object(value, path, frozenset({"id", "epoch_year", "new_year_day", "months"}),
                   frozenset({"used_by", "week", "festivals", "era"}))
    calendar = _checked(path, lambda: LocalCalendar(
        _integer(item["epoch_year"], _join(path, "epoch_year")),
        _integer(item["new_year_day"], _join(path, "new_year_day")),
        _items(item["months"], _join(path, "months"), _month),
        _names(item.get("week", []), _join(path, "week")),
        _items(item.get("festivals", []), _join(path, "festivals"), _festival),
        _optional(item, "era", path, _text),
    ))
    return _checked(path, lambda: Local(
        _identity(item["id"], _join(path, "id")), calendar,
        _items(item.get("used_by", []), _join(path, "used_by"), _identity),
    ))


def _calendar(value: object, path: str) -> Calendar:
    item = _object(value, path, optional=frozenset({"days_per_year", "local"}))
    return _checked(path, lambda: Calendar(
        _integer(item.get("days_per_year", Calendar().days_per_year), _join(path, "days_per_year")),
        _items(item.get("local", []), _join(path, "local"), _local),
    ))


def _setting_value(value: object) -> object:
    return tuple(cast(list[object], value)) if isinstance(value, list) else value


def _checked_setting(name: str, value: object, path: str) -> SettingValue:
    return _checked(path, lambda: check(name, _setting_value(value)))


def _settings(value: object, path: str) -> Settings:
    groups = _object(value, path, optional=frozenset(GROUPS))
    values: dict[str, SettingValue] = {}
    for group, members in groups.items():
        group_path = _join(path, group)
        for name, member in _object(members, group_path, optional=None).items():
            at = _join(group_path, name)
            spec = SETTINGS.get(name)
            if spec is None:
                raise _fail(at, f"no setting is named {name!r}.")
            if spec.group != group:
                raise _fail(at, f"{name} belongs to the group {spec.group!r}.")
            values[name] = _checked_setting(name, member, at)
    return _checked(path, lambda: Settings().with_values(values))


def _scope(value: object, path: str) -> Scope:
    if value == "world":
        return Scope(ScopeKind.WORLD)
    kinds = frozenset(kind.value for kind in ScopeKind if kind is not ScopeKind.WORLD)
    item = _object(value, path, optional=kinds)
    if len(item) != 1:
        raise _fail(path, "a scope is 'world' or one of "
                          f"{sorted(kinds)}.")
    [(key, inner)] = item.items()
    at = _join(path, key)
    kind = ScopeKind(key)
    if kind is ScopeKind.CIRCLE:
        circle = _object(inner, at, frozenset({"lon", "lat", "km"}))
        return _checked(at, lambda: Scope(kind, circle=Circle(
            _point({"lon": circle["lon"], "lat": circle["lat"]}, at),
            _number(circle["km"], _join(at, "km")))))
    if kind is ScopeKind.KINGDOM and not isinstance(inner, str):
        return _checked(at, lambda: Scope(kind, selector=_selector(inner, at)))
    return _checked(at, lambda: Scope(kind, target=_identity(inner, at)))


def _override(value: object, path: str) -> Override:
    item = _object(value, path, frozenset({"set"}), frozenset({"scope", "from", "until", "note"}))
    values = _object(item["set"], _join(path, "set"), optional=None)
    scope = _scope(item.get("scope", "world"), _join(path, "scope"))
    return _checked(path, lambda: Override(
        {name: cast(SettingValue, _setting_value(member)) for name, member in values.items()},
        scope,
        _optional(item, "from", path, _integer),
        _optional(item, "until", path, _integer),
        _text(item.get("note", ""), _join(path, "note")),
    ))


def _traits(value: object, path: str) -> dict[str, float]:
    item = _object(value, path, optional=None)
    return {name: _number(member, _join(path, name)) for name, member in item.items()}


def _habitat(value: object, path: str) -> Habitat:
    item = _object(value, path, optional=frozenset({"summer_c", "moisture", "ground", "strict"}))
    return _checked(path, lambda: Habitat(
        _optional(item, "summer_c", path, _pair),
        _optional(item, "moisture", path, _pair),
        _traits(item.get("ground", {}), _join(path, "ground")),
        _flag(item.get("strict", False), _join(path, "strict")),
    ))


def _people(value: object, path: str) -> PeopleEntry:
    item = _object(value, path, frozenset({"id"}),
                   frozenset({"homelands", "sounds", "traits", "habitat"}))
    return _checked(path, lambda: PeopleEntry(
        _identity(item["id"], _join(path, "id")),
        _items(item.get("homelands", []), _join(path, "homelands"), _point),
        _optional(item, "sounds", path, _identity),
        _traits(item.get("traits", {}), _join(path, "traits")),
        _optional(item, "habitat", path, _habitat),
    ))


def _sound_set(value: object, path: str) -> SoundSet:
    item = _object(value, path, frozenset({"id", "onsets", "vowels", "patterns", "length"}),
                   frozenset({"codas", "endings"}))
    least, most = (_integer(member, _join(_join(path, "length"), n))
                   for n, member in enumerate(_pair_of(item["length"], _join(path, "length"))))
    endings = _object(item.get("endings", {}), _join(path, "endings"), optional=None)
    return _checked(path, lambda: SoundSet(
        _identity(item["id"], _join(path, "id")),
        _names(item["onsets"], _join(path, "onsets")),
        _names(item["vowels"], _join(path, "vowels")),
        _names(item.get("codas", []), _join(path, "codas")),
        _names(item["patterns"], _join(path, "patterns")),
        (least, most),
        {key: _names(member, _join(_join(path, "endings"), key))
         for key, member in endings.items()},
    ))


def _pair_of(value: object, path: str) -> list[object]:
    items = _list(value, path)
    if len(items) != 2:
        raise _fail(path, "expected two values.")
    return items


def _race(value: object, path: str) -> Race:
    item = _object(value, path, frozenset({"id"}), frozenset({"traits", "habitat", "peoples"}))
    return _checked(path, lambda: Race(
        _identity(item["id"], _join(path, "id")),
        _traits(item.get("traits", {}), _join(path, "traits")),
        _optional(item, "habitat", path, _habitat),
        _items(item.get("peoples", []), _join(path, "peoples"), _people),
    ))


def _faith(settings: Settings) -> Callable[[object, str], FaithEntry]:
    defaults = faith_defaults(settings)

    def read(value: object, path: str) -> FaithEntry:
        item = _object(value, path, frozenset({"id", "founded"}),
                       frozenset({"place", "parent", "holy", "clergy", "deities", *defaults}))
        own = {name: _integer(item.get(name, default), _join(path, name))
               if isinstance(default, int) else _number(item.get(name, default), _join(path, name))
               for name, default in defaults.items()}
        auto = item.get("parent") == AUTO_PARENT
        return _checked(path, lambda: FaithEntry(
            _identity(item["id"], _join(path, "id")),
            _integer(item["founded"], _join(path, "founded")),
            _optional(item, "place", path, _point),
            None if auto else _optional(item, "parent", path, _identity),
            holy=_items(item.get("holy", []), _join(path, "holy"), _where),
            clergy=_names(item.get("clergy", []), _join(path, "clergy")),
            deities=_items(item.get("deities", []), _join(path, "deities"), _identity),
            schism=auto or item.get("parent") is not None,
            **own,  # pyright: ignore[reportArgumentType]
        ))

    return read


def _deity(value: object, path: str) -> Deity:
    item = _object(value, path, frozenset({"id"}), frozenset({"domains"}))
    return _checked(path, lambda: Deity(_identity(item["id"], _join(path, "id")),
                                        _names(item.get("domains", []), _join(path, "domains"))))


def _condition(value: object, path: str) -> Condition:
    if isinstance(value, str):
        return _enum(Need, value, path)
    item = _object(value, path, optional=frozenset({"any", "all", "size_at_least"}))
    if len(item) != 1:
        raise _fail(path, "a condition is a name or one of 'any', 'all', 'size_at_least'.")
    [(key, inner)] = item.items()
    at = _join(path, key)
    if key == "size_at_least":
        return _checked(at, lambda: SizeAtLeast(_integer(inner, at)))
    conditions = _items(inner, at, _condition)
    return AnyOf(conditions) if key == "any" else AllOf(conditions)


def _office(value: object, path: str) -> Office:
    item = _object(value, path, frozenset({"id", "title", "when"}),
                   frozenset({"count", "succession", "years"}))
    title = _object(item["title"], _join(path, "title"), optional=None)
    years = _optional(item, "years", path, _pair)
    return _checked(path, lambda: Office(
        _identity(item["id"], _join(path, "id")),
        {key: _text(text, _join(_join(path, "title"), key)) for key, text in title.items()},
        _condition(item["when"], _join(path, "when")),
        _integer(item.get("count", 1), _join(path, "count")),
        _text(item.get("succession", "appointed"), _join(path, "succession")),
        None if years is None else _whole_pair(years, _join(path, "years")),
    ))


def _whole_pair(pair: tuple[float, float], path: str) -> tuple[int, int]:
    if not all(value.is_integer() for value in pair):
        raise _fail(path, "expected two whole numbers.")
    return int(pair[0]), int(pair[1])


def _cause(value: object, path: str) -> Cause:
    item = _object(value, path, frozenset({"kind"}), frozenset({"by", "events"}))
    return _checked(path, lambda: Cause(
        _enum(CauseKind, item["kind"], _join(path, "kind")),
        _optional(item, "by", path, _identity),
        _items(item.get("events", []), _join(path, "events"), _identity),
    ))


def _actor(value: object, path: str) -> Actor:
    item = _object(value, path, frozenset({"role"}), frozenset({"id", "select"}))
    return _checked(path, lambda: Actor(
        _text(item["role"], _join(path, "role")),
        _optional(item, "id", path, _identity),
        _optional(item, "select", path, _selector),
    ))


def _number_of_effect(value: object, path: str) -> Number:
    if isinstance(value, list):
        return _names(cast(list[object], value), path)
    return _scalar(value, path)


def _effect(value: object, path: str) -> AuthoredEffect:
    item = _object(value, path, frozenset({"lever", "target"}), optional=None)
    target, at = item["target"], _join(path, "target")
    return _checked(path, lambda: AuthoredEffect(
        _enum(Lever, item["lever"], _join(path, "lever")),
        _identity(target, at) if isinstance(target, str)
        else _selector(target, at) if _is_selector(target) else _where(target, at),
        {name: _number_of_effect(number, _join(path, name))
         for name, number in item.items() if name not in ("lever", "target")},
    ))


def _lead_up(value: object, path: str) -> LeadUp:
    item = _object(value, path, optional=frozenset({"overrides", "events"}))
    return _checked(path, lambda: LeadUp(
        _items(item.get("overrides", []), _join(path, "overrides"), _override),
        _items(item.get("events", []), _join(path, "events"), _identity),
    ))


def _fit(value: object, path: str) -> Fit:
    item = _object(value, path, frozenset({"text", "score"}))
    return _checked(path, lambda: Fit(_text(item["text"], _join(path, "text")),
                                      _number(item["score"], _join(path, "score"))))


_EVENT_KEYS = frozenset({
    "lasts", "where", "who", "cause", "part_of", "effects", "strength", "odds", "outcome",
    "severity", "lead_up", "fit", "importance", "secrecy",
})


def _event(value: object, path: str) -> AuthoredEvent:
    item = _object(value, path, frozenset({"id", "kind", "start"}), _EVENT_KEYS)
    outcome = _object(item.get("outcome", {}), _join(path, "outcome"), optional=None)
    return _checked(path, lambda: AuthoredEvent(
        _identity(item["id"], _join(path, "id")),
        _enum(EventKind, item["kind"], _join(path, "kind")),
        _date(item["start"], _join(path, "start")),
        _optional(item, "lasts", path, _lasts),
        _optional(item, "where", path, _where),
        _items(item.get("who", []), _join(path, "who"), _actor),
        _optional(item, "cause", path, _cause),
        _optional(item, "part_of", path, _identity),
        _items(item.get("effects", []), _join(path, "effects"), _effect),
        _enum(Strength, item.get("strength", "must"), _join(path, "strength")),
        _optional(item, "odds", path, _number),
        {name: _scalar(v, _join(_join(path, "outcome"), name)) for name, v in outcome.items()},
        _optional(item, "severity", path, _number),
        _lead_up(item.get("lead_up", {}), _join(path, "lead_up")),
        _optional(item, "fit", path, _fit),
        _number(item.get("importance", 0.0), _join(path, "importance")),
        _number(item.get("secrecy", 0.0), _join(path, "secrecy")),
    ))


def _entity(value: object, path: str) -> AuthoredEntity:
    item = _object(value, path, frozenset({"id", "kind"}),
                   frozenset({"born", "where", "attrs", "tags", "importance", "secrecy"}))
    attrs = _object(item.get("attrs", {}), _join(path, "attrs"), optional=None)
    return _checked(path, lambda: AuthoredEntity(
        _identity(item["id"], _join(path, "id")),
        _enum(EntityKind, item["kind"], _join(path, "kind")),
        _optional(item, "born", path, _date),
        _optional(item, "where", path, _where),
        {name: _scalar(v, _join(_join(path, "attrs"), name)) for name, v in attrs.items()},
        _names(item.get("tags", []), _join(path, "tags")),
        _number(item.get("importance", 0.0), _join(path, "importance")),
        _number(item.get("secrecy", 0.0), _join(path, "secrecy")),
    ))


def _fact(value: object, path: str) -> Fact:
    item = _object(value, path, frozenset({"s", "p", "at"}),
                   frozenset({"op", "o", "v", "by", "importance", "secrecy"}))
    if ("o" in item) == ("v" in item):
        raise _fail(path, "a fact has exactly one of 'o' and 'v'.")
    return _checked(path, lambda: Fact(
        _enum(FactOp, item.get("op", "set"), _join(path, "op")),
        _identity(item["s"], _join(path, "s")),
        _enum(Predicate, item["p"], _join(path, "p")),
        _optional(item, "o", path, _identity),
        _optional(item, "v", path, _scalar),
        _date(item["at"], _join(path, "at")),
        _optional(item, "by", path, _identity),
        Origin.AUTHORED,
        _number(item.get("importance", 0.0), _join(path, "importance")),
        _number(item.get("secrecy", 0.0), _join(path, "secrecy")),
    ))


def _name(value: object, path: str) -> NameRow:
    item = _object(value, path, frozenset({"id", "name"}), frozenset({"by", "from", "until"}))
    return _checked(path, lambda: NameRow(
        _identity(item["id"], _join(path, "id")),
        _text(item["name"], _join(path, "name")),
        _optional(item, "by", path, _identity),
        _optional(item, "from", path, _integer),
        _optional(item, "until", path, _integer),
    ))


def _text_row(value: object, path: str) -> TextRow:
    item = _object(value, path, frozenset({"id", "text"}), frozenset({"players"}))
    return _checked(path, lambda: TextRow(
        _identity(item["id"], _join(path, "id")),
        _text(item["text"], _join(path, "text")),
        _flag(item.get("players", False), _join(path, "players")),
    ))


def _field(value: object, path: str) -> FieldRow:
    item = _object(value, path, frozenset({"id"}), optional=None)
    data = {key: _json(member, _join(path, key)) for key, member in item.items() if key != "id"}
    return _checked(path, lambda: FieldRow(_identity(item["id"], _join(path, "id")),
                                           MappingProxyType(data)))


_TOP = frozenset({
    "seed", "span", "calendar", "settings", "overrides", "races", "faiths", "deities",
    "offices", "trades", "notables", "events", "entities", "facts", "names", "text", "fields",
    "knowledge", "sounds",
})


def _scenario(value: object) -> Scenario:
    top = _object(value, "", frozenset({"schema", "planet"}), _TOP)
    if top["schema"] != SCHEMA:
        raise _fail("schema", f"expected {SCHEMA!r}, not {top['schema']!r}.")
    settings = _settings(top.get("settings", {}), "settings")
    return Scenario(
        planet=_text(top["planet"], "planet"),
        seed=_integer(top.get("seed", DEFAULT_SEED), "seed"),
        span=_span(top.get("span", {}), "span"),
        calendar=_calendar(top.get("calendar", {}), "calendar"),
        settings=settings,
        overrides=_items(top.get("overrides", []), "overrides", _override),
        races=_items(top.get("races", []), "races", _race),
        faiths=_items(top.get("faiths", []), "faiths", _faith(settings)),
        deities=_items(top.get("deities", []), "deities", _deity),
        offices=_items(top.get("offices", []), "offices", _office),
        trades=_carried(top.get("trades", {}), "trades"),
        notables=_carried(top.get("notables", {}), "notables"),
        events=_items(top.get("events", []), "events", _event),
        entities=_items(top.get("entities", []), "entities", _entity),
        facts=_items(top.get("facts", []), "facts", _fact),
        names=_items(top.get("names", []), "names", _name),
        text=_items(top.get("text", []), "text", _text_row),
        fields=_items(top.get("fields", []), "fields", _field),
        knowledge=_carried(top.get("knowledge", {}), "knowledge"),
        sounds=_items(top.get("sounds", []), "sounds", _sound_set),
    )


def scenario_from_bytes(raw: bytes, source: str = "scenario") -> Scenario:
    """The scenario of a document, with every default filled in."""
    if len(raw) > MAX_SCENARIO_BYTES:
        raise ScenarioFileError(f"{source}: a scenario must not exceed 64 MiB.")
    try:
        value: object = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs,
                                   parse_constant=_no_constant)
    except (UnicodeDecodeError, ValueError, RecursionError) as error:
        raise ScenarioFileError(f"{source}: not a JSON document ({error}).") from None
    try:
        return _scenario(value)
    except ScenarioError as error:
        raise ScenarioFileError(f"{source}: {error}") from None
    except RecursionError:
        raise ScenarioFileError(f"{source}: the document nests too deeply.") from None


def read_scenario(path: Path) -> Scenario:
    with path.open("rb") as stream:
        raw = stream.read(MAX_SCENARIO_BYTES + 1)
    return scenario_from_bytes(raw, str(path))


# Writing the resolved scenario


def _write_point(point: Point) -> dict[str, object]:
    return {"lon": float(point.lon), "lat": float(point.lat)}


def _write_where(where: Where) -> dict[str, object]:
    value: dict[str, object] = {} if where.point is None else _write_point(where.point)
    if where.at is not None:
        value["at"] = str(where.at)
    if where.km is not None:
        value["km"] = float(where.km)
    if where.cells:
        value["cells"] = [str(cell) for cell in where.cells]
    return value


def _write_spot(spot: Spot) -> object:
    return str(spot) if isinstance(spot, Identity) else _write_point(spot)


def _write_named(value: Selector | Identity) -> object:
    return str(value) if isinstance(value, Identity) else _write_selector(value)


def _write_selector(selector: Selector) -> dict[str, object]:
    match selector:
        case Holds(place):
            return {"holds": _write_spot(place)}
        case CrownOver(place):
            return {"crown_over": _write_spot(place)}
        case StrongestNeighbourOf(of):
            return {"strongest_neighbour_of": _write_named(of)}
        case CapitalOf(of):
            return {"capital_of": _write_named(of)}
        case HouseOf(of):
            return {"house_of": _write_named(of)}
        case Nearest(kind, to):
            return {"nearest": kind.value, "to": _write_spot(to)}
        case Role(name):
            return {"role": name}


def _write_date(date: StandardDate) -> dict[str, object]:
    value: dict[str, object] = {"year": date.year, "precision": date.precision.value}
    if date.day is not None:
        value["day"] = date.day
    return value


def _write_setting(value: SettingValue) -> object:
    if isinstance(value, tuple):
        return [float(value[0]), float(value[1])]
    if isinstance(value, bool | int | str):
        return value
    return float(value)


def _write_settings(settings: Settings) -> dict[str, object]:
    groups: dict[str, dict[str, object]] = {group: {} for group in GROUPS}
    for name, spec in SETTINGS.items():
        groups[spec.group][name] = _write_setting(settings.value(name))
    return dict(groups)


def _write_scope(scope: Scope) -> object:
    if scope.kind is ScopeKind.WORLD:
        return "world"
    if scope.circle is not None:
        return {"circle": {**_write_point(scope.circle.centre), "km": float(scope.circle.km)}}
    if scope.selector is not None:
        return {"kingdom": _write_selector(scope.selector)}
    return {scope.kind.value: str(scope.target)}


def _write_override(override: Override) -> dict[str, object]:
    return {"set": {name: _write_setting(value) for name, value in override.values.items()},
            "scope": _write_scope(override.scope), "from": override.start,
            "until": override.until, "note": override.note}


def _write_pair(pair: tuple[float, float] | None) -> object:
    return None if pair is None else [float(pair[0]), float(pair[1])]


def _write_habitat(habitat: Habitat | None) -> object:
    if habitat is None:
        return None
    return {"summer_c": _write_pair(habitat.summer_c), "moisture": _write_pair(habitat.moisture),
            "ground": {name: float(cost) for name, cost in habitat.ground.items()},
            "strict": habitat.strict}


def _write_race(race: Race) -> dict[str, object]:
    return {
        "id": str(race.id), "traits": {k: float(v) for k, v in race.traits.items()},
        "habitat": _write_habitat(race.habitat),
        "peoples": [{"id": str(p.id), "homelands": [_write_point(h) for h in p.homelands],
                     "sounds": None if p.sounds is None else str(p.sounds),
                     "traits": {k: float(v) for k, v in p.traits.items()},
                     "habitat": _write_habitat(p.habitat)} for p in race.peoples],
    }


def _write_faith(faith: FaithEntry) -> dict[str, object]:
    return {
        "id": str(faith.id), "founded": faith.founded,
        "place": None if faith.place is None else _write_point(faith.place),
        "parent": str(faith.parent) if faith.parent is not None
        else AUTO_PARENT if faith.schism else None,
        "zeal": float(faith.zeal), "mission_h": float(faith.mission_h),
        "convert": float(faith.convert), "young": faith.young,
        "rival_mission": float(faith.rival_mission), "lord_turns": float(faith.lord_turns),
        "found_h": float(faith.found_h), "schism_h": float(faith.schism_h),
        "schism_share": float(faith.schism_share),
        "holy": [_write_where(w) for w in faith.holy], "clergy": list(faith.clergy),
        "deities": [str(d) for d in faith.deities],
    }


def _write_condition(condition: Condition) -> object:
    match condition:
        case Need():
            return condition.value
        case SizeAtLeast(people):
            return {"size_at_least": people}
        case AnyOf(conditions):
            return {"any": [_write_condition(c) for c in conditions]}
        case AllOf(conditions):
            return {"all": [_write_condition(c) for c in conditions]}


def _write_office(office: Office) -> dict[str, object]:
    return {"id": str(office.id), "title": dict(office.title),
            "when": _write_condition(office.when), "count": office.count,
            "succession": office.succession,
            "years": None if office.years is None else list(office.years)}


def _write_number(number: Number) -> object:
    return list(number) if isinstance(number, tuple) else number


def _write_effect(effect: AuthoredEffect) -> dict[str, object]:
    target = effect.target
    written = str(target) if isinstance(target, Identity) \
        else _write_where(target) if isinstance(target, Where) else _write_selector(target)
    return {"lever": effect.lever.value, "target": written,
            **{name: _write_number(number) for name, number in effect.numbers.items()}}


def _write_cause(cause: Cause | None) -> object:
    if cause is None:
        return None
    value: dict[str, object] = {"kind": cause.kind.value}
    if cause.by is not None:
        value["by"] = str(cause.by)
    if cause.events:
        value["events"] = [str(event) for event in cause.events]
    return value


def _write_actor(actor: Actor) -> dict[str, object]:
    if actor.select is not None:
        return {"role": actor.role, "select": _write_selector(actor.select)}
    return {"role": actor.role, "id": str(actor.id)}


def _write_event(event: AuthoredEvent) -> dict[str, object]:
    return {
        "id": str(event.id), "kind": event.kind.value, "start": _write_date(event.start),
        "lasts": None if event.lasts is None else {event.lasts.unit.value: event.lasts.amount},
        "where": None if event.where is None else _write_where(event.where),
        "who": [_write_actor(actor) for actor in event.who],
        "cause": _write_cause(event.cause),
        "part_of": None if event.part_of is None else str(event.part_of),
        "effects": [_write_effect(effect) for effect in event.effects],
        "strength": event.strength.value,
        "odds": None if event.odds is None else float(event.odds),
        "outcome": dict(event.outcome),
        "severity": None if event.severity is None else float(event.severity),
        "lead_up": {"overrides": [_write_override(o) for o in event.lead_up.overrides],
                    "events": [str(e) for e in event.lead_up.events]},
        "fit": None if event.fit is None else {"text": event.fit.text,
                                               "score": float(event.fit.score)},
        "importance": float(event.importance), "secrecy": float(event.secrecy),
    }


def _write_entity(entity: AuthoredEntity) -> dict[str, object]:
    return {
        "id": str(entity.id), "kind": entity.kind.value,
        "born": None if entity.born is None else _write_date(entity.born),
        "where": None if entity.where is None else _write_where(entity.where),
        "attrs": dict(entity.attrs), "tags": list(entity.tags),
        "importance": float(entity.importance), "secrecy": float(entity.secrecy),
    }


def _write_fact(fact: Fact) -> dict[str, object]:
    value: dict[str, object] = {
        "op": fact.op.value, "s": str(fact.s), "p": fact.p.value, "at": _write_date(fact.at),
        "by": None if fact.by is None else str(fact.by),
        "importance": float(fact.importance), "secrecy": float(fact.secrecy),
    }
    if fact.o is not None:
        value["o"] = str(fact.o)
    else:
        value["v"] = fact.v
    return value


def _thaw(value: Json) -> object:
    if isinstance(value, tuple):
        return [_thaw(item) for item in value]
    if isinstance(value, Mapping):
        return {key: _thaw(item) for key, item in value.items()}
    return value


def scenario_document(scenario: Scenario) -> dict[str, object]:
    """The resolved scenario: every key present, every default filled in."""
    calendar = scenario.calendar
    return {
        "schema": SCHEMA,
        "planet": scenario.planet,
        "seed": scenario.seed,
        "span": {"first": scenario.span.first, "last": scenario.span.last,
                 "population": None if scenario.span.population is None
                 else float(scenario.span.population),
                 "age": scenario.span.age},
        "calendar": {"days_per_year": calendar.days_per_year, "local": [{
            "id": str(local.id), "used_by": [str(p) for p in local.used_by],
            "epoch_year": local.calendar.epoch_year,
            "new_year_day": local.calendar.new_year_day,
            "era": local.calendar.era,
            "months": [{"name": m.name, "days": m.days} for m in local.calendar.months],
            "week": list(local.calendar.week),
            "festivals": [{"name": f.name, "month": f.month, "day": f.day}
                          for f in local.calendar.festivals],
        } for local in calendar.local]},
        "settings": _write_settings(scenario.settings),
        "overrides": [_write_override(o) for o in scenario.overrides],
        "races": [_write_race(race) for race in scenario.races],
        "faiths": [_write_faith(faith) for faith in scenario.faiths],
        "deities": [{"id": str(d.id), "domains": list(d.domains)} for d in scenario.deities],
        "offices": [_write_office(office) for office in scenario.offices],
        "trades": _thaw(scenario.trades),
        "notables": _thaw(scenario.notables),
        "events": [_write_event(event) for event in scenario.events],
        "entities": [_write_entity(entity) for entity in scenario.entities],
        "facts": [_write_fact(fact) for fact in scenario.facts],
        "names": [{"id": str(n.id), "name": n.name, "by": None if n.by is None else str(n.by),
                   "from": n.start, "until": n.until} for n in scenario.names],
        "text": [{"id": str(t.id), "text": t.text, "players": t.players}
                 for t in scenario.text],
        "fields": [{"id": str(f.id), **cast(dict[str, object], _thaw(f.data))}
                   for f in scenario.fields],
        "knowledge": _thaw(scenario.knowledge),
        "sounds": [_write_sound_set(sounds) for sounds in scenario.sounds],
    }


def _write_sound_set(sounds: SoundSet) -> dict[str, object]:
    return {"id": str(sounds.id), "onsets": list(sounds.onsets), "vowels": list(sounds.vowels),
            "codas": list(sounds.codas), "patterns": list(sounds.patterns),
            "length": list(sounds.length),
            "endings": {key: list(endings) for key, endings in sounds.endings.items()}}


def encode_scenario(scenario: Scenario) -> bytes:
    """The canonical bytes of the resolved scenario."""
    return canonical_json(scenario_document(scenario))


def scenario_sha256(scenario: Scenario) -> str:
    return sha256(encode_scenario(scenario)).hexdigest()


def write_scenario(path: Path, scenario: Scenario) -> None:
    """Create ``path`` with the resolved scenario; an existing file is kept."""
    data = encode_scenario(scenario)
    if len(data) > MAX_SCENARIO_BYTES:
        raise ValueError("A scenario must not exceed 64 MiB.")
    with path.open("xb") as stream:
        stream.write(data)


def write_new_scenario(path: Path, planet: str) -> None:
    """Create ``path`` with a scenario that names only its planet build."""
    if not path.name.endswith(SCENARIO_EXTENSION):
        raise ValueError(f"Save a scenario with the {SCENARIO_EXTENSION} extension.")
    data = canonical_json({"schema": SCHEMA, "planet": planet})
    scenario_from_bytes(data, str(path))
    with path.open("xb") as stream:
        stream.write(data)


def planet_path(scenario: Scenario, scenario_file: Path) -> Path:
    """The planet build a scenario file names; a relative path is from the file's folder."""
    planet = Path(scenario.planet)
    return planet if planet.is_absolute() else scenario_file.parent / planet


def relative_planet(planet: Path, folder: Path) -> str:
    """``planet`` as a path from ``folder``, in forward slashes; absolute when there is no
    relative path (another drive)."""
    try:
        return Path(os.path.relpath(planet.resolve(), folder.resolve())).as_posix()
    except ValueError:
        return planet.resolve().as_posix()


def rebased(scenario: Scenario, scenario_file: Path, target: Path) -> Scenario:
    """The scenario of ``scenario_file`` with its planet named from ``target``'s folder, for
    writing it there (a build's resolved scenario)."""
    return replace(scenario, planet=relative_planet(planet_path(scenario, scenario_file),
                                                    target.parent))
