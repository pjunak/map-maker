"""Dating the century (LW-B9b): synthetic rows with their dates worked out from the rules,
and the invariants of dated rows, which the reference harness checks on whole centuries.

With 360 days a year the northern season runs from day 79 to day 276. The calm settings
draw nothing that matters: a campaign sets out on the opening, a battle lasts a day, a
siege its median of 47 days and no battle is lost on the way.
"""

from dataclasses import dataclass
from math import cos, radians, sin

import numpy as np
import pytest
from numpy.typing import NDArray

from map_maker.history.domain import placement
from map_maker.history.domain.dates import Duration, DurationUnit, Precision, StandardDate
from map_maker.history.domain.ids import Identity, cell_of, generated
from map_maker.history.domain.record import (
    Effect,
    Entity,
    EntityKind,
    Event,
    EventKind,
    Fact,
    FactOp,
    Lever,
    Origin,
    Participant,
    Place,
    Predicate,
)
from map_maker.history.domain.settings import Settings
from map_maker.history.pipeline import dating, faith, houses, lineage, marches, relations, spans
from map_maker.history.pipeline import towns as town_stages
from map_maker.history.pipeline.dating import Dated, DatingError, Rows, Undated
from map_maker.history.pipeline.marches import WarDraft
from map_maker.history.pipeline.spans import March, MarchGround, Sack, SackKind, SpanSettings, Spot
from map_maker.terrain.domain.seeds import stage_seed

type F64 = NDArray[np.float64]

R_KM = 6000.0
D = 360
Y = 600
SEED = 20261119
CALM = Settings().with_values({
    "SET_OUT": 0.0, "BATTLE_LONG": 0.0, "SIEGE_SPREAD": 0.0, "RAID_SIEGE_SPREAD": 0.0,
    "P_BARRIER": 0.0, "P_BORDER": 0.0, "P_FIELD": 0.0, "P_HOLD_BARRIER": 0.0,
    "P_HOLD_FIELD": 0.0,
})


# -- the invariants of dated rows -----------------------------------------------------------


def day_of(date: StandardDate, days: int = D) -> int:
    return date.year * days + (0 if date.day is None else date.day - 1)


def end_of(event: Event, days: int = D) -> tuple[int, bool]:
    """The first day after an event as a cause, and whether it is known to the day; an
    authored event and a drought or cold spell act from their start."""
    day = day_of(event.start, days)
    from_start = event.origin is Origin.AUTHORED or event.kind in (EventKind.DROUGHT,
                                                                    EventKind.COLD_SPELL)
    if event.lasts is not None and not from_start:
        day += event.lasts.amount * (days if event.lasts.unit is DurationUnit.YEARS else 1)
    return day, event.start.day is not None


def not_before(start: StandardDate, end: tuple[int, bool], days: int = D) -> bool:
    """``start`` is no earlier than ``end``: to the day when both are known to the day,
    else by year (a row may follow its cause in the same year)."""
    day, exact = end
    if start.day is not None and exact:
        return day_of(start, days) >= day
    return start.year >= day // days


@dataclass
class Counts:
    wars: int = 0
    results: int = 0
    sacks: int = 0
    moved: int = 0  # sacks outside their war's span, each a violation
    shortened: int = 0


def violations(undated: Undated, dated: Dated, counts: Counts | None = None) -> list[str]:
    """Every way the dated rows of a century break the rules of dating."""
    year, days = undated.year, undated.spans.days_per_year
    first = year - 99
    found: list[str] = []
    events = {e.id: e for rows in dated.rows.values() for e in rows.events}
    entities = [e for rows in dated.rows.values() for e in rows.entities]
    facts = [f for rows in dated.rows.values() for f in rows.facts]
    before = {e.id: e for rows in undated.rows.values() for e in rows.events}
    if set(events) != set(before):
        found.append("the dated events are not the century's")
    drafts = {d.parent: d for d in undated.drafts}
    own_war = {sack.id: d.parent for d in undated.drafts for sack, _ in d.sacks}
    for event in events.values():
        if not first <= event.start.year <= year:
            found.append(f"{event.kind} {event.id} dated in {event.start.year}")
        if (before[event.id].start.precision is not Precision.CENTURY
                or event.origin is Origin.AUTHORED) and event.start != before[event.id].start:
            found.append(f"{event.kind} {event.id}: a dated row was dated again")
        for cause in event.caused_by:
            if cause not in events or own_war.get(event.id) == cause:
                continue  # a sack lies inside its war (below)
            if not not_before(event.start, end_of(events[cause], days), days):
                found.append(f"{event.kind} {event.id} at {event.start} starts before "
                             f"{events[cause].kind} {cause} ends")
    for sack, war in own_war.items():
        plan, start = dated.plans.get(war), events[sack].start
        if plan is not None and (start.day is None
                                 or not plan.start <= day_of(start, days) < plan.end):
            found.append(f"sack {sack} at {start} outside the span of its war {war}")
            if counts is not None:
                counts.moved += 1
    for row, partner in undated.same_date.items():
        if events[row].start != events[partner].start:
            found.append(f"{row} is not dated with {partner}")
    for parent, draft in drafts.items():
        plan, war = dated.plans.get(parent), dated.wars.get(parent)
        if plan is None or war is None:
            found.append(f"war {parent} has no plan")
            continue
        found += [f"war {parent}: {problem}" for problem in plan_violations(
            war, plan, undated.spans)]
        event = events[parent]
        if (spans.day_number(event.start, days), event.lasts) != (
                plan.start, Duration(plan.end - plan.start, DurationUnit.DAYS)):
            found.append(f"war {parent} is not dated by its plan")
        ends = [end_of(events[c], days)[0] for c in event.caused_by if c in events]
        if ends and war.after < max(ends):
            found.append(f"war {parent} sets out before its causes end")
        if counts is not None:
            counts.wars += 1
            counts.sacks += len(draft.sacks)
            counts.shortened += plan.shortened is not spans.Shortening.NONE
    if counts is not None:
        counts.results += len(undated.results)
    beginning: dict[tuple[EventKind, Identity], list[Event]] = {}
    for event in events.values():
        if event.who:
            beginning.setdefault((event.kind, event.who[0].id), []).append(event)
    births: dict[Identity, StandardDate] = {}
    begin_of: dict[Identity, Identity] = {}
    for entity in entities:
        began = [e for kind in dating.BEGINS[entity.kind]
                 for e in beginning.get((kind, entity.id), [])]
        if len(began) != 1 or entity.born != began[0].start:
            found.append(f"{entity.kind} {entity.id} is not born at its beginning")
        else:
            begin_of[entity.id] = began[0].id
        births[entity.id] = entity.born
    found += named_too_early(undated, events, facts, begin_of)
    for fact in facts:
        if not first <= fact.at.year <= year:
            found.append(f"fact {fact.s} {fact.p} dated in {fact.at.year}")
        if fact.by is not None:
            plan = dated.plans.get(fact.by)
            at = events[fact.by].start if plan is None else spans.date_of(plan.end, days)
            if fact.at != at:
                found.append(f"fact {fact.s} {fact.p} is not at its event {fact.by}")
        birth = births.get(fact.s)
        if birth is not None and not not_before(
                fact.at, (day_of(birth, days), birth.day is not None), days):
            found.append(f"fact {fact.s} {fact.p} at {fact.at} before its subject's birth")
    return found


def named_too_early(undated: Undated, events: dict[Identity, Event], facts: list[Fact],
                    begin_of: dict[Identity, Identity]) -> list[str]:
    """Events dated before an entity of the century they name (a participant or the target
    of an effect) began, unless the event caused that beginning: through the causes of the
    century, rows of one date, or a fact it sets on an entity of the century."""
    days = undated.spans.days_per_year
    preds = {e.id: {c for c in e.caused_by if c in events} for e in events.values()}
    for row, partner in undated.same_date.items():
        preds[row].add(partner)
        preds[partner] |= preds[row] - {partner}
    for fact in facts:
        began = begin_of.get(fact.s)
        if fact.by in events and began is not None and began != fact.by:
            preds[fact.by].add(began)
    above: dict[Identity, set[Identity]] = {}

    def causes_of(began: Identity) -> set[Identity]:
        if began not in above:
            seen: set[Identity] = set()
            stack = [began]
            while stack:
                for cause in preds[stack.pop()]:
                    if cause not in seen:
                        seen.add(cause)
                        stack.append(cause)
            above[began] = seen
        return above[began]

    found: list[str] = []
    for event in events.values():
        named = {who.id for who in event.who} | {
            e.target for e in event.effects if isinstance(e.target, Identity)}
        for entity in named:
            began = begin_of.get(entity)
            if began is None or began == event.id or event.id in causes_of(began):
                continue
            if began in (undated.same_date.get(event.id), event.id) or \
                    undated.same_date.get(began) == event.id:
                continue
            if not not_before(event.start, end_of(events[began], days), days):
                found.append(f"{event.kind} {event.id} at {event.start} names {entity}, which "
                             f"began at {events[began].start}")
    return found


def plan_violations(war: spans.War, plan: spans.Plan, settings: SpanSettings) -> list[str]:
    """LW-F0's invariants of a plan."""
    days = settings.days_per_year
    found: list[str] = []
    least = max(war.after, (war.year - 99) * days)
    if not least <= plan.start < plan.end <= spans.latest_end(war.year, war.depth, settings):
        found.append("span outside its century or before its causes end")
    if any(not plan.start <= act.start < act.end <= plan.end for act in plan.acts):
        found.append("an act outside the span")
    if plan.acts and plan.acts[-1].winner is not war.winner:
        found.append("the last act is not the winner's")
    for one, two in zip(plan.campaigns, plan.campaigns[1:], strict=False):
        if not one.start < one.end <= two.start < two.end:
            found.append("campaigns overlap")
    for act in plan.acts:
        if act.campaign is not None:
            held = plan.campaigns[act.campaign]
            if not (held.start <= act.start and act.end <= held.end):
                found.append("a campaign does not hold its act")
    if (war.march is March.RAID or not plan.acts) != (plan.campaigns == ()):
        found.append("campaigns without acts, or acts of a march without campaigns")
    return found


# -- synthetic rows ---------------------------------------------------------------------------

WARS, LINEAGE, HOUSES = marches.STAGE, lineage.STAGE, houses.STAGE
SITES, TOWNS, RELATIONS, FAITHS = (town_stages.SITES_STAGE, town_stages.TOWNS_STAGE,
                                   relations.STAGE, faith.COURT_STAGE)
PLUNDER, RISINGS = "history.plunder", "history.risings"
FIRST_DAY = (Y - 99) * D
SETTINGS = SpanSettings(CALM, D)
NORTH, SOUTH, WEST, EAST = (Identity.parse(f"kingdom-{n}")
                            for n in ("north", "south", "west", "east"))


def unit(lon: float, lat: float) -> F64:
    phi, lam = radians(lat), radians(lon)
    return np.array([cos(phi) * cos(lam), cos(phi) * sin(lam), sin(phi)])


def chain(nodes: int = 6, km: float = 40.0) -> MarchGround:
    """Nodes along the equator ``km`` apart, each linked to the next both ways."""
    lons = np.degrees(np.arange(nodes) * km / R_KM)
    xyz = np.stack([unit(float(lon), 0.0) for lon in lons])
    nbr = [j for i in range(nodes) for j in (i - 1, i + 1) if 0 <= j < nodes]
    ptr = np.concatenate(([0], np.cumsum([(i > 0) + (i < nodes - 1) for i in range(nodes)])))
    links = len(nbr)
    return MarchGround(R_KM, xyz, ptr, np.array(nbr), np.full(links, km / 5.0),
                       np.zeros(links), np.zeros(links, dtype=np.int8), np.ones(nodes, bool),
                       np.zeros(nodes))


GROUND = chain()


def where(node: int) -> Place:
    lon = float(np.degrees(node * 40.0 / R_KM))
    return Place(lon, 0.0, cell_of(lon, 0.0))


def town(node: int) -> Identity:
    return Identity.parse(f"town-at-{node}")


def event(name: str, kind: EventKind, who: tuple[tuple[Identity, str], ...] = (),
          causes: tuple[Event, ...] = (), node: int = 0) -> Event:
    return Event(Identity.parse(f"event-{name}"), kind, century(Y), None, where(node),
                 tuple(Participant(i, role) for i, role in who), tuple(c.id for c in causes),
                 None, (), Origin.GENERATED, 0.0, 0.0)


def entity(identity: Identity, kind: EntityKind, node: int = 0) -> Entity:
    return Entity(identity, kind, century(Y), where(node), Origin.GENERATED, 0.0, 0.0, {}, ())


def fact(op: FactOp, s: Identity, p: Predicate, o: Identity, by: Event | None = None) -> Fact:
    return Fact(op, s, p, o, None, century(Y), None if by is None else by.id,
                Origin.GENERATED, 0.0, 0.0)


def draft(war: Event, march: March = March.KINGDOM_TAKEN, way: tuple[int, ...] = (0, 1, 2),
          attacker: Identity = NORTH, defender: Identity = SOUTH,
          sacks: tuple[tuple[Sack, SackKind], ...] = (), stormed: bool = False) -> WarDraft:
    return WarDraft(war.id, march, attacker, defender, Y, way,
                    np.array(way[1:], dtype=np.int64), target=Spot(town(way[-1]), way[-1]),
                    stormed=stormed, sacks=sacks)


def undated(rows: dict[str, Rows], drafts: tuple[WarDraft, ...] = (),
            results: dict[Identity, tuple[Identity, ...]] | None = None,
            same_date: dict[Identity, Identity] | None = None,
            fixed: dict[Identity, int] | None = None) -> Undated:
    return Undated(Y, SEED, rows, drafts, results or {}, same_date or {}, fixed or {}, GROUND,
                   SETTINGS)


def dated_events(dated: Dated) -> dict[Identity, Event]:
    return {e.id: e for rows in dated.rows.values() for e in rows.events}


def expected_plan(war: WarDraft, after: int = FIRST_DAY, depth: int = 0,
                  causes: tuple[StandardDate, ...] = ()) -> spans.Plan:
    """The plan the rule's draws give the war, worked out without the dating stage."""
    seed = stage_seed(SEED, WARS)
    placed = placement.place(war.parent, Y, seed, causes)
    return spans.plan(war.war(placed.year, after, depth), GROUND, SETTINGS, seed)


def on(day: int) -> StandardDate:
    return spans.date_of(day, D)


def century(year: int) -> StandardDate:
    return StandardDate(year, None, Precision.CENTURY)


# -- the gate's cases -------------------------------------------------------------------------


def test_a_war_and_its_results_are_dated_at_its_end() -> None:
    war = event("the-long-war", EventKind.CONQUEST, ((NORTH, "attacker"), (SOUTH, "defender")))
    ended = event("south-ended", EventKind.KINGDOM_ENDED, ((SOUTH, "kingdom"),), (war,))
    moved = event("north-moved", EventKind.COURT_MOVED, ((NORTH, "kingdom"),), (war,))
    u = undated({WARS: Rows(events=(war,)), LINEAGE: Rows(events=(ended,)),
                 TOWNS: Rows(events=(moved,))},
                (draft(war),), {ended.id: (war.id,), moved.id: (war.id,)})
    d = dating.date(u)
    events = dated_events(d)
    plan = expected_plan(draft(war))
    assert d.plans == {war.id: plan}
    assert events[war.id].start == on(plan.start)
    assert events[war.id].lasts == Duration(plan.end - plan.start, DurationUnit.DAYS)
    assert events[ended.id].start == events[moved.id].start == on(plan.end)
    assert violations(u, d) == []


def test_a_partition_is_dated_at_the_later_end_of_its_takers() -> None:
    short = event("west-takes-a-share", EventKind.CONQUEST, ((WEST, "attacker"),))
    long = event("north-takes-the-capital", EventKind.CONQUEST, ((NORTH, "attacker"),))
    parted = event("south-partitioned", EventKind.PARTITIONED, ((SOUTH, "kingdom"),),
                   (short, long))
    ended = event("south-ended", EventKind.KINGDOM_ENDED, ((SOUTH, "kingdom"),),
                  (parted, short, long))
    drafts = (draft(short, March.LAND_TAKEN, (4, 5), WEST),
              draft(long, March.PARTITION, (0, 1, 2, 3, 4, 5)))
    both = (short.id, long.id)
    u = undated({WARS: Rows(events=(short, long)), LINEAGE: Rows(events=(parted, ended))},
                drafts, {parted.id: both, ended.id: both})
    d = dating.date(u)
    events = dated_events(d)
    ends = [expected_plan(w).end for w in drafts]
    assert events[parted.id].start == events[ended.id].start == on(max(ends))
    assert violations(u, d) == []


def test_a_war_caused_by_a_war_sets_out_after_its_end() -> None:
    cause = event("the-first-war", EventKind.CONQUEST, ((NORTH, "attacker"),))
    effect = event("the-second-war", EventKind.CONQUEST, ((WEST, "attacker"),), (cause,))
    drafts = (draft(cause), draft(effect, March.LAND_TAKEN, (3, 2, 1), WEST))
    u = undated({WARS: Rows(events=(cause, effect))}, drafts)
    d = dating.date(u)
    first = expected_plan(drafts[0])
    assert d.plans[cause.id] == first
    second = d.wars[effect.id]
    assert (second.after, second.depth) == (first.end, 1)
    assert d.plans[effect.id] == expected_plan(drafts[1], first.end, 1,
                                               (century(first.end // D),))
    assert d.plans[effect.id].start >= first.end
    assert violations(u, d) == []


def test_house_years_are_kept_and_give_way_only_to_a_later_cause() -> None:
    oak, ash = Identity.parse("house-of-the-oak"), Identity.parse("house-of-the-ash")
    began = event("oak-began", EventKind.HOUSE_BEGAN, ((oak, "house"), (NORTH, "kingdom")))
    fell = event("oak-fell", EventKind.HOUSE_FELL, ((oak, "house"), (NORTH, "kingdom")),
                 (began,))
    after = event("ash-began", EventKind.HOUSE_BEGAN, ((ash, "house"), (NORTH, "kingdom")),
                  (fell,))
    rows = {HOUSES: Rows((entity(oak, EntityKind.HOUSE), entity(ash, EntityKind.HOUSE)),
                         (began, fell, after))}
    # The house rule drew 500 for the oak, which the step clamps into the century.
    u = undated(rows, fixed={began.id: 501, fell.id: 520, after.id: 520})
    d = dating.date(u)
    events = dated_events(d)
    assert [events[e.id].start for e in (began, fell, after)] == [
        century(501), century(520), century(520)]
    assert [e.born for e in d.rows[HOUSES].entities] == [century(501), century(520)]
    assert violations(u, d) == []
    # A house that falls in the century it began falls no earlier than it began.
    late = dating.date(undated(rows, fixed={began.id: 540, fell.id: 530, after.id: 530}))
    events = dated_events(late)
    assert [events[e.id].start for e in (began, fell, after)] == [century(540)] * 3
    with pytest.raises(DatingError, match="outside the century"):
        dating.date(undated(rows, fixed={began.id: 500}))


def test_a_new_kingdom_and_its_first_house_begin_on_one_date() -> None:
    elm = Identity.parse("house-of-the-elm")
    rose = event("east-rose", EventKind.PROVINCE_ROSE, ((NORTH, "kingdom"),), node=3)
    began = event("east-began", EventKind.KINGDOM_BEGAN, ((EAST, "kingdom"),), (rose,), 3)
    house = event("elm-began", EventKind.HOUSE_BEGAN, ((elm, "house"), (EAST, "kingdom")))
    seat = Spot(town(3), 3)
    war = WarDraft(rose.id, March.BROKE_AWAY, NORTH, seat.id, Y, (0, 1, 2, 3),
                   np.array([3], dtype=np.int64), target=seat)
    houses_rows = Rows((entity(elm, EntityKind.HOUSE),), (house,))
    rows = {RISINGS: Rows(events=(rose,)),
            LINEAGE: Rows((entity(EAST, EntityKind.KINGDOM),), (began,)), HOUSES: houses_rows}
    # The house rule drew the century's first year; the province's war ends later.
    u = undated(rows, (war,), {began.id: (rose.id,)}, {house.id: began.id}, {began.id: 501})
    d = dating.date(u)
    events = dated_events(d)
    end = on(d.plans[rose.id].end)
    assert events[began.id].start == events[house.id].start == end
    assert [e.born for rows in d.rows.values() for e in rows.entities] == [end, end]
    assert violations(u, d) == []
    # Without the war the house rule's year decides.
    alone = event("east-began", EventKind.KINGDOM_BEGAN, ((EAST, "kingdom"),), node=3)
    u = undated({LINEAGE: Rows((entity(EAST, EntityKind.KINGDOM),), (alone,)),
                 HOUSES: houses_rows}, same_date={house.id: began.id}, fixed={began.id: 530})
    d = dating.date(u)
    events = dated_events(d)
    assert events[began.id].start == events[house.id].start == century(530)
    assert violations(u, d) == []


def test_a_faith_is_founded_in_its_year_and_in_a_town_that_stands() -> None:
    lamp = Identity.parse("faith-the-lamp")  # authored
    cell = where(5).cell
    assert cell is not None
    wheel = generated("faith", 560, cell)
    ford = town(5)
    lit = event("lamp-founded", EventKind.FAITH_FOUNDED, ((lamp, "faith"),), node=2)
    turned = event("wheel-founded", EventKind.FAITH_FOUNDED, ((wheel, "faith"),), node=5)
    founded = event("ford-founded", EventKind.FOUNDED, ((ford, "town"),), node=5)
    rows = {
        SITES: Rows((entity(ford, EntityKind.TOWN, 5),), (founded,)),
        FAITHS: Rows((entity(lamp, EntityKind.FAITH, 2), entity(wheel, EntityKind.FAITH, 5)),
                     (lit, turned),
                     (fact(FactOp.SET, town(2), Predicate.HIGH_SEAT_OF, lamp, lit),
                      fact(FactOp.SET, ford, Predicate.HIGH_SEAT_OF, wheel, turned))),
    }
    u = undated(rows, fixed={lit.id: 550, turned.id: 501})
    d = dating.date(u)
    events = dated_events(d)
    assert events[lit.id].start == StandardDate(550, None, Precision.YEAR)
    # The wheel's year gives way to its town's founding: no seat before the town.
    town_year = placement.place(founded.id, Y, stage_seed(SEED, SITES)).year
    assert events[founded.id].start == century(town_year)
    expected = max(501, town_year)
    assert events[turned.id].start == century(expected)
    born = {e.id: e.born for e in d.rows[FAITHS].entities}
    assert born == {lamp: events[lit.id].start, wheel: events[turned.id].start}
    assert [f.at for f in d.rows[FAITHS].facts] == [events[lit.id].start,
                                                    events[turned.id].start]
    assert violations(u, d) == []


def test_the_storm_of_a_target_and_a_sack_on_the_way_follow_the_plan() -> None:
    war = event("the-storm", EventKind.CONQUEST, ((NORTH, "attacker"),))
    target = event("sack-of-the-capital", EventKind.SACK, ((town(3), "town"),), (war,), 3)
    on_way = event("sack-of-the-ford", EventKind.SACK, ((town(1), "town"),), (war,), 1)
    sacks = ((Sack(target.id, Spot(town(3), 3)), SackKind.TARGET),
             (Sack(on_way.id, Spot(town(1), 1)), SackKind.ON_WAY))
    drafted = draft(war, way=(0, 1, 2, 3), sacks=sacks, stormed=True)
    u = undated({WARS: Rows(events=(war,)), PLUNDER: Rows(events=(target, on_way))},
                (drafted,))
    d = dating.date(u)
    events = dated_events(d)
    plan = d.plans[war.id]
    siege = plan.acts[-1]
    assert siege.ground is spans.Ground.TARGET and siege.sacked
    three = Duration(3, DurationUnit.DAYS)
    assert (events[target.id].start, events[target.id].lasts) == (on(siege.end), three)
    reached = plan.arrival(1)
    assert reached is not None and reached < siege.start
    assert (events[on_way.id].start, events[on_way.id].lasts) == (on(reached + 1), three)
    assert plan.end == siege.end + 3
    assert violations(u, d) == []


def test_a_war_without_a_plan_that_stormed_a_sacked_town_took_it_by_the_sack() -> None:
    raid = event("a-raid", EventKind.RAID, ((NORTH, "attacker"),))
    taking = event("the-taking", EventKind.CONQUEST, ((WEST, "attacker"),))
    sack = event("sack-of-the-hold", EventKind.SACK, ((town(2), "town"),), (raid, taking), 2)
    drafted = WarDraft(raid.id, March.RAID, NORTH, SOUTH, Y, (0, 1, 2),
                       np.array([2], dtype=np.int64), prizes=(Spot(town(2), 2),),
                       sacks=((Sack(sack.id, Spot(town(2), 2)), SackKind.PRIZE),))
    u = undated({"history.raids": Rows(events=(raid,)), WARS: Rows(events=(taking,)),
                 PLUNDER: Rows(events=(sack,))}, (drafted,))
    d = dating.date(u)
    events = dated_events(d)
    plan = d.plans[raid.id]
    prize = spans.sack_dates(plan, Sack(sack.id, Spot(town(2), 2)), SackKind.PRIZE,
                             stage_seed(SEED, "history.raids"))
    # Placed alone the taking would fall in 564, years after the raid took its prize: the
    # sack stays inside the raid, and the taking comes no later than its year.
    assert placement.place(taking.id, Y, stage_seed(SEED, WARS)).year == 564
    assert (events[sack.id].start, events[sack.id].lasts) == (
        on(prize.start), Duration(prize.end - prize.start, DurationUnit.DAYS))
    assert events[taking.id].start == century(events[sack.id].start.year)
    counts = Counts()
    assert violations(u, d, counts) == [] and counts.moved == 0


def test_a_sack_another_planned_war_caused_too_lies_in_its_war_after_both() -> None:
    raid = event("a-raid", EventKind.RAID, ((NORTH, "attacker"),))
    taking = event("the-storm", EventKind.CONQUEST, ((WEST, "attacker"), (SOUTH, "defender")))
    sack = event("sack-of-the-hold", EventKind.SACK, ((town(2), "town"),), (raid, taking), 2)
    raided = WarDraft(raid.id, March.RAID, NORTH, SOUTH, Y, (0, 1, 2),
                      np.array([2], dtype=np.int64))
    stormed = draft(taking, way=(0, 1, 2), attacker=WEST, stormed=True,
                    sacks=((Sack(sack.id, Spot(town(2), 2)), SackKind.TARGET),))
    u = undated({"history.raids": Rows(events=(raid,)), WARS: Rows(events=(taking,)),
                 PLUNDER: Rows(events=(sack,))}, (raided, stormed))
    d = dating.date(u)
    events = dated_events(d)
    # Placed alone the storm (516) would come before the raid (557) that took the town
    # too: the storm sets out when the raid has ended, and its sack lies inside it.
    assert placement.place(taking.id, Y, stage_seed(SEED, WARS)).year == 516
    assert placement.place(raid.id, Y, stage_seed(SEED, "history.raids")).year == 557
    end = d.plans[raid.id].end
    assert d.wars[taking.id].after == end and d.plans[taking.id].start >= end
    assert events[sack.id].start == on(d.plans[taking.id].acts[-1].end)
    assert violations(u, d) == []


def test_the_storm_of_a_town_founded_in_the_century_finds_it_standing() -> None:
    war = event("the-storm", EventKind.CONQUEST, ((NORTH, "attacker"), (SOUTH, "defender")))
    founded = event("ford-founded", EventKind.FOUNDED, ((town(3), "town"),), node=3)
    storm = event("sack-of-the-ford", EventKind.SACK, ((town(3), "town"), (NORTH, "attacker")),
                  (war,), 3)
    moved = event("north-moved", EventKind.COURT_MOVED,
                  ((NORTH, "kingdom"), (town(3), "to")), (war,), 3)
    drafted = draft(war, way=(0, 1, 2, 3), stormed=True,
                    sacks=((Sack(storm.id, Spot(town(3), 3)), SackKind.TARGET),))
    u = undated({WARS: Rows(events=(war,)),
                 SITES: Rows((entity(town(3), EntityKind.TOWN, 3),), (founded,)),
                 PLUNDER: Rows(events=(storm,)), TOWNS: Rows(events=(moved,))},
                (drafted,), {moved.id: (war.id,)})
    d = dating.date(u)
    events = dated_events(d)
    plan = d.plans[war.id]
    siege = plan.acts[-1]
    # The storm lies inside the war. Placed alone the town would be founded in 579, after
    # the storm: it is founded no later than the storm's year, and the court moves in at
    # the war's end.
    assert siege.ground is spans.Ground.TARGET and events[storm.id].start == on(siege.end)
    assert placement.place(founded.id, Y, stage_seed(SEED, SITES)).year == 579
    assert events[storm.id].start.year < 579
    assert events[founded.id].start == century(events[storm.id].start.year)
    assert events[moved.id].start == on(plan.end)
    assert violations(u, d) == []


def test_league_facts_without_an_event_take_a_date_of_their_own() -> None:
    old_league, league = Identity.parse("league-of-old"), Identity.parse("league-of-the-sea")
    formed = event("sea-league-formed", EventKind.LEAGUE_FORMED, ((league, "league"),))
    began = event("east-began", EventKind.KINGDOM_BEGAN, ((EAST, "kingdom"),))
    facts = (
        fact(FactOp.SET, NORTH, Predicate.MEMBER_OF, old_league),  # joins a league that goes on
        fact(FactOp.END, WEST, Predicate.MEMBER_OF, old_league),  # leaves it for the new one
        fact(FactOp.SET, WEST, Predicate.MEMBER_OF, league, formed),
        fact(FactOp.SET, EAST, Predicate.MEMBER_OF, league),  # a new kingdom joins the new one
    )
    u = undated({LINEAGE: Rows((entity(EAST, EntityKind.KINGDOM),), (began,)),
                 RELATIONS: Rows((entity(league, EntityKind.LEAGUE),), (formed,), facts)})
    d = dating.date(u)
    events = dated_events(d)
    at = [f.at for f in d.rows[RELATIONS].facts]
    assert at[0] == placement.place(NORTH, Y, stage_seed(SEED, RELATIONS))
    assert at[1] == at[2] == events[formed.id].start
    assert at[3] == max(events[formed.id].start, events[began.id].start)
    assert violations(u, d) == []


def test_a_war_without_a_draft_and_its_result_are_placed_like_any_event() -> None:
    war = event("a-war-with-no-way", EventKind.CONQUEST, ((NORTH, "attacker"),))
    ended = event("south-ended", EventKind.KINGDOM_ENDED, ((SOUTH, "kingdom"),), (war,))
    u = undated({WARS: Rows(events=(war,)), LINEAGE: Rows(events=(ended,))},
                results={ended.id: (war.id,)})
    d = dating.date(u)
    events = dated_events(d)
    placed = placement.place(war.id, Y, stage_seed(SEED, WARS))
    assert events[war.id].start == placed and d.plans == {}
    assert events[ended.id].start == placement.place(
        ended.id, Y, stage_seed(SEED, LINEAGE), (placed,))
    assert violations(u, d) == []


def test_a_cycle_of_causes_and_an_entity_without_its_beginning_are_refused() -> None:
    one = event("one", EventKind.HOUSE_FELL, ((NORTH, "kingdom"),))
    two = event("two", EventKind.HOUSE_FELL, ((WEST, "kingdom"),), (one,))
    loop = Event(one.id, one.kind, one.start, None, one.where, one.who, (two.id,), None, (),
                 Origin.GENERATED, 0.0, 0.0)
    with pytest.raises(DatingError, match="cycle: house_fell event-one, house_fell event-two"):
        dating.date(undated({HOUSES: Rows(events=(loop, two))}))
    lost = entity(Identity.parse("house-of-nobody"), EntityKind.HOUSE)
    with pytest.raises(DatingError, match="house-of-nobody"):
        dating.date(undated({HOUSES: Rows((lost,), (two,))}))


def test_the_same_rows_give_the_same_dates_in_any_order() -> None:
    wars = [event(f"war-{k}", EventKind.CONQUEST, ((NORTH, "attacker"),)) for k in range(4)]
    chained = event("war-after", EventKind.CONQUEST, ((WEST, "attacker"),), (wars[0], wars[2]))
    unrest = tuple(event(f"unrest-{k}", EventKind.UNREST, ((town(k), "town"),), node=k)
                   for k in range(5))
    drafts = tuple(draft(w, way=(k % 3, 3, 4)) for k, w in enumerate((*wars, chained)))
    rows = {WARS: Rows(events=(*wars, chained)), PLUNDER: Rows(events=unrest)}
    flipped = {PLUNDER: Rows(events=unrest[::-1]),
               WARS: Rows(events=(chained, *wars[::-1]))}
    one = dating.date(undated(rows, drafts))
    two = dating.date(undated(rows, drafts))
    three = dating.date(undated(flipped, drafts[::-1]))
    assert dated_events(one) == dated_events(two) == dated_events(three)
    assert one.plans == two.plans == three.plans
    assert one.wars[chained.id].depth == 1
    assert violations(undated(rows, drafts), one) == []


def test_a_raid_on_a_kingdom_begun_in_the_century_waits_for_its_beginning() -> None:
    elm = Identity.parse("house-of-the-elm")
    began = event("east-began", EventKind.KINGDOM_BEGAN, ((EAST, "kingdom"),), node=4)
    house = event("elm-began", EventKind.HOUSE_BEGAN, ((elm, "house"), (EAST, "kingdom")))
    raid = event("a-raid-on-a-new-kingdom", EventKind.RAID,
                 ((NORTH, "attacker"), (EAST, "defender")))
    drafted = WarDraft(raid.id, March.RAID, NORTH, EAST, Y, (0, 1, 2, 3),
                       np.array([2, 3], dtype=np.int64))
    rows = {LINEAGE: Rows((entity(EAST, EntityKind.KINGDOM),), (began,)),
            HOUSES: Rows((entity(elm, EntityKind.HOUSE),), (house,)),
            "history.raids": Rows(events=(raid,))}
    u = undated(rows, (drafted,), same_date={house.id: began.id}, fixed={began.id: 580})
    d = dating.date(u)
    events = dated_events(d)
    # Placed alone, the raid would fall in 541, before the kingdom it raids began.
    assert placement.place(raid.id, Y, stage_seed(SEED, "history.raids")).year < 580
    assert events[began.id].start == events[house.id].start == century(580)
    assert d.wars[raid.id].after == 580 * D and d.plans[raid.id].start >= 580 * D
    assert violations(u, d) == []


def test_an_end_names_an_heir_that_began_before_it() -> None:
    began = event("east-began", EventKind.KINGDOM_BEGAN, ((EAST, "kingdom"),), node=4)
    ended = event("south-merged", EventKind.KINGDOM_ENDED, ((SOUTH, "kingdom"), (EAST, "heir")))
    u = undated({LINEAGE: Rows((entity(EAST, EntityKind.KINGDOM),), (began, ended))},
                fixed={began.id: 570})
    d = dating.date(u)
    events = dated_events(d)
    alone = placement.place(ended.id, Y, stage_seed(SEED, LINEAGE))
    assert alone.year < 570  # the heir took the land of a kingdom that had ended before it
    assert events[ended.id].start == placement.place(ended.id, Y, stage_seed(SEED, LINEAGE),
                                                     (century(570),))
    assert events[ended.id].start.year >= 570
    assert violations(u, d) == []


def test_an_heir_born_of_an_end_begins_after_it() -> None:
    parted = event("south-partitioned", EventKind.PARTITIONED,
                   ((SOUTH, "kingdom"), (EAST, "taker"), (WEST, "taker")))
    ended = event("south-ended", EventKind.KINGDOM_ENDED, ((SOUTH, "kingdom"), (EAST, "heir")),
                  (parted,))
    began = event("east-began", EventKind.KINGDOM_BEGAN, ((EAST, "kingdom"), (SOUTH, "parent")),
                  (ended,), 4)
    u = undated({LINEAGE: Rows((entity(EAST, EntityKind.KINGDOM),), (parted, ended, began))},
                fixed={began.id: 501})
    d = dating.date(u)
    events = dated_events(d)
    # The partition and the end name the new kingdom that rose out of them: no cycle, and
    # the kingdom begins after the end that made it.
    assert events[parted.id].start <= events[ended.id].start <= events[began.id].start
    assert events[began.id].start == century(events[ended.id].start.year)
    assert violations(u, d) == []


def test_a_town_named_by_a_row_of_the_schedule_stands_by_then() -> None:
    ford = town(5)
    founded = event("ford-founded", EventKind.FOUNDED, ((ford, "town"),), node=5)
    struck = Event(Identity.parse("event-a-pestilence"), EventKind.PESTILENCE,
                   StandardDate(530, None, Precision.YEAR), Duration(2, DurationUnit.YEARS),
                   where(5), (), (), None, (Effect(Lever.PEOPLE, ford, {"share": 0.1}),),
                   Origin.GENERATED, 0.0, 0.0)
    u = undated({SITES: Rows((entity(ford, EntityKind.TOWN, 5),), (founded,)),
                 "history.troubles": Rows(events=(struck,))})
    d = dating.date(u)
    events = dated_events(d)
    # Placed alone the town would be founded in 579; the pestilence of 530 keeps its year.
    assert placement.place(founded.id, Y, stage_seed(SEED, SITES)).year == 579
    assert events[struck.id] == struck and events[founded.id].start == century(530)
    assert d.rows[SITES].entities[0].born == century(530)
    assert violations(u, d) == []


def test_a_row_caused_by_a_drought_follows_its_start_not_its_end() -> None:
    ford = town(5)
    drought = Event(Identity.parse("event-a-long-drought"), EventKind.DROUGHT,
                    StandardDate(570, None, Precision.YEAR), Duration(80, DurationUnit.YEARS),
                    where(5), (), (), None, (), Origin.GENERATED, 0.0, 0.0)
    spared = Event(Identity.parse("event-the-town-spared"), EventKind.SPARED, century(Y), None,
                   where(5), (Participant(ford, "target"),), (drought.id,), None,
                   (Effect(Lever.PROTECT, ford, {"harms": "drought"}),), Origin.GENERATED,
                   0.3, 0.0)
    u = undated({"history.troubles": Rows(events=(drought,)),
                 "history.wards": Rows(events=(spared,))}, fixed={spared.id: 501})
    d = dating.date(u)  # the drought ends in 650, after the century: it bounds by its start
    assert dated_events(d)[spared.id].start == century(570)
    assert violations(u, d) == []
