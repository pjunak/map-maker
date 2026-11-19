"""Lines, families, trades and noble households of residents (ADR-0164, LW-D2).

At birth a person is born into a line: a trade, the nobility or the common line, with
the chances of its town in its year of birth. It belongs to one family of that line and
its people, so families recur as long as children are born into them. As an adult it
practises its line's trade with the chance ``TRADE_KEEP``, else a trade drawn with the
chances of its town in the year it came of age, or a common occupation. Noble
households are counted by the town's size and kinds.

The tables are the scenario's ``trades`` and ``notables``; a key left out is the
default below, and ``with_tables`` writes them into the resolved scenario. Holders per
thousand people come in four columns: village, small town, town and city, split by
``classes``. The city column of most trades is the Paris tax roll of 1292 divided by
200 (Gies and Gies, *Life in a Medieval City*, 1969, after Géraud, 1837); the other
columns are declared.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from math import ceil, isfinite
from types import MappingProxyType
from typing import cast

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain import chance
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.persons import (
    CHILD,
    COMMON,
    NOBLE,
    family_numbers,
    name_number,
)
from map_maker.history.domain.record import EntityKind
from map_maker.history.domain.scenario import Json, Scenario, ScenarioError, check_name
from map_maker.history.domain.settings import Persons
from map_maker.history.pipeline.lifetable import LifeTable
from map_maker.history.pipeline.residents import Listing, TownHistory

type B = NDArray[np.bool_]
type I64 = NDArray[np.int64]
type U64 = NDArray[np.uint64]
type F64 = NDArray[np.float64]

NOBLE_SALT = chance.salt("families.noble")
LINE = chance.salt("families.line")
FAMILY = chance.salt("families.family")
KEEP = chance.salt("families.keep")
OWN = chance.salt("families.own")
COMMON_SALT = chance.salt("families.common")

KINDS = ("port", "capital", "stronghold")
CLASSES = ("village", "small_town", "town", "city")
RESERVED = (NOBLE, COMMON, CHILD)  # ids no trade or common occupation may take

_P, _C, _S = "port", "capital", "stronghold"
_ROWS: tuple[tuple[str, tuple[float, float, float, float], dict[str, float], str | None],
             ...] = (
    ("blacksmith", (3.0, 1.5, 0.5, 0.17), {_S: 1.5}, None),
    ("miller", (3.0, 1.0, 0.3, 0.1), {}, None),
    ("carpenter", (1.5, 1.0, 0.6, 0.48), {}, None),
    ("mason", (0.5, 0.5, 0.5, 0.52), {}, None),
    ("plasterer", (0.0, 0.1, 0.15, 0.18), {}, None),
    ("roofer", (0.3, 0.2, 0.15, 0.14), {}, None),
    ("weaver", (2.0, 1.0, 0.6, 0.43), {}, None),
    ("tailor", (0.5, 0.8, 1.0, 0.99), {}, None),
    ("shoemaker", (1.0, 1.5, 1.8, 1.83), {}, None),
    ("tanner", (0.3, 0.3, 0.2, 0.12), {}, None),
    ("furrier", (0.0, 0.3, 0.7, 1.07), {_C: 1.5}, None),
    ("glover", (0.0, 0.05, 0.1, 0.11), {}, None),
    ("saddler", (0.0, 0.2, 0.3, 0.38), {_S: 1.5}, None),
    ("hatter", (0.0, 0.0, 0.2, 0.27), {}, None),
    ("purse_maker", (0.0, 0.0, 0.15, 0.23), {}, None),
    ("scabbard_maker", (0.0, 0.0, 0.15, 0.29), {}, None),
    ("cutler", (0.0, 0.05, 0.1, 0.11), {}, None),
    ("locksmith", (0.0, 0.05, 0.1, 0.14), {}, None),
    ("armourer", (0.0, 0.05, 0.1, 0.1), {_C: 2.0, _S: 3.0}, None),
    ("goldsmith", (0.0, 0.0, 0.3, 0.66), {_C: 2.0}, None),
    ("baker", (1.0, 0.6, 0.4, 0.31), {}, None),
    ("pastrycook", (0.0, 0.2, 0.4, 0.53), {}, None),
    ("butcher", (1.0, 0.7, 0.5, 0.47), {}, None),
    ("fishmonger", (0.0, 0.2, 0.2, 0.21), {_P: 3.0}, None),
    ("brewer", (1.5, 0.6, 0.3, 0.19), {}, None),
    ("wine_seller", (0.0, 0.2, 0.28, 0.28), {}, None),
    ("cook", (1.0, 0.8, 0.7, 0.65), {}, None),
    ("innkeeper", (0.0, 0.3, 0.2, 0.12), {_P: 2.0}, None),
    ("cooper", (0.5, 0.4, 0.35, 0.35), {_P: 1.5}, None),
    ("potter", (1.0, 0.5, 0.2, 0.1), {}, None),
    ("chandler", (0.0, 0.3, 0.35, 0.36), {}, None),
    ("oil_merchant", (0.0, 0.1, 0.15, 0.22), {}, None),
    ("spice_merchant", (0.0, 0.0, 0.1, 0.18), {_C: 1.5}, None),
    ("mercer", (0.0, 0.2, 0.35, 0.35), {_C: 1.5}, None),
    ("merchant", (0.0, 0.3, 0.5, 0.5), {}, None),
    ("old_clothes_dealer", (0.0, 0.2, 0.5, 0.61), {}, None),
    ("wood_seller", (0.3, 0.2, 0.1, 0.11), {}, None),
    ("barber", (0.3, 0.6, 0.75, 0.76), {}, None),
    ("bath_keeper", (0.0, 0.1, 0.13, 0.13), {}, None),
    ("physician", (0.0, 0.0, 0.1, 0.15), {_C: 1.5}, None),
    ("healer", (1.0, 0.3, 0.1, 0.0), {}, None),
    ("scribe", (0.0, 0.05, 0.1, 0.12), {_C: 2.0}, None),
    ("painter", (0.0, 0.0, 0.1, 0.17), {_C: 1.5}, None),
    ("laundress", (0.0, 0.1, 0.15, 0.22), {}, None),
    ("water_carrier", (0.0, 0.0, 0.2, 0.29), {}, None),
    ("porter", (0.0, 0.1, 0.2, 0.21), {}, None),
    ("rope_maker", (0.0, 0.1, 0.13, 0.13), {_P: 3.0}, None),
    ("shipwright", (0.5, 0.5, 0.4, 0.3), {}, _P),
    ("shipmaster", (0.5, 0.5, 0.5, 0.5), {}, _P),
    ("sailor", (8.0, 6.0, 5.0, 5.0), {}, _P),
    ("fisher", (5.0, 3.0, 2.0, 1.0), {}, _P),
)

_COMMON = (("farmer", (0.80, 0.45, 0.15, 0.03)), ("labourer", (0.10, 0.30, 0.45, 0.50)),
           ("servant", (0.10, 0.25, 0.40, 0.47)))

DEFAULT_TRADES: Mapping[str, object] = MappingProxyType({
    "classes": [1000.0, 5000.0, 25000.0],
    "rows": [{"id": name, "per_thousand": list(rates), "kinds": dict(kinds), "only": only}
             for name, rates, kinds, only in _ROWS],
    "common": [{"id": name, "share": list(share)} for name, share in _COMMON],
})
"""Holders per thousand people by class of town, and the shares of common occupations
among the other adults."""

DEFAULT_NOTABLES: Mapping[str, object] = MappingProxyType({
    "village": 0.3, "per_thousand": [0.0, 0.5, 0.3, 0.25], "capital": 3.0, "stronghold": 1.0,
})
"""Noble households: in a village, per thousand people by class, times this in a
capital, and this many more with a stronghold."""


# The tables


@dataclass(frozen=True)
class Trade:
    id: str
    per_thousand: tuple[float, float, float, float]
    kinds: Mapping[str, float]
    only: str | None
    title: Mapping[str, str]


@dataclass(frozen=True)
class Occupation:
    """A common occupation: its share of the adults without a trade, by class."""

    id: str
    share: tuple[float, float, float, float]
    title: Mapping[str, str]


@dataclass(frozen=True)
class Trades:
    classes: tuple[float, float, float]
    rows: tuple[Trade, ...]
    common: tuple[Occupation, ...]


@dataclass(frozen=True)
class Notables:
    village: float
    per_thousand: tuple[float, float, float, float]
    capital: float
    stronghold: float


def _fail(path: str, problem: str) -> ScenarioError:
    return ScenarioError(path, problem)


def _object(value: object, path: str, keys: frozenset[str],
            required: frozenset[str] = frozenset()) -> Mapping[str, object]:
    if not isinstance(value, Mapping):
        raise _fail(path, "expected an object.")
    item = cast(Mapping[str, object], value)
    unknown = sorted(set(item) - keys)
    if unknown:
        raise _fail(f"{path}.{unknown[0]}", "is not a key here.")
    missing = sorted(required - set(item))
    if missing:
        raise _fail(f"{path}.{missing[0]}", "is required.")
    return item


def _list(value: object, path: str) -> Sequence[object]:
    if isinstance(value, str) or not isinstance(value, Sequence):
        raise _fail(path, "expected a list.")
    return cast(Sequence[object], value)


def _number(value: object, path: str) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float) or not isfinite(value):
        raise _fail(path, f"expected a number, not {value!r}.")
    if value < 0:
        raise _fail(path, f"must not be negative, not {value}.")
    return float(value)


def _four(value: object, path: str) -> tuple[float, float, float, float]:
    items = _list(value, path)
    if len(items) != len(CLASSES):
        raise _fail(path, "expected four numbers: village, small town, town and city.")
    a, b, c, d = (_number(item, f"{path}[{n}]") for n, item in enumerate(items))
    return a, b, c, d


def _id(value: object, path: str) -> str:
    if not isinstance(value, str):
        raise _fail(path, "expected an id.")
    try:
        check_name("An id", value)
    except ValueError as error:
        raise _fail(path, str(error)) from None
    if value in RESERVED:
        raise _fail(path, f"{value!r} is the name of a line, not a trade.")
    return value


def _title(value: object, path: str) -> Mapping[str, str]:
    """A title per people, as an office has: keys 'default' or a people's identity."""
    if not isinstance(value, Mapping):
        raise _fail(path, "expected an object.")
    titles: dict[str, str] = {}
    for key, title in cast(Mapping[str, object], value).items():
        if key != "default":
            try:
                if Identity.parse(key).kind != EntityKind.PEOPLE:
                    raise ValueError
            except ValueError:
                raise _fail(f"{path}.{key}", "is 'default' or a people.") from None
        if not isinstance(title, str) or not title.strip():
            raise _fail(f"{path}.{key}", "expected a title.")
        titles[key] = title
    return MappingProxyType(dict(sorted(titles.items())))


def _kind(value: object, path: str) -> str:
    if value not in KINDS:
        raise _fail(path, f"a kind of town is one of {list(KINDS)}, not {value!r}.")
    return cast(str, value)


def _trade(value: object, path: str) -> Trade:
    item = _object(value, path, frozenset({"id", "per_thousand", "kinds", "only", "title"}),
                   frozenset({"id", "per_thousand"}))
    kinds = _object(item.get("kinds", {}), f"{path}.kinds", frozenset(KINDS))
    only = item.get("only")
    return Trade(
        _id(item["id"], f"{path}.id"),
        _four(item["per_thousand"], f"{path}.per_thousand"),
        MappingProxyType({_kind(kind, f"{path}.kinds"): _number(factor, f"{path}.kinds.{kind}")
                          for kind, factor in sorted(kinds.items())}),
        None if only is None else _kind(only, f"{path}.only"),
        _title(item.get("title", {}), f"{path}.title"),
    )


def _occupation(value: object, path: str) -> Occupation:
    item = _object(value, path, frozenset({"id", "share", "title"}), frozenset({"id", "share"}))
    return Occupation(_id(item["id"], f"{path}.id"), _four(item["share"], f"{path}.share"),
                      _title(item.get("title", {}), f"{path}.title"))


def trades_of(value: Mapping[str, Json]) -> Trades:
    """The scenario's ``trades``, with the default of every key it leaves out."""
    item = _object(value, "trades", frozenset({"classes", "rows", "common"}))
    classes = _list(item.get("classes", DEFAULT_TRADES["classes"]), "trades.classes")
    if len(classes) != len(CLASSES) - 1:
        raise _fail("trades.classes", "expected three sizes that part the four classes.")
    low, mid, high = (_number(size, f"trades.classes[{n}]") for n, size in enumerate(classes))
    if not 0 < low < mid < high:
        raise _fail("trades.classes", "the sizes must be positive and rise.")
    rows = tuple(_trade(row, f"trades.rows[{n}]") for n, row in enumerate(
        _list(item.get("rows", DEFAULT_TRADES["rows"]), "trades.rows")))
    common = tuple(_occupation(row, f"trades.common[{n}]") for n, row in enumerate(
        _list(item.get("common", DEFAULT_TRADES["common"]), "trades.common")))
    if not common:
        raise _fail("trades.common", "needs at least one common occupation.")
    seen: dict[str, str] = {}
    for path, name in ((f"trades.rows[{n}].id", row.id) for n, row in enumerate(rows)):
        if name in seen:
            raise _fail(path, f"{name!r} is also at {seen[name]}.")
        seen[name] = path
    for n, row in enumerate(common):
        if row.id in seen:
            raise _fail(f"trades.common[{n}].id", f"{row.id!r} is also at {seen[row.id]}.")
        seen[row.id] = f"trades.common[{n}].id"
    for c, name in enumerate(CLASSES):
        total = sum(row.share[c] for row in common)
        if abs(total - 1) > 1e-9:
            raise _fail("trades.common", f"the shares of a {name} add up to {total:g}, not 1.")
    return Trades((low, mid, high), rows, common)


def notables_of(value: Mapping[str, Json]) -> Notables:
    """The scenario's ``notables``, with the default of every key it leaves out."""
    item = _object(value, "notables", frozenset(DEFAULT_NOTABLES))
    given = {**DEFAULT_NOTABLES, **item}
    return Notables(_number(given["village"], "notables.village"),
                    _four(given["per_thousand"], "notables.per_thousand"),
                    _number(given["capital"], "notables.capital"),
                    _number(given["stronghold"], "notables.stronghold"))


def tables(scenario: Scenario) -> tuple[Trades, Notables]:
    return trades_of(scenario.trades), notables_of(scenario.notables)


def _frozen_json(value: object) -> Json:
    if isinstance(value, Mapping):
        items = cast(Mapping[str, object], value)
        return MappingProxyType({key: _frozen_json(item) for key, item in items.items()})
    if isinstance(value, list | tuple):
        return tuple(_frozen_json(item) for item in cast(Sequence[object], value))
    return cast(Json, value)


def with_tables(scenario: Scenario) -> Scenario:
    """The scenario with its ``trades`` and ``notables`` written in full, every key it
    left out filled with the default, as the resolved scenario holds them."""
    trades, notables = tables(scenario)
    written_trades = {
        "classes": list(trades.classes),
        "rows": [{"id": row.id, "per_thousand": list(row.per_thousand), "kinds": dict(row.kinds),
                  "only": row.only, "title": dict(row.title)} for row in trades.rows],
        "common": [{"id": row.id, "share": list(row.share), "title": dict(row.title)}
                   for row in trades.common],
    }
    written_notables = {"village": notables.village, "per_thousand": list(notables.per_thousand),
                        "capital": notables.capital, "stronghold": notables.stronghold}
    return replace(scenario, trades=cast(Mapping[str, Json], _frozen_json(written_trades)),
                   notables=cast(Mapping[str, Json], _frozen_json(written_notables)))


# The town in a year


def size_class(trades: Trades, size: F64) -> I64:
    """0 village, 1 small town, 2 town, 3 city."""
    return np.searchsorted(np.array(trades.classes), size, side="right").astype(np.int64)


def rates(trades: Trades, size: F64, port: bool, capital: B, stronghold: B) -> F64:
    """Holders per thousand people of every trade (columns) for towns of ``size`` with
    the given kinds (rows)."""
    table = np.array([row.per_thousand for row in trades.rows]).reshape(-1, len(CLASSES))
    out = table[:, size_class(trades, size)].T.copy()
    has = {"port": np.full(len(size), port), "capital": capital, "stronghold": stronghold}
    for x, row in enumerate(trades.rows):
        for kind, factor in row.kinds.items():
            out[has[kind], x] *= factor
        if row.only is not None:
            out[~has[row.only], x] = 0.0
    return out


def households(notables: Notables, trades: Trades, size: F64, capital: B, stronghold: B,
               town: int, seed: int) -> I64:
    """H: noble households of towns of ``size``. A town has the whole part and one
    more when its own draw is under the fraction."""
    c = size_class(trades, size)
    part = np.where(c == 0, notables.village, 0.0)
    part = part + np.array(notables.per_thousand)[c] * size / 1000
    part = part * np.where(capital, notables.capital, 1.0) + np.where(
        stronghold, notables.stronghold, 0.0)
    whole = np.floor(part)
    more = chance.uniform(town, 0, NOBLE_SALT, seed) < part - whole
    return np.where(size > 0, whole + more, 0).astype(np.int64)


@dataclass(frozen=True, eq=False)
class Occupations:
    """Line, family and trade of each listed person. A line is the index of its trade,
    ``noble`` (the number of trades) or ``common`` (one more). A trade is -1 for a
    child, the index of a trade, ``noble``, or ``common`` plus 1 plus the index of a
    common occupation."""

    trades: Trades
    line: I64
    family: U64
    trade: I64
    households: int  # noble households in the list's year

    @property
    def noble(self) -> int:
        return len(self.trades.rows)

    @property
    def common(self) -> int:
        return len(self.trades.rows) + 1

    def line_name(self, code: int) -> str:
        if code == self.noble:
            return NOBLE
        return COMMON if code == self.common else self.trades.rows[code].id

    def trade_name(self, code: int) -> str:
        if code < 0:
            return CHILD
        if code == self.noble:
            return NOBLE
        if code > self.noble:
            return self.trades.common[code - self.common - 1].id
        return self.trades.rows[code].id


def _draw(cumulative: F64, years: I64, u: F64) -> I64:
    """For each person, the number of entries of its year's cumulative chances at or
    under its draw."""
    out = np.zeros(len(u), dtype=np.int64)
    for year in np.unique(years).tolist():
        mine = years == year
        out[mine] = np.searchsorted(cumulative[year], u[mine], side="right")
    return out


def occupations(listing: Listing, trades: Trades, notables: Notables, persons: Persons,
                seed: int) -> Occupations:
    """Lines, families and trades of the persons of a list."""
    town: TownHistory = listing.town
    window = listing.window
    count = len(trades.rows)
    noble, common = count, count + 1
    # The town in every year of the window, as it stands then or next.
    standing = np.maximum(window.standing, 0)
    size = window.size[standing]
    snapshot = window.snapshot
    capital, stronghold = town.capital[snapshot], town.stronghold[snapshot]
    shares = town.shares[snapshot]
    adults = LifeTable.of(persons).adult_share(persons.adult_age)
    per_adult = rates(trades, size, town.port, capital, stronghold) / 1000 / adults
    held = households(notables, trades, size, capital, stronghold, town.key, seed)
    p_noble = np.minimum(0.5, held * persons.noble_people / np.maximum(size, 1e-300))
    p_noble[size <= 0] = 0.0
    lines = np.concatenate([per_adult * (1 - p_noble)[:, None], p_noble[:, None]], axis=1)
    lines = np.concatenate([lines, np.maximum(0.0, 1 - lines.sum(axis=1))[:, None]], axis=1)
    own = np.cumsum(per_adult, axis=1)
    occupations_c = np.cumsum(np.array([row.share for row in trades.common]).T[
        size_class(trades, size)], axis=1)
    # Persons.
    number, people = listing.number, listing.people
    birth = window.index(listing.born)
    u_line = chance.uniform_many(number, 0, LINE, seed)
    line = np.minimum(_draw(np.cumsum(lines, axis=1), birth, u_line), common)
    u_family = chance.uniform_many(number, 0, FAMILY, seed)
    family_j = np.zeros(len(number), dtype=np.int64)
    for n in np.flatnonzero(line == noble).tolist():
        y = int(birth[n])
        h = int(held[y])
        cumulative = np.cumsum(shares[y])
        of = np.minimum(np.searchsorted(cumulative, (np.arange(h) + 0.5) / h, side="right"),
                        len(town.peoples) - 1)
        mine = np.flatnonzero(of == people[n])
        if len(mine):
            family_j[n] = int(mine[int(u_family[n] * len(mine))])
        else:
            line[n] = common
    other = line != noble
    p_line = lines[birth, line]
    families = np.maximum(1, np.round(
        size[birth] * shares[birth, people] * p_line / persons.family_people))
    family_j[other] = np.floor(u_family[other] * families[other]).astype(np.int64)
    line_ids = [row.id for row in trades.rows] + [NOBLE, COMMON]
    line_numbers = np.array([name_number(name) for name in line_ids], dtype=np.uint64)
    people_numbers = np.array([chance.key_number(p.id) for p in town.peoples], dtype=np.uint64)
    family = family_numbers(town.key, people_numbers[people], line_numbers[line], family_j)
    # Trades of adults, by the town in the year each came of age.
    of_age = np.array([ceil(persons.adult_age * p.lifespan) for p in town.peoples])[people]
    adult = listing.age >= of_age
    came_of_age = np.minimum(birth + of_age, len(size) - 1)
    keep = chance.uniform_many(number, 0, KEEP, seed) < persons.trade_keep
    drawn = _draw(own, came_of_age, chance.uniform_many(number, 0, OWN, seed))
    practised = np.where(keep, line, np.where(drawn >= count, common, drawn))
    practised = np.where(line == noble, noble, practised)
    occupation = _draw(occupations_c, came_of_age,
                       chance.uniform_many(number, 0, COMMON_SALT, seed))
    occupation = np.minimum(occupation, len(trades.common) - 1)
    trade = np.where(practised == common, common + 1 + occupation, practised)
    trade = np.where(adult, trade, -1)
    return Occupations(trades, line, family, trade, int(held[-1]))
