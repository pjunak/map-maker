# Track C: ages and festivals

Names, pages, search and calendars are built ([guide](../../../world-history.md),
[data model](../data-model.md#names)). [Board](README.md#board)

## LW-C6: Ages and festivals

- **Checked 2027-01-01:** right. Local calendars already hold festivals on fixed days that the
  owner writes; this adds those that come from the history.
- **Direction:** one step for ages, small festivals and moons. Whether a festival is stored
  with a keeper and lapses fifty years after the keeper is gone, or is drawn when a page is
  drawn, awaits the owner
  ([outside view](../../../research/living-world/2026-12-03-outside-view-on-the-living-world.md#play-packages-that-need-a-design)).
- **Status:** design first. **After:** nothing open.
- **Settle:**
  - ages: named spans of the standard calendar ("the Third Age begins at the
    Sundering"). Set by hand in the scenario with the event that begins each; offered
    from the record's greatest events for the owner to accept. How a date reads with
    its age on pages, and how an age differs from the era of a local calendar;
  - festivals of a town, a kingdom and a faith from their own dated events: a
    founding, a sparing by a ward, a siege that failed, a court's conversion, a union;
    a fair by a town's place among markets. Where the event has no day, the day
    of `pipeline/event_days.py`, so a campaign's forecast and the festival agree. How
    many a town keeps by its size, when one fades, and its name;
  - where they show: the note of a settlement, with its smaller local festivals; the
    page of a faith and a kingdom; the campaign's page of the world now
    (the campaign's `now.md`), and the player export at the level of the event behind them.
  - moons: their periods in the standard calendar and the phase on a date, for pages and
    the campaign's present.
- **Leave out:** daily weather (ADR-0173); what a season is like (LW-I12).
