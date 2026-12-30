"""The settings of the history's rules, as typed groups with their defaults (ADR-0159).

Every setting has a name in capitals, the prototype's name, unique over all groups; a
scenario sets it in ``settings`` under its group, and an override sets it by name
alone. The defaults are the prototype's with the recommended values of the reference
history in their place (``docs/strategy/living-world/rules.md``). Nothing here reads
the environment.

A setting is a share (0 to 1), an amount (0 or more), a count (a whole number, 0 or
more), a flag, a band (two numbers, the first no larger), or one of named choices.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, replace
from enum import StrEnum
from math import isfinite
from types import MappingProxyType
from typing import Annotated, Any, cast, get_args, get_origin, get_type_hints


@dataclass(frozen=True)
class Bounds:
    low: float
    high: float | None = None


Share = Annotated[float, Bounds(0.0, 1.0)]
Amount = Annotated[float, Bounds(0.0)]
Times = Annotated[float, Bounds(1.0)]  # a factor of at least one
Logs = Annotated[float, Bounds(0.0, 10.0)]  # a loss as -ln(what is left)
Count = Annotated[int, Bounds(0)]
Days = Annotated[int, Bounds(1)]
Band = Annotated[tuple[float, float], Bounds(0.0)]
ShareBand = Annotated[tuple[float, float], Bounds(0.0, 1.0)]

type SettingValue = float | int | bool | str | tuple[float, float]


class RaidShare(StrEnum):
    """How a kingdom's raids are shared among its neighbours."""

    LENGTH = "length"
    PEOPLE = "people"


class Disposition(StrEnum):
    """Whether land is disposed to division: as its river towns make it, or set by hand
    (an override in a circle or a region, LW-E1)."""

    RIVERS = "rivers"
    DIVIDED = "divided"
    UNITED = "united"


class Kind(StrEnum):
    SHARE = "share"
    AMOUNT = "amount"
    COUNT = "count"
    FLAG = "flag"
    BAND = "band"
    CHOICE = "choice"


@dataclass(frozen=True)
class People:
    """People of a place: settlement, growth and travel (LW-B1)."""

    start_share: Annotated[Share, "share of the land's capacity settlers arrive with"] = 0.02
    core_share: Annotated[Share, "share of capacity filled in the homelands at year 0"] = 0.3
    walk_km_h: Annotated[Amount, "walking pace (km/h) the speed of spread is quoted against"] = 5.0
    river_boat_m3_s: Annotated[Amount, "discharge (m3/s) from which a river carries boats"] = 100.0
    freight_river: Annotated[Amount, "freight on a river, as a share of cart hours"] = 0.25
    freight_sea_h_per_km: Annotated[Amount, "freight hours per km by ship"] = 0.02
    freight_port_h: Annotated[Amount, "freight hours to load and unload at a port"] = 4.0
    stream_m3_s: Annotated[Amount, "discharge (m3/s) from which a river has a belt of irrigable "
                                   "land"] = 30.0
    die_back_years: Annotated[Amount, "years in which people above the land's capacity fall "
                                      "to it"] = 25.0
    recovery: Annotated[Share, "growth a year of land refilling to the people it held "
                               "before"] = 0.02


@dataclass(frozen=True)
class Troubles:
    """The schedule of pestilences, droughts and cold spells (LW-B1)."""

    schedule: Annotated[bool, "generate the schedule; false leaves only authored troubles"] = True
    troubles: Annotated[Amount, "times every rate of troubles; 0 none"] = 1.0
    lean_per_century: Annotated[Amount, "droughts and cold spells a century"] = 12.0
    pest_per_century: Annotated[Amount, "pestilences a century"] = 3.0
    dry: Annotated[Share, "share of the water a full drought leaves"] = 0.65
    cold_c: Annotated[Amount, "degrees a full cold spell takes from summer and year"] = 2.0
    lean_km: Annotated[Band, "radius (km) of a drought or cold spell"] = (600.0, 3000.0)
    lean_years: Annotated[Band, "years a drought or cold spell lasts"] = (50.0, 220.0)
    lean_strength: Annotated[Band, "strength of a drought or cold spell against a "
                                   "full one"] = (0.6, 1.5)
    pest_hours: Annotated[Band, "freight hours a pestilence travels"] = (150.0, 2000.0)
    pest_deaths: Annotated[ShareBand, "share of the people a pestilence kills"] = (0.15, 0.5)
    sea_h_per_km: Annotated[Amount, "hours per km a pestilence travels by ship"] = 0.06


@dataclass(frozen=True)
class Kingdoms:
    """Seats, land and falls of kingdoms, settled anew each century (LW-B2)."""

    range_p: Annotated[Amount, "hours of the potential that slows rule in thin land"] = 15.0
    range_k: Annotated[Amount, "hours of the potential that ranks seats"] = 100.0
    site: Annotated[Amount, "power of the site bonus in the rank of a seat"] = 2.0
    need_k: Annotated[Amount, "people a royal seat needs within REACH_K hours of rule"] = 300_000.0
    reach_k: Annotated[Amount, "hours of rule within which a seat counts its people"] = 140.0
    seat_need: Annotated[Amount, "people a seat needs instead of NEED_K; 0: NEED_K"] = 0.0
    thin: Annotated[Amount, "potential (people per km2) under which rule is slowed"] = 20.0
    power: Annotated[Amount, "rule is slowed by (THIN / potential) to this power"] = 1.0
    far: Annotated[Amount, "weighted reaches from every seat beyond which land is nobody's"] = 6.0
    depth: Annotated[Share, "share of a reach a seat wants to stand inside its borders"] = 0.35
    seat_dense: Annotated[Amount, "seats stand closer in full land: the spacing is the reach times "
                                  "(SEAT_U0 / potential) to this power; 0: one spacing"] = 2.0
    seat_u0: Annotated[Amount, "potential (people per km2) at which seats stand a reach "
                               "apart"] = 16.0
    seat_min: Annotated[Share, "least spacing of seats, as a share of the reach"] = 0.3
    port_rule_h: Annotated[Amount, "hours of rule a landing costs"] = 12.0
    least: Annotated[Amount, "potential (people per km2) below which nobody rules"] = 0.5
    fall: Annotated[Share, "share of the people of its land a kingdom lost in the century "
                           "it ended"] = 0.15
    cascade: Annotated[Count, "rounds in which a bloc presses with the weight of all its "
                              "kingdoms"] = 1


@dataclass(frozen=True)
class Division:
    """Land disposed to division by river towns (LW-B8)."""

    water_q: Annotated[Amount, "discharge (m3/s) from which a river carries boats"] = 300.0
    water_km: Annotated[Amount, "km around a town within which river towns count"] = 150.0
    water_people: Annotated[Amount, "people in river towns around a town from which its land is "
                                    "disposed to division"] = 80_000.0
    water_town: Annotated[Amount, "people from which a river town counts"] = 2000.0
    water_keep: Annotated[bool, "land once disposed to division stays so"] = True
    water_from: Annotated[Count, "year from which towns on the rivers govern themselves"] = 0
    free_need: Annotated[Times, "how many times harder an overlord presses on a kingdom whose "
                                 "heart lies in land disposed to division"] = 1.0
    division: Annotated[Disposition, "land disposed to division as its river towns make it, or "
                                     "set divided or united"] = Disposition.RIVERS


@dataclass(frozen=True)
class Relations:
    """Borders, overlords and clients, rivals, allies and leagues (LW-B3)."""

    thin_border: Annotated[Amount, "potential (people per km2) under which a border is a natural "
                                   "one"] = 5.0
    rough_m: Annotated[Amount, "relief (m) on a divide that makes it a natural border"] = 150.0
    river_m3_s: Annotated[Amount, "discharge (m3/s) of a river that is a natural border"] = 300.0
    open_km: Annotated[Amount, "km of open border that let a neighbour press with its whole "
                               "weight"] = 60.0
    client: Annotated[Times, "times a kingdom's people a neighbour presses with to be its "
                             "overlord"] = 2.0
    keep: Annotated[Amount, "share of CLIENT down to which an overlord keeps a client"] = 0.6
    switch: Annotated[Amount, "times harder another must press to take a client"] = 1.5
    loyal: Annotated[bool, "an overlord keeps his clients (KEEP, SWITCH) while his house "
                           "stands"] = True
    peer: Annotated[Share, "ratio of people within which blocs are peers"] = 0.5
    reach_e: Annotated[Amount, "hours of rule from a crown to the seat of a client"] = 900.0
    empire_people: Annotated[Amount, "people of a bloc that is an empire"] = 8e6
    empire_realms: Annotated[Count, "kingdoms of a bloc that is an empire"] = 3
    pact: Annotated[Amount, "neighbours an overlord would take stand together if PACT times their "
                            "joined weight resists him; 0: no leagues"] = 1.0
    pact_people: Annotated[Amount, "people under which a kingdom joins a league"] = 1.5e6
    pact_peace: Annotated[bool, "members of a league are never rivals"] = True
    pact_all: Annotated[bool, "every cluster of small neighbours is a league, whoever "
                              "presses them"] = True
    friction_same: Annotated[Share, "trade between towns of one kingdom"] = 1.0
    friction_bloc: Annotated[Share, "trade between towns of one bloc"] = 0.8
    friction_allied: Annotated[Share, "trade between towns of allies"] = 0.7
    friction_neutral: Annotated[Share, "trade between towns of neutral kingdoms"] = 0.5
    friction_hostile: Annotated[Share, "trade between towns of enemies"] = 0.2
    lawless: Annotated[Share, "trade in land nobody rules"] = 0.2
    gate_slack: Annotated[Amount, "ways up to this many times the cheapest between two rival seats "
                                  "are guarded"] = 1.3
    garrison: Annotated[Share, "share of a kingdom's people in its border fortresses"] = 0.001
    holy_least: Annotated[Times, "times a kingdom's people a court presses with to subject it, "
                                  "even in a holy war"] = 1.2
    press_h: Annotated[Amount, "hours of rule a rival bloc twice as heavy takes across an open "
                               "border"] = 30.0


@dataclass(frozen=True)
class Towns:
    """Towns, courts, capitals, houses and fortune (LW-B4)."""

    lag_up: Annotated[Amount, "years in which a town grows to the size its place calls for"] = 80.0
    lag_down: Annotated[Amount, "years in which a town shrinks to the size its place calls "
                                "for"] = 60.0
    court_share: Annotated[Share, "share of the people a court brings to its town"] = 0.5
    seat_in: Annotated[Amount, "years in which a court's people come"] = 300.0
    seat_out: Annotated[Amount, "years in which a court's people leave"] = 150.0
    seat_pull: Annotated[Amount, "pull in trade a court gives its town"] = 1.2
    standing_keep: Annotated[Share, "share of its standing a town keeps each century after the "
                                    "court left"] = 0.4
    court_damage: Annotated[Share, "share of its place among towns a former capital loses a "
                                   "century"] = 0.3
    seat_hold: Annotated[Amount, "a capital stays until another town well inside is this many "
                                 "times its size"] = 3.0
    capital_stays: Annotated[bool, "a capital stays while it lies in its kingdom"] = True
    old_seat: Annotated[Share, "least standing of an old seat a kingdom without a capital takes; "
                               "0: none"] = 0.3
    house_years: Annotated[Amount, "median years a ruling house lasts"] = 170.0
    house_spread: Annotated[Amount, "spread of the lognormal of a house's years"] = 0.65
    home_stay: Annotated[Amount, "weight of the sitting capital when a new house chooses its "
                                 "seat"] = 0.5
    strife: Annotated[Share, "share of its people a kingdom counts for in the century its house "
                             "fell"] = 1.0
    house_fresh: Annotated[Share, "a new house does not sit in a former capital of this standing "
                                  "or more; 0: off"] = 0.01
    calamity: Annotated[Share, "chance a town and century of a calamity of its own"] = 0.10
    calamity_loss: Annotated[ShareBand, "share of its people a calamity takes"] = (0.2, 0.5)
    fortune_keep: Annotated[Share, "share of a town's fortune (in logs) kept over a century"] = 0.6
    fortune_turn: Annotated[Amount, "size of a century's turn of fortune (in logs)"] = 0.33
    marked: Annotated[Amount, "a turn this many times the usual is a boom or a bust"] = 1.5


@dataclass(frozen=True)
class Wars:
    """Conquest, plunder, kingdoms that yield and conquerors who move in (LW-B5)."""

    war_march: Annotated[Amount, "chance of plunder of a town of 20,000 on an army's march"] = 1.0
    war_land: Annotated[Amount, "chance of plunder of a town of 20,000 in land that changed "
                                "hands"] = 0.2
    war_capital: Annotated[Share, "a sitting capital is this much less likely to be "
                                  "plundered"] = 0.3
    war_scar_lo: Annotated[Logs, "least lasting loss (in logs) of a plundered town's trade"] = 0.1
    war_scar_hi: Annotated[Logs, "most lasting loss (in logs) of a plundered town's trade"] = 0.55
    war_scar_keep: Annotated[Share, "share of the loss left a century on"] = 0.95
    war_blow: Annotated[bool, "a plunder also takes people at once, as a calamity"] = False
    war_scar_now: Annotated[Share, "share of the loss in the century of the plunder"] = 0.5
    war_scar_later: Annotated[Share, "share of the loss still to come in each century after"] = 0.6
    war_exposure: Annotated[Amount, "spread of the lognormal part of the chance that belongs to "
                                    "the town"] = 1.2
    war_size: Annotated[Amount, "the chance grows with the town's people to this power"] = 0.75
    war_damage: Annotated[Share, "share of its place among towns a plundered town loses"] = 0.0
    sack: Annotated[Share, "share of its people a sacked capital loses"] = 0.35
    sack_damage: Annotated[Share, "share of its place among towns a sacked town loses"] = 0.5
    yield_: Annotated[Amount, "a kingdom taken by a crown with this many times its people yields; "
                              "0: off"] = 2.0
    yield_free: Annotated[bool, "a kingdom whose heart lies in land disposed to division yields on "
                                "terms"] = True
    yield_faith: Annotated[bool, "no kingdom yields to a court of another faith"] = True
    holy_land: Annotated[Amount, "plunder in land taken by a crown of another faith, against any "
                                 "conquered land"] = 1.0
    part_force: Annotated[bool, "a partition is a war only for the parts a rival or a neighbour "
                                "took"] = True
    move_in: Annotated[Amount, "a conqueror moves his court into the largest town he took if its "
                               "trade is this many times his capital's; 0: never"] = 0.5
    move_capital: Annotated[bool, "a conqueror moves only into the capital he took"] = False
    move_sack: Annotated[bool, "the town a conqueror moves into was stormed and plundered"] = True
    unrest: Annotated[Share, "chance a century that a town of 20,000 far from its court is "
                             "plundered in unrest; 0: off"] = 0.2
    unrest_lord: Annotated[Share, "the same for a client's town far from its overlord, as a share "
                                  "of UNREST"] = 0.0
    unrest_km: Annotated[Band, "km from the court: peace within the first, none "
                               "beyond the second"] = (400.0, 600.0)


@dataclass(frozen=True)
class Raids:
    """Raids along ways, strongholds and prizes (LW-B5)."""

    war_raid: Annotated[Share, "chance of a raid at the border"] = 0.24
    war_reach: Annotated[Amount, "hours a raid reaches"] = 85.0
    fort_hold: Annotated[Share, "chance a stronghold holds against the raids of a century"] = 0.5
    war_forts: Annotated[bool, "strongholds other than the capital stand in a raid's way"] = True
    war_gates: Annotated[bool, "the first town on a rival's way is a stronghold"] = True
    war_side: Annotated[Amount, "an hour off the way counts as this many along it"] = 1.5
    route_raid: Annotated[Share, "chance of plunder of a town of 20,000 on a raid's way"] = 0.5
    route_reach: Annotated[Amount, "hours a raid reaches off its way; 0: a third of the "
                                   "median way"] = 60.0
    hold_site: Annotated[Share, "chance a stronghold behind a barrier holds"] = 0.6
    hold_open: Annotated[Share, "chance a stronghold in an open border town holds"] = 0.4
    side_km: Annotated[Amount, "km a raid reaches off its way"] = 50.0
    site_town_km: Annotated[Amount, "km within which a town is a stronghold's town"] = 15.0
    site_barrier: Annotated[Amount, "hours a barrier must add to be worth standing behind"] = 5.0
    fort_abandon: Annotated[Count, "centuries without a raid after which a stronghold is a ruin; "
                                   "0: none is kept"] = 3
    fort_none: Annotated[bool, "no stronghold stops a raid or falls to it"] = False
    raid_neutral: Annotated[Share, "chance a century that a neighbour that is no rival raids"] = 0.9
    raid_match: Annotated[Amount, "a raid is made with (raider's people / the raided's) to this "
                                  "power; 0: off"] = 1.0
    raid_people: Annotated[Amount, "people under which a kingdom raids that much less often; 0: "
                                   "off"] = 2_100_000.0
    raid_rival: Annotated[Share, "chance a century that a rival raids"] = 1.0
    raid_host: Annotated[Amount, "people for whom a kingdom sends one raid a century; 0: a raid "
                                 "for every border"] = 3_000_000.0
    raid_way_km: Annotated[Amount, "km between the ways of two raids over one border; 0: any "
                                   "two links"] = 150.0
    raid_most: Annotated[Count, "most raids over one border in a century"] = 12
    raid_share: Annotated[RaidShare, "a kingdom's raids are shared among its neighbours by border "
                                     "length or people"] = RaidShare.LENGTH
    raid_deep: Annotated[bool, "raids a border has no room for take more towns instead"] = True
    prize_capital: Annotated[Amount, "a capital's worth as a prize, against a town of its "
                                     "size"] = 0.01
    fort_all: Annotated[bool, "a kingdom stands against every neighbour outside its bloc"] = True
    fort_way_km: Annotated[Amount, "km within which a stronghold defends a way"] = 20.0
    pass_h: Annotated[Amount, "hours a divide's link must add to be part of a barrier; 0: every "
                              "divide"] = 70.0
    site_first: Annotated[bool, "stand behind the first barrier strong enough, not the "
                                "strongest"] = False
    march_reach: Annotated[Amount, "hours behind the border over which a prize counts for "
                                   "less"] = 100.0
    capital_hold: Annotated[Share, "chance a capital holds against the raids of a century"] = 0.9
    prize_size: Annotated[Amount, "a prize's worth grows with its people to this power"] = 1.0
    prize_luck: Annotated[Share, "chance in the choice of a prize: 1 by worth, 0 the "
                                 "worthiest"] = 0.5
    war_prizes: Annotated[Count, "towns a raid that gets through plunders; 0: every town it "
                                 "reaches has a chance"] = 1
    limit_h: Annotated[Amount, "hours of march from a capital within which enemies count"] = 560.0
    min_share: Annotated[Share, "share of a kingdom's enemies that makes a way a great way"] = 0.03
    depth_h: Annotated[Amount, "hours of march inside the border a stronghold stands within"] = 30.0
    barrier_h: Annotated[Amount, "hours a barrier adds, summed over its links"] = 5.0
    part_h: Annotated[Amount, "hours a link adds to be part of a barrier"] = 1.5


@dataclass(frozen=True)
class Refine:
    """A war's campaigns, battles and sieges in days: its span (LW-F0)."""

    army_km_day: Annotated[Amount, "km an army marches a day over a long march, rest days "
                                   "included"] = 20.0
    fleet_km_day: Annotated[Amount, "km a fleet sails a day, landings and stops included"] = 80.0
    midsummer: Annotated[Share, "midsummer in the north, as a share of the year"] = 0.47
    season_opens: Annotated[Share, "armies take the field this share of a year before "
                                    "midsummer"] = 0.25
    season_closes: Annotated[Share, "armies go into winter quarters this share of a year after "
                                     "midsummer"] = 0.30
    set_out: Annotated[Share, "a campaign sets out within this share of a year after the "
                              "opening"] = 0.08
    crossing_q: Annotated[Amount, "discharge (m3/s) from which a river crossing is fought "
                                  "for"] = 300.0
    p_barrier: Annotated[Share, "chance of a battle at a landing, a pass or a crossing"] = 0.5
    p_border: Annotated[Share, "chance of a battle where the way enters the defender's land, "
                               "when none was fought at a barrier"] = 0.4
    p_field: Annotated[Share, "chance of a decisive battle before a capital is taken or a rising "
                              "put down"] = 0.6
    max_sieges: Annotated[Count, "strongholds an army besieges on its way"] = 2
    p_hold_barrier: Annotated[Share, "chance the defender wins a battle at a barrier in a war it "
                                     "loses"] = 0.4
    p_hold_field: Annotated[Share, "chance the defender wins a battle in the open in a war it "
                                   "loses"] = 0.3
    max_setbacks: Annotated[Count, "battles a winning attacker loses on the way at most"] = 2
    siege_days: Annotated[Amount, "median days of a siege"] = 47.0
    siege_spread: Annotated[Amount, "spread of the lognormal of a siege's days"] = 1.5
    raid_siege_days: Annotated[Amount, "median days of a raid's siege"] = 7.0
    raid_siege_spread: Annotated[Amount, "spread of the lognormal of a raid's siege's days"] = 0.8
    siege_min: Annotated[Days, "fewest days of a siege"] = 3
    siege_max: Annotated[Days, "most days of a siege"] = 730
    battle_long: Annotated[Share, "chance a battle lasts two or three days"] = 0.1
    sack_days: Annotated[Days, "days of a sack"] = 3
    field_km: Annotated[Amount, "km before the target from which the decisive battle is "
                                "fought"] = 10.0
    authored_km: Annotated[Amount, "km from a war's way within which it holds an authored battle "
                                   "or siege"] = 300.0
    merge_km: Annotated[Amount, "km from an authored battle within which a generated battle is "
                                "left out"] = 50.0
    room_days: Annotated[Days, "days at the end of a century kept for wars caused by "
                               "wars"] = 10


@dataclass(frozen=True)
class Unions:
    """Unions, absorbed clients, provinces and clients that rise (LW-B7)."""

    union_breaks: Annotated[Share, "chance a union breaks up when its ruling house falls"] = 0.35
    annex: Annotated[Count, "centuries under one crown after which a client may be absorbed; 0: "
                            "never"] = 2
    annex_p: Annotated[Share, "chance a century that such a client is absorbed"] = 1.0
    annex_km: Annotated[Amount, "km between hearts within which a client is absorbed; 0: "
                                "any"] = 500.0
    annex_free: Annotated[bool, "a client whose heart lies in land disposed to division is never "
                                "absorbed"] = False
    rise: Annotated[Share, "chance a century that a far province of a merged kingdom rises"] = 0.3
    rise_wins: Annotated[Share, "chance a rising breaks the province away"] = 0.5
    rise_foe: Annotated[bool, "a province that broke away and its crown are enemies that "
                              "century"] = True
    rise_km: Annotated[Band, "km from the court: no rising within the first, the full chance "
                             "beyond the second"] = (400.0, 600.0)
    revolt: Annotated[Share, "chance a century that a far client rises against its overlord"] = 0.3
    revolt_km: Annotated[Band, "km from the overlord's court: no rising within the first, the full "
                               "chance beyond the second"] = (600.0, 1200.0)
    revolt_faith: Annotated[Share, "chance a century that a client rises against an overlord of "
                                   "another faith"] = 0.2
    revolt_free: Annotated[Share, "the same for a client whose heart lies in land disposed to "
                                  "division"] = 0.0
    revolt_foe: Annotated[bool, "a client that broke free and its crown are enemies that "
                                "century"] = True
    revolt_land: Annotated[Amount, "plunder in a risen client's land, against conquered land"] = 1.0
    revolt_capital: Annotated[Amount, "plunder of a risen client's capital, against a conquered "
                                      "capital"] = 0.0


@dataclass(frozen=True)
class Faith:
    """Faiths that found, split, convert courts and spread (LW-B6)."""

    faith: Annotated[bool, "faiths are founded and spread"] = True
    faith_count: Annotated[Count, "faiths founded in land of their own"] = 6
    faith_first: Annotated[Count, "year of the first of them"] = 500
    faith_last: Annotated[Count, "year of the last of them"] = 1900
    faith_schisms: Annotated[Count, "faiths founded as a schism of an older one"] = 4
    faith_schism_first: Annotated[Count, "year of the first schism"] = 1800
    faith_schism_last: Annotated[Count, "year of the last schism"] = 2700
    faith_schism_h: Annotated[Amount, "hours around a schism's place within which courts of its "
                                      "parent choose"] = 400.0
    faith_schism_share: Annotated[Share, "chance such a court takes the schism in its first "
                                         "century"] = 0.5
    faith_mission_h: Annotated[Amount, "hours a faith's word goes in a century among people of the "
                                       "old ways"] = 200.0
    faith_found_h: Annotated[Amount, "hours around the founding place whose people take the faith "
                                     "at once"] = 40.0
    faith_adopt: Annotated[Share, "share of people of the old ways that take their court's faith "
                                  "in a century"] = 0.6
    faith_convert: Annotated[Share, "share of people of another faith that take their court's "
                                    "faith in a century"] = 0.3
    faith_court_turns: Annotated[Share, "a court takes the faith this share of its people "
                                        "holds"] = 0.6
    faith_zeal: Annotated[Amount, "how much more a faith stands against courts of other "
                                  "faiths"] = 2.0
    faith_holy: Annotated[Amount, "a court needs CLIENT / zeal to this power times a kingdom's "
                                  "people to subject a court of another faith"] = 1.0
    faith_holy_sack: Annotated[Share, "chance the capital of a court subjected by arms is "
                                      "sacked"] = 0.5
    faith_far_h: Annotated[Amount, "hours from people of other faiths a generated faith is "
                                   "founded, if it can"] = 500.0
    faith_young: Annotated[Count, "centuries after its founding in which a faith also wins people "
                                  "of other faiths"] = 3
    faith_rival_mission: Annotated[Share, "share of its hours a young faith's word goes among "
                                          "people of other faiths"] = 0.3
    faith_border_h: Annotated[Amount, "hours rule loses on a link between people of two "
                                      "faiths"] = 40.0
    faith_lord_turns: Annotated[Share, "chance a century that a client court takes its overlord's "
                                       "faith"] = 0.3
    faith_seat_km: Annotated[Amount, "km seats of one faith stand apart at least"] = 120.0
    faith_high_km: Annotated[Amount, "km high seats of one faith stand apart at least"] = 300.0
    faith_seat_people: Annotated[Amount, "people a town needs to become a seat"] = 5000.0


@dataclass(frozen=True)
class Persons:
    """Residents of towns, their families and trades (LW-D2). The life table is Siler's
    hazard a1·e^(-b1·x) + a2 + a3·e^(b3·x) at age x in years of a lifespan of 1."""

    life_a1: Annotated[Amount, "life table: hazard of infancy at birth, a year"] = 0.39
    life_b1: Annotated[Amount, "life table: rate at which the hazard of infancy falls, a "
                               "year"] = 1.0
    life_a2: Annotated[Amount, "life table: hazard at every age, a year"] = 0.0115
    life_a3: Annotated[Amount, "life table: hazard of old age at birth, a year"] = 0.00025
    life_b3: Annotated[Amount, "life table: rate at which the hazard of old age grows, a "
                               "year"] = 0.085
    adult_age: Annotated[Amount, "age, in years of a lifespan of 1, from which a person "
                                 "practises a trade"] = 16.0
    person_spread: Annotated[Amount, "spread of a person's traits about its people's, in "
                                     "logs"] = 0.3
    family_people: Annotated[Amount, "people of one family in a town"] = 25.0
    trade_keep: Annotated[Share, "chance a person practises the trade of the line it was born "
                                 "into"] = 0.7
    noble_people: Annotated[Amount, "people of a noble household"] = 8.0
    died_in: Annotated[Share, "chance a person an event removes from a town dies, for a kind "
                              "without its own"] = 0.5
    died_in_pestilence: Annotated[Share, "the same in a pestilence"] = 1.0
    died_in_drought: Annotated[Share, "the same in a drought"] = 1.0
    died_in_cold_spell: Annotated[Share, "the same in a cold spell"] = 1.0
    died_in_eruption: Annotated[Share, "the same in an eruption"] = 0.8
    died_in_earthquake: Annotated[Share, "the same in an earthquake"] = 0.8
    died_in_sea_wave: Annotated[Share, "the same in a sea wave"] = 0.8


@dataclass(frozen=True)
class Settings:
    """Every rule setting, by group."""

    people: People = field(default_factory=People)
    troubles: Troubles = field(default_factory=Troubles)
    kingdoms: Kingdoms = field(default_factory=Kingdoms)
    division: Division = field(default_factory=Division)
    relations: Relations = field(default_factory=Relations)
    towns: Towns = field(default_factory=Towns)
    wars: Wars = field(default_factory=Wars)
    raids: Raids = field(default_factory=Raids)
    refine: Refine = field(default_factory=Refine)
    unions: Unions = field(default_factory=Unions)
    faith: Faith = field(default_factory=Faith)
    persons: Persons = field(default_factory=Persons)

    def __post_init__(self) -> None:
        for name, spec in SETTINGS.items():
            check(name, getattr(getattr(self, spec.group), spec.field))
        _check_order(self.faith.faith_first, self.faith.faith_last, "FAITH_FIRST", "FAITH_LAST")
        _check_order(self.faith.faith_schism_first, self.faith.faith_schism_last,
                     "FAITH_SCHISM_FIRST", "FAITH_SCHISM_LAST")
        _check_order(self.wars.war_scar_lo, self.wars.war_scar_hi, "WAR_SCAR_LO", "WAR_SCAR_HI")
        refine = self.refine
        _check_order(refine.siege_min, refine.siege_max, "SIEGE_MIN", "SIEGE_MAX")
        if not 0 < refine.season_opens + refine.season_closes < 1:
            raise ValueError("SEASON_OPENS and SEASON_CLOSES must add up to more than 0 and "
                             "less than 1: a season is shorter than a year.")
        if refine.army_km_day <= 0 or refine.fleet_km_day <= 0:
            raise ValueError("ARMY_KM_DAY and FLEET_KM_DAY must be above 0.")

    def value(self, name: str) -> SettingValue:
        spec = setting(name)
        return getattr(getattr(self, spec.group), spec.field)

    def with_values(self, values: Mapping[str, SettingValue]) -> Settings:
        """These settings with the named values replaced."""
        groups: dict[str, dict[str, SettingValue]] = {}
        for name, value in values.items():
            spec = setting(name)
            groups.setdefault(spec.group, {})[spec.field] = check(name, value)
        return replace(self, **{
            group: replace(getattr(self, group), **changes) for group, changes in groups.items()
        })


def _check_order(low: float, high: float, low_name: str, high_name: str) -> None:
    if low > high:
        raise ValueError(f"{low_name} ({low}) must not exceed {high_name} ({high}).")


@dataclass(frozen=True)
class Spec:
    """One setting: its name, where it lives, what it holds and its default."""

    name: str
    group: str
    field: str
    kind: Kind
    default: SettingValue
    about: str
    low: float | None = None
    high: float | None = None
    choice: type[StrEnum] | None = None

    @property
    def choices(self) -> tuple[str, ...]:
        return () if self.choice is None else tuple(member.value for member in self.choice)


def setting(name: str) -> Spec:
    try:
        return SETTINGS[name]
    except KeyError:
        raise ValueError(f"No setting is named {name!r}.") from None


def check(name: str, value: object) -> SettingValue:
    """``value`` if it is a valid value of the setting ``name``; else ValueError."""
    spec = setting(name)
    match spec.kind:
        case Kind.FLAG:
            if not isinstance(value, bool):
                raise ValueError(f"{name} must be true or false, not {value!r}.")
            return value
        case Kind.CHOICE:
            if spec.choice is None or not isinstance(value, str) or value not in spec.choices:
                raise ValueError(f"{name} must be one of {list(spec.choices)}, not {value!r}.")
            return spec.choice(value)
        case Kind.COUNT:
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(f"{name} must be a whole number, not {value!r}.")
            _check_bounds(name, spec, value)
            return value
        case Kind.BAND:
            items = cast(tuple[object, ...], value) if isinstance(value, tuple) else ()
            if len(items) != 2 or not all(_is_number(v) for v in items):
                raise ValueError(f"{name} must be two numbers, not {value!r}.")
            low, high = (float(cast(float, v)) for v in items)
            _check_bounds(name, spec, low)
            _check_bounds(name, spec, high)
            if low > high:
                raise ValueError(f"{name} must not fall: {low} is above {high}.")
            return (low, high)
        case Kind.SHARE | Kind.AMOUNT:
            if not _is_number(value):
                raise ValueError(f"{name} must be a number, not {value!r}.")
            number = float(cast(float, value))
            _check_bounds(name, spec, number)
            return number


def _is_number(value: object) -> bool:
    return not isinstance(value, bool) and isinstance(value, int | float) and isfinite(value)


def _check_bounds(name: str, spec: Spec, value: float) -> None:
    if spec.low is not None and value < spec.low:
        raise ValueError(f"{name} must be at least {spec.low:g}, not {value:g}.")
    if spec.high is not None and value > spec.high:
        raise ValueError(f"{name} must be at most {spec.high:g}, not {value:g}.")


def _spec(group: str, item: Any, hint: Any) -> Spec:
    name = item.name.rstrip("_").upper()
    base, *extras = get_args(hint)  # every setting is annotated with what it means
    about: str = next(extra for extra in extras if isinstance(extra, str))
    bounds = next((extra for extra in extras if isinstance(extra, Bounds)), None)
    low, high = (None, None) if bounds is None else (bounds.low, bounds.high)
    if base is bool:
        kind = Kind.FLAG
    elif base is int:
        kind = Kind.COUNT
    elif base is float:
        kind = Kind.SHARE if (low, high) == (0.0, 1.0) else Kind.AMOUNT
    elif get_origin(base) is tuple:
        kind = Kind.BAND
    elif isinstance(base, type) and issubclass(base, StrEnum):
        return Spec(name, group, item.name, Kind.CHOICE, item.default, about, choice=base)
    else:
        raise TypeError(f"Setting {name} has an unsupported type {base!r}.")
    return Spec(name, group, item.name, kind, item.default, about, low, high)


def _registry() -> Mapping[str, Spec]:
    specs: dict[str, Spec] = {}
    groups = get_type_hints(Settings)
    for group in fields(Settings):
        cls: type[Any] = groups[group.name]
        hints = get_type_hints(cls, include_extras=True)
        for item in fields(cls):
            spec = _spec(group.name, item, hints[item.name])
            if spec.name in specs:
                raise TypeError(f"Setting {spec.name} is defined twice.")
            specs[spec.name] = spec
    return MappingProxyType(specs)


SETTINGS: Mapping[str, Spec] = _registry()
"""Every setting by name, in the order of the groups and their fields."""

GROUPS: tuple[str, ...] = tuple(item.name for item in fields(Settings))

TRAITS: tuple[str, ...] = (
    "aggression", "loyalty", "separatism", "unity", "economy", "seafaring", "lifespan",
    "fertility", "zeal", "openness",
)
"""Traits of a race or a people: multipliers on the rules, 1.0 the fitted behaviour (ADR-0163)."""


def check_trait(name: str, value: object) -> float:
    if name not in TRAITS:
        raise ValueError(f"No trait is named {name!r}; traits are {', '.join(TRAITS)}.")
    if not _is_number(value) or cast(float, value) < 0:
        raise ValueError(f"Trait {name} must be a number of 0 or more, not {value!r}.")
    return float(cast(float, value))
