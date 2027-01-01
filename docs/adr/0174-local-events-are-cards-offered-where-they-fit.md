# ADR-0174: Local events are cards offered where they fit

- Status: accepted (implemented: LW-G6, with 66 cards in the library; the effects of a
  played card on the world are planned with LW-G3)
- Date: 2026-11-21
- Evidence: a prototype on the rehearsal build, 66 cards on 99,807 towns; numbers in
  [LW-G6](../world-history.md#local-events).
- Plan: [local events](../world-history.md#local-events).

## Context

The history decides kingdoms, wars and faiths by century. What a party meets is
smaller: an inquisition going round a kingdom whose one lawful faith has a neighbour
of another, growing faith; a fair; a feud. The owner wants these as a library that
grows: most offered from the circumstances of a place, and others written by hand and
used wherever they fit when the party comes by. The game master must see what fits
while planning, not only on arrival.

## Decision

1. **A card** has an identity, tests, a text with slots and, optionally, effects.
   - Tests are asked of the record at a date: the kingdom, faith and people of a
     place, its land, a frontier, events of the last years. They are the tests of the
     finder (LW-K1).
   - Slots take the names of the place: its kingdom, ruler, faith, town.
   - Effects have the shape of an authored event (ADR-0162).
2. **One format, two sources:** cards that come with the tool, and the owner's own
   files.
3. **A card is offered for a place and a date** when its tests hold there:
   - near a position, within a distance, for planning;
   - everywhere a given card fits;
   - at the party's place.

   The same place, date and cards give the same offers.
4. **Cards never write the record.** The campaign keeps what the game master did with
   an offer: pinned to a place and date, dismissed, or played.
5. **A played card is an entry of the campaign's log** (ADR-0167). Its effects act
   only in a build continued from the present.
6. Offers are for the game master. What players learn of a played card follows the
   knowledge rules like any event (ADR-0166).

## Alternatives considered

- **Generate local events into the record at build time:** the record of 3,000 years
  would grow by orders of magnitude for events nobody reads, and the fitted figures of
  the history would have to be held again.
- **Hand-made events as authored events of the scenario:** they are tied to the
  party's presence, which the scenario does not know.

## Consequences

- The finder and the cards use one module of tests.
- The library can grow without a change of the history's algorithms.
- Hooks (LW-G4) are cards that come with the tool.

## Refined 2026-12-30: when it was designed (LW-G6)

- **An offer lasts, and is not a yes or no of the day.** "The same place, date and cards give
  the same offers" (decision 3) also holds for a tool that shuffles its page every morning. So
  each card cuts time into turns, an offer stands for one of them with a first and a last
  day. What a town is, is asked at the present (a siege changes the offers at once); what
  counts years is asked at the turn's first day.
- **Fitting is not being offered.** A town of the prototype fits 24 of 66 cards on average. Of
  the towns near each other that fit, one has the card, and no other for a year or more.
  "Everywhere a given card fits" is therefore two answers: how many towns fit, and where it
  is offered now.
- **An event of the record or of the campaign's forecast may bring a card,** also before its
  day: strangers buy oats before an army comes. The record itself is still never written.
- **Some cards travel.** The owner's inquisition goes round: a card may have stops, and is in
  the next town when its days are over.
- **A hand-written card that waits for the party** is not a second kind of card: the game
  master pins it without a place, and it is offered in the first town that fits.
- **Persons** are the residents of LW-D2, not invented names, so a card's miller is the miller
  of the town's page. Offices have a stand-in until LW-D3.
- **A pinned or played offer keeps its words.** Cards and tool may change; what was told at the
  table does not.
- **Cards are TOML files.** The scenario stays JSON: a tool writes it. Cards are prose that a
  person writes, and no tool writes them.

## Refined 2026-12-30: from the first build (LW-G6, commits 1 to 4)

- **A round comes from the court and goes back there,** so a capital is no stop.
- **An offer with nothing to name is given up,** such as the capital of a kingdom without one,
  like an offer whose part finds nobody.
- **A town that the game master saves keeps its people:** residents are worked out from the
  campaign's events, not the build's.

## Refined 2026-12-30: what a campaign keeps (LW-G6, commits 5 and 6)

- **What is kept holds its own words.** A pinned or played offer keeps its texts, its ends, its
  people and its last day in `cards.jsonl`, so no later change of a card, the tool or the date
  alters what was told at the table.
- **One line for each card and town,** and one for the card itself, which waits for a place or is
  dismissed from the campaign.
- **The owner's cards are read beside the tool's.** They replace a card by its identity and
  switch cards or subjects off.
- **Nothing of a card reaches the players' version** until its entry of the log does (LW-G3).
