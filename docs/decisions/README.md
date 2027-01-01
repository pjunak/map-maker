# Decisions by area

One page for each area of Map Maker: what was chosen, what was tried and rejected, and
what would reopen the question. Read the page of your area before you investigate
anything in it.

| Area | Conclusions | Evidence |
|---|---|---|
| Source maps, drawn features, wonders | [authoring](authoring.md) | [research](../research/authoring/README.md) |
| Land relief: uplift, erosion, relief stitched from Earth | [relief](relief.md) | [research](../research/relief/README.md) |
| Sea floor, shelves, coast step | [sea-and-coast](sea-and-coast.md) | [research](../research/sea-and-coast/README.md) |
| Climate, ice, rivers and lakes of the planet | [climate-and-water](climate-and-water.md) | [research](../research/climate-and-water/README.md) |
| Regional, province and local maps | [regional-maps](regional-maps.md) | [research](../research/regional-maps/README.md) |
| Map themes, globe, desktop app | [maps-and-app](maps-and-app.md) | [research](../research/maps-and-app/README.md) |
| Generated history, persons, campaign, land cover | [living-world](living-world.md) | [research](../research/living-world/README.md) |
| Technology, speed and memory | [engineering](engineering.md) | [research](../research/engineering/README.md) |
| The local generator retired on 2026-11-24 | [retired](retired.md) | in Git |

Accepted architecture decisions are [ADRs](../adr/README.md), listed by the same areas.
Known misses that are left open on purpose are in
[Accepted for now](../strategy/accepted-for-now.md).

## How a page is kept

- It states the present conclusion, not its history: a changed conclusion replaces the
  old one, and Git keeps what stood there.
- `D` numbers name a family of methods, `T` numbers a trial that failed. They are stable:
  code, ADRs and reports use them. A new one takes the next free number over all pages.
- A `D` section says what is used and why, what was rejected and why, the evidence (a
  link to the dated report) and what would reopen it. A `T` section says what was tried,
  what it did, why it failed and what would justify another attempt.
- Figures belong to the report. The page repeats only those a reader needs to decide.
