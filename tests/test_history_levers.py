"""Levers of authored events (LW-E1): checks, the people step's levers, forced relations,
strength and belief."""

import numpy as np
import pytest

from map_maker.history.domain.dates import Duration, DurationUnit, Precision, StandardDate
from map_maker.history.domain.ids import Identity, cell_of
from map_maker.history.domain.overrides import Area, Circle
from map_maker.history.domain.record import EventKind, Lever
from map_maker.history.domain.scenario import AuthoredEffect, AuthoredEvent, Where
from map_maker.history.domain.selectors import Point, Role, Selector
from map_maker.history.domain.settings import Settings
from map_maker.history.pipeline import levers, relations
from map_maker.history.pipeline.levers import Cut, Harvest, LeverError, PeopleLevers, Relation
from map_maker.history.pipeline.relations import Forcing

EVENT = Identity.parse("event-the-long-rains")
KINGDOM = Identity.parse("kingdom-0000000000ab")
PLACE = Where(Point(10.0, 5.0), km=300.0)


def effect(lever: Lever, target: Identity | Where | Selector = PLACE,
           **numbers: str | float | bool | tuple[str, ...]) -> AuthoredEffect:
    return AuthoredEffect(lever, target, numbers)


@pytest.mark.parametrize(("made", "match"), [
    (effect(Lever.PROTECT, harms=("raid",)), "acts on a town"),
    (effect(Lever.SIZE_BAND, least=1, most=2), "acts on a town"),
    (effect(Lever.TOWN_DAMAGE, share=0.3), "LW-E3"),
    (effect(Lever.SHARES, share=0.3), "LW-H2"),
    (effect(Lever.KNOWLEDGE, secrecy=0.5), "LW-G1"),
    (effect(Lever.ROUTE, closed=True), "route"),
    (effect(Lever.RULE, to="kingdom-0000000000ac"), "union"),
    (effect(Lever.SITE, found=True), "site"),
    (effect(Lever.PEOPLE, share=0.2, to="town-x"), "moves no people"),
    (effect(Lever.PEOPLE, Role("defender"), share=0.2), "area"),
    (effect(Lever.HARVEST, factor=1.4, years=2), "never carries more"),
    (effect(Lever.HARVEST, factor=0.4), "needs 'years'"),
    (effect(Lever.RELATION, Role("a"), relation="hostile"), "'with'"),
    (effect(Lever.RELATION, Role("a"), relation="free", **{"with": "b"}), "except 'free'"),
    (effect(Lever.RELATION, Role("a"), relation="war", **{"with": "b"}), "one of"),
    (effect(Lever.RELATION, Role("a"), relation="hostile", side="b"), "takes"),
    (effect(Lever.RELATION, PLACE, relation="hostile", **{"with": "b"}), "kingdom"),
    (effect(Lever.STRENGTH, Role("a"), factor=0.0), "positive"),
    (effect(Lever.BELIEF, faith="faith-dawn", share=0.0), "above 0"),
])
def test_an_effect_no_rule_honours_is_refused_by_name(made: AuthoredEffect, match: str) -> None:
    with pytest.raises(LeverError, match=match):
        levers.check(made, {}, lasting=False)


def test_honoured_effects_pass() -> None:
    for made in (
        effect(Lever.PEOPLE, share=0.2),
        effect(Lever.HARVEST, factor=0.5, years=3),
        effect(Lever.RELATION, Role("a"), relation="hostile", **{"with": "b"}),
        effect(Lever.RELATION, Role("a"), relation="free"),
        effect(Lever.STRENGTH, Role("a"), factor=1.5),
        effect(Lever.BELIEF, faith="faith-dawn"),
        effect(Lever.BELIEF, KINGDOM, faith="faith-dawn", share=0.5),
    ):
        levers.check(made, {}, lasting=True)


def test_an_area_is_a_circle_cells_or_a_region() -> None:
    region = Identity.parse("region-the-marches")
    regions = {region: Area(Circle(Point(0.0, 0.0), 500.0))}
    xyz = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [np.cos(0.05), np.sin(0.05), 0.0]])
    assert levers.area_nodes(regions[region], xyz, 6000.0).tolist() == [True, False, True]
    assert levers.area_of(Where(at=region), regions) == regions[region]
    cells = levers.area_of(Where(cells=(cell_of(0.0, 0.0),)), {})
    assert cells is not None and levers.area_nodes(cells, xyz, 6000.0).tolist() == [
        True, False, False]


def test_a_harvest_lowers_what_the_land_carries_for_its_share_of_a_decade() -> None:
    harvest = Harvest(EVENT, 333 * 360, 337 * 360, np.array([0, 2]), 0.5)
    made = PeopleLevers(harvests=(harvest,))
    slot = np.array([0, -1, 1])
    k = np.array([100.0, 100.0])
    made.lower(k, slot, 331 * 360, 341 * 360)
    assert k.tolist() == [80.0, 80.0]  # four years of ten at half
    assert made.acting(301 * 360, 337 * 360).harvests == (harvest,)
    assert not made.acting(337 * 360, 401 * 360)  # the first day it no longer holds


def test_a_cut_kills_its_share_in_the_decade_it_starts() -> None:
    cut = Cut(EVENT, 331 * 360, np.array([1, 2]), 0.25)
    made = PeopleLevers(cuts=(cut,))
    people = np.array([10.0, 40.0, 80.0])
    killed: dict[Identity, float] = {}
    made.kill(people, np.array([0, 1, 2]), 321 * 360, 331 * 360, killed)
    assert killed == {}
    made.kill(people, np.array([0, 1, 2]), 331 * 360, 341 * 360, killed)
    assert people.tolist() == [10.0, 30.0, 60.0] and killed == {EVENT: 30.0}


@pytest.mark.parametrize(("start", "lasts", "held"), [
    (StandardDate(230, None, Precision.YEAR), None, (82800, 83160)),  # an instant: its year
    (StandardDate(230, 7, Precision.DAY), None, (82806, 82807)),  # or its day
    (StandardDate(230, 7, Precision.DAY), Duration(2, DurationUnit.YEARS), (82806, 83526)),
    (StandardDate(230, None, Precision.YEAR), Duration(30, DurationUnit.DAYS), (82800, 82830)),
])
def test_an_event_holds_whole_days_until_the_first_it_no_longer_holds(
        start: StandardDate, lasts: Duration | None, held: tuple[int, int]) -> None:
    event = AuthoredEvent(EVENT, EventKind.CUSTOM, start, lasts)
    assert levers.event_days(event, 360) == held
    own = effect(Lever.HARVEST, factor=0.5, years=0.25)
    assert levers.effect_days(own, held, 360) == (held[0], held[0] + 90)
    assert levers.effect_days(effect(Lever.HARVEST, factor=0.5), held, 360) == held


def test_relations_are_forced_as_the_lever_says() -> None:
    pins = levers.forced([Relation(3, 5, "client"), Relation(3, 5, "hostile"),
                          Relation(4, -1, "free")], None)
    assert [(p.a, p.b, p.what) for p in pins] == [
        (5, 3, Forcing.CLIENT), (3, 5, Forcing.WAR), (4, 4, Forcing.CROWN)]


def test_strength_multiplies_and_none_is_none() -> None:
    assert levers.strengths(3, []) is None
    made = levers.strengths(3, [(1, 2.0), (1, 0.5), (2, 3.0)])
    assert made is not None and made.tolist() == [1.0, 1.0, 3.0]


def test_belief_takes_a_share_of_places_by_hash() -> None:
    belief = np.zeros(1000, np.int16)
    places = np.zeros(1000, bool)
    places[:600] = True
    whole = levers.believe(belief, places, 2, 1.0, 400, 7)
    assert (whole[:600] == 2).all() and (whole[600:] == 0).all()
    half = levers.believe(belief, places, 2, 0.5, 400, 7)
    assert 250 < int((half == 2).sum()) < 350 and (half[600:] == 0).all()
    assert np.array_equal(half, levers.believe(belief, places, 2, 0.5, 400, 7))
    assert (belief == 0).all()


def test_a_war_set_by_hand_keeps_the_two_out_of_one_bloc() -> None:
    a, b, ones = np.array([0, 0, 1]), np.array([1, 2, 2]), np.ones(3)
    borders = relations.Borders(a, b, ones * 100, ones * 100, ones * 2000, ones * 0, ones * 0,
                                ones * 0, ones * 0, ones * 10)
    power = np.array([1e8, 2e6, 2e6])
    assert relations.relate(power, borders, Settings()).crown.tolist() == [0, 0, 0]
    enmity = relations.relate(power, borders, Settings(),
                              forced=[relations.Forced(1, 2, Forcing.HOSTILE)])
    assert enmity.crown[1] == enmity.crown[2]  # the rule's own enmity is no war
    war = relations.relate(power, borders, Settings(),
                           forced=[relations.Forced(1, 2, Forcing.WAR)])
    assert war.crown[1] != war.crown[2]
    assert war.code[war.crown[1], war.crown[2]] == relations.Code.HOSTILE
