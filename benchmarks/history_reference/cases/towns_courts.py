"""The towns and courts stage (LW-B4) fed the prototype's arrays.

The stage reads the century's sites and markets (``towns-sites``), the kingdoms and their
final relations, the court each kingdom has after a new house chose (``house-seat``),
the hours to a border (``houses``), and what wars did (LW-B5's boundaries): sacked
capitals and land nobody rules (``wars``), the plundered towns (``plunder``) and the
armies of last century's kingdoms (the ``wars`` list). It owns every array of its
boundary; ``plundered`` and ``why`` gain the town a conqueror stormed and lose the towns
that are new this century. The prototype scars a town once a century, however often it was
harmed, and so does the harm given here.
"""

from collections.abc import Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray

from benchmarks.history_reference.cases import towns_common as common
from benchmarks.history_reference.dumps import Boundary
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.settings import Settings
from map_maker.history.pipeline import courts, towns

OWNS = frozenset({
    "friction", "idx", "standing", "hit", "keep", "struck", "local", "damage", "start.0",
    "start.1", "start.2", "o.got.0", "o.got.1", "o.got.2", "o.got.3", "o.parent.0",
    "o.parent.1", "o.parent.2", "o.steps", "plain_target", "fortune", "capital", "moved_in",
    "scar", "scar_due", "trade_target", "st.town_kingdom", "st.royal", "st.imperial",
    "st.kingdom", "st.empire", "st.got.0", "st.got.1", "st.seat", "ft.fort", "ft.garrison",
    "ft.gate_links", "ft.main_links", "ft.hostile_links", "ft.border_links", "court_target",
    "trade", "court", "actual", "new_cap", "flags", "peak", "level", "plundered", "why",
})


def run(
    reads: Mapping[str, Boundary], settings: Mapping[str, str], year: int
) -> Mapping[str, NDArray[Any]]:
    common.settings_check(settings)
    people, kingdoms, wars = reads["people"], reads["kingdoms"], reads["wars"]
    plunder = reads["plunder"]
    start = reads["start"]
    ground = common.node_ground(start)
    realm = common.realm(people, kingdoms, year, ground.lon, ground.lat)
    sites = common.sites(reads["towns-sites"])
    listed: dict[str, list[list[int]]] = wars.lists().get("wars") or {}
    armies = [
        courts.War(int(by), int(on), courts.WarKind(int(kind)))
        for by, fought in listed.items() for on, kind in fought
    ]
    robbed = plunder["plundered"] & np.isin(sites.node, people["prev.seats"])
    severity = towns.scar_shock(Settings(), common.PrototypeDraws(), sites.node, year)

    def storm(t: int, _: Identity | None) -> float | None:
        return None if robbed[t] else float(1 - np.exp(-severity[t]))

    harm = towns.Harm(
        (wars["flags"] & towns.SACKED) > 0, wars["nobody"], plunder["plundered"],
        plunder["why"], robbed * severity, storm, tuple(armies),
        people["prev_step.own"].astype(np.int64),
    )
    n = realm.count
    plan = towns.CourtPlan(
        reads["house-seat"]["before_cap"].astype(np.int64), reads["houses"]["deep"],
        people["cap_node"].astype(np.int64), (None,) * n,
    )
    got = towns.grow_towns(
        year, Settings(), common.PrototypeDraws(), ground, sites, common.town_table(people),
        realm, common.blocs(reads["relations"]), plan, harm,
    )
    return arrays(got)


def arrays(got: towns.Grown) -> dict[str, NDArray[Any]]:
    """The towns and courts under the dump's names."""
    o, st, ft = got.orders, got.seats, got.forts
    return {
        "friction": got.friction, "idx": got.index, "standing": got.standing, "hit": got.hit,
        "keep": 1 - got.damage, "struck": got.struck, "local": got.local, "damage": got.damage,
        **common.flat("start", got.start), **common.flat("o.got", o.got),
        **common.flat("o.parent", o.parent), "o.steps": np.array(o.steps, dtype=np.int64),
        "plain_target": got.plain_target, "fortune": got.fortune, "capital": got.capital,
        "moved_in": got.moved_in, "scar": got.scar, "scar_due": got.scar_due,
        "trade_target": got.trade_target, "st.town_kingdom": st.town_kingdom,
        "st.royal": st.royal, "st.imperial": st.imperial, "st.kingdom": st.kingdom,
        "st.empire": st.empire, **common.flat("st.got", st.ruled), "st.seat": st.seat,
        "ft.fort": ft.fort, "ft.garrison": ft.garrison, "ft.gate_links": ft.gate_links,
        "ft.main_links": ft.main_links, "ft.hostile_links": ft.hostile_links,
        "ft.border_links": ft.border_links, "court_target": got.court_target,
        "trade": got.trade, "court": got.court, "actual": got.size, "new_cap": got.capital_node,
        "flags": got.flags, "peak": got.peak, "level": o.level, "plundered": got.plundered,
        "why": got.why,
    }
