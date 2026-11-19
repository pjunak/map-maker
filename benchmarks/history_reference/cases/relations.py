"""The final relations of a century (LW-B3) against the prototype's ``relations`` boundary.

Inputs: the kingdoms, their borders and lineage (``kingdoms``), people and the last
century's overlords (``people``), the faith of courts and the zeal of faiths
(``faith-court``), the houses that fell and the forced relations (``houses``).

Clients that rise are decided by the risings of LW-B7, not built yet. They change
``bond`` (a risen client keeps no overlord) and add a hostile relation between a client
that broke free and its old crown, so they reach every array of ``rel`` and ``step``.
Until LW-B7 exists the risings the prototype listed (``revolts`` of the ``relations``
boundary) stand in for them, applied as the prototype does: break the bond, relate,
make each client that left its crown that crown's enemy, relate again. The stage table
does not hand a case the boundary it writes, so ``compare stage relations`` runs without
them and differs in centuries with risings;
``python -m benchmarks.history_reference.cases.relations HISTORY YEAR`` hands it over.

The boundary also holds the faith's ``rel.creed`` and ``rel.zeal`` (inputs here) and the
borders and kingdom arrays of ``step`` that the kingdoms stage made; they are not owned.
"""

import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.compare import compare_stage
from benchmarks.history_reference.dumps import Boundary, open_dump
from map_maker.history.domain.settings import Settings, SettingValue
from map_maker.history.pipeline.relations import (
    Borders,
    CourtFaith,
    Forced,
    Forcing,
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

# Prototype settings this stage reads, under the names the product gives them too.
_FLAGS = ("PACT_PEACE", "PACT_ALL", "LOYAL", "REVOLT_FOE")
_NUMBERS = ("PACT", "PACT_PEOPLE", "STRIFE", "FREE_NEED", "FAITH_HOLY")


def settings_of(given: Mapping[str, str], faith_defaults: Mapping[str, Any]) -> Settings:
    """The product's settings with the prototype's values for this stage."""
    values: dict[str, SettingValue] = {}
    for name in _FLAGS:
        values[name] = bool(int(float(given[name])))
    for name in _NUMBERS:
        values[name] = float(given[name])
    if "holy" in faith_defaults:  # the scenario's faith defaults win over the environment
        values["FAITH_HOLY"] = float(faith_defaults["holy"])
    return Settings().with_values(values)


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


def risings(reads: Mapping[str, Boundary]) -> list[dict[str, Any]]:
    """The clients that rose, as the prototype listed them beside the boundary this stage
    writes (LW-B7 decides them); none when that boundary is not handed over."""
    written = reads.get("relations")
    if written is None:
        return []
    listed: list[dict[str, Any]] = list(written.lists().get("revolts", []))
    return listed


def run(reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int
        ) -> Mapping[str, NDArray[Any]]:
    people, kingdoms = reads["people"], reads["kingdoms"]
    court, houses = reads["faith-court"], reads["houses"]
    doc: dict[str, Any] = people.lists().get("faith.doc") or {}
    rules = settings_of(settings, doc.get("defaults", {}))
    if rules.division.free_need != 1.0:
        raise ValueError("FREE_NEED other than 1 needs the land disposed to division.")
    count = int(kingdoms["n"])
    power = kingdom_power(kingdoms["k.own"].astype(np.int64), people["people"], count)
    house_falls = houses["house_falls"].astype(np.int64)
    bond = bonds(kingdoms["ln.pred"].astype(np.int64), kingdoms["ln.succ"].astype(np.int64),
                 people["prev_step.lord"].astype(np.int64), house_falls, rules)
    forced = [Forced(int(a), int(b), Forcing(what))
              for a, b, what in houses.lists().get("forced_now", [])]
    rose = risings(reads)
    if bond is not None:  # LW-B7 stand-in: a client that rose keeps no overlord
        for rising in rose:
            bond[int(rising["y"])] = -1
    faith = CourtFaith(court["creed"].astype(np.int64), court["faith.zeal"])

    def final(pins: list[Forced]) -> Standing:
        return relate(power, borders_of(kingdoms), rules, bond=bond, house_falls=house_falls,
                      faith=faith, forced=pins)

    standing = final(forced)
    if rose and rules.unions.revolt_foe:  # a client that broke free is its crown's enemy
        crown = standing.crown
        foes = [Forced(int(v["top"]), int(v["y"]), Forcing.HOSTILE) for v in rose
                if crown[int(v["y"])] != crown[int(v["top"])]]
        if foes:
            standing = final(forced + foes)
    return arrays(bond, standing)


def main(arguments: list[str]) -> int:
    """Compare with the risings of the dump standing in for LW-B7."""
    history, year = Path(arguments[0]), int(arguments[1])
    written = open_dump(history, year).boundary("relations")

    def with_risings(reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int
                     ) -> Mapping[str, NDArray[Any]]:
        return run({**reads, "relations": written}, settings, year)

    # A run handed in directly is held against every array of the boundary: keep ours.
    found = [d for d in compare_stage("relations", history, year, run=with_risings)
             if d.name in OWNS]
    for difference in found:
        print(f"{difference.name}: {difference.what}")
    print("same" if not found else f"{len(found)} differences")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
