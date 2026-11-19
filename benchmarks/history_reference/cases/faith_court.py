"""Faith at court (LW-B6) fed the prototype's arrays.

Faiths are founded in the century (in the town nearest the place the document gives, or
for a faith with no place in a great town) and every court takes its faith. Inputs: the
faith state and last century's creeds as the century received them (``people``), the
century's towns and the people each serves (``towns-sites``), and the kingdoms with
their lineage and the crowns of the plain relations (``kingdoms``). The case also writes
the stage's rows and checks them against its arrays (one entity per faith founded; one
``court_converted`` per court that goes on and changed its faith); the comparison does
not read rows.

The boundary also holds ``faith.self_rule``, the flag the product dropped (land disposed
to division comes from river towns); it is not owned.
"""

from collections.abc import Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.cases import faith_common as common
from benchmarks.history_reference.dumps import Boundary
from map_maker.history.domain.ids import Identity, cell_of, generated
from map_maker.history.domain.record import EventKind
from map_maker.history.pipeline import faith
from map_maker.history.pipeline import town_records as rows

OWNS = frozenset({
    "creed", "born", "share", "faith.belief", "faith.parent", "faith.holy_faith",
    "faith.holy_node", "faith.seat_node", "faith.seat_faith", "faith.seat_since",
    "faith.high_node", "faith.high_faith", "faith.high_since", "faith.turned", "faith.bowed",
    "faith.split", "faith.zeal", "faith.mission", "faith.convert", "faith.lord_turns",
})


def kingdom_ids(ground: faith.FaithGround, hearts: NDArray[np.int64],
                year: int) -> tuple[Identity, ...]:
    """Made-up kingdom identities from the hearts: they only name participants."""
    out: list[Identity] = []
    for i, heart in enumerate(hearts.tolist()):
        lon, lat = ground.position(int(heart))
        out.append(generated("kingdom", year, cell_of(lon, lat), i))
    return tuple(out)


def town_ids(ground: faith.FaithGround, towns: NDArray[np.int64],
             founded: NDArray[Any]) -> tuple[Identity, ...]:
    return tuple(rows.town_identity(*ground.position(int(node)), int(year))
                 for node, year in zip(towns.tolist(), founded.tolist(), strict=True))


def run(
    reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int
) -> Mapping[str, NDArray[Any]]:
    people, sites, kingdoms = reads["people"], reads["towns-sites"], reads["kingdoms"]
    doc = common.document(people)
    rules = common.settings_of(doc)
    book = faith.FaithBook.of(common.faiths_of(doc))
    ground = common.ground(reads["start"])
    draws = common.PrototypeDraws(int(doc["defaults"]["seed"]))
    before = common.state_of(people, book)
    realm = faith.Realm(*(kingdoms[name].astype(np.int64)
                          for name in ("k.own", "k.seats", "ln.pred", "rel.crown")))
    creed_before = people["creed_prev"].astype(np.int64)
    towns = sites["seats"].astype(np.int64)
    got = faith.faith_court(
        year, rules, book, draws, ground, before, towns, sites["b.served_all"].astype(np.float64),
        realm, people["people"].astype(np.float64), creed_before,
    )
    record = faith.court_record(
        year, book, ground, before, got, realm, creed_before,
        kingdom_ids(ground, realm.hearts, year), towns, town_ids(ground, towns, sites["founded"]),
    )
    check_rows(record, got, realm.pred, creed_before)
    return arrays(got, book)


def check_rows(record: faith.Record, got: faith.CourtFaiths, pred: NDArray[np.int64],
               creed_before: NDArray[np.int64] | None) -> None:
    """One entity per faith founded; one ``court_converted`` per court that goes on and
    changed its faith."""
    changed = sum(
        1 for y in range(len(pred))
        if pred[y] >= 0 and creed_before is not None and len(creed_before) and got.creed[y] > 0
        and got.creed[y] != creed_before[pred[y]]
    )
    converted = sum(1 for e in record.events if e.kind is EventKind.COURT_CONVERTED)
    if len(record.entities) != len(got.founded) or converted != changed:
        raise AssertionError(f"Rows differ from the arrays: {len(record.entities)} faiths for "
                             f"{len(got.founded)} founded, {converted} conversions for {changed}")


def arrays(got: faith.CourtFaiths, book: faith.FaithBook) -> dict[str, NDArray[Any]]:
    """The faith of courts under the dump's names."""
    return {
        "creed": got.creed, "born": np.array(got.founded, dtype=np.int64).reshape(-1, 2),
        "share": got.share, "faith.turned": np.array(int(got.turned.sum())),
        "faith.bowed": np.array(int(got.bowed.sum())), "faith.split": np.array(got.split),
        **common.state_arrays(got.state, book), **common.book_arrays(book),
    }
