# Research by area

Dated reports: what was asked, how it was measured, the figures, and what was decided.
Each area has a folder with its own index, newest first, one result a line.

| Area | Reports | Conclusions |
|---|---|---|
| Source maps, drawn features, wonders | [authoring](authoring/README.md) | [decisions](../decisions/authoring.md) |
| Land relief: uplift, erosion, relief stitched from Earth | [relief](relief/README.md) | [decisions](../decisions/relief.md) |
| Sea floor, shelves, coast step | [sea-and-coast](sea-and-coast/README.md) | [decisions](../decisions/sea-and-coast.md) |
| Climate, ice, rivers and lakes of the planet | [climate-and-water](climate-and-water/README.md) | [decisions](../decisions/climate-and-water.md) |
| Regional, province and local maps | [regional-maps](regional-maps/README.md) | [decisions](../decisions/regional-maps.md) |
| Map themes, globe, desktop app | [maps-and-app](maps-and-app/README.md) | [decisions](../decisions/maps-and-app.md) |
| Generated history, persons, campaign, land cover | [living-world](living-world/README.md) | [decisions](../decisions/living-world.md) |
| Technology, speed and memory | [engineering](engineering/README.md) | [decisions](../decisions/engineering.md) |
| Reviews of the whole project, the owner's decisions on them | [reviews](reviews/README.md) | in the page of the area |

Start with the decision page of an area: it says what the reports add up to.

- A new report is `docs/research/<area>/YYYY-MM-DD-<subject>.md`. It gets a line in the
  area's index, and its conclusion goes into the area's decision page.
- A report is evidence of its date. It is not rewritten when something changes later: the
  decision page says what holds now.
- A report whose subject has left the program leaves the tree. The reports on the local
  generator (September 2026) went this way: `git show fb2f2b5:docs/research/` lists them,
  and [retired](../decisions/retired.md) keeps what they taught.
