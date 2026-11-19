"""The final relations of a century (LW-B3) against the prototype's ``relations`` boundary.

Inputs: the kingdoms, their borders and lineage (``kingdoms``), people and the last
century's overlords (``people``), the faith of courts and the zeal of faiths
(``faith-court``) and the houses that fell (``houses``).

The relations hold the risings of LW-B7. The provinces that broke away and their crowns
are enemies (``risings.record_provinces`` from the provinces the merge listed at the
``kingdoms`` boundary); they are all the forced relations of the reference history,
which has no pins, and the case checks them against the prototype's ``forced_now``.
Clients rise (``risings.rise_clients``), which breaks their bond, and strength decides
(``risings.settle_clients``); the case checks the risings and their outcomes against the
prototype's ``revolts``, which lie beside the boundary it writes.

The boundary also holds the faith's ``rel.creed`` and ``rel.zeal`` (inputs here) and the
borders and kingdom arrays of ``step`` that the kingdoms stage made; they are not owned.
"""

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.cases import unions_common as common
from benchmarks.history_reference.dumps import Boundary
from map_maker.history.domain.settings import Settings
from map_maker.history.pipeline import risings
from map_maker.history.pipeline.relations import (
    Borders,
    CourtFaith,
    Forced,
    Standing,
    bonds,
    kingdom_power,
    relate,
)

OWNS = frozenset({
    "bond",
    "rel.power", "rel.lord", "rel.crown", "rel.bloc_power", "rel.members", "rel.empire",
    "rel.code", "rel.league", "rel.friction", "rel.pair_code", "rel.apart",
    "rel.bloc_pairs.a", "rel.bloc_pairs.b", "rel.bloc_pairs.open_km",
    "rel.bloc_pairs.contact", "rel.bloc_pairs.parity", "rel.bloc_pairs.tension",
    "rel.bloc_pairs.rival",
    "step.power", "step.lord", "step.crown", "step.is_empire", "step.code", "step.pair_code",
})


def borders_of(kingdoms: Boundary) -> Borders:
    return Borders(**{
        name: kingdoms[f"bd.{name}"] for name in (
            "a", "b", "length_km", "open_km", "contact", "sea_share", "divide_share",
            "river_share", "thin_share", "hours",
        )
    })


def arrays(bond: NDArray[np.int64] | None, standing: Standing) -> dict[str, NDArray[Any]]:
    """The owned arrays under the prototype's names."""
    blocs = standing.blocs
    rel: dict[str, NDArray[Any]] = {
        "power": standing.power, "lord": standing.lord, "crown": standing.crown,
        "bloc_power": standing.bloc_power, "members": standing.members,
        "empire": standing.empire, "code": standing.code, "league": standing.league,
        "friction": standing.friction, "pair_code": standing.pair_code,
        "apart": standing.apart, "bloc_pairs.a": blocs.a, "bloc_pairs.b": blocs.b,
        "bloc_pairs.open_km": blocs.open_km, "bloc_pairs.contact": blocs.contact,
        "bloc_pairs.parity": blocs.parity, "bloc_pairs.tension": blocs.tension,
        "bloc_pairs.rival": blocs.rival,
    }
    out = {f"rel.{name}": value for name, value in rel.items()}
    out.update({
        "step.power": standing.power, "step.lord": standing.lord, "step.crown": standing.crown,
        "step.is_empire": standing.empire, "step.code": standing.code,
        "step.pair_code": standing.pair_code,
    })
    if bond is not None:
        out["bond"] = bond
    return out


def province_foes(reads: Mapping[str, Boundary], year: int, rules: Settings
                  ) -> tuple[Forced, ...]:
    """The enmities of provinces that broke away, from the provinces the merge listed,
    checked against the prototype's forced relations (it has no pins)."""
    kingdoms, start = reads["kingdoms"], reads["start"]
    unit, _ = common.ground(start)
    lon, lat = common.lonlat(unit)
    hearts = kingdoms["k.seats"].astype(np.int64)
    rows = risings.record_provinces(
        year, rules, common.provinces_listed(kingdoms), common.kingdom_ids(hearts, year, lon, lat),
        common.town_spots(reads["towns-sites"], lon, lat), unit,
    )
    check_foes(rows.foes, reads["houses"])
    return rows.foes


def check_foes(foes: Sequence[Forced], written: Boundary) -> None:
    """The enmities of provinces that broke away against the prototype's forced
    relations, which lie beside its ``houses`` boundary."""
    listed: list[Sequence[Any]] = written.lists().get("forced_now") or []
    theirs = [(int(a), int(b), str(what)) for a, b, what in listed]
    mine = [(f.a, f.b, f.what.value) for f in foes]
    if mine != theirs:
        raise AssertionError(f"Forced relations {mine}, the prototype's {theirs}")


def check_clients(settled: risings.SettledClients, written: Boundary | None) -> None:
    """The clients that rose against the prototype's ``revolts``, when that boundary is
    handed over."""
    if written is None:
        return
    listed: list[dict[str, Any]] = written.lists().get("revolts") or []
    theirs = [(int(v["y"]), int(v["top"]), int(v["x"]), int(v["top_was"]), bool(v["won"]))
              for v in listed]
    mine = [(r.client, r.crown, r.client_before, r.crown_before, r.won)
            for r in settled.risings]
    if mine != theirs:
        raise AssertionError(f"Clients that rose: {mine}, the prototype's {theirs}")


def rules_of(reads: Mapping[str, Boundary], settings: Mapping[str, str]) -> Settings:
    doc: dict[str, Any] = reads["people"].lists().get("faith.doc") or {}
    return common.settings_of(settings, doc.get("defaults", {}))


def clients(reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int
            ) -> tuple[risings.RisenClients, risings.SettledClients]:
    """The final relations with the clients that rose and how strength decided them."""
    people, kingdoms = reads["people"], reads["kingdoms"]
    court, houses = reads["faith-court"], reads["houses"]
    rules = rules_of(reads, settings)
    if rules.division.free_need != 1.0:
        raise ValueError("FREE_NEED other than 1 needs the land disposed to division.")
    count = int(kingdoms["n"])
    power = kingdom_power(kingdoms["k.own"].astype(np.int64), people["people"], count)
    house_falls = houses["house_falls"].astype(np.int64)
    pred, succ = kingdoms["ln.pred"].astype(np.int64), kingdoms["ln.succ"].astype(np.int64)
    bond = bonds(pred, succ, people["prev_step.lord"].astype(np.int64), house_falls, rules)
    forced = province_foes(reads, year, rules)
    faith = CourtFaith(court["creed"].astype(np.int64), court["faith.zeal"])
    unit, radius_km = common.ground(reads["start"])
    risen = risings.rise_clients(
        year, rules, common.PrototypeDraws(), bond=bond, pred=pred, succ=succ,
        crown_before=people["prev_step.crown"].astype(np.int64),
        courts_before=people["cap_node"].astype(np.int64),
        hearts_before=people["prev_step.hearts"].astype(np.int64),
        hearts=kingdoms["k.seats"].astype(np.int64), creed=faith.creed,
        disposed=reads["division"]["prone"].astype(bool), unit=unit, radius_km=radius_km,
    )

    def final(pins: Sequence[Forced]) -> Standing:
        return relate(power, borders_of(kingdoms), rules, bond=risen.bond,
                      house_falls=house_falls, faith=faith, forced=pins)

    return risen, risings.settle_clients(risen.risings, final, forced, rules)


def client_rows(reads: Mapping[str, Boundary], settled: risings.SettledClients, year: int
                ) -> risings.ClientRows:
    """The rows of the clients that rose, with made-up identities of kingdoms."""
    kingdoms = reads["kingdoms"]
    unit, _ = common.ground(reads["start"])
    lon, lat = common.lonlat(unit)
    hearts = kingdoms["k.seats"].astype(np.int64)
    return risings.record_clients(
        year, settled, common.kingdom_ids(hearts, year, lon, lat), hearts, unit,
    )


def run(reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int
        ) -> Mapping[str, NDArray[Any]]:
    risen, settled = clients(reads, settings, year)
    check_clients(settled, reads.get("relations"))
    client_rows(reads, settled, year)  # the rows are written without fault
    return arrays(risen.bond, settled.standing)
