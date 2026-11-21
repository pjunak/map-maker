"""The world a history's centuries share (LW-B9): what every rule reads of the ground,
worked out once for a build.

``World.of(ground, scenario)`` reads the planet's mesh and fields and makes the land's
fields and capacity, the hours of walking, travel, freight and rule, the settlement
front, the ground of markets, the plain graph of rule with its barriers, the grounds of
raids, marches, division, borders and faith, and the world as the schedule of troubles
reads it. The settings these read are fixed for a build (``WORLD_SETTINGS``); a scenario
that overrides one is refused. Arrays are read-only and shared: no stage copies them.
The schedule of troubles of a century is drawn by hash when it is asked for, and the
world keeps the ``KEPT_SCHEDULES`` used last.
"""

from dataclasses import dataclass, field
from typing import Any

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.ground import Ground
from map_maker.history.domain.overrides import Override, ScopeKind
from map_maker.history.domain.scenario import FAITH_OWN, Scenario
from map_maker.history.domain.settings import SETTINGS, TRAITS, Settings
from map_maker.history.domain.state import CENTURY_YEARS
from map_maker.history.pipeline import capacity as cap
from map_maker.history.pipeline import (
    division,
    levers,
    markets,
    people,
    potential,
    raids,
    relations,
    spans,
    strongholds,
    travel,
)
from map_maker.history.pipeline import faith as faiths
from map_maker.history.pipeline import troubles as tb
from map_maker.terrain.domain.seeds import stage_seed

type B = NDArray[np.bool_]
type F32 = NDArray[np.float32]
type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

FAITH_OWN_SETTINGS: frozenset[str] = frozenset(f"FAITH_{name.upper()}" for name in FAITH_OWN)
"""The defaults of a faith's own numbers, filled in once when the scenario is read or the
faiths are planned: the world's book of faiths holds them for the build."""
FAITH_PLAN_SETTINGS: frozenset[str] = frozenset({
    "FAITH_COUNT", "FAITH_SCHISMS", "FAITH_FIRST", "FAITH_LAST", "FAITH_SCHISM_FIRST",
    "FAITH_SCHISM_LAST",
})
"""What ``faith.resolve`` reads once to plan the faiths of a scenario that lists none."""
WORLD_SETTINGS: frozenset[str] = frozenset({
    *(name for name, spec in SETTINGS.items() if spec.group == "people"),
    "PORT_RULE_H",  # potential.rule_graph
    "PART_H", "PASS_H",  # strongholds.barriers
    "DRY", "COLD_C", "SEA_H_PER_KM",  # troubles.prepare
    "FAITH",  # the faiths of the world and their ground
    *FAITH_OWN_SETTINGS, *FAITH_PLAN_SETTINGS,
})
"""Settings the world reads once for a build; no override may change them."""
if WORLD_SETTINGS - set(SETTINGS):
    raise RuntimeError(f"Unknown world settings: {sorted(WORLD_SETTINGS - set(SETTINGS))}")

UNIT_TOLERANCE = 1e-12  # the mesh's ``xyz`` are unit vectors within this
KEPT_SCHEDULES = 4  # schedules of troubles the world keeps; others are drawn again


PLACE_SETTINGS: frozenset[str] = frozenset({"DIVISION"})
"""Settings a rule reads per place: an override of one may hold for a circle, a region, a
people or a faith (of the place's people)."""
KINGDOM_SETTINGS: frozenset[str] = frozenset({
    "RISE", "RISE_WINS", "RISE_KM",  # risings.provinces, at a province's heart
    "REVOLT", "REVOLT_KM", "REVOLT_FAITH", "REVOLT_FREE",  # risings.rise_clients
    "ANNEX", "ANNEX_P", "ANNEX_KM", "ANNEX_FREE", "UNION_BREAKS",  # unions.after
    "YIELD", "YIELD_FREE", "YIELD_FAITH",  # marches, by the kingdom taken
})
"""Settings a rule reads per kingdom, at its heart: an override of one may hold for any
scope. A province (a kingdom settled inside a union) has no identity of its own, so a
kingdom scope never reaches its ``RISE`` settings."""
SCOPED_SETTINGS = PLACE_SETTINGS | KINGDOM_SETTINGS


def overrides_of(scenario: Scenario) -> tuple[Override, ...]:
    """Every override of a scenario: its own, then those that lead up to its events, in
    the order of the events. The later entry wins where two of one scope meet."""
    return (*scenario.overrides,
            *(override for event in scenario.events for override in event.lead_up.overrides))


def check_overrides(scenario: Scenario) -> None:
    """Refuse what the step cannot apply: an override of a trait (LW-H1), of a setting of
    ``WORLD_SETTINGS``, or with a scope narrower than the world of a setting no rule
    reads per place or per kingdom (``SCOPED_SETTINGS``)."""
    for number, override in enumerate(overrides_of(scenario)):
        traits = sorted(set(override.values) & set(TRAITS))
        if traits:
            raise ValueError(f"Override {number} sets the traits {traits}; the step applies "
                             "no traits (LW-H1).")
        own = sorted(set(override.values) & FAITH_OWN_SETTINGS)
        if own:
            raise ValueError(f"Override {number} sets {own}: a faith's own numbers are set on "
                             "the faith in the scenario; these settings are only their "
                             "defaults, filled in when the scenario is read.")
        fixed = sorted(set(override.values) & WORLD_SETTINGS)
        if fixed:
            raise ValueError(f"Override {number} sets {fixed}, which the world reads once for a "
                             "build; set them in the scenario's settings instead.")
        kind = override.scope.kind
        if kind is ScopeKind.WORLD:
            continue
        loose = sorted(set(override.values) - SCOPED_SETTINGS)
        if loose:
            raise ValueError(
                f"Override {number} sets {loose} for a {kind}; a rule reads them for the whole "
                f"world only. Settings a rule reads per place or kingdom: "
                f"{sorted(SCOPED_SETTINGS)}.")
        if kind is ScopeKind.KINGDOM and set(override.values) & PLACE_SETTINGS:
            raise ValueError(
                f"Override {number} sets {sorted(set(override.values) & PLACE_SETTINGS)} for a "
                "kingdom; land is disposed to division before the century's kingdoms are "
                "settled, so set it for a circle, a region, a people or a faith.")


def settings_at(scenario: Scenario, year: int) -> Settings:
    """The scenario's settings with every world-wide override active in ``year``, the
    later entry winning: the settings of the century ``year``. Overrides of a narrower
    scope reach the rules that read their settings per place or kingdom (``authored``)."""
    check_overrides(scenario)
    values: dict[str, Any] = {}
    for override in overrides_of(scenario):
        if override.scope.kind is ScopeKind.WORLD and override.active(year):
            values.update(override.values)
    return scenario.settings.with_values(values) if values else scenario.settings


def _frozen[T: np.generic](array: NDArray[T]) -> NDArray[T]:
    """``array``, which the world made or the ground holds, made read-only."""
    array.flags.writeable = False
    return array


@dataclass(frozen=True, eq=False)
class World:
    """What the rules read of the ground, fixed for a build.

    Per mesh node: the unit vector ``xyz``, ``lon`` and ``lat`` in degrees, ``area_km2``
    and the 32-bit unit vectors the prototype's distances were worked out with
    (``unit32``). Per directed mesh link: hours of walking, travel, freight and rule.
    """

    scenario: Scenario
    radius_km: float
    xyz: F64
    lon: F64
    lat: F64
    area_km2: F64
    unit32: F32
    land: B
    receiver: I64
    discharge_m3_s: F64
    fields: cap.LandFields
    capacity: cap.Capacity
    walk_h: F64
    travel_h: F64
    freight_h: F64
    rule_h: F64
    site_bonus: F64
    settlement: people.Settlement
    trade: markets.TradeGround
    plain: potential.RuleGraph
    barriers: strongholds.Barriers
    raid: raids.RaidGround
    march: spans.MarchGround
    river: division.RiverGround
    border: relations.BorderGround
    faith: faiths.FaithGround
    book: faiths.FaithBook
    troubles: tb.TroubleGround
    people_levers: levers.PeopleLevers = field(default_factory=levers.PeopleLevers)
    _schedules: dict[int, tuple[tb.Trouble, ...]] = field(
        default_factory=dict[int, tuple[tb.Trouble, ...]])

    @property
    def size(self) -> int:
        return len(self.xyz)

    @property
    def settings(self) -> Settings:
        """The settings the world was made with: those of ``WORLD_SETTINGS`` hold for every
        century."""
        return self.scenario.settings

    @classmethod
    def of(cls, ground: Ground, scenario: Scenario) -> World:
        check_overrides(scenario)
        mesh = ground.mesh
        xyz = mesh.xyz
        norm = np.linalg.norm(xyz, axis=1)
        if not np.all(np.abs(norm - 1.0) <= UNIT_TOLERANCE):
            raise ValueError("The mesh's xyz must be unit vectors: the identities of places "
                             "read them as they are.")
        settings = scenario.settings
        rules = settings.people
        habitat = cap.LOWLANDERS
        radius_km = mesh.radius_m / 1000.0
        lon = np.degrees(np.arctan2(xyz[:, 1], xyz[:, 0]))
        lat = np.degrees(np.arcsin(np.clip(xyz[:, 2], -1.0, 1.0)))
        unit32 = faiths.unit_vectors(lon, lat)
        land = np.asarray(ground.land, dtype=bool)
        receiver = ground.water.receiver.astype(np.int64)
        discharge = ground.water.discharge_m3_s.astype(np.float64)
        fields = cap.land_fields(ground, rules)
        carrying = cap.capacity(ground, fields, habitat, rules)
        walk_h = travel.walk_hours(ground, fields, habitat, rules)
        travel_h = travel.travel_hours(ground, fields, habitat, rules)
        freight_h = travel.freight_hours(ground, fields, walk_h, habitat, rules)
        rule_h = travel.rule_hours(ground, fields, walk_h, rules)
        bonus = cap.site_bonus(ground, fields)
        settlement = people.settle(ground, carrying, travel_h,
                                   people.homelands(ground, carrying), habitat, rules)
        trade = markets.TradeGround(
            mesh.ptr, mesh.nbr, walk_h, freight_h, carrying.habitable, bonus, land,
            travel.sailable(ground, fields, habitat.seafaring_km), lon, lat,
        )
        plain = potential.rule_graph(mesh.ptr, mesh.nbr, rule_h, travel_h, settings.kingdoms)
        barriers = strongholds.barriers(mesh.ptr, mesh.nbr, walk_h, rule_h, travel_h, plain,
                                        land, receiver, discharge, settings)
        return cls(
            scenario=scenario, radius_km=radius_km, xyz=_frozen(xyz), lon=_frozen(lon),
            lat=_frozen(lat), area_km2=_frozen(mesh.area_m2 / 1e6), unit32=_frozen(unit32),
            land=_frozen(land), receiver=_frozen(receiver), discharge_m3_s=_frozen(discharge),
            fields=fields, capacity=carrying, walk_h=_frozen(walk_h),
            travel_h=_frozen(travel_h), freight_h=_frozen(freight_h), rule_h=_frozen(rule_h),
            site_bonus=_frozen(bonus), settlement=settlement, trade=trade, plain=plain,
            barriers=barriers,
            raid=raids.RaidGround.of(plain, barriers, land, unit32, radius_km),
            march=spans.MarchGround(radius_km, xyz, plain.ptr, plain.nbr, barriers.march_h,
                                    barriers.extra, barriers.kind, land, discharge),
            river=division.RiverGround(radius_km, unit32.astype(np.float64), discharge),
            border=relations.border_ground(ground),
            faith=faiths.FaithGround(plain, unit32, radius_km),
            book=faiths.FaithBook.of(scenario.faiths),
            troubles=tb.prepare(ground, fields, carrying, walk_h, habitat, settings),
            people_levers=levers.people_levers(scenario.events, scenario.regions, xyz, radius_km,
                                               scenario.calendar.days_per_year),
        )

    def schedule(self, year: int) -> tuple[tb.Trouble, ...]:
        """The troubles that begin in the century ``year`` (none when the schedule is
        off), drawn by hash with the settings of that century. The world keeps the
        ``KEPT_SCHEDULES`` schedules used last, whatever their years, so the one asked for
        is never the one let go."""
        drawn = self._schedules.pop(year, None)
        if drawn is None:
            settings = settings_at(self.scenario, year)
            seed = stage_seed(self.scenario.seed, tb.STAGE)
            drawn = tb.century(self.troubles, settings, seed, year)
        self._schedules[year] = drawn  # the one used last stands last
        while len(self._schedules) > KEPT_SCHEDULES:
            del self._schedules[next(iter(self._schedules))]
        return drawn

    def acting(self, year: int) -> tuple[tb.Trouble, ...]:
        """The troubles that may change people in the century ``year``: those of every
        century from the first whose spells can still act in it."""
        first = self.scenario.span.first
        found: list[tb.Trouble] = []
        for c in range(first, year + CENTURY_YEARS, CENTURY_YEARS):
            longest = settings_at(self.scenario, c).troubles.lean_years[1]
            reach = longest + tb.SET_IN_YEARS + tb.LIFT_YEARS
            if c <= year - CENTURY_YEARS - reach:
                continue
            found += (t for t in self.schedule(c) if t.acts(year - CENTURY_YEARS, year))
        return tuple(found)

