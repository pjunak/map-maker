"""Dating the century (LW-B9b): the last stage of the step dates every row once, in
causal order (``docs/strategy/living-world/work/b-history-engine.md``, data model, dates).

The rules write their rows undated, at the century's year with precision ``century``.
This stage takes the century's events in the order of their causes and gives each a
date no earlier than the end of every cause:

* a row a schedule dated already (troubles) keeps its date, and so does an authored
  row (LW-E1), which bounds the rows it causes by its start: it acts from its start on,
  also when its years run past them; so does a drought or a cold spell (the rows a ward
  writes when it turns one away, LW-E2);
* a war a rule drafted is planned with ``spans.plan`` once its causes are dated: it
  starts when its first campaign sets out and lasts until its last act (LW-F0);
* a row that shares a date with another (``same_date``) copies it;
* a sack of a war is dated by the war's plan (``spans.sack_dates``) alone; a row it would
  wait for and its war does not comes after it, no later than its year, where a hash
  places it (the founding of a town it names), else the war waits for it (another
  planned war that sacked the town);
* a result of a war, or a row whose rule drew its year (``fixed``), takes the latest of
  that year and the ends of its causes; at precision ``day`` when a date known to the
  day decides it;
* any other row is placed by a hash inside the century (``placement.place``).

A row an authored entry caused starts no later than the entry's last year (an instant's:
its start's) where its other causes end no later: a hash places it, and a war sets out,
by then (LW-R6). In the century in which a relation or a court held for some years ends
without holding its last day, a row that changes what it held starts no earlier than
its end (``Undated.earliest``).

An event is also no earlier than the beginning of every entity of the century it names,
unless that beginning follows from the event (it causes it, or shares its date); a row a
schedule dated cannot wait, so an entity it names that a hash places begins no later than
that row's year when its causes allow. Entities
are born when the event that begins them starts, and facts are dated by the event that
set them. Nothing is dated again afterwards. The plans stay with the dated
rows for the refinement of wars (LW-F1).
"""

import heapq
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace

from map_maker.history.domain import placement
from map_maker.history.domain.dates import Duration, DurationUnit, Precision, StandardDate
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.record import (
    Entity,
    EntityKind,
    Event,
    EventKind,
    Fact,
    Origin,
    Predicate,
)
from map_maker.history.domain.state import CENTURY_YEARS, check_century
from map_maker.history.pipeline import marches, raids, spans
from map_maker.history.pipeline.marches import WarDraft
from map_maker.history.pipeline.spans import March, MarchGround, Plan, Sack, SackKind, SpanSettings
from map_maker.terrain.domain.seeds import stage_seed

STAGE = "history.dating"
ALGORITHM = "dating@5"

# The events that begin an entity of each kind written by the century step.
BEGINS: Mapping[EntityKind, frozenset[EventKind]] = {
    EntityKind.KINGDOM: frozenset({EventKind.KINGDOM_BEGAN}),
    EntityKind.TOWN: frozenset({EventKind.FOUNDED}),
    EntityKind.STRONGHOLD: frozenset({EventKind.FOUNDED}),
    EntityKind.HOUSE: frozenset({EventKind.HOUSE_BEGAN}),
    EntityKind.LEAGUE: frozenset({EventKind.LEAGUE_FORMED}),
    EntityKind.FAITH: frozenset({EventKind.FAITH_FOUNDED, EventKind.SCHISM}),
}
_FOUNDINGS = frozenset({EventKind.FAITH_FOUNDED, EventKind.SCHISM})
# Generated events that act from their start on: a row they cause follows their start.
_FROM_START = frozenset({EventKind.DROUGHT, EventKind.COLD_SPELL})


class DatingError(ValueError):
    """The century's rows cannot be dated: the build stops."""


@dataclass(frozen=True, eq=False)
class Rows:
    """The rows one stage wrote in a century."""

    entities: tuple[Entity, ...] = ()
    events: tuple[Event, ...] = ()
    facts: tuple[Fact, ...] = ()


@dataclass(frozen=True, eq=False)
class Undated:
    """What the step hands the dating stage.

    ``rows`` are the century's rows by the stage that wrote them, whose stage seed (of
    the master ``seed``) places them. ``drafts`` are the wars the rules drafted, each with
    its sacks; ``results`` names the wars that decided each result, ``same_date`` the row
    whose date each row copies and ``fixed`` the year a rule drew for a row, clamped into
    the century (the causes between stages). ``march`` and ``spans`` are what a plan
    reads. ``latest`` holds the last year a row an authored entry caused may start in (its
    end's, LW-R6), kept where the row's other causes end no later; ``earliest`` the first
    year of a row that changes what a relation or a court held for some years held, in the
    century those years end in (their end's).
    """

    year: int
    seed: int
    rows: Mapping[str, Rows]
    drafts: Sequence[WarDraft] = ()
    results: Mapping[Identity, tuple[Identity, ...]] = field(
        default_factory=dict[Identity, tuple[Identity, ...]])
    same_date: Mapping[Identity, Identity] = field(default_factory=dict[Identity, Identity])
    fixed: Mapping[Identity, int] = field(default_factory=dict[Identity, int])
    march: MarchGround | None = None
    spans: SpanSettings = field(default_factory=SpanSettings)
    latest: Mapping[Identity, int] = field(default_factory=dict[Identity, int])
    earliest: Mapping[Identity, int] = field(default_factory=dict[Identity, int])


@dataclass(frozen=True, eq=False)
class Dated:
    """The century's rows dated, by stage as given; each war as it was planned and its
    plan, by the war's identity; the events in the order they were dated."""

    rows: dict[str, Rows]
    wars: dict[Identity, spans.War]
    plans: dict[Identity, Plan]
    order: tuple[Identity, ...]


def rule_of(draft: WarDraft) -> str:
    """The stage of the rule that drafted a war: its draws plan the war."""
    return raids.STAGE if draft.march is March.RAID else marches.STAGE


# -- days ---------------------------------------------------------------------------------------


@dataclass(frozen=True, order=True)
class _End:
    """The first day after an event: its day number, and whether the day is known (an
    event dated to the day) or only its year (day 1 of the year, plus what it lasts)."""

    day: int
    exact: bool


def _start_day(date: StandardDate, days: int) -> int:
    return date.year * days + (0 if date.day is None else date.day - 1)


def _end(event: Event, days: int) -> _End:
    """The first day after an event as a cause; an authored event and a lean spell act
    from their start."""
    day = _start_day(event.start, days)
    lasting = event.origin is not Origin.AUTHORED and event.kind not in _FROM_START
    if event.lasts is not None and lasting:
        day += event.lasts.amount * (days if event.lasts.unit is DurationUnit.YEARS else 1)
    return _End(day, event.start.day is not None)


def _date(end: _End, days: int, coarse: Precision = Precision.CENTURY) -> StandardDate:
    if end.exact:
        return spans.date_of(end.day, days)
    return StandardDate(end.day // days, None, coarse)


def _year_of(end: _End, days: int) -> StandardDate:
    """The end of a cause as ``placement`` reads it: its year."""
    return StandardDate(end.day // days, None, Precision.CENTURY)


# -- the order ----------------------------------------------------------------------------------


@dataclass
class _Century:
    """The century's events, where each comes from, and the graph of their order."""

    year: int
    days: int
    events: dict[Identity, Event]
    stage: dict[Identity, str]
    drafts: dict[Identity, WarDraft]
    sacks: dict[Identity, tuple[WarDraft, Sack, SackKind]]
    begins: dict[Identity, Identity]  # entity -> the event that begins it
    preds: dict[Identity, set[Identity]]
    latest: dict[Identity, int]  # row -> the latest year a hash may place it in
    bounded: dict[Identity, set[Identity]]  # sack -> rows that come no later than it


def _gather(undated: Undated) -> _Century:
    year, days = undated.year, undated.spans.days_per_year
    events: dict[Identity, Event] = {}
    stage: dict[Identity, str] = {}
    for name, rows in undated.rows.items():
        for event in rows.events:
            if event.id in events:
                raise DatingError(f"Event {event.id} is written twice in the century of {year}.")
            events[event.id], stage[event.id] = event, name

    def known(what: str, identity: Identity) -> None:
        if identity not in events:
            raise DatingError(f"{what} {identity} is not an event of the century of {year}.")

    drafts: dict[Identity, WarDraft] = {}
    sacks: dict[Identity, tuple[WarDraft, Sack, SackKind]] = {}
    for draft in undated.drafts:
        known("The war of a draft", draft.parent)
        if draft.parent in drafts:
            raise DatingError(f"War {draft.parent} has two drafts.")
        drafts[draft.parent] = draft
        for sack, kind in draft.sacks:
            known("A sack of a draft", sack.id)
            if sack.id in sacks:
                raise DatingError(f"Sack {sack.id} belongs to two wars.")
            sacks[sack.id] = (draft, sack, kind)
    for result, wars in undated.results.items():
        known("A result", result)
        for war in wars:
            known("A war of a result", war)
    for row, partner in undated.same_date.items():
        known("A row of the same date", row)
        known("A row of the same date", partner)
    for row, drawn in undated.fixed.items():
        known("A row of a fixed year", row)
        if not year - CENTURY_YEARS < drawn <= year:
            raise DatingError(f"Row {row} has the fixed year {drawn}, outside the century of "
                              f"{year}.")
    for what, bounds in (("latest", undated.latest), ("earliest", undated.earliest)):
        for row, bound in bounds.items():
            known(f"A row of an {what} year", row)
            if not year - CENTURY_YEARS < bound <= year:
                raise DatingError(f"Row {row} has the {what} year {bound}, outside the century "
                                  f"of {year}.")

    begins = _beginnings(undated, events)
    preds: dict[Identity, set[Identity]] = {
        e.id: {c for c in e.caused_by if c in events} for e in events.values()}
    for row, partner in undated.same_date.items():
        # Rows of one date share their bounds: the partner waits for the row's causes.
        preds[row].add(partner)
        preds[partner].update(c for c in preds[row] if c != partner)
    for sack, (draft, _, _) in sacks.items():
        preds[sack].add(draft.parent)
    for rows in undated.rows.values():
        for fact in rows.facts:
            began = begins.get(fact.s)
            if fact.by is not None and fact.by in events and began is not None and \
                    began != fact.by:
                # An event that sets a fact on an entity of the century follows its birth.
                preds[fact.by].add(began)
    _after_named(undated.same_date, events, begins, preds)
    bounded = _sacks_first(undated, events, drafts, sacks, preds)
    latest: dict[Identity, int] = {}
    for event in events.values():
        if _kept(event):  # dated by a schedule or by its author
            for entity in names(event):
                began = begins.get(entity)
                if began is not None and began != event.id:
                    latest[began] = min(latest.get(began, event.start.year), event.start.year)
    return _Century(year, days, events, stage, drafts, sacks, begins, preds, latest, bounded)


def _kept(event: Event) -> bool:
    """A row whose date is kept: dated by a schedule (not at precision ``century``), or
    authored."""
    return event.start.precision is not Precision.CENTURY or event.origin is Origin.AUTHORED


def names(event: Event) -> set[Identity]:
    """The entities an event names: its participants and the targets of its effects."""
    named = {who.id for who in event.who}
    named.update(effect.target for effect in event.effects if isinstance(effect.target, Identity))
    return named


def _after_named(same_date: Mapping[Identity, Identity], events: Mapping[Identity, Event],
                 begins: Mapping[Identity, Identity], preds: dict[Identity, set[Identity]]
                 ) -> None:
    """An event follows the beginning of every entity of the century it names, unless that
    beginning follows from the event: the event causes it, directly or through other rows
    of the century, or shares its date. So an heir born of a kingdom's end begins after
    the end, and a kingdom that only takes land from it has begun before."""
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

    added: list[tuple[Identity, Identity]] = []
    for event in events.values():
        for entity in names(event):
            began = begins.get(entity)
            if began is None or began == event.id or event.id in causes_of(began):
                continue
            if same_date.get(event.id) == began or same_date.get(began) == event.id:
                continue
            added.append((began, event.id))
    for began, event_id in added:
        preds[event_id].add(began)
    for row, partner in same_date.items():
        preds[partner].update(c for c in preds[row] if c != partner)


def _sacks_first(undated: Undated, events: Mapping[Identity, Event],
                 drafts: Mapping[Identity, WarDraft],
                 sacks: Mapping[Identity, tuple[WarDraft, Sack, SackKind]],
                 preds: dict[Identity, set[Identity]]) -> dict[Identity, set[Identity]]:
    """A sack of a planned war is dated by the war's plan alone, inside its span. A row it
    would otherwise wait for and its war does not (a war without a plan that stormed the
    town, the founding of a town it names) comes after it instead and, as a hash places
    it, no later than its year: the town a conqueror stormed stood by then. A row no hash
    places (another planned war that sacked the town) is waited for by the sack's war."""

    def placed(row: Identity) -> bool:  # dated by ``placement.place`` (``_date_event``)
        settled = row in undated.fixed or (
            row in undated.results and any(c in drafts for c in preds[row]))
        return not (_kept(events[row]) or row in drafts or row in undated.same_date
                    or row in sacks or settled)

    above: dict[Identity, set[Identity]] = {}

    def causes_of(row: Identity) -> set[Identity]:
        if row not in above:
            seen: set[Identity] = set()
            stack = [row]
            while stack:
                for cause in preds[stack.pop()]:
                    if cause not in seen:
                        seen.add(cause)
                        stack.append(cause)
            above[row] = seen
        return above[row]

    moves = [(sack, draft.parent, {c for c in preds[sack] if c != draft.parent
                                   and c not in causes_of(draft.parent)})
             for sack, (draft, _, _) in sacks.items()]
    bounded: dict[Identity, set[Identity]] = {}
    for sack, war, rows in moves:
        preds[sack] = {war}
        for row in rows:
            if placed(row):
                preds[row].add(sack)
                bounded.setdefault(sack, set()).add(row)
            elif war not in causes_of(row):
                preds[war].add(row)
    return bounded


def _beginnings(undated: Undated, events: Mapping[Identity, Event]) -> dict[Identity, Identity]:
    """The event that begins each entity of the century, by its first participant."""
    kinds = frozenset(kind for kinds in BEGINS.values() for kind in kinds)
    first: dict[tuple[EventKind, Identity], Identity] = {}
    for event in events.values():
        if event.who and event.kind in kinds:
            key = (event.kind, event.who[0].id)
            if key in first:
                raise DatingError(f"Events {first[key]} and {event.id} both begin "
                                  f"{event.who[0].id}.")
            first[key] = event.id
    begins: dict[Identity, Identity] = {}
    for rows in undated.rows.values():
        for entity in rows.entities:
            found = [first[(kind, entity.id)] for kind in sorted(BEGINS.get(entity.kind, ()))
                     if (kind, entity.id) in first]
            if len(found) != 1:
                raise DatingError(f"Entity {entity.id} of the century of {undated.year} has "
                                  f"{len(found)} events that begin it, not one.")
            begins[entity.id] = found[0]
    return begins


def _order(century: _Century) -> list[Identity]:
    """The events in topological order of ``preds``, ties by identity."""
    after: dict[Identity, list[Identity]] = {e: [] for e in century.events}
    waiting = {e: len(p) for e, p in century.preds.items()}
    for e, p in century.preds.items():
        for c in p:
            after[c].append(e)
    ready = [(str(e), e) for e, n in waiting.items() if n == 0]
    heapq.heapify(ready)
    order: list[Identity] = []
    while ready:
        _, e = heapq.heappop(ready)
        order.append(e)
        for f in after[e]:
            waiting[f] -= 1
            if waiting[f] == 0:
                heapq.heappush(ready, (str(f), f))
    if len(order) < len(century.events):
        left = {e for e, n in waiting.items() if n > 0}
        cycle = _cycle(left, century.preds)
        named = ", ".join(f"{century.events[e].kind} {e}" for e in cycle)
        raise DatingError(f"The causes of the century of {century.year} make a cycle: {named}.")
    return order


def _cycle(left: set[Identity], preds: Mapping[Identity, set[Identity]]) -> list[Identity]:
    """One cycle among events that never became ready, by following causes."""
    at = min(left, key=str)
    seen: dict[Identity, int] = {}
    path: list[Identity] = []
    while at not in seen:
        seen[at] = len(path)
        path.append(at)
        at = min((c for c in preds[at] if c in left), key=str)
    return path[seen[at]:]


# -- dating -------------------------------------------------------------------------------------


@dataclass
class _Dates:
    starts: dict[Identity, StandardDate] = field(default_factory=dict[Identity, StandardDate])
    lasts: dict[Identity, Duration | None] = field(default_factory=dict[Identity, Duration | None])
    ends: dict[Identity, _End] = field(default_factory=dict[Identity, _End])
    wars: dict[Identity, spans.War] = field(default_factory=dict[Identity, spans.War])
    plans: dict[Identity, Plan] = field(default_factory=dict[Identity, Plan])
    wars_before: dict[Identity, int] = field(default_factory=dict[Identity, int])


def date(undated: Undated) -> Dated:
    """Date every row of the century once, in causal order. Raises ``DatingError`` when
    the causes make a cycle or a row cannot be dated, and ``spans.SpanError`` when a war
    cannot end in its century."""
    check_century(undated.year)
    century = _gather(undated)
    if century.drafts and undated.march is None:
        raise DatingError("Wars are planned on a march ground, and none was given.")
    order = _order(century)
    dates = _Dates()
    for identity in order:
        _date_event(century, undated, dates, identity)
    births = {entity: dates.starts[event] for entity, event in century.begins.items()}
    alike = _alike(century, undated, dates)
    rows = {name: _dated_rows(century, undated, dates, births, alike, name, stage_rows)
            for name, stage_rows in undated.rows.items()}
    return Dated(rows, dates.wars, dates.plans, tuple(order))


def _date_event(century: _Century, undated: Undated, dates: _Dates,
                identity: Identity) -> None:
    event = century.events[identity]
    year, days = century.year, century.days
    preds = century.preds[identity]
    ends = [dates.ends[c] for c in preds]
    earliest = undated.earliest.get(identity)
    if earliest is not None:  # a held relation or court ended (LW-R6)
        ends.append(_End(earliest * days, False))
    last = (year + 1) * days
    late = [c for c in preds if dates.ends[c].day >= last]
    if late:
        raise DatingError(f"Event {identity} of the century of {year} follows {late[0]}, which "
                          "ends after the century.")
    dates.wars_before[identity] = max(
        (dates.wars_before[c] + (c in century.drafts) for c in preds), default=0)
    start: StandardDate
    lasts = event.lasts
    if _kept(event):  # dated by a schedule or by its author
        start = event.start
    elif identity in century.drafts:
        start, lasts = _war(century, undated, dates, identity, ends)
    elif identity in undated.same_date:
        start = dates.starts[undated.same_date[identity]]
    elif identity in century.sacks:
        start, lasts = _sack(century, undated, dates, identity)
    elif identity in undated.fixed or (identity in undated.results and any(
            c in dates.plans for c in preds)):
        start = _settled(event, undated.fixed.get(identity), ends, days)
    else:
        seed = stage_seed(undated.seed, century.stage[identity])
        start = placement.place(identity, year, seed, (_year_of(e, days) for e in ends),
                                latest=_latest(undated, identity, ends, days))
        cap = century.latest.get(identity)
        if cap is not None and start.year > cap and all(e.day // days <= cap for e in ends):
            start = StandardDate(cap, None, Precision.CENTURY)  # a dated row or a sack names it
    if not year - CENTURY_YEARS < start.year <= year:
        raise DatingError(f"Event {identity} is dated in {start.year}, outside the century of "
                          f"{year}.")
    dates.starts[identity], dates.lasts[identity] = start, lasts
    dates.ends[identity] = _end(replace(event, start=start, lasts=lasts), days)


def _war(century: _Century, undated: Undated, dates: _Dates, identity: Identity,
         ends: Sequence[_End]) -> tuple[StandardDate, Duration]:
    """A drafted war: placed after its causes, planned, dated by its plan."""
    assert undated.march is not None
    draft = century.drafts[identity]
    year, days = century.year, century.days
    seed = stage_seed(undated.seed, rule_of(draft))
    after = max((e.day for e in ends), default=(year - CENTURY_YEARS + 1) * days)
    after = max(after, (year - CENTURY_YEARS + 1) * days)
    cap = _latest(undated, identity, ends, days)
    placed = placement.place(identity, year, seed, (_year_of(e, days) for e in ends),
                             latest=cap)
    more = {} if cap is None else {"setting_out": (cap + 1) * days - 1}
    war = draft.war(placed.year, after, dates.wars_before[identity], **more)
    plan = spans.plan(war, undated.march, undated.spans, seed)
    dates.wars[identity], dates.plans[identity] = war, plan
    return spans.date_of(plan.start, days), Duration(plan.end - plan.start, DurationUnit.DAYS)


def _latest(undated: Undated, identity: Identity, ends: Sequence[_End], days: int
            ) -> int | None:
    """The last year a row an authored entry caused may start in, where what it follows
    (its other causes, the beginnings of what it names) ends no later; else that wins, and
    the entry's fate says so (``caused_late``)."""
    cap = undated.latest.get(identity)
    if cap is None or any(e.day // days > cap for e in ends):
        return None
    return cap


def _sack(century: _Century, undated: Undated, dates: _Dates,
          identity: Identity) -> tuple[StandardDate, Duration]:
    """A sack of a war: at its act, or on its day, in the war's plan. The rows it bounds
    (``_sacks_first``) take no later year than it."""
    draft, sack, kind = century.sacks[identity]
    plan = dates.plans.get(draft.parent)
    if plan is None:
        raise DatingError(f"Sack {identity} belongs to war {draft.parent}, which has no plan.")
    span = spans.sack_dates(plan, sack, kind, stage_seed(undated.seed, rule_of(draft)))
    start = spans.date_of(span.start, century.days)
    for row in century.bounded.get(identity, ()):
        century.latest[row] = min(century.latest.get(row, start.year), start.year)
    return start, Duration(span.end - span.start, DurationUnit.DAYS)


def _settled(event: Event, fixed: int | None, ends: Iterable[_End], days: int) -> StandardDate:
    """A result or a row whose year a rule drew: the latest of that year (day 1) and the
    ends of its causes; known to the day when a date known to the day decides it."""
    bounds = list(ends)
    coarse = Precision.CENTURY
    if fixed is not None:
        bounds.append(_End(fixed * days, False))
        if event.kind in _FOUNDINGS and event.who and not event.who[0].id.generated:
            coarse = Precision.YEAR  # an authored faith's founding
    latest = max(bounds, key=lambda end: (end.day, end.exact))
    if fixed is not None and not latest.exact and latest.day // days != fixed:
        coarse = Precision.CENTURY  # a cause, not the authored year, decides
    return _date(latest, days, coarse)


def _dated_rows(century: _Century, undated: Undated, dates: _Dates,
                births: Mapping[Identity, StandardDate], alike: Mapping[_Said, StandardDate],
                stage: str, rows: Rows) -> Rows:
    events = tuple(replace(e, start=dates.starts[e.id], lasts=dates.lasts[e.id])
                   for e in rows.events)
    entities = tuple(replace(e, born=births[e.id]) for e in rows.entities)
    facts = tuple(replace(f, at=_fact_date(century, undated, dates, births, alike, stage, f))
                  for f in rows.facts)
    return Rows(entities, events, facts)


type _Said = tuple[Identity, Predicate]  # a fact's subject and predicate


def _alike(century: _Century, undated: Undated, dates: _Dates) -> dict[_Said, StandardDate]:
    """By subject and predicate, the earliest date of a fact of the century set by an
    event."""
    found: dict[_Said, StandardDate] = {}
    for rows in undated.rows.values():
        for fact in rows.facts:
            if fact.by is not None and fact.by in century.events:
                at = _by_date(dates, fact.by, century.days)
                key = (fact.s, fact.p)
                found[key] = min(found.get(key, at), at)
    return found


def _fact_date(century: _Century, undated: Undated, dates: _Dates,
               births: Mapping[Identity, StandardDate], alike: Mapping[_Said, StandardDate],
               stage: str, fact: Fact) -> StandardDate:
    """A fact is set at the date of its event (a planned war's end); one without an event
    at the date of a fact of its subject and predicate that has one (the earliest), else
    the later birth of its subject and object in the century, else a placement keyed by
    its subject; and never before its subject's birth."""
    days = century.days
    if fact.by is not None:
        if fact.by not in century.events:
            raise DatingError(f"A fact on {fact.s} {fact.p} names {fact.by}, which is not an "
                              f"event of the century of {century.year}.")
        return _by_date(dates, fact.by, days)
    at = alike.get((fact.s, fact.p))
    if at is None:
        born = [births[e] for e in (fact.s, fact.o) if e is not None and e in births]
        if born:
            at = max(born, key=lambda d: _start_day(d, days))
        else:
            at = placement.place(fact.s, century.year, stage_seed(undated.seed, stage))
    birth = births.get(fact.s)
    if birth is not None and _start_day(birth, days) > _start_day(at, days):
        at = birth
    return at


def _by_date(dates: _Dates, by: Identity, days: int) -> StandardDate:
    plan = dates.plans.get(by)
    return dates.starts[by] if plan is None else spans.date_of(plan.end, days)
