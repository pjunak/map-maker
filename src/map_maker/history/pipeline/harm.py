"""The judge of harm (LW-R8): which harms of a century's wars, raids and unrest fall on a
day a ward of their town holds.

The rules of wars, raids and plunder draw what they do without reading a ward, and the
first dating (``dating.py``) gives each harm its day. ``judge`` takes them by day, then
identity. A harm on a day that a ward of its town against it holds is turned away
(``wards.Turned``); every other stays as it is, with its date:

- **Days.** A ward holds whole days. A harm known only to its year (unrest, a sack of a war
  without a march) counts on that year's first day. A town founded in the century has no
  rows: its harm counts on the century's last day.
- **One act of several harms.** What one war does to a town is one row, and its harms are
  weighed one by one: a ward against ``conquest`` alone leaves the plunder of the march.
- **The days are spent.** The war or raid keeps its dates and its end. In its plan the act
  is no longer ``sacked``: the target surrendered, the stronghold was taken.
- **A raid goes on** to the first of the towns ahead of it (``Plan.ahead``) that it reaches
  on that day or later, that stood when the century began, that it has not visited and
  whose sack ends by the latest end of a war of the century and before the first row that
  follows from the raid, such as an entry it caused. That visit is judged on its own day.
  With none left it goes home. The visit adds a sack and the raid ends no earlier than it.
- **Storms.** A conqueror who moves his court into a town storms it on the century's last
  day (``Storms``, asked by the towns stage). Where his war has an act at the town
  already, the storm is part of it: it stands with an act that stands, and with one that
  was turned away whole there is none.

So a ward removes harms, adds ``spared`` rows and changes only what follows from the towns'
losses: nothing dated before its first day but the length of a raid it sent on.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from heapq import heappop, heappush
from itertools import count

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.dates import Duration, DurationUnit, date_of, first_day
from map_maker.history.domain.ids import Identity
from map_maker.history.pipeline import plunder, wards
from map_maker.history.pipeline.dating import Dated, Rows
from map_maker.history.pipeline.marches import WarDraft, with_sacks
from map_maker.history.pipeline.plunder import Act, Plundered
from map_maker.history.pipeline.spans import (
    Ground,
    How,
    Plan,
    Sack,
    SackKind,
    SpanSettings,
    Spot,
    latest_end,
)
from map_maker.history.pipeline.wards import Turned, Wards

type B = NDArray[np.bool_]
type I64 = NDArray[np.int64]
type F64 = NDArray[np.float64]


@dataclass(frozen=True, eq=False)
class Judged:
    """The century's harms once judged: the first dating without the rows that were turned
    away and with the visits of raids sent on; the wars' drafts with the sacks that stand;
    the acts that stand; the harms turned away; and the town and cause of each act turned
    away whole."""

    dated: Dated
    drafts: tuple[WarDraft, ...]
    acts: tuple[Act, ...]
    turned: tuple[Turned, ...] = ()
    gone: frozenset[tuple[int, Identity]] = frozenset()


@dataclass(frozen=True)
class Storms:
    """The judge of the century's storms, as the towns stage asks it."""

    judged: Judged
    ward: Wards
    town_ids: Sequence[Identity]
    last_day: int

    def held(self, town: int) -> tuple[Identity, ...]:
        """The wards that hold the town against a storm of the century's last day."""
        return self.ward.holding(self.town_ids[town], wards.CONQUEST, self.last_day)

    def stands(self, town: int, taking: Identity | None) -> bool:
        """Whether a conqueror who moves his court into the town storms it: his war
        (``taking``) has done the town a harm that stands, or has done it none yet and no
        ward holds the last day."""
        mine = [a for a in self.judged.acts if a.town == town and a.row is not None
                and taking is not None and a.cause == taking]
        return bool(mine) or not ((town, taking) in self.judged.gone or self.held(town))

    def turned(self, away: Sequence[tuple[int, Identity | None, Identity]]
               ) -> tuple[Turned, ...]:
        """The storms of ``away`` (the town, the taking and the conqueror) as harms turned
        away on the last day; none for one whose war's act was turned away before."""
        return tuple(Turned(self.town_ids[t], wards.CONQUEST, taking, conqueror, self.held(t), None)
                     for t, taking, conqueror in away if (t, taking) not in self.judged.gone)


def judge(year: int, settings: SpanSettings, dated: Dated, plundered: Plundered,
          ward: Wards | None, old: B, towns: I64, town_ids: Sequence[Identity], lon: F64,
          lat: F64) -> Judged:
    """Every harm of ``plundered`` (dated by ``dated``, the first dating of the century
    ending in ``year``) held against the wards of its day. ``towns`` are the nodes of the
    century's towns, ``town_ids`` their identities, ``old`` those that stood before it."""
    if ward is None:
        return Judged(dated, plundered.drafts, plundered.acts)
    days = settings.days_per_year
    last_day = (year + 1) * days - 1
    events = {e.id: e for e in dated.rows[plunder.STAGE].events}
    drafts = {draft.parent: draft for draft in plundered.drafts}
    plans = dict(dated.plans)
    kinds = {sack.id: kind for draft in plundered.drafts for sack, kind in draft.sacks}
    standing = {town: t for t, town in enumerate(town_ids) if old[t]}
    seen = {(act.cause, act.town) for act in plundered.acts}  # a raid visits a town once
    follows = _followed(dated, days)
    number = count()
    queue: list[tuple[int, str, int, Act]] = []
    acts: list[Act] = []
    turned: list[Turned] = []
    gone: set[tuple[int, Identity]] = set()

    def propose(act: Act) -> None:
        day = last_day if act.row is None else first_day(events[act.row].start, days)
        heappush(queue, (day, str(act.row or town_ids[act.town]), next(number), act))

    def go_on(raid: Identity, attacker: Identity | None, day: int) -> None:
        """Propose the visit of a raid turned away on ``day`` to the next town ahead."""
        plan = plans[raid]
        latest = min([latest_end(year, dated.wars[raid].depth, settings),
                      *(first for first in follows.get(raid, ()) if first >= plan.end)]
                     ) - plan.sack_days
        for town, index in plan.ahead:
            reached = plan.road[index][1]
            t = standing.get(town)
            if t is None or (raid, t) in seen or not day <= reached <= latest:
                continue
            seen.add((raid, t))
            node = int(towns[t])
            row = replace(
                plunder.sack_row(year, town, node, raid, attacker, lon, lat),
                start=date_of(reached, days), lasts=Duration(plan.sack_days, DurationUnit.DAYS))
            events[row.id], kinds[row.id] = row, SackKind.PRIZE
            plans[raid] = plan.sent_on(town)
            drafts[raid] = with_sacks(
                drafts[raid], [(Sack(row.id, Spot(town, node)), SackKind.PRIZE)])
            propose(Act(t, raid, attacker, frozenset({wards.RAID}), plunder.PRIZE, row.id))
            return

    for act in plundered.acts:
        propose(act)
    while queue:
        day, _, _, act = heappop(queue)
        town, row = town_ids[act.town], act.row
        held = {harm: by for harm in sorted(act.harms) if (by := ward.holding(town, harm, day))}
        at = None if row is None else events[row].start
        turned += (Turned(town, harm, act.cause, act.attacker, by, at)
                   for harm, by in held.items())
        left = act.without(held.keys())
        if left.harms:
            acts.append(left)
        elif row is not None:
            del events[row]
            if act.cause is not None:
                gone.add((act.town, act.cause))
            if act.cause in drafts:
                drafts[act.cause] = _unsacked(drafts[act.cause], row)
                plans[act.cause] = _spared(plans[act.cause], kinds[row])
        if wards.RAID in held and row is not None and act.cause is not None:
            go_on(act.cause, act.attacker, day)
    rows = {**_lengthened(dated, plans), plunder.STAGE: Rows(events=tuple(events.values()))}
    return Judged(replace(dated, rows=rows, plans=plans), tuple(drafts.values()), tuple(acts),
                  tuple(turned), frozenset(gone))


def _followed(dated: Dated, days: int) -> dict[Identity, list[int]]:
    """By cause, the days its end must not pass for the rows that name it: a row's first
    day, or the end of the year it is known by."""
    found: dict[Identity, list[int]] = {}
    for rows in dated.rows.values():
        for event in rows.events:
            for cause in event.caused_by:
                found.setdefault(cause, []).append(
                    first_day(event.start, days) + (days if event.start.day is None else 0))
    return found


def _unsacked(draft: WarDraft, row: Identity) -> WarDraft:
    """The draft without the sack ``row``."""
    return replace(draft, sacks=tuple(s for s in draft.sacks if s[0].id != row))


def _spared(plan: Plan, kind: SackKind) -> Plan:
    """The plan of a war whose sack of ``kind`` was turned away: its target surrendered, or
    the stronghold was taken without its town."""
    ground = {SackKind.TARGET: Ground.TARGET, SackKind.STRONGHOLD_TOWN: Ground.STRONGHOLD
              }.get(kind)
    return replace(plan, acts=tuple(
        replace(act, sacked=False,
                how=How.SURRENDERED if act.how is How.STORMED else act.how)
        if act.sacked and act.ground is ground else act for act in plan.acts))


def _lengthened(dated: Dated, plans: Mapping[Identity, Plan]) -> dict[str, Rows]:
    """The dated rows with the length of each raid that was sent on."""
    longer = {war for war, plan in plans.items() if plan.end != dated.plans[war].end}
    if not longer:
        return dict(dated.rows)
    out: dict[str, Rows] = {}
    for stage, rows in dated.rows.items():
        out[stage] = replace(rows, events=tuple(
            replace(e, lasts=plans[e.id].span.lasts) if e.id in longer else e
            for e in rows.events))
    return out
