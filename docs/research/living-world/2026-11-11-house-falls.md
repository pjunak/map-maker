# When a house falls: what the fall of a ruling house does — 2026-11-11

Follows [ruling houses](2026-11-11-ruling-houses.md), where the fall of a
house did nothing but move the court. The owner chose to make the fall matter:
wars of succession, and an empire that loses its clients.
Catalog entry: D35 in the [decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. Does the fall of a real house bring a sack to its capital?
2. In the generated history, do empires break up when their house falls?
3. Which rules make the fall of a house matter among its neighbours, and
   what do they cost?

## Answer in short

- **A fallen house brings no sack of its own.** A real capital that kept its
  court through a century was plundered as often as any other city: 4.3 %
  against 4.6 %. A plunder goes with a court that leaves or arrives (16 and
  17 %), and the generated history has that already (18 and 19 %).
- **Generated empires broke up as often as real ones, but not when their
  house fell.** Of the changes to a smaller sovereign, 60 and 63 % came in a
  century when the old sovereign's house fell or its kingdom ended. That is
  little more than chance.
- **One rule ties the two: an overlord keeps his clients while his house
  stands.** When it falls the bond is gone. Then 74 and 72 % of break-ups come
  with the fall of the house, and the fit to Earth holds.
- **Weakness after a fall is not worth its cost.** A kingdom that counts for
  less in the century its house fell comes under a neighbour for a century and
  is free again. Empires then last one century, and the new sovereign seldom
  sits in the old capital.
- **The price of the loyal overlord is repeatability.** Under a 3 % richer
  harvest 85 % of people are in the same empire in both worlds, against 89 %
  with houses alone.

## Method

**Earth.** The city table of Bosker, Buringh and van Zanden marks how often a
city was plundered in each century; it is read here by whether the city was a
capital at the start and the end of the century. For what follows a state,
the Seshat figures of the last report stand: the successor is smaller in 22 %
of successions, about as large in 45 % and larger in 32 %. By Seshat's
counting every such change is the end of a state.

**Generated.** The sovereign over a place, the places and the sizes are those
of the last report. New here: of the centuries in which the head of the bloc
over a place changed, the share in which the old head's house fell or its
kingdom ended. A house falls in 37 % of a kingdom's centuries and a kingdom
ends in 13 %, so about half is chance.

**Rules tested** (mode `strife` of `t2_towns.py`; seven variants on one world,
three on both):

| | |
|---|---|
| Loyal overlord | An overlord keeps a client he had the century before while his own house stands, down to 0.6 of what makes an overlord, until another presses 1.5 times harder. When his house falls the bond is gone, and the client stays only if he still presses hard enough. |
| Weakness | In the century its house fell, a kingdom presses on its neighbours and resists them with a share of its people (0.85, 0.7 or 0.5). |

Neither changes the land of a kingdom or its towns' sizes directly.

## 1. Plunder and the court

Cities of 5,000 and more at the start of a century:

| | Cases | Plundered in the century |
|---|---:|---:|
| A capital that kept its court | 210 | 4.3 % |
| A capital that lost its court | 43 | 16.3 % |
| A city that won a court | 48 | 16.7 % |
| A city that was no capital | 2,189 | 4.6 % |

- **Keeping the court means no more plunder than elsewhere.** A change of
  house that leaves the court in place is not seen in the plunder figures.
- **A court that moves and a plunder go together**, in both directions.
- **A plunder costs an ordinary city a fifth of its place** in the century
  (0.79 against 0.97 for the unplundered, 92 cases). The nine plundered
  capitals that kept their court lost less (0.94 against 1.07).

So no sack was added to the fall of a house.

## 2. The rules, one world

At the 100 largest towns of the first world:

| Rule | Changes of sovereign a century | Smaller, as large, larger | In the old capital | Break-ups with a fallen house | Take-overs with a fallen house | Empires that ended (median, mean years) | Overlord kept a century on |
|---|---:|---:|---:|---:|---:|---:|---:|
| Earth | 0.62 | 22, 45, 32 % | 37 % | | | 210; about 220 | |
| Houses only | 0.62 | 24, 51, 26 % | 39 % | 60 % | 53 % | 200, 264 | 74 % |
| Loyal overlord | 0.58 | 27, 47, 26 % | 37 % | 74 % | 57 % | 200, 293 | 76 % |
| Weak at 0.85 | 0.60 | 25, 50, 25 % | 35 % | 63 % | 66 % | 100, 226 | 71 % |
| Weak at 0.7 | 0.62 | 30, 42, 29 % | 26 % | 60 % | 68 % | 100, 209 | 63 % |
| Weak at 0.5 | 0.65 | 29, 41, 30 % | 14 % | 60 % | 68 % | 100, 212 | 53 % |
| Loyal, weak at 0.7 | 0.58 | 32, 40, 28 % | 25 % | 79 % | 69 % | 200, 251 | 66 % |
| Loyal, weak at 0.85 | 0.56 | 32, 42, 27 % | 31 % | 76 % | 63 % | 200, 255 | 72 % |

- **Loyalty ties the break-up to the house** and changes little else.
- **Weakness ties the take-over to the house**, but by churn: at half
  strength a kingdom keeps its overlord from one century to the next in 53 %
  of cases against 74 %, and the new sovereign sits in the old capital in
  14 %. The kingdom comes under a neighbour of its own size for one century.
- **Weakness alone does nothing for break-ups.**

## 3. Three candidates, two worlds

| Measure | Earth | Houses only | Loyal overlord | Loyal, weak at 0.85 |
|---|---:|---:|---:|---:|
| Changes of sovereign per place and century | 0.62 | 0.62 and 0.64 | 0.58 and 0.63 | 0.56 and 0.63 |
| The new sovereign is smaller, about as large, larger | 22, 45, 32 % | 24, 51, 26 % and 21, 57, 22 % | 27, 47, 26 % and 25, 51, 24 % | 32, 42, 27 % and 29, 43, 28 % |
| It sits in the capital of the old one | 37 % | 39 % and 42 % | 37 % and 39 % | 31 % and 32 % |
| Break-ups that come with a fallen house | | 60 % and 63 % | 74 % and 72 % | 76 % and 81 % |
| Take-overs that come with a fallen house | | 53 % and 55 % | 57 % and 56 % | 63 % and 65 % |
| Empires that ended: median, mean years | 210; about 220 | 200, 264 and 200, 268 | 200, 293 and 200, 268 | 200, 255 and 200, 249 |
| Capitals of 5,000 and more that lose the court in a century | 17 % | 15 % and 16 % | 15 % and 16 % | 16 % and 16 % |
| People in the same empire, or in none, in both worlds: median century, worst century | | 89 %, 75 % | 85 %, 69 % | 81 %, 54 % |
| Capitals within 30 km of a capital of the other world | | 41 % | 41 % | 41 % |

- **The loyal overlord keeps the fit of the last report** and moves three in
  four break-ups to the fall of a house.
- **Adding weakness ties a little more and costs twice as much**: the capital
  is kept less often, and empires repeat in 81 % of people, 54 % in the worst
  century.
- **Weakness at 0.85 alone** repeats no better than loyalty (84 %, 63 %).
- **Towns do not change**: the 100 largest turn over as before (80, 63 and 52
  left after one, three and five centuries), 84 % of towns change in the same
  direction under the richer harvest, and 73 % of new houses come in the same
  century.

## Layers

The pages were rebuilt for the history with the loyal overlord (region 9.1 MB,
whole planet 5.9 MB) and opened; they load without errors.

- **The list of events** now says when an empire lost kingdoms with the fall
  of its house, as in "Rosaesia lost Corouwyn, Draaelund, Helyden, Falouria
  and others when its house fell". The region page has 17 such events, the
  planet page 121 (it lists the 40 largest events of a century).
- With weakness switched on, the list also says when a kingdom came under a
  neighbour, and the pointer box marks a kingdom in strife.

## What this settles

Recommendations, for the owner to accept or change:

1. **The fall of a house brings no sack.** A sack stays with a court that
   leaves because its kingdom was taken.
2. **An overlord keeps a client while his own house stands**, down to 0.6 of
   what makes an overlord, until another presses 1.5 times harder.
3. **No weakness after a fall.** It stays a setting: a war of succession that
   the owner writes into one kingdom and century can use it.
4. **Break-ups are measured against the fall of a house**: the share of
   changes to a smaller sovereign that come with it.

## Problems found

- **Memory costs repeatability**, as [wars and unions](2026-11-11-wars-and-unions.md)
  found for any memory: 85 % of people in the same empire under a richer
  harvest against 89 %.
- **A take-over is still not tied to the house**: 57 and 56 % come with its
  fall, about chance.
- **Empires live a little long** with loyalty: 293 and 268 years on average
  against about 220.
- **A war costs the towns nothing.** A real plunder cost an ordinary city a
  fifth; generated towns have calamities of their own, but none follows an
  army. ([Costly wars](2026-11-11-costly-wars.md) adds armies that plunder.)
- **Unchanged from the last report:** a court returns to a former capital too
  often (15 and 16 % against 2 %), too few houses end young, and a sovereign
  that is smaller or larger seldom sits in the old capital.

## Limits

- One world and one changed harvest.
- The plunder figures rest on 9 plundered capitals that kept their court.
- "With a fallen house" counts a kingdom that ended as a fallen house, and
  half of it is chance.
- No product code, schema or test changed.

## Sources

- Bosker, M., Buringh, E. and van Zanden, J. L. (2013). From Baghdad to
  London. *Review of Economics and Statistics* 95.
  [Replication data](https://doi.org/10.7910/DVN/24747), Harvard Dataverse,
  CC0. Downloaded, measured and deleted.
- The Seshat figures and the lives of real empires are those of
  [ruling houses](2026-11-11-ruling-houses.md) and
  [wars and unions](2026-11-11-wars-and-unions.md).

## Files

Scripts and results are kept locally in `artifacts/research-notes/living-world/`,
not tracked: `t2_towns.py` (mode `strife`; the chosen run is `strife4`, the
defaults; `STRIFE` sets the weakness), `polity.py` (`strength` in
`relations`), `t12_sovereigns.py` (changes with a fallen house),
`t3_chronicle.py` (lives of empires, and empires in two worlds),
`t5_layers.py` with `layers_viewer.html`; results under
`out/t/towns-strife4-quick-100` and `-103` (loyal overlord) and
`out/t/towns-strife-quick-100` and `-103` (with weakness at 0.85), pages under
`out/layers`. The Earth measure is
`artifacts/research-notes/town-falls/earth_plunder.py`.
