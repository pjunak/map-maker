# Decisions: Living world

## D34 — land cover as continuous fields with classes on top; tree instances on nested world-fixed cells; recursive Wang tiles, plant-competition simulation

**Disposition and conclusion**

**Adopted for implementation 2026-11-18 (ADR-0168, ADR-0169); not implemented. Prototyped
2026-11-10.** Cover fields are functions of world position; classes are thresholds over them and
wetlands an overlay. Forest borders hold across pixel sizes at one level (overlap 0.997) and are
redrawn within about a mesh spacing between levels (median shift 0.14 and 0.28 of the parent
spacing). Each cell of a nested cubed-sphere grid owns the point of one hashed child, so coarser
levels hold exact subsets; overlapping windows gave identical trees, and density is within 2 %
once thinning and crowding use separate hashes and the kept share follows gap² over cell area.
Recursive Wang tiles were not tried: they tile a plane, not the sphere. Simulation is deferred:
on a map it mostly buys clumping.

**Regional, 2026-11-10:** drawn rivers repeat across pixel sizes and windows at the province
level (97-100 % of ink within 1.5 pixels) but not below it: a local window 4 km away drew twice
the ink from 200 km² catchments, and the local map meanders off the province's line.

**Edges between levels, 2026-11-10:** single trees are only drawn at the local level; of the
forest symbols on a coarser map 12-21 % differ on the next finer one, all at margins. Using the
local level everywhere needs 613 local tiles under a 300 km window, and anchoring the finer
field over 500 m halves the differences but moves a tenth of the local forest off its own
relief, so each level keeps its own cover. Riverside trees in dry country differ by nine tenths
because the levels draw different rivers.

**2026-11-19:** land cover and instances are pipeline stages (`planet_cover`,
`planet_instances`, ADR-0168, ADR-0169): parchment symbols and the single trees of local maps
stand on points carried down nested cells; overlapping windows give identical points, a coarser
budget an exact part of a finer one, density 0.98 to 1.01 of what is asked.

**Evidence / reason to revisit**

[Survey](../research/living-world/2026-11-10-vegetation-and-civilization-survey.md),
[measurements](../research/living-world/2026-11-10-land-cover-and-tree-instances.md). [Open
decisions](../research/living-world/2026-11-10-living-world-open-decisions.md). [Regional
measurements](../research/living-world/2026-11-10-regional-units-and-local-detail.md),
[synthesis](../research/living-world/2026-11-10-vegetation-and-civilization-synthesis.md). Revisit when regional relief
gives wetlands and river forest, when terrain position no longer depends on the window, and when
rivers keep one line and identity through levels.

## D35 — generated civilization: staged growth on the planet mesh from authored peoples and pins; regional units with world-fixed identity; static one-pass placement, narrated history simulation

**Disposition and conclusion**

**Adopted for implementation 2026-11-18 (ADR-0157 to ADR-0167, ADR-0170, ADR-0171;
[plan](../strategy/living-world/README.md)); in progress, with the game master's tools accepted
on 2026-11-21 (ADR-0172 to ADR-0175). Research, 2026-11-10 to 2026-11-18.** Owner decisions:
growth over a few coarse epochs; pins for capitals, homelands, borders and roads; one
medieval-fantasy technology level; footprints with landmarks at the closest zoom. A scenario is
a separate derived build marked as a hypothesis, never part of the planet build. The planet
carries density, towns, trunk roads and states; villages, minor roads, bridges, parcels and
footprints are regional. One-pass placement was not chosen because it looks regular and has no
old cores; narrated history because it is sensitive to its seed and hard to steer.

**Prototyped on the mesh, 2026-11-10:** eight epochs with towns and roads take under ten seconds
and repeat exactly. Population density follows the world on an 800k and a 3.2M mesh (people
within 4 %), but towns counted in mesh rings do not, and which town leads is fragile (26 of the
top 100 shared between one and eight epochs), so rank is a suggestion and pins are the levers.
Epochs give towns an age and states old cores; nine tenths of town sites are the same in one
pass. Borders by travel time lie on divides less often than chance; no river cost changes that,
since capitals stand on rivers and states grow along both banks; a cost on divides does. Travel
pace and costs, climate comfort and ways of living move people; steep-ground tolerance, fishing,
irrigation and river cost do not.

**Regional units, 2026-11-10:** villages as leaves of a density-adaptive quadtree of world-fixed
cells, with a Gabriel road graph, are identical in overlapping and nested windows (0 of 238, 37
and 43 villages and of 462, 41 and 56 links differ) and hold 94-97 % of the planet's people.
Moving villages by a window's relief was rejected: a quarter land elsewhere in an overlapping
window, three quarters at another level. Bridges need rivers with an identity.

**Open decisions tested, 2026-11-10:** years of settlement move a frontier while settled land is
always full; a scale on capacity thins the world evenly but leaves no towns below a fixed
hinterland; fast spread with slow growth grades density from cores to margins. Seafaring as
sailable water within half a crossing range costs seconds, fills islands, draws lanes and ports
and raises the population by 20-38 %, mostly by coasting; ports stay small and states by sea
break into pieces. Provinces, kingdoms and empires nest only bottom-up or top-down, and
bottom-up keeps provinces as market areas. Seats picked in kilometres hold under a 3 % change
(98-100 %) where mesh rings lose a tenth, but no rule matches seats between an 800k and a 3.2M
mesh (16-39 %), so a scenario stays keyed on one planet build and accepted seats become pins.

**Town information, 2026-11-10:** time in closed form (an arrival year and a growth curve) gives
any year from one flood. Towns placed best site first, each needing 5,000 people within 10
hours, exist in thin worlds, space themselves by density and match England's count around 1300.
Towns competing for trade over a freight network with roadsteads (Harris-Wilson) grade into
cities, great cities and metropolises, with ports and river towns at the top; a separate
competition for rule gives royal and imperial seats whose flooded realms are compact. History in
steps with memory and lagged sizes gives founding years, ranks held and former seats; function,
setting and marks follow from the routes. A 3 % richer harvest keeps 98 % of towns in one pass
but a quarter of cities through a history, while a pin changes only its surroundings, so the
gazetteer is a stored build edited with pins.

**Realms first, 2026-11-10:** an audit found the towns sound for the land (94 of the 100 largest
on a navigable river) but blind to realms: 45 % of people traded with a great city in another
kingdom and borders ran through dense land a third more often than chance. Natural regions of
the population landscape alone give ten realms with most of the world, since a plain has no
valley of people. Kingdoms with seats a reach apart on the best sites, ranked by the people
within reach and the site's worth, and territory by whose rule arrives first, follow drainage
divides for 53 % of their border length (34 % before). Settled from each year's people alone
they hold through the history under a 3 % richer harvest (97 % of people in the same kingdom, 76
% before); with elder seats given first claim they do not (77 %). Relations follow from open
border and unequal weight: clients and overlords, empires, rivals and allies, all open to pins.
Trade discounted across borders, the capital as the largest town well inside, and fortress towns
on the roads between rival seats make towns answer to them. Town sites do not move, and cities
and capitals still re-roll.

**Sites for defence, 2026-11-11:** of 378 defensive castles in three hilly regions of Europe
(OpenStreetMap on Copernicus GLO-90), half stand within 370 m of a stream and 40 m above it, 30
% on a spur above a stream and 18 % on a high point; towns are as near the stream and 13 m above
it. On the planet a kingdom's enemies reach its heart on about five ways carrying 91 % of them;
a stronghold on each, at the bloc's edge or behind the first pass or landing, gives 569
strongholds where the earlier fortress towns covered ways with 45 % of the enemy. Ways aimed at
the heart keep 71 % of strongholds under a 3 % richer harvest, at the capital 51 %. Inside the
12 km cell the town stands where the way crosses a stream and the stronghold on the highest
ground within 1.5 km; generated towns match Earth's, strongholds gain 8 m of height where
Earth's upper quarter gain 26 m, on ground that offers 12 m against 62 m. Placed beside a road
routed in the window, half the sites moved when the window shifted; placed against the straight
way, one in ten. A site is therefore worked out once per cell and stored, at two minutes a cell.

**Wars and unions, 2026-11-11:** kingdoms settled every century and followed by their land, not
their seat, give a chronicle read off successive maps: of 941 kingdoms in 3,000 years 562 end,
43 % taken whole by one stronger kingdom (its overlord, a neighbour, seldom a rival), 31 %
partitioned and 25 % merged into a new kingdom. A tenth of kingdoms end per century and empires
that end have lived 200 years at the median, near the figures for Earth (Fazal; Arbesman). Under
a 3 % richer harvest 97 % of people are in the same kingdom in every century and 87 % of the
ends recur in the same century. A standing seat counted 1.25 or 2 times cuts the ends to 7 % and
4 % per century and the people in the same kingdom across the two worlds to 91 % and 81 %;
standing overlords gain as little; a rival's pressure on an open border is undone when the
rivalry ends. The reasons the chronicle shows are weights (the taker has more people 97 % of the
time, large kingdoms shed parts, land goes to the faster-growing); between rival blocs the
heavier side gains in under half the decided cases, so rivalry names an event without causing
it, and a lasting conquest needs memory or a pin.

**Troubles and falls, 2026-11-11:** Europe's towns of 5,000 and more shrank in 32 % of
town-centuries, by a fifth in 23 % and by half in 7.5 % (Buringh, 700 to 1800); under the
earlier rules generated towns lost a fifth in 2 % and never half. People are stepped by decades
under a seeded schedule of pestilences, droughts and cold spells that depends on the world alone
(lean spells lower the capacity through the habitat rule): a place ends a century a tenth lower
11 % of the time and the world ends 11 % below the untroubled one. A kingdom that ends while its
land loses 15 % of its people leaves the land beyond one reach of a standing seat to nobody for
that century: 45 kingdoms fall into chaos in 3,000 years, a seventh of kingdoms end per century
instead of a tenth, and the land is ruled again a century later (a slower return leaves 3 % of
people under nobody and is not recommended). Towns lose what their market lost, a sacked capital
loses 45 % in the century, one that loses its court 32 %, a town in lawless land 67 %, a town
that wins a court grows 2.8 times, and 47,000 market towns are abandoned; a tenth of towns then
lose a third in a century, as in Europe. Under a 3 % richer harvest kingdoms repeat as before
(97 % of people, 88 % of ends) but capitals move, so only three in ten sacks strike the same
town and the town list stays a stored build. Open: towns that fall do not come back (3 % within
a century against 34 %), none boom, and no kingdom falls from within. Every result was drawn as
its own layer with a switch and a century slider; politics is stored as the kingdom of every
place and drawn as fill, borders, empires, relations and lawless land.

**Towns that recover, 2026-11-11:** against the growth of the time only 8 % of Europe's towns
that fell by a third regained their place within a century and 82 % never did by 1800 (34 % and
39 % in plain numbers, because the median town grew 18 to 36 % a century), so the earlier gap
was mostly Europe's growth. People below the most their land has held regrow at 2 % a year
(Europe 1400 to 1500) and the fewest people of each century are kept; a fall is judged at that
worst moment and only when the land ends the century lower (59 kingdoms fall into chaos). Each
town has a fortune drawn from its place and the century, of which 0.6 lasts a century and a
usual turn is × 1.39 or × 0.72; as pull in the competition between towns it reshuffled the whole
order, so it multiplies the town's own size. Town changes then spread as Europe's (against the
century's median × 0.59 and × 1.57 at the tenths, Europe × 0.54 and × 1.67), the 100 largest
turn over almost as fast, and 7 % of fallen towns regain their place within a century. A
deserted site keeps its record and is resettled first (92 %, after one century at the median).
Under a 3 % richer harvest 85 % of towns change in the same direction (76 % before); capitals
still move. Open: 35 % of towns end under half their best (Europe 22 %), a former capital keeps
too little, fortune has no cause, and no kingdom falls from within. The owner asked that events,
kingdoms, wars and wonders carry detailed settings that are generated by default and can be
edited; that design is not done.

**Former capitals, 2026-11-11:** in the city table of Bosker, Buringh and van Zanden (793
cities, 800 to 1800) 43 capitals that lost their court kept 78 %, 62 % and 53 % of their people
over three centuries against the growth of the time, a city that won a court grew 21 % in the
century and 45 % by the next, and in 1800 former capitals held a third of their best as a
capital, 83 % of them still 5,000 or more. The generated court was too strong and too quick (58
%, 44 %, 37 %; a new court added 131 %). Fitted: a court half the size that comes over 300 years
and leaves over 150, a pull in trade of 1.2 of which 0.4 lasts each century after the court
leaves while the town gives up 0.3 of its place among towns, a capital that moves only for a
town three times its size, and a new kingdom that takes over the capital of its land. Former
capitals then keep 75 %, 61 % and 57 %, 63 % end under half their best (Earth 60 %) and the
median has 0.29 of a capital's people (Earth 0.29). Open: a court stays one century at the
median against two, because 38 % of kingdoms are seen in one century only and lasting kingdoms
move their capital in 11 % of centuries; a new court still adds 39 % at once; and the share of
towns that end under half their best (35 %, Europe 22 %) did not change, so its cause is the
town's fortune.

**Steadier courts, 2026-11-11:** the one-century stay was a fault of the measure: the Earth
table holds only cities that reached 10,000, and among generated towns chosen alike a court
stayed two centuries at the median (mean 3.1, Earth 2.9) and 10 % of capitals of 5,000 and more
lost the court in a century (Earth 17 %). In the Seshat databank a state with a capital lasts
145 years at the median (151 states) and a successor sits in a capital of the state before in 36
% of 174 successions; 54 % of generated kingdoms are seen in one century only (real states
looked at once a century: 47 %), but a kingdom of 2 to 10 million lasts six centuries. Of 372
capital moves inside a lasting kingdom 323 followed a border that had come near. Tested: a
capital that sits stays while it lies in its kingdom unless a town well inside is three times
its size, a kingdom without a capital in its land sits in the greatest old seat of that land,
and the court is 0.4 of its old size and leaves over 300 years. Moves inside a kingdom fall to
225 and a new holder of one of the 100 largest towns sits in the old capital in 22 % (15 %); the
city-table measures stay within the difference between two worlds; 7 % of capitals then lose the
court in a century and 44 % of capitals lie within 30 km of the other world's (47 %). Open: no
ruling house changes inside a kingdom that goes on, which is why large kingdoms last too long
and courts in large towns are too steady; 12 to 15 % of capitals are a capital more than once
(Earth 2 %).

**Ruling houses, 2026-11-11:** in Seshat a state lasts 145 years at the median whatever its size
(29 % end in the first century, two in three in each century after), and where a region passes
to another state the successor is about as large in 45 %, smaller in 22 % and larger in 32 % of
99 successions, keeping the capital in 53 %, 36 % and 44 %. Counted by the sovereign over a
place (the head of the bloc), the generated history changed 0.32 times a century at its 100
largest towns (Earth 0.62) with Earth's share of smaller and larger successors already, and
lacked only the change that leaves the realm whole (0.06 a century against 0.28); a kingdom
followed by its land is not to be compared with a state. Tested: every kingdom has a ruling
house that rules 170 years at the median (lognormal, spread 0.65, drawn from the kingdom's heart
and the year it began) and ends of itself or with its kingdom; the next house takes the throne
that year and chooses its seat by size among the towns the court could hold, the sitting capital
at half its size, never a town that held a court within five centuries, by a draw that belongs
to the town and the century; the court is again half its old size and leaves over 150 years. In
two worlds the sovereign then changes 0.62 and 0.64 times a century, the successor is about as
large in 51 and 57 %, houses rule 108, 154 and 222 years at the quartiles (Earth 96, 145, 212),
15 and 16 % of capitals of 5,000 and more lose the court in a century (Earth 17 %; before 7 %),
18 and 19 % of lost courts come with a sack (Earth 16 %; before 38 and 40 %), and 73 % of new
houses come in the same century under a 3 % richer harvest. Open: 15 % of capitals are a capital
more than once (Earth 2 %); 20 % of houses end in their first century (Earth 29 %); the fall of
a house does nothing but move the court; 41 % of capitals lie within 30 km of the other world's
(44 % before).

**House falls, 2026-11-11:** in the city table a capital that kept its court through a century
was plundered as often as any other city (4.3 % of 210 against 4.6 %), while a court that left
or arrived went with a plunder in 16 and 17 %; so the fall of a house brings no sack. Generated
empires broke up as often as real ones but not with their house: 60 and 63 % of changes to a
smaller sovereign came in a century when the old sovereign's house fell or its kingdom ended,
about half of which is chance. Tested: an overlord keeps a client he had while his own house
stands (down to 0.6 of what makes an overlord, until another presses 1.5 times harder), and a
kingdom that counts for a share of its people in the century its house fell. The loyal overlord
alone moves 74 and 72 % of break-ups to the fall of the house and keeps the fit (0.58 and 0.63
changes of sovereign a century, the new one in the old capital in 37 and 39 %, empires that
ended lived 200 years at the median), with 85 % of people in the same empire under a 3 % richer
harvest against 89 %. Weakness alone ties take-overs to the house only by churn (at half
strength an overlord is kept a century on in 53 % against 74 % and the old capital in 14 %);
with loyalty and 0.85 it ties 76 and 81 % of break-ups but repeats in 81 %. Open: take-overs are
not tied to the house; a war costs the towns it crosses nothing.

**Costly wars, 2026-11-11:** in the city table 4.8 % of cities of 5,000 and more were plundered
in a century, 2.4 % of those under 10,000 and 12.6 % of those of 50,000 and more; a plundered
city was plundered again the next century in 19.6 % against 4.1 % for others, hardly more often
near another plundered city than by chance (26 % against 21 % within 150 km), and stood at 0.79,
0.64 and 0.56 of its place in the century and the two after (unplundered 0.97, 0.92, 0.87).
Generated towns other than fallen capitals were never plundered (0.7 % in all). Marches from the
taker's capital to the loser's after a conquest, a partition or land taken by force plunder only
1 to 2 % of towns and in clumps. Tested and fitted: such marches, and raids between kingdoms of
rival blocs with a chance of 0.24 for a town of 20,000 at their border falling off over 85 hours
of rule; the chance grows with the town's people to the power 0.75, a sitting capital has 0.3 of
it, a part belongs to the town alone in every century (lognormal, spread 1.2), and a plundered
town loses 10 to 42 % of the trade its place calls for, half in that century and the rest in
those after. Two worlds then give 5.1 and 5.7 % plundered, 2.5 to 9.7 % and 2.7 to 11.2 % by
size, 15 and 17 % plundered again (others 5 %), 0.75, 0.61, 0.55 and 0.79, 0.67, 0.58 after a
plunder, and 71 % of plundered towns plundered in the other world in the same century. Open: a
raid has no route and no stronghold in its way; the towns in an army's way have no cause in the
ground; a city that wins a court is plundered in 2 and 5 % (Earth 17 %); 9 and 7 % of plundered
towns fall under 5,000 (Earth 21 %).

**Raids and strongholds, 2026-11-11:** at equal size 5.3 % of real cities on a Roman road or a
caravan way were plundered in a century against 3.4 % off them; cities on a river less (4.0 %
against 6.3 %); the most rugged and the highest thirds more than the flattest and lowest (5.7
and 6.1 % against 3.9 %); the table has no figure for fortresses. Tested: a kingdom raids each
neighbour of a rival bloc along the cheapest way between towns from its capital to the
neighbour's; the first town of the neighbour on that way, the towns fortified before and the
capital are strongholds; a stronghold holds with the chance 0.5 and a capital with 0.9 (one draw
for the town and the century), ending the raid, or falls and is plundered; a raid that gets
through takes one prize, the richest town it can reach within 60 hours of the way behind the
border. The chance near a hostile border and the per-town exposure of the last entry are
dropped. Two worlds give 3.9 and 3.8 % of towns plundered (Earth 4.8 %), 1.3 to 8.5 % and 1.5 to
9.0 % by size, 11 % plundered again against 4 % of others, 13 and 12 % with another plundered
town within 150 km against 9 % by chance, 0.74, 0.63, 0.52 and 0.78, 0.65, 0.60 after a plunder,
and 4.9 % on the greatest roads against 3.6 % off them. Against a twin with no strongholds but
capitals, strongholds turn back 59 % of raids (22 %), cut the plunder of towns of 5,000 and more
from 5.4 to 3.9 %, and are themselves plundered in 14.5 % of centuries against 3.7 % for other
towns. A raid that may plunder every town it reaches plunders in clumps (37 to 47 % near another
against 18 to 22 % by chance). Open: 42 % of plundered towns are plundered in the other world in
the same century (71 % before); a stronghold is a town on a way, not a site on the ground; only
neighbours of rival blocs raid each other.

**Sited strongholds, 2026-11-12:** no new Earth figure; measured inside the generated world. A
raid takes the cheapest way of march over the land from the raider's capital to its neighbour's.
The kingdom stands behind the strongest barrier that way crosses within 30 hours' march of its
border if it adds 5 hours or more (the barriers of sites for defence: a river, a divide, a
landing), else in its first town on the way; a town within 15 km is the stronghold's town.
Strongholds stand behind a divide in 38 %, at a landing in 26 %, in an open border town in 36 %
and behind a river in 0.3 %; 86 % have a town. Sited afresh against rivals only, 28 % stood
within 15 km of one a century before (town strongholds 33 %), because rivals and their ways
change; fortifying the way from every neighbour outside the bloc gives 48 %, and keeping a
stronghold until no way has passed it for three centuries 54 % (59 % behind a divide, 67 % at a
landing, 39 % in an open town), two centuries at a place at the median. Under a 3 % richer
harvest 45 % have a stronghold within 30 km in the other world (town strongholds 36 %). With
hold chances of 0.6 behind a barrier, 0.4 in an open town and 0.9 at a capital, raids by rivals
every century and by other neighbours with the chance 0.3, one prize a raid and a capital worth
a twentieth of a town of its size, two worlds give 4.2 and 4.3 % of towns plundered (Earth 4.8
%), 1.8 to 9.6 % and 2.3 to 10.1 % by size (Earth 2.4 to 12.6 %), 11 and 14 % plundered again
against 4 %, and 0.79, 0.67, 0.55 after a plunder; against a twin without strongholds they turn
back 48 % of raids and cut plunder from 7.3 to 4.2 %. Open: a capital that keeps its court is
raided in 7 and 8 % of centuries (Earth 4.3 %); the place is not taken down to local ground; a
stronghold without a town has nothing in it.

**Strongholds on local ground, 2026-11-12:** no new Earth data; the 378 castles of sites for
defence sorted by the relief within 1 km. Under 50 m of relief a real castle stands 0.4 m below
the ground around it at the median, 37 % lie within 500 m of a stream and 31 % stand by the
water; over 200 m of relief 56 % stand on a spur and 70 % within 500 m of a stream; a castle
takes 2 % of the best height within 5 km at the median. Of 47 strongholds of the year 3000 drawn
at random (18 behind a divide, 12 at a landing, 16 in an open border town, 1 behind a river;
local windows of 9 km at 90 m a pixel), 32 stand on ground with under 50 m of relief within 1 km
and 10 on 100 m or more. The rule of sites for defence (the highest ground within 1.5 km of the
way's crossing) over-climbs: 68 % gain 5 m or more where Earth's castles on like ground do in 19
%, and 55 % hold a high point (Earth 10 %). A place set against the raiders' way moves with the
way: the way turns by 19° between centuries and 21 % of places stay within 150 m (24 % under the
other world's way). Chosen rule, from the ground alone: the nearest stream or shore within 1 km
of the place (2 km where the relief within 1 km is 100 m or more); the highest buildable ground
within 300 m of it if 5 m or more above the water, else at the water; without water in reach the
highest ground within 300 m of the place if it gains 5 m, else the place. It gives 0.23, 0.28,
2.11 km to a stream (Earth on like ground 0.18, 0.69, 1.42), 6, 13, 35 m above it (2, 12, 33),
−0.1, +0.7, +2.5 m gained (−2.7, −0.3, +1.6), 19 % gaining 5 m or more (19 %), and spur, high
point, water, other in 13, 15, 26, 47 % (10, 10, 25, 55 %). It has no way in it, so the place is
one for every century and both worlds; worked out again in a window shifted 3 km it moves over
150 m in 2 of 13 cases and at half the pixel size in 5 of 13, so it is worked out once in a
window fixed to the place and kept, and a kept place reads the same on other maps (height gained
differs by 0.1 m at the median). Rugged cells offer as much height as Earth's (69 m against 66 m
within 5 km), so local ground is not too smooth. A stronghold at a landing stands a cell inland
(no sea within 9 km at 9 of 12). A cell takes about 100 s, 31 hours for the 1,155 strongholds of
the year 3000, so places are worked out when first needed. Open: 2 % of generated strongholds
stand 5 m or more below the ground around them (Earth 21 %); the rugged fit rests on ten sites;
the town stands at the very bank; the local road is not led past the stronghold.

**Strongholds at the shore, 2026-11-12:** OpenStreetMap castles and towns on Copernicus GLO-90
in five coastal boxes of Europe (Wales, Argyll, the Danish isles, Dalmatia, Brittany; 432
castles, 337 within 10 km of the sea). Of the castles of the coast 20 % stand within 250 m of
the sea and 34 % within 500 m (ground 5 and 11 %); per 1,000 km² of land there are 34.8 castles
in the first 250 m, 22.6 to 500 m and 6 to 8 from 500 m to 10 km, so only the shore draws them.
On shores of under 50 m of relief (40 castles) they stand 0.18 km from the sea, 9 m above it
(ground as near 3 m), at rank 0.57 among the land within 300 m, and 46 % have the sea on more
than half the ground within 1 km (shore ground 32 %, towns 4 %); 13 % lie within 1 km of a
stream's mouth (shore ground 7 %), towns 19 % (9 %). On the mesh the 1,332 landing strongholds
of the last 1,000 years stand 5.9, 7.2, 8.6 km from the shore and none within 2 km; in the year
3000 all 134 towns at landing strongholds are ports, of 26,000 people at the median. Before 24
sampled strongholds the local map's shore lies 1.0 to 17.0 km from the place (quartiles 4.9,
9.4, 11.6; mesh 5.9, 6.9, 7.5), three places lie in the sea locally and four places of sea are
land, so the shore is found on a province map of 25 km around the place. Chosen rules, from the
ground alone: the stronghold goes to the most seaward shore within 2 km of the shore nearest its
place and takes the highest buildable ground within 300 m if 5 m or more above the sea, else
stands at the water; the port goes to a stream's mouth within 3 km of the nearest shore, else
that shore. The stronghold then stands 0.09, 0.26, 0.29 km from the sea (Earth on like ground
0.09, 0.18, 0.28), 2, 6, 10 m above it (5, 9, 16), at rank 0.59 (0.57), with the sea on more
than half the ground within 1 km in 33 % (46 %); at the nearest shore none has. 16 of 24 ports
stand at a stream's mouth, twice the shore's share as for Earth's towns; the stronghold stands
1.2 km from its port at the median. On a window shifted 3 km the stronghold's place moves over
150 m in 1 of 6 cases and the port's in none. Open: why local maps and the mesh draw the shore
apart; a castle's pull to stream mouths; the port at the very waterline; strongholds behind a
divide not taken to the pass.

**The shore of local maps, 2026-11-12:** the cause is ADR-0090: the planet keeps the drawn coast
(its land is the drawing's at all 3.2 million places) and every regional level uses the drawing
smoothed and moved by a warp of nine waves. In this world a drawing unit is 13.1 km; the warp
moves a point of the coast by 3.6, 5.5, 7.7 km (quartiles), 9.9 km or more at one point in ten
and 19.8 km at most, and the three coarsest waves (105, 52, 26 km long; 7.9, 6.0, 4.5 km high)
do nearly all of it. The mesh's recorded distance to the coast is half a link beside the sea,
not the distance to the drawn coast (landing strongholds: 5.9, 7.1, 8.6 km on the mesh; 5.7,
8.7, 12.9 km to the drawn coast; 4.5, 9.3, 12.9 km on a local map). On a local map 15.6 % of the
places of land beside the sea are sea and 13.6 % of the places of sea beside land are land (0.63
and 0.57 % of the land; the same at region, province and local level; smoothing alone 1.4 %);
0.8 % of people live on such places; 930 towns have their place in the sea (916 ports, 12 % of
the ports; 14 others; 8 of 375 capitals; the largest of 310,000 people), and 33 % of ports lie
over 10 km from their local shore. Of 1,050 sea crossings of raiders' ways 3 close. Land the
warp adds stands 2, 7, 15 m above the sea where the drawing's own land as near the shore has 11,
20, 33 m. The product's coast test is the land of a local window at every pixel, and the nearest
shore by that test (32 bearings, 300 m steps) lies 0.2, 0.6, 0.8 km from the one found on a
province map (19 of 24 within 1 km), in 0.004 s a place. Recommended: the civilization reads
land and shore from the regional coast test, not from the mesh or a composed map; a town whose
place is sea locally stands on the nearest land; ADR-0090 can stay. Other warps, by the coastal
places that change between planet and local map: as it is 14.6 %, half the amplitude 7.5 %, from
one drawing unit down 5.2 %, smoothing alone 1.3 %; a planet given the two waves its mesh
resolves 7.5 %, with its own coast leaving the drawing at 12.7 %. Open: land the warp adds has
no place on the mesh (4,236 places' worth) and so no people.

**Strongholds below the pass, 2026-11-12:** on the mesh a divide is one link (99.8 % of 589;
10.1, 12.4, 15.0 km) whose ends drain to different river mouths; it costs 0.3 hours a metre of
the mesh's relief and counts from 5 hours, and the mesh does not see the crest. Earth
(OpenStreetMap on GLO-90, eight mountain boxes, 411 road passes, 14,426 km of the ways the water
takes down from them): defensive castles per 100 km of route 0.69, 0.37, 0.82, 1.64, 1.77, 2.81
at 0 to 1, 1 to 2, 2 to 5, 5 to 10, 10 to 20, 20 to 40 km below the pass (5 within 1 km of a
pass); forts 1.61 in the first kilometre against 0.20 to 0.69 below; the first defensive castle
stands 5.9, 10.8, 18.5 km below and 346, 554, 974 m lower, where the route falls 13 m a km, the
valley is half open and 175 km² of water have gathered, 64 m above the route and 0.37 km beside
it; 16 % of sides have one within 40 km; castles seek neither a narrows (25.5 % against 24.8 %)
nor a meeting of valleys (18.4 % against 18.4 %); no rule puts more than a quarter of first
castles within 2 km. Generated (60 strongholds behind a divide of the year 3000, province maps
of 30 km at 250 m): the watershed between the two catchments is found at 56, its lowest crossing
within 8 km of the link's middle falls 53, 86, 174 m within 5 km on the lesser side, and 22 are
passes (100 m or more on both sides); the mesh's place lies 2.2, 3.5, 8.0 km beside the
defenders' way down. Chosen: the valley point is the first place 1 to 20 km below the pass where
the route falls under 40 m a km, the valley is a third open and a stream of 50 km² has gathered
(7.9, 9.7, 11.2 km below, 253, 405, 628 m lower, 4.3, 8.6, 10.0 km from the mesh's place); the
stronghold stands there by the rule of local ground (0.25 km from the stream, 41 m above it, a
spur at 18 of 22; Earth on like ground 63 m). On maps shifted 3 km the pass lies 0.10 km apart
and the site, with the valley point kept, within 150 m at 9 of 11; with a stream of 20 km² it
holds at 4 of 15. The same link is fortified in the other world at 98 % of shared places. A
province map of a new place takes 62, 86, 108 seconds. Recommended: not to the pass but to the
valley below it; a gentle watershed keeps its place. Open: three divide strongholds in five
stand at no pass (the barrier counts from 17 m of relief; from 75 hours it would keep 16 of 22
passes and 4 of 34 gentle watersheds); the town, the raids and the way still use the mesh's
place; sites stand lower over the valley than real ones.

**Divides that are passes, 2026-11-12:** of eleven measures of the mesh at a divide's link, the
hours it adds (0.3 hours a metre of relief about its ends) tell a pass from a gentle watershed
best (93 % of pairs in the right order on the 56 crossings of the first sample; rank correlation
0.84 with the lesser fall within 5 km); from 70 hours (233 m) 21 of 22 passes and 7 of 34 gentle
watersheds stay, from 100 hours 13 and none. History re-run in both worlds with a divide a
barrier only from 70 hours: strongholds behind a divide 17 and 15 % of all (38 and 37 %), in an
open border town 57 % (36 %), at a landing 26 and 27 %; 83 and 81 % of ways are defended at the
same place; a way that loses its divide (57 and 59 % of divide ways) is defended in the first
town on it at 95 %, 22 and 23 km away; strongholds held 53 and 55 % of raids that came (57 and
59 %); towns plundered 4.4 % a century (4.2 and 4.3 %; Earth 4.8 %), a capital that kept its
court 7.4 and 8.4 % (7.2 and 7.8 %; Earth 4.3 %); towns, courts and the number of raids
unchanged. On province maps of a second sample of 40 strongholds from 70 hours the watershed is
found at 37 and 23 are passes (62 %; 75 % on the sample the threshold was fitted on); of the
divide strongholds of the new history in both samples 44 of 64 are passes (22 of 56 before) and
17 of the other 20 fall 50 to 100 m; over both samples from 80, 90, 100 and 125 hours 77, 82, 90
and 100 % are passes with 7, 11, 17 and 25 of 44 passes dropped; second measures fitted on the
first sample do not hold on the second. Valley points at the new passes: 9.0 km below, 354 m
lower, 8.2 km from the mesh's place. At 45 passes the valley point lies 8.6 km from the place,
the nearest mesh node is the place at 19, and the place's town lies within 15 km of the valley
point at 29 of 33. Recommended: a divide is a barrier only where its link adds 70 hours; the
province map stays the judge of the pass; the stronghold's town and the raids stay at the mesh's
place. Open: one divide stronghold in three at no pass; more than half of strongholds in open
border towns, which hold least; the hours of rule still charge every divide.

**Capitals and plunder, 2026-11-13:** Earth (Bosker, Buringh and van Zanden; 2,442
city-centuries of 5,000 and more): a capital that kept its court was plundered in 9 of 210
centuries (4.3 %, 95 % interval 2.3 to 7.9), a capital at the start of the century in 16 of 253
(6.3 %), one that lost its court in 7 of 43, a city that was no capital and won no court in 4.3
%; a capital's rate is flat in size (0 of 9, then 6.1, 3.0, 6.2 and 3.7 % from 10,000 to 100,000
and more) while that of other cities rises (2.4, 3.2, 5.3, 17.1, 27.8 %); Christian lands:
capitals 5.2 % (8 of 153), other cities 2.8 %, cities of 50,000 and more that were no capital 5
%; Muslim lands: capitals 1 of 57, other cities 9.5 %, large ones 30 %. Generated (the history
with passes only, both worlds): a capital that kept its court 7.4 and 8.4 %, rising with size
from 3 to 9 and 12 %; causes in the first world: a raid's prize 4.1 % of capital-centuries, the
sack at its kingdom's end 1.8 %, its stronghold fell 1.6 %, an army 0.6 %; with no raid that got
through 2.1 %, with one 13.2 %, with two 24.1 %. Variants (first world; a capital that kept its
court, a capital at the start, other towns, all towns): a capital worth 0.02 of a town as a
prize 4.7, 8.1, 3.1, 4.0 %; 0.01 3.9, 7.4, 3.1, 3.9 %; never a prize 3.5, 7.0, 3.1, 3.8 %; a
prize reach of 50 hours 6.5, 9.7, 3.1, 4.2 %; the prize goes to a town under 5,000 instead.
Chosen: 0.01 with neighbours that are no rivals raiding in 45 % of centuries: 4.2, 7.8, 3.6, 4.3
% and 3.9, 6.5, 3.7, 4.1 % (Earth 4.3, 6.3, 4.3, 4.8 %); capitals flat in size (3 to 5 %); raids
343 and 348 a century (275 and 284); a raid comes to 58 % of strongholds (47 %); towns, courts
and where strongholds stand unchanged. Open: nine real plunders cannot choose the number; a
capital that lost its court 27 and 20 % against 16 %; a town that won a court 4 and 3 % against
17 %; seven large towns in ten are capitals that kept their court (Earth 47 %).

**A conqueror moves in, 2026-11-13:** Earth (the same table): a city that won a court was
plundered in that century in 8 of 48 cases (16.7 %, 95 % interval 8.7 to 29.6; 5.6 % if
plundered as other cities of its size), a capital that lost its court in 7 of 43 (16.3 %, 8.1 to
30.0); capitals lose the court in 17.0 % of centuries and 2.2 % of other cities win one; 2 of
the 48 had been a capital before; at least four of the eight are conquests whose victor made the
city his seat (Jerusalem, Edessa, Tripoli, Konya). Generated (both worlds): a town that won a
court 4.2 and 2.8 %, a capital that lost its court 27.0 and 19.9 % (18 % sacked at the end of
the kingdom, 11 % by an army), capitals losing the court 15.6 and 16.2 %; a court moves only to
a town three times the capital's size, so a conqueror keeps his seat. Variants (first world;
conquerors who moved in 1,000 years, a town that won a court, a capital that lost it, a capital
that kept it): into the largest town he took if it has as much trade as his capital 37, 5.8,
23.0, 4.8 %; 1.5 times 15, 4.8, 23.4, 4.6 %; half 90, 6.3, 21.1, 5.3 %; only the taken kingdom's
capital 14, 4.9, 24.0, 4.8 %; as much and taken by storm 38, 7.5, 23.0, 4.8 %. Chosen: half as
much and taken by storm (plundered): 91 and 85 moved, 12.3 and 9.1 %, 21.1 and 15.8 %, 5.4 and
4.9 %; capitals lose the court in 17.0 % of centuries; all towns 4.6 and 4.3 % (Earth 4.8 %);
towns, strongholds and raids unchanged. The owner's notes of 2026-11-13, measured in the year
3000: land that can carry under 1, 1 to 5, 5 to 15 and 15 to 40 people a km² has 0.1, 1.3, 5.5
and 18.9 people a km², 1.7, 18, 81 and 262 towns per 100,000 km², and 0.3, 4, 20 and 45 % of
mesh cells on a road; the largest bloc holds 20 to 96 % of the people of a region (39 blocks of
20 degrees), and the bloc of the average person is larger where the land carries more (rank
correlation +0.43) and smaller on rugged ground (−0.50) and by the coast (−0.36); but small
states on their own hold 0.5 % of the people, none has an ally, and allies share 2 % of borders.
Open: 'taken by storm' is assumed; a court returns to a town that had one in 27 % of courts won
(Earth 4 %); no regions of small states held together by pacts.

**Small states and pacts, 2026-11-13:** Earth (the same table; 284 capital-centuries, 7 to 39
capitals a century): from a capital to the nearest other capital 145 km at the tenth, 214, 315
and 401 km at the quartiles, 587 km at the ninetieth (0.46 and 1.86 of the median); 21 % have
another within 200 km; rank correlation with the cities within 150 km −0.46, with ruggedness
−0.09, with the sea 0.01; by 1 to 3, 4 to 9, 10 to 19 and 20 or more cities around: 345, 301,
197 and 148 km; Italy holds 61 of the 284. Generated before: 196; 243, 312, 400; 493 km (0.63
and 1.58), 11 % within 200 km, correlation −0.19, 343, 309, 306, 290 km by quarters of towns
around; seats stand 140 hours apart everywhere and need 300,000 people; a kingdom holds 2.1
million at the median. Seats closer in full land everywhere: 743 and 1,380 kingdoms, people
under an empire of 10 million and more 37 and 16 % (64 %). Only in regions disposed to division
(a smooth field fixed by the place; spacing the reach times (16 people a km² / wide potential)²,
between 0.3 and 1): with 40 % of the land the seats of the year 3000 lie 357, 289, 189 and 147
km apart by quarters of the potential, 566 kingdoms. Pacts of one overlord's clients: 8 to 16
leagues, 1.5 to 3 % of people. Broad pacts (every cluster of neighbouring kingdoms under 1.5
million): with 40 % of the land 24 and 25 leagues, 285 and 296 kingdoms, 22 % of people, 3, 9
and 15 members, 45 and 46 % of people under a large empire, allies on 28 and 29 % of borders, 14
of 39 regions where no bloc holds 30 % (6), capitals 0.51 and 1.88 of the median, 39 and 42 %
within 200 km, correlation −0.39; with 25 % of the land 23 leagues, 14 % of people, 29 % of
capitals within 200 km. Cost with 40 %: raids 573 a century (342), towns plundered 8.1 and 7.6 %
(4.6 and 4.3 %; Earth 4.8 %), a capital that kept its court 9.4 and 9.1 %, strongholds on a way
1,060 a century (515), kingdoms fallen into chaos 151 in 1,000 years (56), other towns winning a
court 6 % a century; the 100 largest towns and the owner's first note unchanged. Recommended:
seats closer in full land only in regions disposed to division, the disposition a generated and
editable setting over 25 to 40 % of the land; every cluster of neighbouring small kingdoms a
league; not before raids are tuned again. Open: the disposition has no cause; pacts have no
Earth check; leagues grow as large as empires; small states hold 0.4 to 1.5 million, not one
city.

**Raids in a divided world, 2026-11-13:** Earth (the same table; 2,442 city-centuries, 116
plundered): plundered in a century by the other capitals within 300 km, none to five and more:
6.2, 4.7, 4.3, 2.0, 2.1 % (833, 825, 391, 248, 145 cities); by the spacing of capitals where the
city lies, under 150 km to 500 km and more: 1.6, 3.9, 4.7, 7.9 %; by the cities within 300 km (1
to 9, 10 to 29, 30 and more): 9.8, 2.3, 1.6 %, and within those classes with no or one capital
around against two and more: 9.7 and 10.3, 1.7 and 3.5, 1.5 and 1.7 %; Christian lands 4.4, 3.4,
3.7, 1.3, 2.1 %, Muslim lands 9 to 11 %; a commune 1.9 % against 3.2 %. Generated with division
as reported: 7.2, 6.4, 6.5, 10.7, 15.7 % by the capitals around, a league's towns 11.7 and 12.2
%. Causes: the pact rule chose rivals before it made members allies (74 of 317 borders inside a
league between rivals; 146 and 166 of 573 and 576 raids a century from one member on another);
raids follow borders (a kingdom under 1.5 million made 0.91 raids a century, a larger one 1.15,
with 0.7 against 3.9 million people); every partition was a war (91 to 249 in 1,000 years;
armies after a conquest 46 to 94 a century, capitals sacked 19 to 40). Kingdoms fallen into
chaos 151 against 56 leave the same people under nobody (3.8 against 3.7 million a century).
Rules, each added to the last, first world: peace in a league 446 raids and 7.3 % of towns
plundered; a raid with the chance (raider's people / what the raided stands with, itself or its
league) 266 and 5.9 %; a kingdom under 2.1 million raids in proportion to its people 232 and 5.5
%; a partition a war only for the shares a rival or a neighbour took 233 raids, 63 armies, 19
capitals sacked and 4.3 %; neighbours at 0.6 instead of 0.45: 274 and 267 raids, 4.4 and 4.3 %
(Earth 4.8 %, 4.0 to 5.7), a league's towns 2.8 and 2.4 %, a capital that kept its court 3.5 and
2.9 % (4.3 %), that lost it 16.9 and 17.4 % (16.3 %), a town that won one 10.6 and 9.4 % (16.7
%), three or four capitals around 5.8 and 5.9 %, five and more 4.4 and 3.9 %; kingdoms, leagues
(24 and 25, 22 % of people) and empires (45 and 46 %) unchanged; rivals on 9.5 and 7.9 % of
borders (17.4 and 16.5 %). Peace in a league with neighbours at 0.2 alone: 6.0 %. Without
division the rules give 3.3 % at 0.45 and 4.1 % at 0.9 (4.6 % as it was). Recommended: the four
rules with neighbours at 0.6, together with the rules for small states and pacts. Open: plunder
is level with division where Earth's falls; no invasion from outside for Earth's worst-plundered
lands; plundered again 12 and 15 % (Earth 20 %); towns of 50,000 and more 6.6 and 5.4 % (12.6
%); the neighbours' chance depends on the share of divided land; strongholds stay doubled.

**Faith and division, 2026-11-13:** Earth (the same table; its flag is the ruler's faith, Muslim
or Christian, not the people's): by the distance to the nearest city of 5,000 and more under the
other faith's rule (under 100, 100 to 300, 300 to 600, 600 to 1,200, 1,200 km and more)
plundered in a century 12.1, 9.9, 4.8, 4.1, 2.6 % (33, 273, 670, 964, 502 cities) and rule
changes faith 27.6, 11.6, 3.8, 0, 0 %; 59 of 2,197 a century (2.7 %), 30 to Christian and 29 to
Muslim rule, 2 of 47 back in the next century; plundered 20.3 % where rule changed against 4.0
%; a capital stays one in 7 of 14 against 86 %. Christian and Muslim rule: capitals 298 and 426
km apart (quartiles 197 to 373 and 317 to 1,057), under a large state 62 and 83 %,
self-governing from 1200 60.5 and 0.2 %, under an active parliament 56 and 0.6 %, plundered 3.4
and 9.3 %. Seats: bishops 33 to 54 % of cities, archbishops 11 to 17 % (1300 to 1700; 6, 10, 23,
50 % by size), still a seat a century later 97.7 and 99.3 % (capitals 91.4 %), 160 km to the
next archbishop, 43 % of capitals an archbishop's seat and 22 % of those seats capitals, no
growth found. Prototype: the faith of the people of every place and of every court; eight faiths
founded from 500 to 2400 by default, each with self-rule or not, zeal, pace of its word (120 to
260 hours a century among the old ways, 0.3 of it among other faiths for three centuries) and of
conversion under its courts (0.1 to 0.25 a century); a court takes the faith 60 % of its people
hold; land of a faith of self-rule is disposed to division; a league is of one faith and no
alliance crosses faiths; rule reaches 40 hours less far across a frontier; seats 120 and high
seats 300 km apart; one document with pins (region divided or united, court, people, high seat).
Final histories, both worlds: under a faith of self-rule and another, capitals 166 and 315; 162
and 318 km apart, in an empire 21 and 67; 26 and 65 %, in a league's kingdom 47 and 8 %;
disposed to division none in 1000, 10 % of people in 1500, 26 % in 3000; 534 and 555 kingdoms,
21 and 23 leagues with 19 and 20 % of people, 44 % under a large empire; by distance to the
frontier plundered 11.6, 8.5, 5.9, 5.0, 4.1 and 6.2, 7.0, 5.6, 3.9, 3.8 %, rule changes faith
29.4, 12.9, 3.8, 0.5, 0.1 and 14.8, 12.1, 4.3, 0.4, 0.2 %; 4.0 and 3.8 % of towns within 300 km
of a frontier (12.5 % of the table); changed again 4.8 and 4.2 % (22 % without the 40 hours);
plundered where rule changed 9.2 and 8.7 %; high seats 16.5 and 16.4 % of towns (9, 14, 23, 40 %
by size), seats 49 %, 341 and 351 km to the next high seat; plunder 4.5 and 4.0 % with
neighbours at 0.9 (4.1 and 3.5 % at 0.6). Zeal off, generated and doubled: 249, 253, 255 raids a
century. Another seed: 170 and 312 km, 52 and 8 % in a league. Six hand edits held (a faith
given self-rule 75 to 94 kingdoms in its land; a region pinned united 33 to 14; pinned divided
from 2000 6 to 28; a court converted in 2500; a high seat from 1500; people converted in 2200,
98 % still in 3000); more than 500 km from every edit 87 to 100 % of people keep the same
kingdom, century by century. Recommended: faith as two layers; a faith of self-rule as the cause
of division, with region pins; one generated and editable document; leagues of one faith; the 40
hours; seats as marks; neighbours at 0.9. Open: self-rule by faith rests on two faiths; paces of
conversion have no Earth figure; few towns near a frontier; a change of rule is too gentle;
edits ripple; a faith has no content.

**Frontiers of faith and authored situations, 2026-11-13:** Earth: the state over a place a
century later against now (Seshat Equinox, 29 places, states of 10,000 km² and more): territory
doubled 15.3 %, five times 7.7 %, ten times 4.7 %, halved 13.0 % (300 place-centuries); people
14.0, 5.6, 3.7, 9.3 % (214); doubled 2.0 % where the same state holds the place and 28.7 % where
another does; largest: Mongol Empire 315-fold, Kushan 150, Neo-Assyrian 122, Western Han 27,
Roman Republic 25, Japan's unifiers 20, Ottoman 12. Generated: people of the state over a town
doubled 18.6 and 18.7 %, five times 7.2 and 7.3 %, ten times 3.5 %, halved 17.5 and 17.1 %.
Conversion, from summaries: Stark, 40 % a decade for 260 years to a tenth of the Roman Empire in
300; Bulliet, Iran mostly Muslim by the early tenth century and about 80 % by the early
eleventh. Rules: a faith may be a schism (courts of its parent within 400 hours take it with 0.5
in its first century, their people follow at 0.6 a century); six faiths in land of their own
(500 to 1900) and four schisms (1800 to 2700) by default; people take a court's faith at 0.3 a
century; a court subjects a court of another faith with twice its people divided by its zeal, at
least 1.2 times, as a war (march, plunder, capital sacked one time in two); every faith has its
own numbers; pins union (the kingdom at a place makes every kingdom with its heart in a circle
its client by arms, while pinned) and relation (hostile, allied, neutral or client between the
kingdoms at two places, while pinned). Defaults, both worlds: towns within 300 km of a frontier
9.8 and 9.9 % (4.0 %; table 12.5 %); rule changes faith 3.3 and 3.4 % a century (Earth 2.7 %),
under 100 km 29.8 and 27.3 %, at 100 to 300 km 17.8 and 17.3 % (27.6 and 11.6 %); plundered
there 10.9, 9.1 and 12.6, 8.6 % (12.1, 9.9 %); plundered where rule changed 10.9 and 12.3 %
(20.3 %); a capital stays 66 and 69 % (50 %); changed again 2.2 and 4.1 %; wars of faith 5.2 and
4.9 a century; plunder 5.3 and 4.9 %; capitals 198 and 315; 176 and 315 km apart under a faith
of self-rule and another; disposed to division 22 and 24 % of people; three or four capitals
around 8.0 and 7.5 % plundered (6.2 and 6.4 %); high seats 20.4 and 19.3 % of towns. Without
wars of faith: 9.6 %, 3.2 %, 5.1 %. Another seed: 5.1 % of towns near a frontier. Set by hand: a
faith founded 1500 (word 500 hours, eight centuries at 0.8 among other faiths, 0.6 converted a
century, zeal 4) holds 11, 16, 22, 36, 38 and 41 % of people in 1500, 1700, 1900, 2000, 2100 and
3000; a union 2200 to 2400 over 1,200 km takes its crown from 4.6 and 4.7 to 55.3 and 56.9
million with all 15 kingdoms of the circle, 14 wars, 20.6 and 18.6 % of the circle's towns
plundered (4.9 and 2.0 %), and ends with the pin; a war pinned 2000 to 2300 between two
neighbours is hostile in every century with 6, 7, 7, 4 and 5, 10, 6, 6 raids; a faith of zeal 4
with a union 1700 to 2100 over 1,500 km rules 76 to 93 million and holds 18 % of people in 2100
and 15 % in 3000 after the union fell to 8 million. Recommended: schisms in the default; 0.3 a
century; a faith's own numbers; the union and relation pins; wars of faith as a setting. Open:
wars of faith do little; a schism makes divided land less peaceful; a union is an empire of
clients and ends with its pin; nothing resists a faith set to rise; too many seats with ten
faiths; the conversion pace rests on summaries of two cases.

**Kingdoms that merge, 2026-11-13:** Earth (Seshat Equinox): after a century in which the
territory of the state over a place grew at least fivefold (23 cases, 10 followed to their end)
the state stayed at least half as large for 1, 3 and 5 more centuries (quartiles); gone within
the next century 8.7 %; still large after one, two, three, five more centuries 89.5, 75.0, 58.3,
45.5 % of those followed that far (twofold, 46 cases: 89.2, 70.0, 61.5, 43.5 %). Rules: a union
makes one kingdom of every settled kingdom with its heart in its land (the land its kingdom held
a century ago and, while pinned, the pin's circle); the merged kingdom goes on from the
unifier's; a kingdom taken into a pinned union is taken in a war of unification (march, plunder,
capital sacked one time in two); after the pin the union holds while its ruling house stands and
breaks up with the chance 0.35 at the fall of the house (0.22 gave 7.5 % a century); annexation,
off by default: a client under one crown for two or three centuries is absorbed in peace. Union
pinned 2200 to 2400 over 1,200 km, both worlds: the kingdom at the place 4.6 and 4.7 million as
generated, 42.9 and 43.8 million set; one kingdom in the circle where 15 stood; 14 and 16 wars;
21.8 and 20.2 % of the circle's towns plundered (4.9 and 2.0 %), then 1 % and none; it broke up
in 2500 and 2700. In the circle: capitals 15 to 2, then 1; the capitals of before 0.78, 0.68,
0.55, 0.65 and 0.79, 0.74, 0.74, 0.69 of their size as generated; the greatest town 499, 695,
601, 638 thousand against 427, 460, 291, 365 (699 to 1,162 against 186 to 831 in the second
world). Six unions pinned for one century each (1,000 km; 11 to 39 kingdoms into one of 31 to 55
million) lasted 0, 3, 3, 3, 4 and 5 more centuries. The faith that rises by conquest with its
union merged: 18 % of people after a century, 22 % in 3000 (15 % with clients). Annexation after
two centuries and after three (first world; defaults in brackets): kingdoms in 3000 177 and 402
(535); people under an empire of 10 million and more 77 and 73 % (50 %); capitals among towns
7.5 and 16 % (22 %; Earth 10 %), by size 2, 5, 12, 29 and 4, 11, 27, 54 % (5, 15, 37, 78; Earth
2, 3, 11, 56 %); km to the nearest capital 205, 302, 458 and 156, 243, 367 (167, 258, 354; Earth
214, 315, 401); capitals within 200 km 24 and 38 % (32 %; 21 %); people of the state over a town
doubled 6 and 12 %, halved 5 and 12 % (19, 18 %; Earth 14, 9 %); plunder 1.5 and 3.2 % (5.3 %);
raids 92 and 192 a century (319); unions 53 and 47, lasting 2, 3, 6 and 2, 3.5, 5 centuries,
13.9 % breaking up a century (Earth about 15 %). Recommended: a union merges its kingdoms; it
lasts while pinned, then while its house stands (0.35); annexation a setting, off. Open: no war
inside a union; it breaks up all at once; a small unifier merges 14 kingdoms in one century;
annexation undoes the raid tuning.

**Annexation with a reach, 2026-11-14:** Earth (Bosker, Buringh and van Zanden; 2,442
city-centuries of 5,000 and more): 64.9 % under a large state; plundered in a century 5.2 % (4.2
to 6.4) under a large state against 4.0 % (2.9 to 5.5), 3.3 against 3.5 % under Christian rule,
9.8 against 7.5 % under Muslim rule; a city under a large state is still under one a century
later 89.0 %, comes under one 21.1 %; cities that are no capitals by the km to the nearest
capital (under 100, to 200, to 300, to 500, beyond; 21.2, 28.2, 20.3, 21.0, 9.3 % of them)
plundered 3.4, 3.9, 4.3, 4.6, 9.9 % (the last 6.5 to 14.7; 154 of its 203 cases under Muslim
rule, where plunder is 7 to 15 % at every distance; under Christian rule 2.2, 2.9, 3.0, 2.4,
14.3 %, the last on 49 cases). Rules: a kingdom sends a raid a century for every 3 million
people, shared among the borders it stands against by length, ways 150 km apart and at most 12
over one border, what the border has no room for taken as more towns by each raid; unrest far
from the court: a town is plundered with the chance 0.1 at 20,000 people (by its people as in a
conquest) times how far it lies from its kingdom's capital between 400 and 600 km, three tenths
of that for a client's town far from its overlord's capital, capitals left out; annexation: a
client under one crown for two centuries is absorbed if its heart lies within 500 km of the
overlord's, never in land disposed to division; an annex pin sets the centuries (0: never) and
the reach for a circle. Tried on the way (first world, annexation after three centuries at any
distance): a raid for every border 5.3 % plundered without annexation and 3.2 % with; a raid for
every million people limited by the border's room 6.5 and 4.1 % (2.3 % under a large state
against 8.1 %); a raid for every 2 million with the rest taken as more towns 4.9 and 3.3 % (1.7
against 6.9 %; by the km to the nearest capital of a larger kingdom 2.6, 3.5, 3.1, 1.8, 1.0 %;
226 of 508 raids found a border); sharing by the raided's people 3.3 against 3.2 %; no strength
rule 3.8 %, league towns 5.2 against 3.9 %; unrest fitted on that history gives 2.8, 3.8, 4.1,
4.8, 9.8 %. With all three rules (no annexation; recommended, first and second world; annexation
after two centuries at any distance; Earth in brackets): kingdoms in 3000 535; 478 and 504; 365;
plundered 4.5; 4.7 and 4.3; 6.8 % (4.8); under a large state against another 3.7, 5.6; 3.9, 6.6
and 3.8, 5.9; 6.6, 7.4 % (5.2, 4.0); by the km to the nearest capital of a larger kingdom,
recommended 3.8, 3.6, 3.3, 4.5, 5.2 and 3.2, 3.5, 2.8, 4.0, 6.9 %; towns under a large state
57.5; 69.8 and 74.2; 82.0 % (64.9), still under one 81.5; 91.7 and 92.3; 94.5 % (89.0); state
over a town doubled, five times, ten times, halved 18.4, 7.2, 3.5, 17.6; 14.7, 5.9, 3.7, 9.3 and
9.5, 4.6, 3.1, 9.3; 10.0, 3.7, 2.3, 8.0 % (14.0, 5.6, 3.7, 9.3); capitals of kingdoms of 1.5
million and more among towns 12.1; 10.6 and 9.9; 6.1 % (10.4), with another within 200 km 5.4
and 6.2 % (21); capitals of all kingdoms 21.7; 19.6 and 18.4; 12.6 %; towns more than 500 km
from the nearest capital of a larger kingdom 2.4; 5.7 and 8.3; 43.2 % (9.3); courts lost 18.0;
20.8 and 20.1; 26.4 % (17); unions 45 and 41, 13.7 and 11.5 % breaking up a century; raids 147;
106 and 103; 101 a century; largest kingdom 12.5; 36.1 and 37.3; 212 million. Causes of plunder,
recommended: an army of conquest 30 %, a raid 30 %, a court taken by storm 8 %, unrest 36 %.
Leagues 20 of 226 kingdoms with 16.0 % of people (24, 17.2 %); towns per 100,000 km2 by the land
unchanged. Annex pins (2,000 km): never: the circle's largest kingdom 7.7 against 53.6 million
in 2000 and at most 12.5 million; after one century from 1,500 km, 2200 to 2600: 4 kingdoms
against 24 in 2400, the largest 52.8 against 31.4 million, 24 against 56 in 3000. Recommended:
raids by people, unrest far from the court (a fitted chance, not a simulated cause), annexation
on with the reach. Open: towns outside large states plundered too much (conquest: 2.4 % of them
a century by an army against 0.6 %); close capitals bring plunder; capitals of larger kingdoms
too far apart and of all kingdoms too many; unrest never breaks a kingdom; the second world's
states too steady.

**Provinces that break away, 2026-11-18:** Earth (Seshat Equinox; the territory of the state
over a place a century later against now; states of 100,000 km2 and more, 245 place-centuries,
and of 500,000 km2 and more, 157): grew by a tenth and more 26.1 and 27.4 %, steady 46.1 and
36.3 %, lost a tenth to a half 13.1 and 17.2 %, a half to four fifths 6.5 and 9.6 %, more 8.2
and 9.6 %; of the centuries with a loss 47.1, 23.5, 29.4 %; of 25 declines from a peak to less
than half 60 % in one century, 16 % after one century of smaller losses, 24 % after more. City
table: a city under a large state that is no capital is no longer under one a century later 11.3
% (9.7 to 13.2), by the km to the nearest capital 11.2, 8.2, 10.9, 14.3, 14.4 %. Rules: a
province (a settled kingdom inside a merged kingdom that is not the unifier's) rises with the
chance 0.3 a century times how far its heart lies from the court between 400 and 600 km; the
crown marches on it (plunder on the way and in the province as in a conquest); one rising in two
breaks it away, enemies for that century, else it is put down; none while the union is pinned; a
secede pin sets chance and success for a circle. Correction: a merged kingdom whose union broke
up could absorb a client in the same century and stay whole (3 of 28 and 6 of 27 break-ups in
the recommended histories of 2026-11-14); it now absorbs nobody in that century. The recommended
setting of 2026-11-14 corrected (as reported), first and second world: kingdoms 486 (478) and
495 (504); plundered 4.5 (4.7) and 4.6 (4.3) %; state doubled, halved 13.2, 10.4 (14.7, 9.3) and
8.1, 9.1 (9.5, 9.3) %; capitals of larger kingdoms 10.4 (10.6) and 9.5 (9.9) %; unions breaking
up 14.2 (13.7) and 11.3 (11.5) % a century; without the reach a kingdom of 191 (212) million and
39.5 (43.2) % of towns beyond 500 km. With provinces against without (both corrected; first and
second world; Earth in brackets): kingdoms of 10 million and more lose a tenth to a half in 11.3
against 7.1 and 17.0 against 10.1 % of centuries (13.1; 17.2), a half to four fifths 17.5
against 9.8 and 13.1 against 5.1 % (6.5; 9.6), more 6.5 and 7.3 % (8.2; 9.6), grow 20.5 and 20.3
% (26.1; 27.4); kingdoms of 3 million and more lose a tenth to a half 16.6 against 14.1 and 17.1
against 13.4 %; a town under a large state still under one 89.0 against 92.6 and 88.7 against
93.1 % (89.0); no longer under one, no capitals, 10.2 against 6.5 and 10.6 against 6.0 % (11.3),
by the km to the nearest capital 13.2, 11.2, 9.5, 8.9, 11.6 and 10.9, 10.9, 10.7, 8.9, 21.4 %
(10.0, 7.7, 6.7, 5.1, 3.6 and 8.8, 7.8, 6.7, 4.1, 2.6 before); plundered 4.6 and 4.6 % (4.8);
under a large state against another 3.9, 5.9 and 4.2, 5.5 %; towns under a large state 65.8 and
68.2 % (64.9); state doubled, halved 12.4, 11.7 and 14.3, 14.5 % (14.0, 9.3); capitals of larger
kingdoms 11.0 and 10.4 %; courts lost 19.8 and 19.7 %; unions breaking up 15.4 and 12.5 % a
century; largest kingdom 30 and 27 million (35 and 64). Provinces: 67 and 90 risings, 37 and 46
broke away; 2.0 and 2.5 million people, 15 and 18 % of the kingdom at the median; 21.4 and 23.0
% of the province's towns plundered in the century it broke away against 4.3 and 5.1 % in the
rest of the kingdom; under its old crown in that century 16 and 17 %, a century later 71 and 88
%; back in the kingdom after three centuries 23 and 26 %. Chance 0.6: great kingdoms grow in
15.8 % and lose a half to four fifths in 18.4 % of centuries. Without the reach, provinces on:
largest kingdom 131 million, 15.7 % of towns beyond 500 km, plundered 6.7 %, 15.7 risings a
century. Pins: provinces of a 500 km circle set to break away from a pinned union in 2300: 4
kingdoms where 1 stood, the union 34.6 against 41.4 million; the union alone loses its first
province in 2500 and breaks up in 2600; provinces held in a circle of 1,200 km: no rising
against nine. Recommended: provinces rise (0.3, 400 to 600 km, one in two won); the secede pin;
the reach stays. Open: breaking away seldom lasts; too many losses of a half to four fifths and
great kingdoms grow too seldom; only merged kingdoms have provinces; a rising has no cause but
distance; the kingdom still ends all at once.

**Clients that rise, 2026-11-18:** Earth (Seshat Equinox, the bond a state stands in; 342
place-centuries under a state with a coded bond): vassalage 16.4 % (12.8 to 20.7), nominal
allegiance 11.4 %, alliance 30.7 %, none 41.2 %; a place under a client state (vassalage or
nominal allegiance) is under one a century later 58.9 % of 95 (65.1 % of the 86 coded), a place
under another state comes under one 12.1 % of 247 (14.0 % of 215); a spell of vassalage 78, 119,
217 years (27 spells, quartiles), of vassalage or nominal allegiance 64, 126, 212 (53); seen
once a century at 1, 2, 3 and more marks 49, 28, 23 %. Correlates of War: 61 wars of a state
against a dependency of its own 1816 to 2007, 85.2 % begun by the dependency; of the 57 with an
end the state won 71.9 %, the dependency 24.6 % (15.2 to 37.1), compromise or stalemate 3.5 %
(dependency 26.9 % of 26 before 1900, 22.6 % of 31 after); wars inside a state over local issues
1816 to 2014 (129): state 72.1 %, rebels 8.5 %, compromise or stalemate 19.4 %. The prototype
before (first and second world): clients 38.6 and 37.9 % of kingdoms, 47.1 and 46.4 % of towns
under a client; a town under a client is under one a century later 78.7 and 78.5 %, another
comes under one 21.0 and 19.7 %; a client a century later under the same crown 67.4 and 67.8 %,
one kingdom with it 5.7 and 5.3 %, under another crown 8.6 and 8.1 %, under none 17.4 and 18.0
%; it left under an overlord of another faith 42.5 and 36.7 % against 24.0 and 25.0 %; the
overlord marched on it 0.1 %; spells seen 1, 2, 3 and more times 61, 18, 21 and 55, 24, 21 %.
Rules: a client rises with the chance 0.3 a century times how far its heart lies from its
overlord's court between 600 and 1,200 km, plus 0.2 under an overlord of another faith; the
rising breaks the bond of loyalty (the overlord must press with twice its people, not 1.2
times); his army marches on it, plunder on the way and in its land as in a conquest, its capital
spared; still under its old crown it was put down, else it broke free, enemies for that century;
the unrest far from an overlord's court is removed; a revolt pin sets the chance (0 holds) and
may set the outcome for a circle, and where it sets them to win no kingdom of the circle gets an
overlord while it lasts. Settings tried, first world (risings a century; share won; towns
plundered; a capital that kept its court plundered; towns in unrest a century): none -; -; 4.6;
4.6 %; 145; far 0.1: 3.4; 23.5; 4.9; 5.5 %; 145; with faith 0.2: 4.1; 26.8; 4.9; 5.6 %; 145; far
0.2: 7.3; 30.1; 5.2; 6.5 %; 145; far 0.3 without that unrest: 11.6; 27.6; 4.9; 7.2 %; 61; the
capital spared: 12.0; 26.7; 4.5; 4.7 %; 61; and land disposed to division 0.3: 18.3; 29.0; 4.7;
4.7 %; 61 (Earth 25 % modern; 4.8; 4.3 %). Recommended, first and second world: 173 and 212
risings, 43 and 60 won; 12.0 and 15.2 a century, 26.7 and 25.7 % won; 8.2 and 10.7 % of clients
rise in a century; 2.3 and 2.7 million people, 1,070 and 1,100 km from the court at the median;
causes far 97.5 and 99.3 %, faith 11.7 and 15.1 %; towns plundered in the client 12.3 and 9.8 %,
in the overlord's own kingdom 3.1 and 3.8 %; a client that rose left its crown 26.7 and 24.7 %,
one that did not 25.7 and 26.0 %; of the clients that left for no crown 9.0 % rose in arms;
broke free and under its old crown again after one, two, three centuries 33, 37.5, 47 and 40.5,
27, 39 %. With against before: kingdoms 514 and 525 (514, 526); plundered 4.5 and 4.6 % (4.6,
4.6; Earth 4.8); of the plunder by a marching army 48 and 50 % (33, 33), in unrest 15 and 18 %
(31, 36); marches a century 71 and 70 (59, 55); under a large state against another 3.9, 5.6 and
4.3, 5.4 %; a capital that kept its court 4.7 and 4.7 % (Earth 4.3); by the distance to a
frontier of faith 9.3, 7.6, 4.3, 3.5, 4.3 and 5.7, 5.8, 4.4, 2.6, 5.0 % (7.8, 7.0, 5.0, 3.9, 4.3
and 6.3, 5.3, 4.6, 2.9, 4.9; Earth 12.1, 9.9, 4.8, 4.1, 2.6); a town leaves a large state 10.3
and 10.5 % (11.3); a crown of 10 million loses a tenth to a half 16.2 and 17.5 %; state doubled,
halved 11.8, 11.6 and 14.4, 14.3 %; courts lost 19.8 and 19.1 %; unions breaking up 15.4 and
12.5 %; the owner's notes unchanged. With land disposed to division: 18.3 and 22.5 risings a
century, 29.0 and 30.7 % won, half with that cause, plundered 4.7 and 4.9 %, towns of a faith of
self-rule in an empire 29.5 and 39.5 % (32.6, 41.7). Pins, first world: clients within 900 km
set to rise and win 2300 to 2500: 8 risings all won, no client there for three centuries, the
empire 9, 9, 8 million against 45, 52, 59, and 82 million with 8 clients there in 2600; clients
within 1,200 km set to rise in 2300 with strength deciding: 9 risings, all put down, the empire
unchanged; clients within 1,300 km held 2000 to 3000: no rising against 25 (4 won). Recommended:
clients rise (0.3 by distance, 0.2 by faith), strength decides, the capital spared, the unrest
far from an overlord's court removed, the revolt pin; risings in land disposed to division stay
off. Open: a rising does not change who leaves; its rate has no figure of its own and the share
won rests on modern wars; two causes only; a rising put down leaves nothing but plundered towns;
more land under clients than Seshat codes (47 against 16 to 28 %).

**Kingdoms that yield, 2026-11-18:** Earth (the city table, 2,442 city-centuries of 5,000 and
more, 856 outside a large state): plundered in a century by what became of the city's state:
stayed under a large state 4.6 % (1,416), left one 10.0 % (170; 6.3 to 15.4), came under one
10.0 % (190; 6.5 to 15.1), stayed outside 2.3 % (666; 1.4 to 3.7); under Christian rule 2.7,
7.8, 8.7, 2.3 %; no capitals 4.5, 10.8, 8.0, 2.0 %; no capitals, Christian rule 2.4, 8.3, 5.8,
2.2 %; capitals against other cities under a large state 4.6 (151), 5.2 % (1,435), under another
8.8 (102; 4.7 to 15.9), 3.3 % (754); a commune against another city, Christian rule: under a
large state 2.7 (526), 3.8 % (599), under another 1.8 (514), 7.2 % (235); from 1300 2.7, 1.9 %
and 1.6 (487), 5.1 % (178; 2.7 to 9.3); outside and stayed outside 1.6, 4.2 %, came under a
large state 2.8 (71), 14.9 % (67); communes 68.6 % of the cities outside large states under
Christian rule; a city outside comes under a large state in 22.2 % of centuries. The prototype
before (first and second world; a capital is that of a kingdom of 1.5 million and more, as the
table's): under a large state against another 3.9, 5.6 and 4.3, 5.4 %; stayed under a large
state, left, came under, stayed outside 3.2, 8.1, 9.5, 3.7 and 3.7, 9.6, 8.8, 3.6 %; outside:
capitals 11.5 and 11.2 % of the towns, plundered 10.2 and 9.6 %; capitals of smaller kingdoms
(0.86 million at the median) 22.5 and 24.6 %, plundered 8.9 and 8.1 %; other towns 66 and 64 %,
plundered 3.7 and 3.6 % (inside 3.6 and 4.3 %). Conquests in 1,000 years: kingdoms taken 93 and
83, parts taken in a partition 74 and 76, the loser's capital of 5,000 and more plundered in all
103 and 96 cases; land taken 340 and 276, capital plundered 12.1 and 16.3 %; 84 of 93 and 81 of
83 taken kingdoms under 1.5 million people; the taker's crown 21.6 and 17.9 times the loser's
people at the median. Rules: a kingdom taken or partitioned by force yields when the strongest
crown among its takers holds twice its people: no sack of its capital, no plunder on the march,
no storm of the town the conqueror moves into; none yields to a crown of another faith; unrest
far from a kingdom's own court 0.2 a century (0.1); a yield pin makes the kingdoms of a circle
yield or fight to the end. Settings tried, first world (plundered; under a large state, another;
a capital that lost its court; capitals of smaller kingdoms outside; 100 to 300 km from a
frontier of faith; kingdoms that yield a century): before 4.5; 3.9, 5.6; 20.3; 8.9; 7.6 %; -;
yield to five times 4.1; 3.8, 4.7; 15.8; 6.2; 5.8 %; 11.1; the same, never to another faith 4.2;
3.8, 5.0; 17.8; 7.3; 6.6 %; 8.8; twice, same faith 4.0; 3.6, 4.8; 16.7; 6.7; 6.5 %; 10.6; a
self-governing people on terms 4.1; 3.8, 4.6; 17.2; 6.9; 6.2 %; 6.4; twice, same faith, wars of
faith twice as harsh 4.2; 3.7, 5.1; 17.1; 7.3; 7.3 %; 10.6; twice, same faith, unrest 0.2: 4.6;
4.5, 4.9; 18.8; 6.7; 6.4 %; 10.5 (Earth 4.8; 5.2, 4.0; 16.3; -; 9.9 %). Recommended against
before, first and second world: plundered 4.6 and 4.9 % (4.5, 4.6); under a large state against
another 4.5, 4.9 and 5.1, 4.5 %; stayed under a large state, left, came under, stayed outside
3.9, 7.9, 7.3, 3.5 and 4.7, 9.5, 6.6, 3.3 %; outside capitals 9.5 and 8.2 %, other towns 4.4 and
4.1 % (5.0, 4.8; Earth 3.3); capitals of smaller kingdoms 6.7 and 5.7 %; kingdoms taken and
fought out 6.2 and 5.3 a century, yielded 10.5 and 10.5; a capital that lost its court 18.8 and
11.5 % (20.3, 15.0; Earth 16.3), kept it 3.9 and 4.0 %, no capital 3.8 and 4.6 % (Earth 4.3);
plundered again the next century 11.8 and 13.9 % (9.3, 11.6; Earth 19.6); by size 2.5, 4.5, 6.8,
9.3 and 2.6, 5.0, 6.7, 10.0 %; 500 km and more from the capital of a larger kingdom 6.3 and 11.7
% (4.1, 8.1; Earth 9.9), 300 to 500 km 6.1 and 6.5 % (Earth 4.6); 100 to 300 km from a frontier
of faith 6.4 and 5.6 % (7.6, 5.8; Earth 9.9); of the plunder by a marching army 38 and 39 %, in
unrest 29 and 31 % (48, 50; 15, 18); kingdoms 514 and 527; a town leaves a large state 10.4 and
10.6 %; courts lost 19.5 and 20.0 %; unions breaking up 15.4 and 12.8 %; risings of clients 11.9
and 14.7 a century, 26.9 and 23.1 % won; towns in unrest 122 and 149 a century (61, 78); the
owner's notes unchanged, league towns plundered 2.9 and 3.2 % (3.5, 3.4). Pins, first world:
kingdoms within 900 km set to yield in 2300: none fought out and 10 yielded against 8 and 2, no
capital of 10 plundered against 8, 3 of 149 towns plundered against 11; kingdoms within 1,300 km
set to fight to the end in 2200: all 4 fought out and all 4 capitals plundered against 4 yielded
and 1 plundered. Recommended: yielding at twice the people, never to another faith; unrest 0.2;
the yield pin. Open: towns that stay outside large states 3.5 and 3.3 % against 2.0 % (raids
between small neighbours 1.7 and 1.5 % of their ordinary towns, capitals of small kingdoms 4.4
and 3.6 %); self-rule is a matter of faith, so 45 of 58 courts subjected in a war of faith are
of a self-governing people and their towns that come under a large state are plundered 11.5 and
10.7 % against 4.5 and 3.3 % (Earth's communes 2.8 against 14.9 %); a third of the towns outside
large states are capitals; unrest has no name; a kingdom yields or fights and nothing lies
between.

**Self-rule untied from faith, 2026-11-18:** Earth (the city table, cities of 5,000 and more
under Christian rule from 1200, 2,256 city-centuries; a commune is a city with a government of
its own): communes 60.5 %; by century 3.8 % in 1100, 54.3, 65.6, 70.1, 59.4 % in 1200, 1300,
1500, 1700; Germany 91.0, Netherlands 92.5, France 70.0, Spain 66.0, UK 54.4, Italy 29.3 %;
under a large state 54.6 %, under another 69.1 %; on a navigable river 72.6 % (1,432), not 39.4
% (824); land around by ruggedness in thirds 73.6, 63.1, 44.7 %; cities of 5,000 to 10,000 57.7
%, of 50,000 and more 74.2 %; on the sea 51.1, not 62.9 %; the nearest other city a commune 76.4
%, none 37.5 %; a commune still one a century later 96.7 % (934), another city becomes one 16.2
% (582), 16.3 % under a large state and 15.9 % under another; a commune that came under a large
state still one 100 % (64); plundered 2.1 against 3.8 %. Cities outside a large state: 40.6 %;
Netherlands 97.2, Germany 82.1, Italy 43.7, France 15.7, Spain 1.2 %; the nearest other city
outside 90.4 %, inside 7.5 %; still outside a century later 83.8 %; on a navigable river 46.3,
not 30.7 %; by ruggedness 52.0, 39.8, 30.1 %; a commune 46.4, another city 31.7 %. Rules: a
river town is a town of 2,000 and more on a river of 300 m3/s and more; land is disposed to
division in the market areas of the towns that had 80,000 people in river towns within 150 km a
century ago; once disposed it stays so; a region pin overrides; a kingdom of such land taken by
a crown of its own faith yields on terms; an overlord absorbs a client in such land as any
other; whether a faith is of self-rule is not read. Settings tried, first world (kingdoms; towns
of 5,000 in self-rule; towns under a large state; a town leaves a large state; plundered,
inside, outside large states; self-rule towns that came under a large state plundered; courts
subjected in a war of faith, self-governing of all): the faith rule 514; 26.7; 65.5; 10.4 %;
4.6, 4.5, 4.9 %; 11.5 %; 45 of 58; river towns at 50,000 people 573; 20.1; 64.8; 15.7 %; 4.7,
4.8, 4.5 %; 1.9 %; 10 of 55; on terms 560; 20.1; 65.4; 15.0 %; 4.6, 4.7, 4.5 %; 1.5 %; 10 of 56;
kept once divided, on terms 658; 27.9; 59.7; 16.6 %; 4.0, 4.1, 4.0 %; 5.8 %; 19 of 47; the same,
twice as hard to subject 631; 28.2; 49.4; 17.0 %; 4.6, 4.9, 4.3 %; 5.9 %; 12 of 40; river towns,
on terms, clients absorbed 566; 18.9; 66.6; 13.8 %; 5.1, 5.3, 4.7 %; 4.5 %; 10 of 57; the same
kept once divided at 80,000 people (recommended) 553; 19.5; 71.3; 10.9 %; 4.6, 4.8, 4.1 %; 3.5
%; 8 of 50; the last without terms 553; 19.5; 71.3; 10.8 %; 4.7, 4.8, 4.3 %; 3.5 %; 8 of 50.
Recommended against before, first and second world: towns in self-rule 19.5 and 19.4 % (26.7,
26.8; communes 60.5); people in such land in 3000 245 and 240 million (225, 248); a town in
self-rule still so 100 % (91.5, 91.9), another comes into it 1.9 and 1.8 %; the nearest other
town in self-rule 61.1 and 66.3 %, not 8.8 and 7.1 % (96.6, 1.3 and 96.6, 1.0); on a river that
carries boats 37.5 and 37.8 %, not 12.6 and 12.5 % (30.2, 25.3 and 30.8, 25.2); under a large
state self-rule 70.4 and 66.4 %, another 71.6 and 70.3 % (32.0, 77.7 and 41.3, 77.8; communes
53.6, 68.3); in a league's kingdom 24.0 and 30.8 % against 14.5 and 14.9 % (35.2, 7.1 and 34.3,
6.1); capitals among the towns 32.9 and 36.1 % against 17.9 and 18.5 %; courts subjected in a
war of faith 8 of 50 and 26 of 70 self-governing (45 of 58, 47 of 62); self-rule towns that came
under a large state came under one of their own faith in 94 and 94 % (49, 63), plundered then
3.2 and 7.1 % (3.0, 4.9; communes 2.8), under another faith 7.7 and 38.5 % of 13 each (19.5,
20.3); stayed outside 2.8 and 1.8 % (3.4, 2.5; communes 1.6). With against before: kingdoms 553
and 585 (514, 527); plundered 4.6 and 4.8 % (4.6, 4.9; Earth 4.8); under a large state against
another 4.8, 4.1 and 4.9, 4.3 % (4.5, 4.9 and 5.1, 4.5; Earth 5.2, 4.0); towns under a large
state 71.3 and 69.5 % (65.5, 68.0; Earth 65); a town leaves a large state 10.9 and 12.5 % (10.4,
10.6; Earth 11.3), one outside comes under one 29.2 and 27.1 % (23.2, 24.6; Earth 21.1), is
still outside 70.8 and 72.9 % (76.8, 75.4; Earth 83.8); kingdoms of 10 million and more grew
26.0 and 26.6 %, steady 38.3 and 41.4 %, lost a tenth to a half 15.8 and 13.6 %, a half to four
fifths 8.1 and 8.3 %, more 11.9 and 10.0 % (21.7, 43.5, 10.4, 18.0, 6.3 and 23.5, 38.5, 17.0,
12.2, 8.8; Earth 26.1, 46.1, 13.1, 6.5, 8.2); state doubled, halved 13.0, 12.6 and 13.4, 13.7 %;
courts lost 21.1 and 19.6 %; a capital that lost its court plundered 12.1 and 13.6 %, kept it
2.7 and 3.3 % (Earth 16.3, 4.3); unions breaking up 13.0 and 13.0 %; merged kingdoms standing
17.6 and 17.0, clients absorbed 10.2 and 10.2 a century (10.8, 6.2 and 11.8, 5.0); risings of
provinces 8.3 and 8.7 a century (2.5, 5.2); risings of clients 17.1 and 19.4 a century, 17.5 and
30.4 % won; leagues 39 and 34 with 23.9 and 24.4 % of the people (22, 17.2 and 21, 18.1); of the
plunder by a marching army 40 and 42 %, in unrest 35 and 31 %; a town's rule changes faith 3.7
and 4.0 % (3.4, 3.3); towns per 100,000 km2 unchanged. Pins, first world, year 3000: a river
land within 700 km united: 6 kingdoms against 20, none of its towns in such land against 46 %,
99 % under a large state against 61 %; a land within 700 km divided from 1500: 31 kingdoms
against 5, half its towns in a league's kingdom against none, 66 % under a large state against
all. Recommended: the river towns, kept once divided, at 80,000 people; the faith not read;
yielding on terms; clients in such land absorbed. Open: self-rule and division are still one
thing (Earth had communes in six cities in ten, also in large kingdoms); the river rule rests on
Europe; self-rule has no beginning and spreads too little; towns outside large states change
hands too much; provinces rise three times as often in the first world.

**2026-11-19:** disasters (LW-E3, [report](../research/living-world/2026-11-19-disasters-for-the-living-world.md)):
floods, eruptions, earthquakes and sea waves are counted by what they did and placed by the
world's plates, volcanoes, large rivers and coasts; a seeded schedule on the reference world
gives Earth's counts per century scaled to its land.

**2026-11-19:** several races (LW-H0, [report](../research/living-world/2026-11-19-several-races-in-one-history.md)):
shares of peoples per place and a ruling people per kingdom; with every trait at 1.0 the
reference history is reproduced; traits move their own figures but not all beyond chance, and
nothing-else-moves failed; a coalition forms against an aggressor; several peoples cost 2 to 4.5
times the time of a history.

**Evidence / reason to revisit**

[Survey](../research/living-world/2026-11-10-vegetation-and-civilization-survey.md). [Open
decisions](../research/living-world/2026-11-10-living-world-open-decisions.md). [Town
information](../research/living-world/2026-11-10-settlement-gazetteer.md). [Realms first](../research/living-world/2026-11-10-realms-first.md).
[Sites for defence](../research/living-world/2026-11-11-sites-for-defence.md). [Wars and
unions](../research/living-world/2026-11-11-wars-and-unions.md). [Troubles and falls](../research/living-world/2026-11-11-troubles-and-falls.md).
[Towns that recover](../research/living-world/2026-11-11-towns-that-recover.md). [Former
capitals](../research/living-world/2026-11-11-former-capitals.md). [Steadier courts](../research/living-world/2026-11-11-steadier-courts.md).
[Ruling houses](../research/living-world/2026-11-11-ruling-houses.md). [House falls](../research/living-world/2026-11-11-house-falls.md). [Costly
wars](../research/living-world/2026-11-11-costly-wars.md). [Raids and strongholds](../research/living-world/2026-11-11-raids-and-strongholds.md).
[Sited strongholds](../research/living-world/2026-11-12-sited-strongholds.md). [Strongholds on local
ground](../research/living-world/2026-11-12-strongholds-on-local-ground.md). [Strongholds at the
shore](../research/living-world/2026-11-12-strongholds-at-the-shore.md). [The shore of local
maps](../research/living-world/2026-11-12-the-shore-of-local-maps.md). [Strongholds below the
pass](../research/living-world/2026-11-12-strongholds-below-the-pass.md). [Divides that are
passes](../research/living-world/2026-11-12-divides-that-are-passes.md). [Capitals and
plunder](../research/living-world/2026-11-13-capitals-and-plunder.md). [A conqueror moves
in](../research/living-world/2026-11-13-a-conqueror-moves-in.md). [Small states and
pacts](../research/living-world/2026-11-13-small-states-and-pacts.md). [Raids in a divided
world](../research/living-world/2026-11-13-raids-in-a-divided-world.md). [Faith and
division](../research/living-world/2026-11-13-faith-and-division.md). [Frontiers of faith and authored
situations](../research/living-world/2026-11-13-frontiers-of-faith-and-authored-situations.md). [Kingdoms that
merge](../research/living-world/2026-11-13-kingdoms-that-merge.md). [Annexation with a
reach](../research/living-world/2026-11-14-annexation-with-a-reach.md). [Provinces that break
away](../research/living-world/2026-11-18-provinces-that-break-away.md). [Clients that
rise](../research/living-world/2026-11-18-clients-that-rise.md). [Kingdoms that
yield](../research/living-world/2026-11-18-kingdoms-that-yield.md). [Self-rule untied from
faith](../research/living-world/2026-11-18-self-rule-by-river-towns.md). [Planet-mesh
measurements](../research/living-world/2026-11-10-civilization-on-the-planet-mesh.md). [Regional
measurements](../research/living-world/2026-11-10-regional-units-and-local-detail.md),
[synthesis](../research/living-world/2026-11-10-vegetation-and-civilization-synthesis.md) with six proposed ADRs. Next:
the owner's decision; relief and rivers sampled as world functions before terrain-aware
placement.
