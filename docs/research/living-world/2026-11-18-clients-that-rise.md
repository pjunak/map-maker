# Clients that rise: risings against an overlord — 2026-11-18

Follows [provinces that break away](2026-11-18-provinces-that-break-away.md),
which left this open: only merged kingdoms had provinces, and an empire's
clients never rose. The owner chose to let clients rise against their
overlord. Catalog entry: D35 in the [decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. How did real client states stand: how many states were clients, for how
   long, and how often did a dependency that rose in arms win?
2. How do clients leave their overlord in the prototype today?
3. Can a client rise, what should decide whether it wins, and how often
   should it rise?
4. Can it be set by hand, and do the earlier comparisons and the owner's
   notes still hold?

## Answer in short

- **Real states were often clients, and not for long.** 16 % of places
  stood under a vassal state, 28 % with states in nominal allegiance. A
  spell of vassalage lasted 119 years at the median.
- **A dependency that rose in arms won one war in four** (25 % of 57 wars,
  1816 to 2007; no older table that records who won was found).
- **The prototype's clients left in peace only.** A client leaves its crown
  in 26 % of centuries, and no army ever marched. Crowns already lose
  clients about as often as real states lost land, so risings should not
  add to the leaving.
- **Clients now rise.** A client far from its overlord's court rises with a
  chance of 0.3 a century, one under an overlord of another faith with 0.2
  more. The rising breaks its bond of loyalty, and the overlord's army
  marches on it.
- **Strength decides.** If the overlord could subject the client anew, the
  rising is put down. If not, the client breaks free. No chance of success
  is set.
- **One rising in four wins** (27 and 26 % in the two worlds), as for
  Earth's modern dependencies.
- **There are 12 and 15 risings a century**; 8 and 11 % of the clients
  rise in a century.
- **The risings replace the nameless unrest** in clients' towns far from
  the overlord's court. Plunder stays where it was (4.5 and 4.6 %; Earth
  4.8 %), but half of it now has an army and a cause, against a third
  before.
- **A rising does not change who leaves.** A client that rose left its
  crown as often as one that did not. One leaving in eleven is now a war,
  and three risings in four fail.
- **It can be set by hand**: a pin makes the clients of a circle rise, sets
  whether they win, or holds them.
- **A tested option**: clients in land disposed to division rise more. It
  holds Earth's figures too, but nothing measures it; it stays off.

## Method

**Earth.**

- *Seshat Equinox*, the variable "Supra-polity relations" of a polity:
  vassalage, nominal allegiance, alliance, personal union or none. It is
  mostly coded once for the whole polity, sometimes by dates. Places are
  followed century by century, as in the earlier reports: 342
  place-centuries under a state with a coded bond. A client below is a
  state in vassalage or nominal allegiance.
- *Correlates of War*, extra-state wars 1816 to 2007: the 61 wars of a
  state against a colony, dependency or protectorate of its own, by who
  began them and who won. Intra-state wars 1816 to 2014 over local issues
  stand beside the provinces of the last report. Both are modern.

**The prototype.** A client is a kingdom under another kingdom's crown.

- *Rising.* Each century a client rises with the chance 0.3 times how far
  its heart lies from its overlord's court (nothing within 600 km, in full
  beyond 1,200 km), plus 0.2 if its court holds another faith than its
  overlord's.
- *The bond.* A client that does not rise is kept by loyalty: while his
  house stands, its overlord holds it as long as he presses with 1.2 times
  its people. A client that rises has renounced that, and he must press
  with twice its people, as on a kingdom he never held.
- *The march.* The overlord's army marches from his court to the client's.
  Towns on its way and in the client's land are plundered as in a
  conquest. The client's capital is spared: it yields or holds out.
- *The outcome.* A client still under its old crown at the century's end
  was put down. One that is not broke free, and it and its old crown are
  enemies for that century.
- *Unrest.* Until now a client's town far from its overlord's court was
  plundered in unrest that had no name. That rule is removed; the risings
  take its place.
- *Pins.* A new pin, `revolt`, sets the chance of a rising for the clients
  with their heart in a circle (0 holds them), and may set the outcome.
  Where it sets them to win, no kingdom of the circle is given an overlord
  while the pin lasts.

"Crown" below is a kingdom with its clients; a large state is a crown of
10 million people and more.

**Runs.** Ten full histories: six settings in the first world, two of them
again in the second, and the pins twice (the second time after the pin was
made to hold what it frees). The two histories recommended in
the last report are measured again as "before". The measures are the last
1,000 years of each. Histories with the same settings are the same to the
last town until a pin first acts (checked by hash).

## 1. Earth: client states

| | Seshat |
|---|---:|
| Place-centuries under a state with a coded bond | 342 |
| The state is in vassalage | 16.4 % (12.8 to 20.7) |
| In nominal allegiance | 11.4 % (8.5 to 15.2) |
| In an alliance | 30.7 % |
| Under no bond | 41.2 % |
| A place under a client state is under one a century later | 58.9 % of 95; 65.1 % of the 86 with a coded bond |
| A place under another state comes under a client state | 12.1 % of 247; 14.0 % of the 215 coded |
| Years a spell of vassalage lasts (27 spells: quartiles) | 78, 119, 217 |
| Years in vassalage or nominal allegiance (53 spells: quartiles) | 64, 126, 212 |
| Such a spell, looked at once a century, is seen 1, 2, 3 and more times | 49, 28, 23 % |

| Correlates of War | Wars with an end | The state won | The other side won | Compromise or stalemate |
|---|---:|---:|---:|---:|
| A state against a dependency of its own, 1816 to 2007 | 57 | 71.9 % | 24.6 % (15.2 to 37.1) | 3.5 % |
| The same, 1816 to 1899 | 26 | 69.2 % | 26.9 % | 3.8 % |
| The same, 1900 to 2007 | 31 | 74.2 % | 22.6 % | 3.2 % |
| Inside a state over local issues, 1816 to 2014 | 129 | 72.1 % | 8.5 % | 19.4 % |
| Inside a state for the rule of the whole, 1816 to 2014 | 196 | 54.1 % | 34.2 % | 11.7 % |

- **A quarter of places stood under a client state**, and half of the
  spells were over within 126 years.
- **The dependency began the war** in 85 % of the 61 wars, and won a
  quarter of those that ended, in the nineteenth century as in the
  twentieth.
- **A region that fights for itself inside a state wins seldom** (8.5 %),
  but a fifth of such wars end in a compromise.

## 2. The prototype's clients before risings

| | Earth | First world | Second world |
|---|---:|---:|---:|
| Clients among the kingdoms | | 38.6 % | 37.9 % |
| Towns of 5,000 and more under a client kingdom | 16 % (vassalage); 28 % with nominal allegiance | 47.1 % | 46.4 % |
| A town under a client is under one a century later | 59 % (65 % of the coded) | 78.7 % | 78.5 % |
| A town under another kingdom comes under a client | 12 % (14 %) | 21.0 % | 19.7 % |
| A client a century later: under the same crown | | 67.4 % | 67.8 % |
| One kingdom with its crown | | 5.7 % | 5.3 % |
| Under another crown | | 8.6 % | 8.1 % |
| Under no crown | | 17.4 % | 18.0 % |
| It left its crown: under an overlord of another faith; of its own | | 42.5; 24.0 % | 36.7; 25.0 % |
| It left its crown: the overlord's house fell; it stood | | 27.3; 24.9 % | 27.5; 24.9 % |
| The overlord marched on it in the century | | 0.1 % | 0.1 % |
| Spells under one crown seen 1, 2, 3 and more times | 49, 28, 23 % | 61, 18, 21 % | 55, 24, 21 % |
| km from the overlord's court to the client's heart (quartiles) | | 523, 728, 1,013 | 551, 800, 1,064 |

- **A client leaves its crown in 26 % of centuries** (to another crown or
  to none), and always in peace.
- **Spells are no longer than on Earth.** The prototype has more land under
  clients than Seshat codes as vassal, and a place under a client is more
  often under some client a century later. Its "client" is any kingdom
  under a crown, which reaches into what Seshat calls an alliance.
- **Crowns already lose their clients at Earth's rate**: a crown of 10
  million people loses a tenth to a half in 16 and 18 % of centuries
  (Earth 13 to 17 %). Risings that freed more clients would overshoot.

## 3. Settings tried

First world:

| Setting | Risings a century; won | Share won | Towns plundered in a century | A capital that kept its court plundered | Towns plundered in unrest a century |
|---|---:|---:|---:|---:|---:|
| Earth | | 25 % (modern) | 4.8 % | 4.3 % | |
| No risings of clients | | | 4.6 % | 4.6 % | 145 |
| Far from the court 0.1 | 3.4; 0.8 | 23.5 % | 4.9 % | 5.5 % | 145 |
| Far 0.1, another faith 0.2 | 4.1; 1.1 | 26.8 % | 4.9 % | 5.6 % | 145 |
| Far 0.2, another faith 0.2 | 7.3; 2.2 | 30.1 % | 5.2 % | 6.5 % | 145 |
| Far 0.3, faith 0.2, no unrest far from the overlord's court | 11.6; 3.2 | 27.6 % | 4.9 % | 7.2 % | 61 |
| The same, the client's capital spared | 12.0; 3.2 | 26.7 % | 4.5 % | 4.7 % | 61 |
| The same, and land disposed to division 0.3 | 18.3; 5.3 | 29.0 % | 4.7 % | 4.7 % | 61 |

- **The share won holds at a quarter** under every setting. It is not set:
  it is the share of clients their overlord can no longer subject.
- **Risings on top of the unrest plunder too much** (5.2 % at twice the
  first rate).
- **Three fifths of the unrest lay in clients' towns** far from the
  overlord's court (145 towns a century, 61 without that rule). Risings at
  0.3 carry about as much plunder.
- **The client's capital must be spared.** Plundered as a conquered capital
  is, capitals that kept their court are hit in 7.2 % of centuries against
  Earth's 4.3 %.

## 4. Risings in both worlds

The recommended setting: far from the court 0.3, another faith 0.2, the
capital spared, no unrest far from the overlord's court.

| | Earth | First world | Second world |
|---|---:|---:|---:|
| Risings in the history; won | | 173; 43 | 212; 60 |
| Risings a century in the last 1,000 years; won | | 12.0; 3.2 | 15.2; 3.9 |
| Share won | 25 % (modern) | 26.7 % | 25.7 % |
| A client rises in a century | | 8.2 % | 10.7 % |
| People of a client that rose (median) | | 2.3 million | 2.7 million |
| km from its overlord's court (median) | | 1,070 | 1,100 |
| Risings with the cause: far from the court; another faith | | 97.5; 11.7 % | 99.3; 15.1 % |
| Towns of 5,000 and more plundered in that century: the client's; the overlord's own | | 12.3; 3.1 % | 9.8; 3.8 % |
| A client that rose left its crown; one that did not | | 26.7; 25.7 % | 24.7; 26.0 % |
| Of the clients that left for no crown: rose in arms | | 9.0 % | 9.0 % |
| A client that broke free is under its old crown again one, two, three centuries later | | 33, 37.5, 47 % | 40.5, 27, 39 % |

- **The client pays**: a tenth of its larger towns are plundered, against
  3 and 4 % in its overlord's own kingdom.
- **The rising does not decide the outcome.** The bond of loyalty seldom
  holds a client that strength would not hold, so a client that rises
  leaves no more often than one that does not.
- **Freedom often lasts**: 67 and 59.5 % of the clients that broke free
  stand outside their old crown a century later. The provinces of the last
  report were back under it in seven and nine cases in ten.

## 5. What holds from before

| | Earth | Before, first world | With risings | Before, second world | With risings |
|---|---:|---:|---:|---:|---:|
| Kingdoms in 3000 | | 514 | 514 | 526 | 525 |
| Towns plundered in a century | 4.8 % | 4.6 % | 4.5 % | 4.6 % | 4.6 % |
| Of that plunder: by a marching army; in unrest | | 33; 31 % | 48; 15 % | 33; 36 % | 50; 18 % |
| Marches a century | | 59 | 71 | 55 | 70 |
| Under a large state; under another | 5.2; 4.0 % | 3.9; 5.9 % | 3.9; 5.6 % | 4.2; 5.5 % | 4.3; 5.4 % |
| A capital that kept its court | 4.3 % | 4.6 % | 4.7 % | 4.7 % | 4.7 % |
| By the distance to a frontier of faith, nearest to farthest | 12, 10, 5, 4, 3 % | 8, 7, 5, 4, 4 % | 9, 8, 4, 3.5, 4 % | 6, 5, 5, 3, 5 % | 6, 6, 4, 3, 5 % |
| By the km to the nearest capital of a larger kingdom, under 100 to 500 and more, no capitals | 3, 4, 4, 5, 10 % | 2, 3, 3, 5, 5 % | 2, 4, 3, 4, 4 % | 3, 3, 4, 5, 9.5 % | 4.5, 3, 4, 5, 8 % |
| Towns under a large state | 65 % | 65.8 % | 65.8 % | 68.2 % | 67.9 % |
| A town under a large state leaves it | 11.3 % | 10.2 % | 10.3 % | 10.6 % | 10.5 % |
| A crown of 10 million and more loses a tenth to a half | 13; 17 % | 16.2 % | 16.2 % | 17.6 % | 17.5 % |
| State over a town doubled; halved | 14.0; 9.3 % | 12.4; 11.7 % | 11.8; 11.6 % | 14.3; 14.5 % | 14.4; 14.3 % |
| Capitals that lose the court in a century | 17 % | 19.8 % | 19.8 % | 19.7 % | 19.1 % |
| Unions that break up in a century | about 15 % | 15.4 % | 15.4 % | 12.5 % | 12.5 % |
| Risings of provinces a century; broke away | | 2.4; 1.4 | 2.4; 1.4 | 5.6; 2.9 | 5.6; 2.8 |

- **The headline figures do not move.** The breakdowns by distance move by
  a point or two either way.
- **Plunder has a cause more often.** A marching army now accounts for half
  of it; unrest that nobody is named for falls from a third to a sixth.
- **The owner's notes.** Towns per 100,000 km² by what the land carries are
  unchanged (1.7, 18, 81, 262 and 1.6, 18, 80, 268). Leagues are unchanged
  (22 and 21, with 17 and 18 % of the people). A town's rule changes faith
  in 3.4 and 3.3 % of centuries (Earth 2.7 %).

## 6. Land disposed to division: a tested option

With a further chance of 0.3 for a client whose heart lies in land disposed
to division (the land of a faith of self-rule):

| | Earth | First world | Second world |
|---|---:|---:|---:|
| Risings a century; won | | 18.3; 5.3 | 22.5; 6.9 |
| Share won | 25 % (modern) | 29.0 % | 30.7 % |
| Risings with that cause | | 51 % | 49 % |
| Towns plundered in a century | 4.8 % | 4.7 % | 4.9 % |
| Towns of a faith of self-rule in an empire (without the option) | | 29.5 % (32.6) | 39.5 % (41.7) |
| A town under a large state leaves it | 11.3 % | 10.9 % | 11.3 % |

It holds Earth's figures as well as the recommended setting, and makes the
self-governing lands the restless part of an empire. No Earth figure
measures that cause, so it stays off; the setting is there to turn on.

## 7. Set by hand

Three pins in one history of the first world, against the same history
without them:

| Pin | As generated | Set |
|---|---|---|
| Clients within 900 km of a place rise and win, 2300 to 2500 (an empire of 45 million people with 9 clients there) | No rising in the circle in those centuries; 9, 7, 8 clients; the empire holds 45, 52, 59 million | 8 risings in 2300, all won; no clients in 2300, 2400, 2500; the empire holds 9, 9, 8 million; in 2600 it has 8 clients there again and 82 million |
| Clients within 1,200 km of another place rise in 2300, strength decides (an empire of 70 million with 11 clients) | No rising in 2300 | 9 risings, all put down; the empire is unchanged then and after |
| Clients within 1,300 km of a third place are held, 2000 to 3000 | 25 risings in the circle in those centuries, 4 won | None |

- **A region can be made to throw off its overlord** for as long as the pin
  lasts. When the pin ends the empire takes it back: strength decides
  again.
- **A general rising that the empire is strong enough to meet** leaves
  plundered towns and nothing else.
- **A held region has no risings.**

## Layers

The march on a client that rose is drawn with the other marches, in green
(provinces in purple, conquests in red), and listed for the century: "put
down a rising of its client …" and "marched on its client …, which rose
and broke free". The page of one region was built from the recommended
history and looked at: in 2300 one empire marches on five clients (four
put down, one broke free) and another on one that broke free (read from
the page's list; six such marches in the page's data), and green dashed
lines run from the first capital north, south and south-west. The page's
list ranked marches by the wrong kingdom's people, so risings fell off its
end; that is corrected.

## What this settles

Recommendations, for the owner to accept or change:

1. **Clients rise**: a chance of 0.3 a century by the distance from the
   overlord's court (600 to 1,200 km), 0.2 more under an overlord of
   another faith.
2. **Strength decides the outcome**: the rising breaks the bond of loyalty,
   and no chance of success is set. A client that breaks free and its old
   crown are enemies for that century.
3. **The march plunders the client's land and spares its capital.**
4. **The unrest far from an overlord's court is removed.** Unrest far from
   a kingdom's own court stays.
5. **The `revolt` pin** sets risings by hand: clients that rise, whether
   they win, or clients held.
6. **Risings in land disposed to division** stay a setting that is off.

## Problems found

- **A rising does not change who leaves.** It names a war where there was a
  quiet parting, and adds failed wars. A client that fights does not resist
  better than one that waits.
- **The rate has no figure of its own.** It is set so that risings carry
  the plunder the unrest carried. The share won rests on modern wars alone.
- **A rising has two causes only**, distance and faith. No bad century, no
  weak ruler; the fall of the overlord's house does not count (clients
  leave in 27 % of centuries when it falls, 25 % when it stands).
- **A rising that is put down leaves nothing** but plundered towns: no
  harsher rule, no annexation.
- **The prototype has more land under clients than Seshat codes** (47 %
  against 16 to 28 %), and such land stays under some client more often
  (79 % against 59 to 65 %).
- **Towns outside large states are still plundered more than inside** (5.6
  and 5.4 % against 3.9 and 4.3 %; Earth 4.0 against 5.2 %).
  ([Kingdoms that yield](2026-11-18-kingdoms-that-yield.md) takes this up.)
- **Carried over from the last report**: merged kingdoms lose a half to
  four fifths too often, great kingdoms grow too seldom, and a kingdom
  still ends all at once when its house falls.

## Limits

- Seshat codes the bond mostly once for a polity's whole life, so a state
  that was a vassal for a part of it counts for all of it. A polity is
  often one period of a longer state. The places are Seshat's sample, not
  the world.
- The wars are those of 1816 to 2007 with 1,000 battle deaths and more.
  They say how such wars ended, not how often a dependency rose. The older
  catalogue looked at (Brecke, conflicts from 1400 on) records neither the
  kind of war nor who won, and was not used.
- The settings were chosen in the first world; the second world confirms
  them. The two pinned histories and the settings in section 3 other than
  the last two were run in the first world only.
- The share of plunder by its cause is counted over towns that had 5,000
  people a century before; the other plunder figures over towns that have
  them in the century.
- No product code, schema or test changed. The document's format is a
  scratch format, not a schema.

## Sources

- Seshat Equinox release, [github.com/seshatdb/Equinox_Data](https://github.com/seshatdb/Equinox_Data),
  doi 10.5281/zenodo.6642229, CC BY-NC-SA.
- Correlates of War Project, Extra-State War Data v4.0 and Intra-State War
  Data v5.1, [correlatesofwar.org](https://correlatesofwar.org); Sarkees and
  Wayman, "Resort to War: 1816–2007" (2010); Dixon and Sarkees, "A Guide to
  Intra-state Wars" (2015).
