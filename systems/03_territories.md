# 3 Territories, settlement grid, squares, roads

<!-- made by rewrite/tools/docs.py from spec rev 2855, UI doc rev 1065, tracker rev 310; do not edit: change rewrite/docs/plan.json or the source documents -->

Pseudocode of this system: [pseudocode/03_territories/README.md](../pseudocode/03_territories/README.md) (entry routines, call tree, build order; one file per routine in that folder).

## Overview

The planet is split into irregular territories, each of one terrain: plains, forest, swamp, mountains or ocean. The terrain sets a territory's square values, growth and overpopulation limit (W1 to W6; growth and morale are system 5). Ocean territories are never settled; ships fight there (Formulas 19). A Colonizer on Build Settlement settles a land territory (W1); colonists move between one's own territories for 25 credits an icon (W5, command 30, 0x43f65c).

Each land territory opens to a 6 × 6 settlement grid of squares (G1). A square has a kind (clear, rough, lightly or densely wooded, rocky, worthless, water) and five values, food, wood, energy, iron and endurium: the terrain's base plus the counts of its 3 × 3 neighborhood, the square itself twice (Formulas 1, 0x43c64d). Water squares come from the coastline (Formulas 19); how the kinds are rolled at world creation is Formulas 3 in system 1.

Buildings are 1 or 2 × 2 squares (G2). Starting one (command 21, 0x429329) runs the placement checks in order (0x428f5b): no ocean territory, one City Center per territory, ports only beside an ocean, then each square on the grid, free and not water (G3, Formulas 19); the colony pays the credits at once (G12). Demolishing refunds half (G9, command 22, 0x428caa). What a building yields from its squares is G4, G5 and system 4.

Roads are never placed by the player (W4). Inside a settlement the territory's roads are laid again whenever a building is started, placed automatically or upgrades (0x448edc), but a demolition lays again the roads of territory record 0 instead, so the demolished building's road stays until that territory's next rebuild (0x428d43; W4). Each time, a cheapest-path search over the squares (0x448cc1, `formula_tables.json` settlement_road_cost) links the buildings, and each square keeps its road links (the square records are in system 16). On the world map, roads between the local player's settled territories are only drawn (0x448b32, world_road_cost; style road, Hoverway or Transporters, 0x432dbf); shipping needs no road (Formulas 22, system 4).

The views that draw territories, squares and roads and the Select Building dialog 12800 are in system 13; the road and square art in system 14; the territory and square records of the save file in system 16.

Read in this order: Rules (the world map and settlement grid tables), then Formulas 1 and 19, then See also.

## Rules (spec catalog)

### [.18902] World map and territories

[.18928] The planet is split into irregular territories that grow block by block from random starting points (0x438ed2). Each territory has one terrain type (0x439469) that sets its base output for each resource (0x47f274) and the population above which it counts as overpopulated (0x47f960, used at 0x43fda4-0x43fdc9). The population itself is capped by housing, not by terrain.

<!-- table .151292 rows .151293 .151371 .151471 .151609 .151675 .151737 -->
| Territory terrain | Strong at | Weak at | Overpopulated above (before the race factor) | Growth per turn |
| --- | --- | --- | --- | --- |
| Plains (0x47f274, 0x47f960, 0x47f94c) | Food (base 800), large population | Energy (base 150); iron only 300 | 2,000 colonists | 12% |
| Forest (0x47f274, 0x47f960, 0x47f94c, 0x47f338) | Wood (base 800); moderate everything else; most densely wooded squares, which hold the most endurium | Nothing large | 1,500 | 10% |
| Mountains | Iron (base 800) | Wood (200), food (400), energy (150) (0x47f274) | 1,000 (0x47f960) | 7% (0x47f94c) |
| Swamp (0x47f274, 0x47f960, 0x47f94c) | Energy (base 600) | Iron (200), wood (250) | 1,000 | 7% |
| Ocean | Nothing: every base output is 0 (0x47f274). Ships, aircraft and warheads can enter; ground units only aboard a Sea Transport (0x422ae5-0x422b1e) | — | Cannot be settled (0x451bd9) | — |

[.151782] All values in this table are Exe (Formulas 1, 4, 6). Mountains and swamps both grow at the same 7%. Endurium has the same base (100) on every terrain; forests have more of it only because they have more densely wooded squares (Formulas 1, 3).

<!-- table .152131 rows .152132 .152147 .152846 .152914 .153048 .153158 .153558 -->
| # | Rule | Tag |
| --- | --- | --- |
| W1 | A Colonizer on the Build Settlement mission settles its territory at the end of the turn (Formulas 27, code 0x451bd9). Nothing happens, and the Colonizer keeps its mission, when the territory has not a single building square, occupied ones counted (0x451bd9-0x451be1) or belongs to another colony (0x451be3-0x451bf0). A neutral land territory becomes yours. If the territory has no Housing-family building (Housing, Apartment Complex or Luxury Housing, finished or not, 0x451c05), one Housing is placed automatically (Formulas 35) and you are told a new settlement has started (message 22). If it already has one, for example one of your captured territories, which has 0 colonists (Formulas 32), you are told the Colonizer disbanded there (message 23). Either way the Colonizer is used up and its 100 colonists join the territory, up to the housing limit (U6). Only in the first case (no Housing, 0x451c0a) is the routine 0x42306f called (0x451c13); it only checks for a Native Shrine (message 59) and an ancient artifact (F23.4), and no road is built in it. | Exe |
| W2 | Hard cap: room for 5,000 colonists in any territory; it is applied in the growth pass (L-12), so colonists who arrive later in the same turn can stand above it until the next turn (Formulas 4). | Exe |
| W3 | You see your own territories, territories where your units are, and territories next to either; a colony whose working race table row 46 (see everything) is set sees every territory (the Re'Lu with Standard racial abilities; 0x441ca4); Orbital Surveillance shows other players' units everywhere except during an ion storm; a finished City Center shows its territory's owner to everyone (0x441c26; not one with labor left, still being built or damaged, 0x428dc5). Covert units are never seen by other players (F23.6). | Exe |
| W4 | Resources move between territories for a shipping fee set by the route alone (R3, R5, Formulas 22); no road link is needed. In the code, roads are laid inside a settlement: whenever a building is started or placed automatically (0x429329, 0x4294c2), and when a building upgrades in the production step (0x42a5da in 0x42a312, after message 58), the territory's roads are rebuilt (0x448edc); a demolition (0x428caa) rebuilds instead the roads of territory record 0 (0x4f241e), because it reads the territory number from the building record (+0x8, at 0x428d43) after removing the building has cleared that record (0x428c4a, 0x428b39), so the demolished building's road stays until that territory's next rebuild as the cheapest path over the squares, by square type and preferring squares that already have road (0x448cc1, table 0x480a44: a step into a square costs 1 if it already has road links, else by its kind: Clear 2, Rough 4, Lightly wooded 5, Densely wooded 8, Rocky 10, Worthless 2, and 25 into an unusable square; the right square of a 2 × 2 building is never entered), from the first Housing-family building in grid order to every other square whose slot holds a building (slot +0x14), one road at a time in grid order 0 to 35 (0x448edc, 0x448dbe, 0x448e01). The search (0x448cc1) drops a step whose cost is not below the square's stored cost and the best cost to the target so far, so only the target's cost is sure to be the least. The road is then laid from the target back toward the Housing, each step to the neighboring square with the lowest stored cost below the current one (the first of equals in the order up, right, down, left), which need not be the searched path, and it stops after the first step into a square that already has road links; so earlier roads make later ones cheaper and shorter, and the grid order shapes the network. Each square keeps its road links (square byte +0x10), drawn with the road pieces of group 012 (0x449e13). The world map also shows roads, for display only (nothing else reads them): at world creation (0x43c170, which clears them itself for the cells inside width × height, 0x43c1a7, and does not call 0x448c4e) and in step 7 of every turn (0x448c8b, F23.4) all links are cleared (0x448c4e); then, for each pair of neighboring land territories of the local player that both have colonists (0x448b32), the cheapest path is found from one territory's marker cell (terr +0x74, set at world creation 0x43c02e) to the other's, over cells of the local player's settled territories only (0x448a1b, 0x448993; cost per cell by its byte +5: 10, 4, 3, 2, 3, 5, table 0x480a5c; byte +5 is set when the world picture is drawn (0x43eba3, world seed 2): 0 ocean, 1 swamp, 2 forest (4 on a 1-in-8 roll), 3 plains (4 on a 1-in-16 roll), 5 mountains; then each land territory's center cell becomes 3, and each mountain cell next to it becomes 4 when a draw below 100 is under its position's chance (table 0x47f4bc: up-left 10, up 30, up-right 20, left 30, right 100, down-left 20, down 100, down-right 100; a draw is made for every cell of the 3 × 3 that lies on the map, row by row from the left, the center and cells that are not mountains included, 0x43ed1a)), and is laid back from the far end until it meets a cell that already has road (0x4487e4). The search never stores the far cell’s own cost (0x448acb-0x448add), so the lay-back always starts from the neighbor with the lowest stored cost; when no path of the local player’s settled cells joins the two marker cells, no neighbor has one, and the far marker cell itself gets links 1 and 4 (0x4488d6, 0x4488e6), a vertical road piece in the isometric view. This happens when a territory’s blocks are in pieces, which only the leftover step of the world build makes (Formulas 18, 0x4390c2-0x439163), and the local player holds that territory and a neighbor that touches only a detached piece, both with colonists, with no settled territory of its own joining the pieces. It also happens when the search’s queue fills. The queue is a ring of 160 places (0x5751e8) with no test for a full ring (0x448926-0x448934), and a cell is queued again each time its cost falls (0x448af0-0x448b09), so a cell can wait in it more than once; the push that makes 160 entries wait sets the tail equal to the head, and the ring then reads as empty (0x448946). When it was the last push of the cell being handled, the search ends at once, with the far cell unreached if it was not reached before; when more follow for the same cell, the ring holds only those, and the search goes on from them alone. Between neighbors joined inside their own blocks the count stays low (at most 72 waiting in 31 emulated worlds with all land held), because every step at or above the best cost to the far cell is dropped (0x448ac6); it reaches 160 where the two marker cells are joined only by a long way round through other settled territories, found only with a territory in pieces. Example, run on the exe’s own code in the emulator (session 184): a custom world of 40 x 40 blocks, territory size 18, Oceans 0, Plains 40, Forests 0, Marshes 20, Mountains 40, in a single-player game of 3 players with game seed 5010 (world seed 1 = 107 at the build, world seed 2 = 1,232); territory 80 is in pieces of 19 blocks and 1 block (column 0, row 0) and territory 1 touches only that block; with 56 of the 73 land territories held, the search from territory 1’s marker cell (column 2, row 2) to territory 80’s (column 21, row 2) fills the ring at its 1,653rd entry and ends unreached, where a queue without limit would hold up to 320 entries and reach the far cell at cost 236; the far marker cell gets links 1 and 4 as above, and the search from the other end (at most 77 waiting) lays the road. Since every territory is taken in turn (0x448c8b), each pair is searched and laid twice, once from each end. The links are kept in world cell byte +6 and drawn with group 013, in the top-down view only on the local player's territories (owner test at 0x431d89, 0x43159b) but in the isometric view on every cell whose links byte is not 0, whoever owns it (no owner test, 0x432fe5-0x43302d; 0x432438, 0x4327ad), so a cell outside the local player's territories that still holds links shows its road in the isometric view only: road pieces, Hoverway pieces once the local player has Hoverway, Transporters pieces once it has Transporters (0x432dbf). In the settlement view, small sprites of group 103 travel the roads, also for display only: while the settlement is drawn at the local player's seen level 4 (its own territory; 0x44ac77-0x44ac8b), a road square of a territory with colonists (+0x30) adds one (0x451f0a, at most 32, records 0x57e4b4, and none when no sprite slot is free: the sprite maker 0x421790 returns 0 once all 149 sprites are in use, 0x451f1f-0x451f28, and the slots are shared with the building sprites and colonist figures that 0x44ac60 makes first for each square, 0x44ae5a before 0x44ae76), the squares taken in the drawing order of table 0x480b54, not grid order, so with more than 32 road squares the last ones in drawing order get none; at seen level 3 the settlement view shows no road traffic, and each moves one sub-cell every 8–15 ticks (0x451fcb) and picks a way on at each square from its road links (0x451d7e): the links are turned to the mover's heading and a draw from the first generator modulo 6 picks one of six entries of the links' row in table 0x4a7324 (0x451dea-0x451e02), which give the open ways ahead, right and left equal shares (two open ways 3 entries each, three open ways 2 each); since entries 0 and 1 come up 5,462 times in the draw's 32,768 values and entries 2 to 5 5,461 times, going straight on is very slightly favored among three open ways, and the first-listed way among two. A mover turns back only when behind is its only link and goes straight on over a square with no link at all; a new mover starts heading up (0x451ed1), so its first pick treats down as behind, and before that pick it draws its speed (8 + a draw modulo 8, 0x451ee5). The road layer sets each link on both squares at once (0x448eb4, 0x448ec4: up with down, right with left) and links only neighboring squares inside the 6 x 6 grid (0x448e55-0x448e65), and a mover picks its way only on entering a square's first sub-cell, from that square's links (0x452048-0x452055), so while the links do not change a mover always enters a square with the link back and stays on the grid. A step itself checks nothing: it changes the square by 1 or 6 with no bound (0x451fcb). A road rebuild clears every link and lays the network again in the same call (0x448ee7-0x448ef8), so a mover meets a square with no links only when the rebuilt network lacks a link the old one had and no settlement redraw has removed the movers since (0x44ac8e-0x44ac95; the local colony's own building placement redraws at once, 0x425168 at 0x435f43, the network start of construction does not, 0x4457b8; an upgrade’s rebuild in the production step, 0x42a5da, never meets a stepping mover, because the movers step only on map-area timer ticks while the orders flag 0x4bf68c is set, 0x42580f-0x42582b, which is cleared after the orders, 0x443300, before the economy step, 0x443384, and set again, 0x443287, just before the orders step, whose map redraw, 0x425168 at 0x436302, remakes the movers before any message loop runs). Such a mover goes straight on: a step right from column 5 goes to column 0 of the next row and a step left from column 0 to column 5 of the row above (square 0 to -1), and a step up or down can leave squares 0 to 35, reading the links byte past the territory's square records (0x451d95). They do not touch the battle field. | Exe |
| W5 | Moving colonists costs 1 credit per 4 colonists, rounded up (25 credits per 100). A move takes one icon (100 colonists), or everyone if the territory has fewer than 200, but never more than the destination has room for (0x434743-0x434755). The destination must be yours, hold a Housing-family building (finished or not) and have room. Its morale becomes (its colonists × its morale + colonists moved × the source's morale) ÷ (its colonists + colonists moved), rounded toward zero (0x43f702–0x43f729). Colonists leaving a plague territory always carry the plague (0x43f72c–0x43f749). | Exe |
| W6 | Each territory's terrain is rolled at random against the Terrain sliders; nothing places swamps by water or clusters mountains (Formulas 18). Neighboring territories don't change each other's square values; only coastal water squares and off-grid "edge" squares do (Formulas 1, 3, 19). The blending seen in play comes from coastal water. | Exe |

### [.20062] Settlement grid and placement

[.20092] Position matters for food, wood, iron, endurium and energy only (0x429ed3-0x429f0b): a building adds up the values of the squares it covers (0x429c1e), and the value of each square already includes the eight squares around it (0x43c39e). Trade, research, art, culture, steel, triidium, electronic parts, anti-matter pods and units do not depend on where the building stands.

<!-- table .153908 rows .153909 .153924 .154058 .154136 .154349 .154608 .154801 .155319 .155555 .155671 .155931 .156238 -->
| # | Rule | Tag |
| --- | --- | --- |
| G1 | Each territory opens to a 6×6 settlement grid, drawn at an angle (isometric). The grid is 6×6 in the code (Formulas 1, 3). | Exe |
| G2 | Buildings are 1 square or 4 squares (2×2) (building table byte 9). | Exe |
| G3 | A building can't overlap another building, hang off the grid or sit on water. Also only one City Center per territory, and Shipyards and Hydroports need a territory that borders an ocean (Formulas 19). | Exe |
| G4 | A building's output depends on the squares it covers. Each square's value already counts its own 3×3 neighborhood (Formulas 1–2), so in effect a building draws on the squares it covers plus all bordering squares, weighted toward the covered ones. | Exe |
| G5 | Bonus squares carry a resource icon. Each matching bonus square a building covers adds 50%: one gives 150%, two give 200% (Formulas 2). A bonus square it only borders doesn't count. | Exe |
| G6 | Square types: flat land (food), next to water (very good food), light forest (some wood and endurium), dense forest (lots of wood), rocky soil (iron), cracked earth (most energy), water (no building). Each square is stored as one of 7 types (clear, rough, lightly wooded, densely wooded, rocky, worthless, wet) plus an optional bonus of one of five kinds: food, energy, wood, iron or endurium. These are the only kinds that the roll at world creation (0x43c627, table 0x47f2d8; worthless and wet squares get none) and the new-resources event and Shaman Dance (0x43c4f2, kinds from table 0x4808a0) ever give. Square types and their values are in Formulas 1 and 3. | Exe |
| G7 | Defense fortifications shoot within a range of 2.3 (Laser), 2.67 (Energy) or 3 (Anti-Matter) squares (unit table; Military units). They protect nearby buildings only by shooting and by slowing attackers: an attacking ground unit's path pays +10 for each enemy fortification whose range covers the cell (fort cover map 0x42b876, F20.2). A building hit (0x42d137) takes no account of fortifications nearby. | Exe |
| G8 | Attackers always enter from the east: on land they start in the approach area east of the settlement grid (columns 21–26; attacking aircraft in a territory’s normal land battle start 5 columns further east, off the field, .232868), whichever side their territory borders (F20.1). The players' guide's "from the bordering side" is not in the code. Ground units step to the neighboring cell with the lowest path cost, and a road cell costs least (1), so they take roads where those are the cheapest way (F20.2, Formulas 11). | Exe |
| G9 | Demolishing a building whose materials are all in (building +2 bit 0x2, F23.5), finished or not, refunds half its current price for the territory's owner (a City Center the price of its stored number, 0x429641): half the credits to that colony's treasury and half of each resource to that territory's stockpile. So a fully supplied site with labor left also refunds half the full price. Demolishing a site whose materials are not all in refunds half of what had been delivered to it (building +0x30). Each half is rounded down and kept to 16 bits signed, so a half above 32,767 would wrap (code 0x428caa). | Exe |
| G10 | Each square has resource values; a farm, mine or power plant yields what its own and bordering squares hold. The values are worked out from square type and territory type when the world is made (0x43c64d) and saved with the game (0x437dd9), so a load does not work them out again; the values of neighboring territories don't affect them (.50652). Exact values: Formulas 1–2. | Exe |
| G12 | Starting a building (command 21, code 0x429329): the placement checks in Formulas 19 run first. The colony must also know the building's technology and have its credits; the credits are paid at once. Materials come from the territory's stockpile; when it does not cover a material, the whole amount of that material is shipped in automatically, not only the shortfall, and the shipping fee is paid at once (R2). If nothing is still short after that shipment, the site can take workers at once and you are told the colonists have started making it (message 52, 0x4293c2-0x4293e7); otherwise the site cannot take workers yet and gathers what is still missing at every end of turn (L-10, 0x42a07a, F23.5), with no message 52 when it is complete. For a colony whose player type is below 3 (human, and also none 0 or unclaimed −1; 0x429402-0x429417) the game then puts idle colonists on the new site automatically. A new Shipyard or Hydroport is given a default ocean to launch ships into (B15). The new building (0x4290eb) starts switched on, with no workers, an empty unit queue and its remaining labor (0 when placed automatically, so it is finished at once); its bar kinds are set (0x429ad6) and its shares reset (0x428559). A City Center also stores its number among the colony's City Centers (record +0xc = count − 1, 0x42958a), and Housing, Apartment Complex, Luxury Housing, Art Complex and City Center store the owner's race for their pictures (+0x6). There are 1,000 building records of 276 bytes (0x521e3e), cleared and chained into one free list at a new game (0x4289b2); a new building takes the head of that list only when another free record follows it (0x428ad8), so at most 999 buildings, finished or not, exist at once; with none free the start does nothing (it only writes "No Free Buildings!" to DEBUG.TXT, 0x42947c). A removed building's record goes back on the free list (0x428b39). After a load (0x438340, with the unit lists 0x422191) the records before the first one whose type byte +4 is 0 are the buildings in use, and the free list is every record from that one to the last (0x428a36). | Exe |

## Code behavior (spec Formulas)

### [.47255] 1. Square resource values (answers G10, W6)

[.47299] Each of a territory's 36 squares stores five values: food, wood, energy, iron, endurium. Each value is the territory's base plus a contribution from every square in the 3×3 block around it, with the square itself counted twice (10 counts in all). Neighbors that fall off the 6×6 grid count as an "edge" type (Exe: values 0x43c64d, counts 0x43c39e, bases 0x47f274; an unusable square counts as water). No square is ever rolled as Worthless.

<!-- table .47609 rows .47610 .47683 .47717 .47751 .47784 -->
| Territory | Food base | Wood base | Energy base | Iron base | Endurium base |
| --- | --- | --- | --- | --- | --- |
| Plains | 800 | 300 | 150 | 300 | 100 |
| Forest | 600 | 800 | 400 | 600 | 100 |
| Swamp | 400 | 250 | 600 | 200 | 100 |
| Mountains | 400 | 200 | 150 | 800 | 100 |

<!-- table .47821 rows .47822 .47890 .47919 .47965 .48005 .48047 .48077 .48104 .48130 -->
| Square type (each count adds) | Food | Wood | Energy | Iron | Endurium |
| --- | --- | --- | --- | --- | --- |
| Clear | 250 | 50 | 75 | 50 | 25 |
| Rough (cracked earth) | 50 | 25 | 300 | 100 | 50 |
| Lightly wooded | 150 | 250 | 100 | 75 | 75 |
| Densely wooded | 100 | 300 | 150 | 100 | 125 |
| Rocky | 50 | 25 | 50 | 300 | 100 |
| Worthless | 0 | 0 | 0 | 0 | 0 |
| Water | 300 | 0 | 25 | 0 | 0 |
| Edge (off the grid) | 150 | 150 | 75 | 150 | 25 |

[.48175] Example: a clear square surrounded by clear squares on plains has food 800 + 10 × 250 = 3,300 (0x43c39e, 0x43c71d, 0x47f274).

### [.63135] 19. Water

[.63146] - Ocean territories can't be settled (the Build Settlement mission needs a square that is not water, 0x451bd9-0x451be1) or built on (0x428f9a-0x428fa5). Ships, aircraft and warheads fight there; ground units being carried don't take part (0x42f4f1-0x42f505, 0x42f554-0x42f568). Aircraft can pass through and stop (0x422adf-0x422af4, 0x42293e-0x422956; fuel: Formulas 26). An ocean territory can have an owner: in the end-of-turn clean-up a colony that has a ship there, not on a covert mission, becomes its owner (0x4230d1-0x4230f1, 0x4233a6-0x4233da), and it becomes unowned again when no defending unit is left in it (0x4420aa-0x4420ba).

[.63299] - Water squares in a settlement: the 6×6 grid is cut from the coastline pixels of the territory's settlement block. A square is water when more than 10 of its 25 pixels are sea. Coastal territories therefore lose squares to water (0x43c5c5-0x43c5e4, 0x43c29e).

[.63529] - A land territory with fewer than 8 land squares has all the sea under its grid turned to land and its grid rolled again (Formulas 3), so it ends with 36 land squares and no water.

[.63682] - Building on water is not allowed, for any part of a building (0x428fe2-0x42904b).

[.63745] - Water helps farming: each water square in a square's 3×3 neighborhood adds 300 food and 25 energy to it (see Formulas 1), which is why land next to water farms best.

[.63913] - Shipyards and Hydroports can only be built in a territory that borders an ocean territory (0x428fc8-0x428fe0, 0x428ddf).

[.64005] - Placement errors the game checks, in order (0x428f5b): an ocean territory (reported as water); a second City Center in the territory; a Shipyard or Hydroport in a territory with no ocean border; then square by square over the footprint, which for a 2 × 2 building is its anchor square, the next square of that row and the two squares of the row before (rows anchor and anchor − 1, so a 2 × 2 anchored in row 0 is off the grid): off the grid; square taken (a building there, or the square's flag bits 0xf0 at +0x3); water (kind 0xFFF). The City Center test counts one still under construction (0x428d62). Building type 0 (No Building), which only the tutorial’s refused Select Building puts on the pointer (F37.12 Quirks), has size 0, so no square is checked (0x429043-0x42904d) and it goes on any square of a land territory, a taken one or water included.

[.64178] - A 2×2 building covers its anchor square, the one to the right of it, and the two above those (0x42903c-0x42904b, 0x429069-0x4290a8). The anchor is the square under the point half a square (50 pixels) left of the click (0x435e1e-0x435e33), so a click in the left half of a square puts the anchor one square further left.

[.470621] - Choosing a building (Start Construction, Select Building dialog 12800, 0x45c074, list 0x45bfc7): the list holds building types 1–33. Unless Show All Buildings is ticked (0x4af288: off when the game starts, kept between openings and between games, since only the check box (0x45c114) changes it and nothing resets it before the program is started again), it lists only the types the colony can build now (0x443828: technology known and enough credits for the price). Build or a double-click on a type the colony can't build shows "Not enough Stuff!" with what it lacks (0x4436ef, price 0x4295cd): a line with the full credit price, not the amount missing, when the credits are short, and the technology it needs when that is unknown (0x4437dc; materials are never listed, since they are shipped in) and closes the box with nothing chosen; otherwise the building goes on the cursor (0x436018). Advice opens the Buildings help topic.

[.463555] - Setting down a building (0x435e0a, the click with a building on the cursor): the click must land on the settlement grid; a 2×2 building is placed from a point half a square left of the cursor. A territory with no population and no Housing refuses every building ("You must start a settlement before you can make buildings there"). Otherwise each placement error has its own message: off the grid ("cannot be set down here"), square taken ("cannot be built on top of each other"), water or an ocean territory ("too much water in this square"), a second City Center ("already have a City Center"), no ocean border ("only build ports in territories that are next to water"). With no error the building is started (Start a building command, 0x4457ff). The building leaves the cursor at every click, placed, refused or off the grid, because the cursor image is cleared (0x430a1d) before the click routine runs (0x430a38). Only the tutorial puts it back, after any refusal or a click off the grid: the Farm at step 15 and the University at step 38 (0x436018), with the current message shown again (0x44d4b6); the empty-settlement refusal skips this (0x435ecd).

## See also

Blocks of other systems that name this system's rules or code:

- [.149157] system 2, Turn structure: T2 / Optional timers: Auto End starts a countdown at both network sync points ... (names Select Building)
- [.150327] system 2, Turn structure: T7 / Leaving the game: a colony that surrenders, or whose player quits, is ... (names 0x428caa, G9)
- [.22036] system 4, Resources and transport: Iron / Mines (best in mountains, rocky soil) (0x4979a4, 0x47f274, 0x47ff88) / — / ... (names 0x47f274)
- [.22159] system 4, Resources and transport: Endurium / Mines (mostly forests) (0x429b8d, 0x47f274, 0x47ff88) / Endurium Mining / Metal value ... (names 0x47f274)
- [.157539] system 4, Resources and transport: R2 / Resources a building or unit needs are taken from its territory's stockpile ... (names G12)
- [.159154] system 5, Colonists: population, labor, morale, taxes: P1 / Population is counted in icons of 100 colonists (W5, Formulas 28). / ... (names W5)
- [.162057] system 6, Buildings: B1 / Placing a building creates a construction site (G12). A site takes up ... (names G12)
- [.163903] system 6, Buildings: B8 / Unit queues (commands 23 and 24; code 0x429696, 0x4297cc, 0x4298d5). Each unit-building ... (names 0x428c4a, 0x428caa, 0x4436ef, G9)
- [.165133] system 6, Buildings: B9 / Roads are never placed by the player: the game lays them inside ... (names 0x432dbf, W4)
- [.165243] system 6, Buildings: B10 / Labor is not a fixed amount per worker: a construction site has ... (names G10)
- [.166172] system 6, Buildings: B13 / Putting colonists to work (0x42879b): the territory's automatic assignment runs first (0x4281d3); ... (names 0x429329, 0x445dd5, W5)
- [.36228] system 9, Movement, combat and missions: Battles play out automatically on the settlement grid after the turn ends; you set ... (names settlement grid)
- [.169925] system 8, Movement, combat and missions: M4 / Colonists move only from one of your territories to another of yours ... (names W5)
- [.172503] system 10, Movement, combat and missions: Build Settlement (0x455de8, 0x451bd9) / Colonizers / Settles the territory (W1) (names W1)
- [.50092] system 1, 3. Map generation (answers G11): - Each land square's type is picked at random from 10 slots per territory ... (names 0x43c64d)
- [.50652] system 1, 3. Map generation (answers G11): - The values of one territory never enter those of another: a square reads ... (names 0x43c39e)
- [.218638] system 6, 10. Corrections and additions to the catalog: F10.1 Native Shrines and ancient artifacts (Exe; placement 0x43c420, check 0x42306f, find 0x441aea). Placement ... (names 0x428ad8, 0x43c64d)
- [.56652] system 9, 11. Battles in detail: The field. A battle is fought on the settlement grid at 3 cells per ... (names settlement grid)
- [.220904] system 8, 12. Moving on the world map (answers M2): F12.1 When a move is allowed (Exe; move order 0x422886, route search 0x422f9c and ... (names 0x4350f5)
- [.61205] system 1, 18. Building the world map: The world is a grid of blocks, at most 40×40 (0x4af45c), and each block ... (names 0x43c64d)
- [.62495] system 1, 18. Building the world map: - Checks: every territory with blocks, oceans included, needs two blocks side by side ... (names settlement grid)
- [.447331] system 1, 18. Building the world map: - Leftovers: if the 20th sweep still met a free block (even one it ... (names 0x43c64d, 0x448c4e, 0x448edc)
- [.448687] system 1, 18. Building the world map: - Records (0x43c170): every territory record from 0 to the count, both included (0x43c27d; ... (names 0x43c64d, Formulas 1)
- [.232031] system 9, 20. How a battle runs: F20.1 Where units start (Exe; battle setup 0x42ee56, add unit 0x42bcbc, start cell 0x42b985, ... (names settlement grid)
- [.613590] system 9, 20. How a battle runs: - Repeated hits. Nothing marks a building as destroyed (0x42d137 compares only damage with ... (names 0x428bea, 0x428c4a)
- [.65958] system 9, 21. How battles are shown (Combat Report): Battles are calculated instantly at the end of the turn; nothing is recorded frame ... (names 0x428f5b)
- [.841188] system 4, 22. Shipping costs (answers R5): Collect Material keeps a current supplier for each receiving territory (+0x6c8) with its price ... (names Select Building)
- [.199871] system 2, 23. End-of-turn order (answers T6): - Display work for the local player (0x448c8b: the world map's roads between the ... (names 0x448c8b, W4)
- [.438872] system 11, 25. Victory, elimination and surrender (answers V5, V6): F25.3 The victory check, in order (Exe, 0x453338, step 22 of every turn; skipped ... (names 0x428caa, G9)
- [.82962] system 8, 26. Aircraft fuel: - Fuel Depot itself: 50 credits, 50 labor, 20 energy, 25 metal; one square; ... (names 0x428ad8)
- [.428165] system 2, 30. Random-number generator: The second is the runtime library's (seed 0x4b3e44, 64 bits; 0x4636fc): seed = seed ... (names settlement grid)
- [.740024] system 2, 30. Random-number generator: Animation scripts draw from the first generator too: in each animation step (0x421ac3, called ... (names W4)
- [.315443] system 12, 33. How the original computer players work: - Power figure (worked out by the allocator 0x412aa2 at 0x412aec-0x412b4f, with R taken ... (names 0x445dd5)
- [.299937] system 12, 33. How the original computer players work: - In the follow-up step of War, Gov., Commerce and Tech (each passes 25 ... (names 0x445dd5)
- [.300728] system 12, 33. How the original computer players work: - A good site: the building is ordered at once with the human build ... (names 0x4457ff)
- [.301008] system 12, 33. How the original computer players work: - Only a poor site (a farm, mine or power plant site worth under ... (names 0x428f5b)
- [.303821] system 12, 33. How the original computer players work: - Of the territories that need one, the highest value above 0 wins, the ... (names 0x428caa, 0x44587e)
- [.317311] system 12, 33. How the original computer players work: - On order (0x41abde): the units queued in the colony's buildings, per continent and ... (names 0x4289b2)
- [.341202] system 12, 33. How the original computer players work: - Warhead launch site (0x41a076(p, target); from 0x41aad4 and wanted building 0x41b55b): R = ... (names 0x4350f5)
- [.346601] system 12, 33. How the original computer players work: - Placing one: when short, every unfinished defense in T with more than 10 ... (names 0x4457ff)
- [.351162] system 12, 33. How the original computer players work: - Razing empty territories (0x414a20(p, list), Bob, before the war decision): each colony territory ... (names 0x428caa, 0x44587e)
- [.353395] system 12, 33. How the original computer players work: - Colonists to small territories (0x414949; all five personalities): the source is the territory ... (names W5)
- [.366860] system 12, 33. How the original computer players work: - Opening script runner (0x417800; called every turn by each personality's turn routine). While ... (names 0x4457ff, W5)
- [.90040] system 2, 34. Turn order and ties between players: - During planning, each order takes effect at once on the machine where it ... (names 0x429329, 0x4457ff)
- [.92028] system 1, 35. Automatic placement of starting buildings: - It takes the first legal spot whose footprint covers no bonus square (0x428f13-0x428f3e; ... (names 0x428f5b)
- [.92174] system 1, 35. Automatic placement of starting buildings: Legal: the territory is land; the normal placement checks pass (Formulas 19); a shipyard ... (names Formulas 19)
- [.92704] system 13, 36. Cursors: - Demolishing buildings (Exe; button 0x433abe, click 0x4339cd, building at a square 0x43392c; answers ... (names 0x428caa, 0x4339cd, 0x44587e, G9)
- [.396294] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.4 Dialogs (Exe; 48 dialog templates; see dlglist.py). Templates and what opens them, where ... (names 12800, Select Building)
- [.401641] system 13, 37. Menus, keys and dialogs (answers GAP-20): Start Construction / — / Yes / 0x4360c6: Select Building, dialog 12800 / Zoom ... (names 12800, Select Building)
- [.404628] system 13, 37. Menus, keys and dialogs (answers GAP-20): Advice buttons: Territory Morale → Colony Upkeep: Morale; Set Tax Rates → Interface: Taxes ... (names Select Building)
- [.415714] system 13, 37. Menus, keys and dialogs (answers GAP-20): 13 / 1 / Select Building open / 5009 pick the Farm / — (names Select Building)
- [.417076] system 13, 37. Menus, keys and dialogs (answers GAP-20): 36 / 2 / Select Building open / 5030 pick the University / unchanged ... (names Select Building)
- [.417751] system 13, 37. Menus, keys and dialogs (answers GAP-20): While the tutorial runs, actions not called for are refused and the current message ... (names 0x434649, 0x45c074, Formulas 19, Select Building)
- [.845316] system 13, 37. Menus, keys and dialogs (answers GAP-20): Quirks: A refused opening of Unit Orders ends the box before it shows (EndDialog ... (names 0x428bea, 0x428caa, 0x428f5b, 0x4457ff)
- [.848904] system 13, 37. Menus, keys and dialogs (answers GAP-20): From the code, with what was seen in play named: A building’s double-click in ... (names 0x4339cd, 0x44587e, Select Building)
- [.466646] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.13 Mouse on the world map (Exe; map-area mouse messages in 0x425ebc: press 0x425a5b, ... (names 0x434649, W5)
- [.597386] system 13, 37. Menus, keys and dialogs (answers GAP-20): Dropping colonists on a map cell (0x434649, W5): outside the map, or on the ... (names 0x434649, 0x445dd5, W5)
- [.99814] system 14, World map: 012 / Road pieces / 16 / Road pieces on a settlement's squares, chosen ... (names W4)
- [.99897] system 14, World map: 013 / Road and Hoverway overlays (large) / 6 / World-map roads between the ... (names W4)
- [.101550] system 14, Effects: 103 / Small debris / 8 / Small debris/sparks; in the code, the traffic ... (names W4)
- [.103642] system 14, Artwork: 000 / Building portraits / 64 / One picture per building (frame index in ... (names Select Building)
- [.104242] system 14, Buildings: which images each building uses: From the building table in the exe. Settlement sprite = group drawn in the ... (names 0x4290eb, Select Building)
- [.176755] system 2, All actions are commands: 21 / Start a building / 0x445782 → 0x429329 / G12 (names 0x429329, 0x445782, G12)
- [.176804] system 2, All actions are commands: 22 / Demolish a building / 0x445841 → 0x428caa / G9 (names 0x428caa, 0x445841, G9)
- [.177266] system 2, All actions are commands: 30 / Move colonists between territories / 0x445d69 → 0x43f65c / W5 (names 0x43f65c, 0x445d69, W5)
- [.533704] system 0, Data tables in the exe: 0x480a44, 0x480a5c / Road search step costs (W4): 0x480a44, 6 dwords by settlement square ... (names W4)
- [.545481] system 0, Data tables in the exe: 0x4a1054–0x4a1a97 / String pointer block (rewrite data strings.json, string_pointers; session 76): 657 dword slots ... (names 0x4436ef)
- [.121761] system 0, Key code locations: 0x4360c6 / Build button handler (settlement view only); opens the Select Building dialog 0x3200 (names Select Building)
- [.250765] system 0, Key code locations: 0x433abe / Demolish button handler; the click goes to 0x4339cd, which sends command 22 ... (names 0x4339cd)
- [.967007] system 16, What a saved game does not hold: Held by the file, but not what the game goes on with. Besides the ... (names 0x448c8b)
- [.968122] system 16, What a saved game does not hold: Interface settings and display state are not part of a saved game, and a ... (names Select Building)
- [.513146] system 16, Territories (block 11): 0x1C / 4 / Flags / 0x1 the selected territory of the world view ... (names 0x4350f5)
- [.514363] system 16, Territories (block 11): 0x140 / 36 × 32 / Squares / The 6 × 6 settlement grid; ... (names settlement grid)
- [.570477] system 16, Territories (block 11): 0x5CF / 1 / Usable squares / Count of usable squares, set by the ... (names Formulas 1)
- [.515059] system 16, Buildings (block 9): The writer 0x437a58 counts the records in use (type byte +0x4 not 0) of ... (names 0x428a36, 0x4290eb, 0x429329, G12)
- [.518781] system 16, Buildings (block 9): 0x30 / 0x2C / Materials received / 11 dwords, resource k at +0x30 + ... (names G9)
- [.527719] system 16, Small blocks (1, 3, 5, 6, 7, 8): World cells (8): width × height cells (block 3), row by row, 10 bytes ... (names 0x448a1b, W4)
- [.528218] system 16, Territory squares: Each territory record holds its 6 × 6 settlement grid at +0x140: square i ... (names settlement grid)
- [.528486] system 16, Territory squares: 0x02 / 2 / Kind and marks / Low 12 bits the square's kind, ... (names 0x43c39e, 0x43c64d, Formulas 1, W4)
- [.573715] system 16, Territory squares: 0x06 / 2 / Energy value / The square's value of Formulas 1, set ... (names 0x43c64d, Formulas 1)
- [.573901] system 16, Territory squares: 0x08 / 2 / Food value / Set by 0x43c64d (0x43c759); read for bar ... (names 0x43c64d)
- [.573979] system 16, Territory squares: 0x0A / 2 / Wood value / Set by 0x43c64d (0x43c7a4); read for bar ... (names 0x43c64d)
- [.574057] system 16, Territory squares: 0x0C / 2 / Iron value / Set by 0x43c64d (0x43c82c); read for bar ... (names 0x43c64d)
- [.574134] system 16, Territory squares: 0x0E / 2 / Endurium value / Set by 0x43c64d (0x43c86e); read for bar ... (names 0x43c64d)
- [.528886] system 16, Territory squares: 0x10 / 1 / Road links / Bits 1, 2, 4, 8 (rebuilt by ... (names 0x448edc)
- [mghqw6rscwp.192186] system 13, U1 Screen flow: Loading a saved game (session 57). The load command (0x4387fc: File menu 120 and ... (names G12)
- [mghqw6rscwp.134768] system 13, U3 Menus, keys and mouse: A pick-up on the map (F37.13: colonists, a resource, a unit, Demolish, and the ... (names 0x435e0a, Select Building)
- [mghqw6rscwp.60322] system 13, U4 World map view: - For each visible cell, in order: the inner 30 × 30 made two ... (names W4)
- [mghqw6rscwp.145164] system 14, U4.6 World picture: - Cell kinds (0x43eba3, cell byte +5, W4): 0 ocean, 1 swamp, 2 forest, ... (names W4)
- [mghqw6rscwp.64434] system 13, U5 Settlement view: The settlement view (view 1, 0x47fa9c) shows one territory's 6 × 6 grid (G1) ... (names Formulas 19, G1, W4)
- [mghqw6rscwp.64955] system 13, U5 Settlement view: U5.1 Layout. Squares are diamonds 100 wide and 50 high: square (i, j) is ... (names 0x4339cd, 0x435e0a)
- [mghqw6rscwp.65791] system 13, U5 Settlement view: - Ground: the road piece of each square (0x449e13, group 012, frame (links & ... (names 0x480b14, W4)
- [mghqw6rscwp.67903] system 13, U5 Settlement view: - Placing a building: Start Construction (toolbar id 12) opens Select Building 12800 (U6); ... (names 0x435e0a, 12800, Formulas 19, Select Building)
- [mghqw6rscwp.68232] system 13, U5 Settlement view: - Demolish (D, 807, or the toolbar): the demolish pointer (image record 0x479530), then ... (names 0x4339cd)
- [mghqw6rscwp.6822] system 13, U6 Dialogs: The exe holds 48 dialog templates; what opens each is listed in F37.4. Each ... (names 12800)
- [mghqw6rscwp.184655] system 13, U6.1 Setup dialogs: Black-market information picker use (template 9875, proc 0x426593, opened by 0x45dcb2; F37.7 .79735; session ... (names 0x4350f5)
- [mghqw6rscwp.364312] system 13, U6.1 Setup dialogs: Mercenary landing picker use (template 9875, proc 0x427297, opened by the Buy of Purchase ... (names 0x4350f5)
- [mghqw6rscwp.78144] system 13, U6.3 Colony management dialogs: Behavior, unit queue (proc 0x447db0, opened by Add Unit.. in 12500; init 0x447ae4, list ... (names Select Building)
- [mghqw6rscwp.24060] system 13, U6.3 Colony management dialogs: 12800 Select Building (Build button 0x4360c6, settlement view only; proc 0x45c497; the result goes ... (names 12800, Select Building)
- [mghqw6rscwp.74308] system 13, U6.3 Colony management dialogs: Behavior (0x45c497; list 0x45bfc7, details 0x45bd3c, commands 0x45c074; rules in the rules spec's section ... (names 0x435e0a, 0x45bfc7, 0x45c074)
- [mghqw6rscwp.80171] system 13, U6.6 Debug and unused dialogs: Unused proc 0x45f0d7: a dialog proc nothing refers to (no pointer to it in ... (names 0x4350f5)
- [mghqw6rscwp.83271] system 13, U9 Battle screen: - Ground (0x44aed7): the picture is drawn from the world picture around the territory's ... (names Formulas 1)
- [mghqw6rscwp.331380] system 13, U9 Battle screen: Road traffic depth (0x451e85, after every placing and every move of a road walker, ... (names W4)
- [mghqw6rscwp.89208] system 14, U10 Art by screen: Roads between own territories / 013 / by the cell's road links and road ... (names W4)
- [mghqw6rscwp.90086] system 14, U10 Art by screen: Road pieces / 012 / by the square's road links / U5.2, W4 (names W4)
- [mghqw6rscwp.115148] system 14, U10 Art by screen: Construction sites (0x449ed5, drawn while the building still has labor left, +0x14 ≠ 0): ... (names W4)
- [mghqw6rscwp.92523] system 14, U10 Art by screen: Frames 0–5 show a computer, an exclamation mark, an hourglass, screens, a question mark ... (names 0x434649, settlement grid)
- [mghqw6rscwp.92903] system 14, U10 Art by screen: Other dialog art: building portraits (000) in Select Building (0x45c28d), Building Production (0x456cae), the ... (names Select Building)
- [mghqw6rscwp.131467] system 13, U12 Screenshots: 12800_select_building.png / 12800 Select Building / — / — / 1024 × 768 / ... (names 12800, Select Building)
- [mghqw6rscwp.131553] system 13, U12 Screenshots: 10402_setdown_occupied_014f12.png / 10402 message box / 12 / 0x435e0a refusal, one of six that ... (names 0x435e0a)

## Data

| File | Object | Address | Spec |
| --- | --- | --- | --- |
| formula_tables.json | tables.settlement_road_cost | 0x480a44 | W4 .153048, square kinds .528486 |
| formula_tables.json | tables.world_road_cost | 0x480a5c | W4 .153048 |
| buildings.csv | (whole file), also read here by 0x428c4a, 0x428f5b, 0x4290eb, 0x429329, 0x4339cd, 0x435e0a, 0x445782, 0x45c074 (listed under system 6) | 0x4979a4 0x497f1c 0x42c277 | Appendix .119505 |
| strings.json | tables.help_tree, also read here by 0x4436ef (listed under system 13) | 0x47d9a0-0x47f13f (root 0x47f124 = entry 215, topics 0x47efd4-0x47f123 = entries 203-214, Time Dilation 0x47ec00 = entry 168) | F37.3 .394762, F37.5 .398272 (Advice for a technology) |
| strings.json | tables.string_pointers, also read here by 0x4436ef (listed under system 13) | 0x4a1054-0x4a1a97 (657 dword slots; the strings they point to follow from 0x4a1a98) | Appendix .545481 (the block), .535609 (0x4a1148, 0x4a1410), .540420 (0x4a1300), .540970 (0x4a1314) |
| strings.json | tables.code_literals, also read here by 0x4436ef (listed under system 0) |  | Developer labels .203002; DEBUG.TXT .205019; command codes F37.8 .406075 |
| technologies.csv | (whole file), also read here by 0x4436ef (listed under system 7) | 0x498be4 0x45ade8 0x4977a4 | Formulas 24, Appendix .526746 |

## Code map

Tracker rows of this system (by their Spec ref, else by their address in this system's blocks).

| Row | Address | Item | Status | Spec ref |
| --- | --- | --- | --- | --- |
| 57 | 0x47f274 | Square value bases by terrain | Documented | Formulas 1 |
| 69 | 0x480a24 | Road link bits and steps for the settlement road builder | Documented | W4 |
| 71 | 0x480b14 | Road links to road-piece frame | Documented | W4; Assets: World map group 012 (.99814) |
| 114 | 0x445782 | Start a building | Documented | G12 |
| 115 | 0x445841 | Demolish a building | Documented | G9 |
| 122 | 0x445d69 | Move colonists | Documented | W5 |
| 290 | 0x47ac48 | Message 52: Our colonists have started making the %s in %s. | Documented | G12, Formulas 31 |
| 376 | 0x4a4875 | You can only move colonists into territories you own. | Documented | W5 |
| 377 | 0x4a48ab | You must first send a Colonizer here and give it the Build Settlement mission. Then you c... | Documented | W5 |
| 378 | 0x4a493c | You need 25 credits to move each colonist. | Documented | W5 |
| 381 | 0x4a4d73 | You must start a settlement before you can make buildings there. Give a Colonizer the 'Bu... | Documented | Formulas 19 (.463555) |
| 382 | 0x4a4e32 | This building cannot be set down here. You have placed it over the edge of the settlement... | Documented | Formulas 19 (.463555) |
| 383 | 0x4a4e8e | Buildings cannot be built on top of each other. Demolish a few buildings to make room for... | Documented | Formulas 19 (.463555) |
| 384 | 0x4a4ef3 | There is too much water in this square. You cannot put a building here because its founda... | Documented | Formulas 19 (.463555) |
| 385 | 0x4a4f5e | You can only build ports in territories that are next to water. | Documented | Formulas 19 (.463555) |
| 386 | 0x4a4f9e | You already have a City Center in this territory. You cannot build another one here. | Documented | Formulas 19 (.463555) |
| 395 | 0x4a60a9 | To build a %s you will need: | Documented | Formulas 19 |
| 396 | 0x4a60d1 | Not enough Stuff! | Documented | Formulas 19 |
| 912 | 0x4289b2 | Function | Documented | G12 |
| 913 | 0x428a36 | Function | Documented | G12 |
| 914 | 0x428ad8 | Function | Documented | G12 |
| 916 | 0x428bea | Function | Documented | G2 |
| 917 | 0x428c4a | Function | Documented | G9 |
| 918 | 0x428caa | Demolish a building or site: refund half | Documented | G9 |
| 924 | 0x428f5b | Function | Documented | Placement errors (.64005) |
| 926 | 0x4290eb | Place building in slot; building +6 = owner's race for Housing, Apartment, Luxury, Art Complex, City Center (else 0) | Documented | G12, Assets: Buildings |
| 928 | 0x429329 | Function | Documented | G12, F23.5 |
| 1081 | 0x432dbf | Function | Not a rule | W4 |
| 1100 | 0x4339cd | Demolish pointer: a click on a building asks and sends the demolish order | Documented | G9 |
| 1111 | 0x434649 | Drag colonists between territories (checks) | Documented | W5 |
| 1118 | 0x4350f5 | Clear territory flag bits in every territory | Not a rule | Appendix .513146 |
| 1147 | 0x435e0a | Function | Documented | Formulas 19 (.463555) |
| 1292 | 0x43c39e | Function | Documented | Formulas 1 (.47299) |
| 1297 | 0x43c64d | Function | Documented | Formulas 1 (.47299), Formulas 3 (.50561) |
| 1349 | 0x43f65c | Move colonists between territories | Documented | W5 |
| 1441 | 0x4436ef | Function | Documented | Formulas 19 |
| 1503 | 0x445782 | Function | Documented | G12 |
| 1504 | 0x4457ff | Function | Documented | G12, F33.8, Formulas 19 (.463555) |
| 1505 | 0x445841 | Command 22: demolish a building | Documented | G9 |
| 1506 | 0x44587e | Send command 22 and demolish at once | Documented | G9, Formulas 36 |
| 1521 | 0x445d69 | Function | Documented | W5 |
| 1522 | 0x445dd5 | Function | Documented | W5, F33.7, F33.16 |
| 1606 | 0x4487e4 | Function | Not a rule | W4 |
| 1607 | 0x448901 | Function | Not a rule | W4 |
| 1608 | 0x44893e | Function | Not a rule | W4 |
| 1609 | 0x448993 | Function | Not a rule | W4 |
| 1610 | 0x4489f7 | Function | Not a rule | W4 |
| 1611 | 0x448a1b | Function | Not a rule | W4 |
| 1612 | 0x448b32 | Function | Not a rule | W4 |
| 1613 | 0x448c4e | Function | Not a rule | W4 |
| 1614 | 0x448c8b | World-map roads: clear and rebuild the links of all territories | Not a rule | W4, F23.4 |
| 1615 | 0x448cc1 | Settlement road path search (flood fill) | Documented | W4 |
| 1616 | 0x448dbe | Settlement road path: start the search | Documented | W4 |
| 1617 | 0x448e01 | Settlement road path: lay the road | Documented | W4 |
| 1618 | 0x448edc | Rebuild a settlement's roads | Documented | W4 |
| 1995 | 0x45bfc7 | Function | Documented | Formulas 19 |
| 1996 | 0x45c074 | Function | Documented | Formulas 19 |
