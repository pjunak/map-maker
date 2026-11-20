# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false
"""The prototype's carried state as a product snapshot (LW-B9a).

``snapshot_of(boundary, start, year)`` reads the carried state the prototype holds at a
boundary of a dumped century, ``people`` (as the century received it) or ``carry`` (as
it hands it on), and writes it as the product's snapshot of ``year``. What the prototype
does not carry the product's way is made up:

- kingdom identities from the hearts and the year, town identities from the places and
  founding years; they name participants of rows, and the facts of state hold last
  century's towns by them, so the century comparison hands in the world's positions
  (the dump's float32 unit vectors put a town near a cell's edge in another cell);
- a house's identity is its number in the prototype's list of houses, as the houses
  case numbers them;
- the land of a union is the kingdoms whose land its mask covers (``unions.live_land.*``);
- the prototype carries no leagues: every kingdom stands in none.

Columns the prototype does not carry (what happened in a century: a town's flags, a
kingdom's court moved in) are left out, so the century comparison holds only carried
columns.
"""

from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.cases import faith_common, unions_common
from benchmarks.history_reference.cases import towns_common as common
from benchmarks.history_reference.dumps import Boundary
from map_maker.history.domain.ids import Identity, cell_of, generated, key_number
from map_maker.history.domain.state import Column, Snapshot
from map_maker.history.pipeline import (
    courts,
    division,
    faith,
    houses,
    kingdoms,
    lineage,
    people,
    relations,
    strongholds,
    towns,
    unions,
)
from map_maker.history.pipeline import town_records as rows

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

# Made up for the comparison: identities, and the leagues the prototype does not carry.
MADE_UP: frozenset[Column[Any]] = frozenset({
    lineage.IDENTITY, houses.HOUSE, towns.IDENTITY, relations.LEAGUE,
})


def kingdom_ids(hearts: I64, year: int, lon: F64, lat: F64) -> tuple[Identity, ...]:
    """Made-up identities of the kingdoms with these hearts."""
    return tuple(generated("kingdom", year, cell_of(float(lon[h]), float(lat[h])), i)
                 for i, h in enumerate(hearts.tolist()))


def snapshot_of(boundary: Boundary, start: Boundary, year: int,
                lonlat: tuple[F64, F64] | None = None) -> Snapshot:
    """The prototype's carried state at ``boundary`` as the product's snapshot of
    ``year``. ``lonlat`` are the positions the identities are made from: the world's,
    as the product makes them; by default the dump's."""
    lon, lat = common.lonlat(start) if lonlat is None else lonlat
    own = boundary["prev_step.own"].astype(np.int64)
    hearts = boundary["prev_step.hearts"].astype(np.int64)
    count = int(boundary["prev_step.n"])
    if len(hearts) != count:
        raise ValueError(f"The boundary holds {len(hearts)} hearts for {count} kingdoms.")
    values: dict[Column[Any], NDArray[Any]] = {
        people.PEOPLE: boundary["before_people"].astype(np.float64),
        division.DIVIDED: boundary["water_was"].astype(bool),
        kingdoms.KINGDOM_OF: own.astype(np.int32),
        lineage.EVER_RULED: boundary["ever"].astype(bool),
        kingdoms.HEART: hearts,
        lineage.IDENTITY: np.array([key_number(i) for i in kingdom_ids(hearts, year, lon, lat)],
                                   dtype=np.uint64),
        relations.POWER: boundary["prev_step.power"].astype(np.float64),
        relations.LORD: boundary["prev_step.lord"].astype(np.int64),
        relations.CROWN: boundary["prev_step.crown"].astype(np.int64),
        relations.EMPIRE: boundary["prev_step.is_empire"].astype(bool),
        relations.CODE: boundary["prev_step.code"].astype(np.int8).reshape(count, count),
        relations.LEAGUE: np.full(count, -1, dtype=np.int64),
        courts.CAPITAL: boundary["cap_node"].astype(np.int64),
        unions.HELD: boundary["unions.held"].astype(np.int32),
        faith.CREED: boundary["creed_prev"].astype(np.int16),
    }
    values.update(_houses(boundary))
    values.update(_towns(boundary, lon, lat))
    values.update(common.deserted(boundary).columns())
    values.update(strongholds.Strongholds(
        boundary["castles.node"].astype(np.int64), boundary["castles.kind"].astype(np.int8),
        boundary["castles.hours"].astype(np.float64), boundary["castles.built"].astype(np.int32),
        boundary["castles.used"].astype(np.int32),
    ).columns())
    doc = faith_common.document(boundary)
    book = faith.FaithBook.of(faith_common.faiths_of(doc))
    values.update(faith_common.state_of(boundary, book).columns())
    values.update(unions_common.union_table(boundary, own, year).columns())
    return Snapshot.of(year, values)


def _houses(boundary: Boundary) -> dict[Column[Any], NDArray[Any]]:
    """Each kingdom's house, numbered by its place in the prototype's list."""
    table = common.house_table(boundary)
    if table is None:
        return {}
    return table.columns()


def _towns(boundary: Boundary, lon: F64, lat: F64) -> dict[Column[Any], NDArray[Any]]:
    """The towns the prototype carries, with identities from their places and years."""
    table = common.town_table(boundary)
    ids = [rows.town_identity(float(lon[n]), float(lat[n]), int(y))
           for n, y in zip(table.node.tolist(), table.founded.tolist(), strict=True)]
    return {
        towns.NODE: table.node, towns.FOUNDED: table.founded,
        towns.IDENTITY: np.array([key_number(i) for i in ids], dtype=np.uint64),
        towns.SIZE: table.size, towns.PEAK: table.peak, towns.TRADE: table.trade,
        towns.COURT: table.court, towns.SERVED: table.served, towns.STANDING: table.standing,
        towns.FORTUNE_OF: table.fortune, towns.SCAR_OF: table.scar,
        towns.SCAR_DUE: table.scar_due, towns.GOT: table.got,
    }
