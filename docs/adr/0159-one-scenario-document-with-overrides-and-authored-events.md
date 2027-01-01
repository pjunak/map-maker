# ADR-0159: One scenario document with generated defaults, overrides and authored events

- Status: accepted (implemented: the scenario document LW-A2, authored events LW-E1 and
  wards LW-E2; places set by hand, LW-E4, and disasters, LW-E3, are planned)
- Date: 2026-11-18
- Evidence: [faith and division](../research/living-world/2026-11-13-faith-and-division.md),
  [frontiers of faith and authored situations](../research/living-world/2026-11-13-frontiers-of-faith-and-authored-situations.md),
  [settlement gazetteer](../research/living-world/2026-11-10-settlement-gazetteer.md).
- Plan: [scenario](../strategy/living-world/scenario.md), tracks A and E.

## Context

The owner wants believable history from defaults and also points that must happen: a
great battle, a faith that rises, a city spared by a divine being. Such points need
not follow from the history. The prototype grew eleven kinds of pin (`region`,
`court`, `people`, `seat`, `union`, `relation`, `crown`, `annex`, `secede`, `revolt`,
`yield`), one per rule, in the faith document. Tests showed that what is set by hand
holds and stays local: far from an edit 87 to 100 % of people kept their kingdom.

## Decision

1. One JSON document, the scenario, holds everything authored. Every value has a
   generated default. A build writes the **resolved scenario** with every default
   filled in; that file is the one to edit and feed back.
2. An **override** sets any setting or trait for a scope (the world, a circle, a named
   region, a people, a faith, a kingdom found by a selector) and a period. It replaces
   the kinds of pin that only change a rate.
3. An **authored event** has the same shape as a generated one, with a strength:
   `must` happen, `likely` (odds raised or lowered), or `never`.
4. Participants are named by identity or by a **selector**: a place, a role ("the
   kingdom that holds this place then", "its strongest neighbour").
5. Authored events are imposed forward: earlier history is not steered toward them. A
   lead-up, if wanted, is written as ordinary overrides and events. After the build
   every authored event carries a **fit note** that says how far the history
   supported it.
6. The cause of an event is free: divine, natural, unexplained, or links to events.
7. Authored input is authoritative. It is honoured exactly or the build fails with a
   message that names the entry; nothing is silently dropped.

## Alternatives considered

- **Steering earlier history toward a point:** a search over a history in which a
  3 % change of harvests re-rolls three quarters of the cities; not feasible, and the
  owner does not ask for it.
- **A kind of pin per rule:** every new rule adds a format.
- **Several documents (faiths, peoples, pins):** the prototype's state; nothing ties
  an event to a faith or a people across files.

## Consequences

- An "age of strife" or a cursed land is one override.
- The resolved scenario makes a round trip: build, edit a value, build again.
- The eleven pins of the prototype map onto overrides and events
  ([table](../strategy/living-world/scenario.md#from-the-prototypes-pins)).

## Refinements

2026-11-20, from authored events (LW-E1):

- The selectors of a lasting event resolve anew in every century it acts in; a kingdom
  scope found by a selector is resolved once and carried.
- Imposed forward holds at the century: centuries before an entry's start are unchanged,
  and within its century the outcome is the one set.
- Overrides with a scope reach only the rules that read a setting per place or per
  kingdom; any other setting in a narrower scope is refused by name.
- A war set by hand keeps the two kingdoms out of one bloc for its years.
- Towns and facts set by hand are refused until a rule places an authored town (LW-E4).

2026-11-21, from the game master's tools (ADR-0172, ADR-0175):

- Entries have an order of precedence and each reports its fate. An entry no rule
  can honour still stops the build.
- A goal tries draws for a state wanted at a date and reports whether it was
  reached. History is still only imposed forward.
- Tools that shape a history write entries of this one document.
