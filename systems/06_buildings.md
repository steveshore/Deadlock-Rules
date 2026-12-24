# 6 Buildings and construction

<!-- made by rewrite/tools/docs.py from spec rev 2855, UI doc rev 1065, tracker rev 310; do not edit: change rewrite/docs/plan.json or the source documents -->

Pseudocode of this system: [pseudocode/06_buildings/README.md](../pseudocode/06_buildings/README.md) (entry routines, call tree, build order; one file per routine in that folder).

## Overview

There are 33 buildings a colony can build, from Housing to the City Center, and a 34th, the Native Shrine, that only world creation places (Buildings table, Formulas 10). The building table 0x4979a4 holds 35 records of 40 bytes (`buildings.csv`): price, labor, materials, technology, size, worker limit, upkeep, production bars and hit points; the buildings of a game are records of the save file (system 16).

Starting a building creates a construction site (B1; placement and price are G12 in system 3). Its materials are shipped in when it is placed, and what is missing is tried again every end of turn (B2); once they are in, it takes up to 4 workers and its single construction bar does 25 labor a turn per worker, or 10 with no workers, times the race's construction %, doubled by Fast Production, until none is left (B10, Formulas 31). A City Center costs its base price times the number the colony already owns, half the base credits for the first (Formulas 17, 0x4295cd).

A working building has up to five production bars whose shares the player sets (B3, command 25, 0x4284eb); five bar kinds need a technology (B4, 0x429ad6). A building can be shut down (B5, command 26); short of energy, energy users slow down (B6). What the bars yield from the squares and workers is Formulas 2 in system 4.

Workers: each building takes up to its worker limit (B11, 0x4280c8); the player moves workers one at a time (B12, command 29) ; putting idle colonists to work (B13, 0x42879b) and All workers home, which empties every building but housing (B14), are orders of the computer players. Only happy colonists work (system 5).

A building can upgrade to the next of its family once the colony knows that one's technology (Formulas 31; Housing to Apartment Complex to Luxury Housing, P4 in system 5). Unit-building buildings hold a queue of up to 4 units (B8, commands 23 and 24); the units are system 8. Demolishing refunds half (G9, system 3); riot, sabotage and earthquake damage turns a building back into a site (F28.4, system 5); battle hit points are system 9.

Native Shrines and ancient artifacts (F10.1): placed once at new-game setup (0x43c420), found when a territory is settled, captured or landed on (0x42306f); an artifact gives a technology (0x441aea).

The Building Production dialog 12500, Select Building 12800 and Build Unit are in system 13; building sprites and portraits in system 14. Read in this order: Rules (the Buildings table and B1 to B15), then Formulas 10, 17 and the construction and upgrade parts of Formulas 31, then See also.

## Rules (spec catalog)

### [.24650] Buildings

[.24660] There are 33 buildable buildings, from Housing to the City Center, plus the Native Shrine found on some territories (see Formulas 10). All figures below are Exe, checked against the building table (0x4979a4) and the building cost table (0x497f1c). Size 4 = a 2×2 block. Upkeep is the energy a finished building that is switched on uses each turn, with or without workers (Formulas 5).

<!-- table .24794 rows .24795 .24889 .24961 .25036 .25109 .25151 .25260 .25374 .25436 .25538 .25667 .25740 .25834 .25963 .26044 .26167 .26313 .26369 .26439 .26530 .26624 .26720 .26853 .26998 .27074 .27190 .27257 .27380 .27451 .27589 .27681 .27808 .27946 .28072 -->
| Building | Credits | Labor | Other resources | Tech needed | Size | Max workers | Upkeep | Produces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Housing | 50 | 10 | — | — | 1 | — | — | Room for 500 colonists; faster growth |
| Apartment Complex | 100 | 50 | — | — | 1 | — | — | Room for 1,000; faster growth |
| Luxury Housing | 150 | 100 | — | — | 1 | — | — | Room for 1,500; faster growth |
| Farm | 50 | 75 | — | — | 4 | 8 | — | Food, wood |
| Hydroponic Farm | 100 | 150 | 50 wood, 50 metal | Synthetic Fertilizer | 4 | 6 | 2 energy | Food, wood (much more) |
| Food Replicator | 200 | 250 | 50 energy, 100 wood, 100 metal | Food Replication | 1 | 4 | 10 energy | Food, wood (most) |
| Surface Mine | 100 | 100 | 50 wood | — | 4 | 5 | — | Iron, endurium |
| Mantle Drill | 200 | 200 | 50 wood, 10 metal | Molecular Bonding | 1 | 4 | 5 energy | Iron, endurium (more) |
| Sub-Space Magnet | 300 | 350 | 100 wood, 50 metal, 15 electronic parts | Sub-Space Scanner | 1 | 3 | 10 energy | Iron, endurium (most) |
| Nuclear Plant | 100 | 50 | 25 metal | — | 1 | 5 | — | Energy, anti-matter pods |
| Fusion Plant | 200 | 150 | 100 metal | Nuclear Fusion | 1 | 3 | — | Energy, anti-matter pods (more) |
| Anti-Matter Plant | 400 | 250 | 200 metal, 25 energy, 20 electronic parts (exe adds the metal) | Anti-Matter Containment | 1 | 2 | — | Energy, anti-matter pods (most) |
| University | 100 | 100 | 25 metal | — | 4 | 4 | 10 energy | Research; electronic parts |
| Tech Lab | 200 | 200 | 5 electronic parts, 100 metal | Chaos Computers | 1 | 4 | 20 energy | Research (faster); electronic parts |
| Collective Tech Lab | 500 | 300 | 250 metal, 25 energy, 25 electronic parts | Cortex Scanner | 1 | 3 | 40 energy | Research (fastest); electronic parts |
| Culture Center | 50 | 100 | 25 wood | — | 1 | 5 | — | Culture |
| Museum | 100 | 200 | 10 energy, 25 wood, 25 metal | — | 1 | 3 | — | Culture |
| Art Complex | 200 | 200 | 15 energy, 15 wood, 25 metal | — | 4 | 4 | — | Art objects (by chance) |
| Factory | 100 | 100 | 50 metal | — | 4 | 8 | 2 energy | Steel, triidium; infantry, artillery; trade |
| Automated Factory | 250 | 150 | 100 metal | Automation | 1 | 6 | 5 energy | Same, builds units faster |
| Robotic Factory | 500 | 200 | 200 metal, 25 energy, 20 electronic parts | Artificial Intelligence | 1 | 4 | 10 energy | Same, faster still |
| Replication Station | 750 | 250 | 50 energy, 50 electronic parts, 500 metal | Metal Replication | 1 | 3 | 25 energy | Same |
| Shipyard | 150 | 150 | 75 metal | — | 1 | 8 | 2 energy | Ships; most trade income, with the Replication Station |
| Hydroport | 250 | 250 | 250 metal, 20 energy, 10 electronic parts | Shockwave Projector | 1 | 6 | 5 energy | Ships; trade |
| Airport | 150 | 300 | 100 metal | — | 4 | 8 | 5 energy | Aircraft; trade |
| Military Airbase | 300 | 500 | 300 metal, 20 energy, 25 electronic parts | Neutrionic Fuel | 4 | 6 | 10 energy | Aircraft; trade |
| Missile Base | 100 | 100 | 50 metal | Rocketry | 1 | 4 | 2 energy | Warheads |
| Anti-Colony Assault Silo | 250 | 200 | 150 metal, 25 energy, 10 electronic parts | Orbital Surveillance | 1 | 2 | 15 energy | Warheads (faster) |
| Laser Defense | 75 | 100 | 15 metal | — | 1 | none | — | Defense: attack 4, defense 15, range 2.3 |
| Energy Defense | 100 | 150 | 50 metal, 5 energy | Energy Deflectors | 1 | none | 5 energy | Defense: attack 6, defense 30, range 2.67 |
| Anti-Matter Defense | 150 | 200 | 100 metal, 10 energy, 10 electronic parts (exe adds the parts) | Anti-Matter Deflectors | 1 | none | 10 energy | Defense: attack 8, defense 45, range 3 |
| Fuel Depot | 50 | 50 | 20 energy, 25 metal | — | 1 | none | — | Aircraft refuel point (Formulas 26); no ground movement bonus in the code |
| City Center | 500 | 600 | 250 metal, 50 energy | — | 4 | 8 | — | Colonizers, Scouts, Command Corps; trade; culture |

[.134366] Building hit points (Exe, building table byte 38, which the battle code reads alone as a byte at 0x42c277, 0x42c29a, 0x42ce9c and 0x42cec5, byte 39 being 0 in every record; the same field gives the Fuel Depot its 10 hit points in Formulas 26; battle use: F20.3): Housing 10, Apartment Complex 20, Luxury Housing 30; Farm 15, Hydroponic Farm 20, Food Replicator 25; Surface Mine 20, Mantle Drill 30, Sub-Space Magnet 40; Nuclear Plant 20, Fusion Plant 30, Anti-Matter Plant 40; Factory 30, Automated Factory 40, Robotic Factory 50, Replication Station 60; University 20, Tech Lab 30, Collective Tech Lab 40; Culture Center 20, Museum 30, Art Complex 40; Shipyard 30, Hydroport 50; Airport 20, Military Airbase 35; Fuel Depot 10; Laser Defense 20, Energy Defense 35, Anti-Matter Defense 50; Missile Base 30, Anti-Colony Assault Silo 40; City Center 40; Native Shrine 30. The game itself writes five of these names another way: Sub Space Magnet, Anti Matter Plant, Cultural Center, Anti Matter Defense and AntiColony Assault Silo (data file names.tsv).

<!-- table .162041 rows .162042 .162057 .162290 .162508 .162898 .163286 .163490 .163619 .163903 .165133 .165243 .165373 .166011 .166172 .166369 .166551 -->
| # | Rule | Tag |
| --- | --- | --- |
| B1 | Placing a building creates a construction site (G12). A site takes up to 4 workers, but only once all its materials are in the territory; more workers = faster (code 0x4280c8). | Exe |
| B2 | A site without all its materials gathers them automatically: when the stock does not cover a material, the whole amount of it is shipped in, not only the shortfall, and the fee paid, when the building is placed (0x4439c5-0x4439d8). Work can start only when they have arrived (code 0x443935, 0x4280c8). What can't be gathered then is tried again at every end of turn (F23.5, L-10), but only while the site is switched on and its territory has an owner (0x42a09b-0x42a0c6): a site whose Shut Down box is ticked gathers nothing until it is switched on again. | Exe |
| B3 | Every working building has up to five production bars, for example a City Center's trade, culture and unit building. The player sets the shares of four of them and the fifth gets what is left, so the shares always add up to 100% (command 25, 0x4284eb). A bar can be locked on the Building Production screen (check boxes 0x49–0x4d of dialog 12500, 0x45799a). The lock is kept in the building record (bit 0x100 << bar of +0x2), so it is saved, but only the screen uses it: command 25 carries only the shares, and neither 0x4284eb nor the bar refresh (0x429ad6) reads the lock bits. On the screen, setting one bar's share (0x45692e: the + and − buttons, and the unit bar after Add Unit, B8) leaves locked bars alone, caps the new share at 100 minus the locked total, and shares the rest among the other unlocked bars that make something (a bar whose code +0x1e is 0 is left out of both the locked total and the sharing, and keeps its share) in proportion to their shares before the change (taken when the mouse button goes down on the bar, 0x456b03, so every step of one drag shares from the same starting shares; evenly if they were all 0), rounded down, the last of them taking the remainder; a locked bar, or one with no other unlocked bar, does not move. The + button sets the lowest share whose output (0x429d62) is at least one more than now, the − button the lowest share that still gives the output of one share less (0x456fac; the other bars keep their shares while it tries, and when no share from 0 to 99 reaches the target the result is 100); + works below 100, − above 0. OK sends the shares (command 25) and the settings (command 26), then the territory's automatic assignment runs (0x4281d3, B13). Cancel puts back every setting the box changed except the unit queue, whose changes were already sent (commands 23 and 24), and then does what OK does (0x457318). | Exe |
| B4 | Five bar kinds need a technology the colony knows (0x429ad6, switch 0x429b64): endurium needs Endurium Mining, electronic parts Electronics, steel Metallurgy, triidium Triidium Processing and anti-matter pods Anti-Matter Containment. Until then that bar is left out, its share is 0 and the rest of 100% goes to the first bar shown (the Upgrade bar, else the first of bars 1–4 with a kind; with no bar shown, bar 0): 100 minus the sum of the kept shares is added to its share as an 8-bit number. An Upgrade bar appears when the next building of the family can be built (Formulas 31) and turns the building into it. An upgrade costs only labor: 3 × the labor difference, supplied by the Upgrade bar. The code charges no credits or resources for it (Formulas 31). | Exe |
| B5 | A building can be shut down and turned on again (command 26, 0x428525). Command 26 carries the building's whole 16-bit flags word (+0x2) and its launch ocean (+0x10); the receiver writes both as sent, so the sender's copy of every flag bit replaces the building's, and then re-runs the territory's automatic assignment (0x4281d3). A shut-down building takes no workers and produces nothing (code 0x4280c8, 0x42a37f), so it uses no energy (Formulas 5). The Building Production screen (dialog 12500, 0x4578e6) leaves out its Shut Down box for a building that is switched on (flag 0x4), has all its materials (flag 0x2, so labor may still remain, .516570) and has no energy upkeep (0x457a19-0x457a3b); a switched-off building with no upkeep keeps the box, shown ticked, so it can be switched on again there (building table +0xc = 0: Housing, Apartment Complex, Luxury Housing, Farm, Surface Mine, the Nuclear, Fusion and Anti Matter Plants, Culture Center, Museum, Art Complex, Fuel Depot, Laser Defense, City Center, Native Shrine), so the player can't shut those down; command 26 itself does not check. Every sender (0x445d30) first changes the building and then sends command 26 and applies it on its own machine: the Building Production screen's OK (0x457318), the construction-site box's Shut Down (0x45b3d0, F37.9), and the computer players' technology minister (0x419d08, 0x419d6a), unit orders (0x41a430) and Shipyard launch ocean (0x41d6f8, F33.15). | Exe |
| B6 | Short of energy, energy-using buildings run at stock ÷ demand of their normal rate, but never below 50% (Formulas 5). | Exe |
| B7 | A City Center does not change trade income: trade output goes straight to the treasury (code 0x429d62, 0x42a82a). What a City Center doubles is tax income in its territory (Formulas 7). | Exe |
| B8 | Unit queues (commands 23 and 24; code 0x429696, 0x4297cc, 0x4298d5). Each unit-building building holds up to 4 queued units. A unit can only be queued in its kind of building: infantry and artillery at factories, aircraft at airports, ships at shipyards, Command Corps, Scouts and Colonizers at City Centers, warheads at missile buildings. The screen (Add Unit in dialog 12500, 0x457318; the unit is picked in Build Unit, dialog 12700, proc 0x447db0) refuses to queue in a building that is under construction or whose Shut Down box is ticked, even if not yet saved ("You may not queue units in a building which is either shut down or under construction."), and when the fourth queue place is taken ("Only four units may be queued in a building at one time..."). After Add Unit.. sends the queuing, a fifth bar (+0x1d) below 50 is raised to 50 (0x45692e, B3) and the queue list is redrawn with no test of the queuing's result (0x457635-0x45769d), so this happens also when the queuing is refused. Remove asks "Do you want to remove this <unit> from the build queue?" first; with no queue line selected it says "You must have a unit in the build queue selected before you can delete one.", and on an empty line "You must select a unit before you may delete it." The credits, and as much of the materials as can be gathered (with any shipping), are paid when the unit is queued; the payment refuses only for a missing technology or too few credits (0x4437dc). The queue routine 0x429696 itself also refuses (returns -1, which callers count as refused) when the building's family (+0x5) does not match the unit's class (classes 0, 1, 2, 10 and any other go to family 4, the factories), when all 4 places are taken, or for a Colonizer when the territory has 100 colonists or fewer; it does not check that the building is finished or switched on, which only the screen does. When only materials are short the unit is queued with labor left -1 until they are in. A command 23 is applied again on every machine with that machine's credits and stockpiles (0x445af8); if it is refused there, only a DEBUG.TXT line ("Illegal Queue Unit Sent!") is written and nothing makes the machines agree again. A Colonizer also needs more than 100 colonists in the territory and takes 100 of them at once. Removing a unit from the queue (0x4297cc) gives back its credit cost (worked out again, 0x429547), puts back into the territory's stockpile the materials still recorded for its place (building +0x5c): all of them when they were all paid as it was queued (the record is kept, 0x42975a), those gathered so far while some are still missing, and none once the last of them came in at an end of turn, because that gathering clears the record (0x42a1ee in 0x42a13c); and, for a Colonizer, returns the 100 colonists to the territory (its automatic assignment then runs, 0x4281d3); shipping fees already paid are not refunded. Remove sends command 24 first and then removes the unit on this machine (0x445c07); the screen's refusal of an empty line comes before the send. The units behind it each move up one place (0x42984c). Unit output pays off the labor of the first queued unit, then the next, and leftover output carries on to the next unit the same turn. A finished unit appears in the territory (ships in the launch ocean, B15; with no launch ocean set, building +0x10 = 0, 0x4298d5 only writes "Building Ship in NULL territory." to DEBUG.TXT and passes 0x422656 the territory pointer left from an earlier place of the same pass, or an unset one); if the unit limit (U1) is full, it waits in the queue. With the circular-queue box ticked, each finished unit is queued again and paid for again; if that can't be paid, or if it is a Colonizer and the territory has 100 colonists or fewer (0x429718-0x429725), it is dropped with a message (message 57); when the payment is refused for the local colony, the queue routine also opens the "Not enough Stuff!" box ("To build a <unit> you will need:" with the credit price or the technology lacking, 0x4436ef from 0x429696), in the middle of the turn, as it does when Add Unit is refused for payment. Materials still missing are gathered at each end of turn, and the unit's labor starts only when they are all in (F23.5, L-11), so a unit waits in the queue while its materials are short. The Build Unit screen does not refuse earlier: it lists the building's unit types whose technology the colony has (all of them with Show All Units ticked; 0x4479df), shows in color each material that the territory’s own stock does not cover (yellow when the stocks of all the colony’s territories together cover it, 0x4436ab, red when not, 0x447d43-0x447d9c) and in red missing credits (0x447cd4) or a missing technology (0x447d15), and returns the pick; the queue command makes the checks above. Demolishing the building (0x428caa), or its loss in battle (0x42d129, 0x42d1ef), frees its record through 0x428c4a, which clears all of it (0x428ba8): the queued units are lost, with no refund of the credits or materials paid for them and no return of a queued Colonizer’s 100 colonists; the demolishing refund counts the building only (G9). When the territory is captured, the building keeps its queue (0x441f8e writes no building), and the new owner gets the finished units, pays for the circular queue and has the missing materials gathered, since 0x4298d5 and 0x42a13c take the colony from the territory’s owner (0x42999f, 0x429a2d, 0x42a1b6). A damaged building (F28.4) keeps its queue and each unit’s labor left, but the queue gets no labor until the building is repaired: 0x4298d5 does nothing while the building has labor left (0x4298fc), and from the next bar refresh the building has no unit bar (0x429af3-0x429b0e); the missing materials of its queued units are still gathered at each end of turn, since 0x42a13c tests only that the building is paid and switched on (0x42a167-0x42a175). | Exe |
| B9 | Roads are never placed by the player: the game lays them inside a settlement each time a building there is started, placed automatically or upgrades; a demolition lays again the roads of territory record 0 instead (0x428d43; W4). Hoverway and Transporters are technologies, not buildings; they lower shipping prices (R3, F22.1) and choose the picture style of the roads the local player sees (0x432dbf). | Exe |
| B10 | Labor is not a fixed amount per worker: a construction site has one construction bar at 100% (F23.1) whose rate is 100 for every building (building table, bar 0), so its labor per turn is the Formulas 2 output. With a site's 4-worker limit that is 10 with no workers (column 0 of the table 0x4977ac is 10 in every row, read at 0x429e98) and 25, 50, 75 or 100 for 1–4 workers, times the owner’s construction %, row 2 of the working race table 0x4b8600 (ChCh-t 120% with Standard racial abilities; 0x429ea5), doubled by Fast Production (0x429f18–0x429f27). Resource output depends on the squares a building covers and borders (see G10). | Exe |
| B11 | Worker limits (code 0x4280c8, 0x4281d3): a building takes up to its table value (Buildings: Max workers); a construction site takes 4 once its materials are in, a housing site too (housing needs no switch-on); a building that is shut down or still waiting for materials takes none. Housing holds the colonists who aren't working, up to its capacity in icons (times row 18 of the working race table 0x4b8600, in an owned territory only, so doubled for the ChCh-t with Standard racial abilities; 0x428149). Whenever a territory is recounted, each building keeps at most as many workers as there are happy colonists left, colonists already at home stay there, and any happy colonists left over are put to work in free places, building by building in grid order. The exact steps are in B13 (0x4281d3). | Exe |
| B12 | Moving workers (command 29, 0x4284af): one worker moves from one building to another in the same territory, if the source has a worker and the target is below its worker limit; otherwise nothing moves and the territory's automatic assignment runs (0x4281d3). The computer's sender (0x44597f) makes the move locally first and sends command 29 only when it worked; 0x428741 moves a worker from the first housing in grid order that has one. The player's drag (0x433b44) uses the same sender: a worker taken from one building is dropped on a settlement square. On the same building nothing happens (command 29 itself then reports success with no change, or, when the building is at its worker limit, fails and runs the automatic assignment, 0x4284c0-0x4284e3). Off the grid, on an empty square, or on a building that can't take the worker, the screen refuses: a construction site whose materials aren't all in, a shut-down building, or one at its worker limit (the failed move has already run the automatic assignment locally). Holding Alt then sends max(1, min(workers left in the source, room left in the target)) further moves, both taken after the first move as signed 8-bit numbers (0x433c55); when the first move emptied the source or filled the target, the one further move fails and runs the automatic assignment locally. In the tutorial Alt is not read (0x433b5b), and a worker can be dropped only at step 21 and only on a Farm (0x433bed-0x433c2b, F37.12). | Exe |
| B13 | Putting colonists to work (0x42879b): the territory's automatic assignment runs first (0x4281d3); then up to n idle colonists (workers in finished housing, 0x42868d; n = −1 means all) go to work, each moved from the first housing in grid order that has workers, never past a building's worker limit (0x4286cd, 0x4280c8). The source may be any housing with workers, finished or not, while the idle count (0x42868d) counts only finished housing (labor left 0); a target of type 1 (Housing) is refused even as a site, while an Apartment Complex or Luxury Housing site with labor left can take a worker. On one chosen building: a site takes at most its remaining labor (+0x14), finished housing none. With no building, pass 1 goes over the 36 squares in grid order and, for each site with fewer workers than labor left, asks for the least of labor left − workers, the colonists still to place and the site's full worker limit (not the room left under it); the whole amount asked is counted as placed even when moves are refused, so fewer colonists may be placed than are idle; then, for command 31 only, pass 2 gives one worker per round to each non-housing building below its limit that is marked (+0x12), and pass 3 one per round to each building of families 1–12 below its limit, each pass until a round lowers the count by nothing or the count reaches 0 (every try counts, placed or refused). Only computer players send command 31 (0x445a88, with passes 2 and 3 on; receiver 0x445a07). The count travels as its low byte (0xff is read back as -1; every caller passes -1), bits 0x4000 and 0x8000 carry the two pass switches, and building number 0xffff means none; a building number that finds no building (0x445487 writes a DEBUG.TXT line) also runs the passes on the whole territory. The other callers: starting a building (command 21, 0x429329) puts all idle colonists on the new site when its colony's player type is below 3 (human, or 0 and −1; 0x429402-0x429417); automatic placement (0x4294c2) does the same for any colony; population growth (0x43f847) puts new ÷ 100 − (old − 100) workers on sites by pass 1 when that is above 0 (Formulas 4); a disbanded Colonizer's colonists (0x4227a4) add one worker by pass 1. The automatic assignment (0x4281d3) re-staffs a territory from its happy colonist icons H (P2): every non-housing building, in grid order, keeps the least of its workers, what is left of H and its limit, and H drops by that; then every housing the same way; then what is left of H fills non-housing buildings up to their limits in grid order, and the rest goes to any building with room (in practice housing). A territory with no colonists first gets morale 100. So unhappy icons never work, and workers above H are lost from the last buildings in grid order. After a colonist move (command 30, W5) both territories are re-staffed: by the automatic assignment when the move came from the player's drag on the map (0x4348ca), by a version without the non-housing fill and the morale step (0x42836a, leftovers stay in housing) when a computer player sent it (0x445dd5). | Exe |
| B14 | All workers home (command 27, 0x428168): every building in the territory that isn't housing gets 0 workers, and the territory's happy colonist icons (P2) are put back into its dwellings in grid order, each up to its room (0x4280c8; a site or damaged building of the Housing family counts as a dwelling with room for 4 once its materials are in, B11). Only computer players send it (0x416c0d, every territory every turn; F33.16). | Exe |
| B15 | Building settings (command 26, 0x428525): shut down or turn on (B5), the circular-queue box (B8), and for Shipyards and Hydroports the ocean territory that new ships are launched into. The launch ocean is picked in the Select Ship Launch Site dialog (0x4557b6), which offers only the territory's ocean neighbors that have +0x7e set and lack territory flag +0x1d bit 0x1 (0x4556e8), and selects the first of them (0x45577f, territory number into 0x4af4d4); when there is none it does not close: 0x45577f then returns −1 but the init ends the dialog only on a result of 0 (0x4557fa-0x455801), so the dialog opens with 0x4af4d4, the cell all the territory pickers share, as the last picker left it, and OK ends it with that value, which becomes the launch ocean unless it is −1 (0x457834-0x457842); command 26 itself does not check the choice. When a Shipyard or Hydroport is placed, its launch ocean starts as (0x42922b, from 0x429436): the first ocean neighbor in use, not an unusable slot, that the colony owns and that has room for a Sea Transport (0x422521); otherwise the ocean neighbor (in use, not unusable) with the highest score, 8 for room for a Sea Transport + 4 if the colony owns it + 2 if unowned + 1 for the first one met, the first on a tie; with no ocean neighbor it is 0 ("Error assigning default ship launch site."). | Exe |

## Code behavior (spec Formulas)

### [.54971] 10. Corrections and additions to the catalog

[.55017] - Costs: Fusion Plant 100 metal, Anti-Matter Plant 200 metal, Collective Tech Lab 500 credits, Anti-Matter Defense 10 electronic parts (building cost table 0x497f1c); Disruptor Cannon 10 anti-matter pods (unit cost table 0x498798).

[.55246] - Native Shrine: a 34th building, 2×2, 4 workers, makes culture and research. Where shrines and ancient artifacts are placed, when they are found and which technology an artifact gives: F10.1.

[.218638] F10.1 Native Shrines and ancient artifacts (Exe; placement 0x43c420, check 0x42306f, find 0x441aea). Placement runs once, at new-game setup after every colony has landed (0x441945), and only when the Random Events option is on (0x47fb50); with Random Events off a game has no artifacts and no shrines. For every territory record from 0 to the territory count (both included) a random number below 8 is drawn first (RandomBelowLimit 0x440678 at 0x43c43e, before any test, so unused, ocean and owned records use up a draw too); on 0, a territory that is in use (+0x7e), land (terrain +0x21 not ocean), not flagged 0x100 (+0x1c) and owned by no colony gets an artifact (flag +0x1c bit 0x10), and only while the color map (0x4dd87c) exists. An artifact territory also gets a Native Shrine (building 34, placed already finished in a free spot of its grid, 0x4294c2): the first artifact territory always, each later one 1 time in 10 (a second draw below 10 at 0x43c47c, made only while the shrine count 0x4dd7f0 is not 0). The count goes up after every placing call, even when 0x4294c2 placed nothing (no free spot, 0x428eba, or no free building record, 0x428ad8), so when the first placing fails that territory keeps its artifact without a shrine and no territory gets the sure shrine. So shrines exist only on artifact territories, and home territories never get either. The shrine count is reset at map generation (0x43c64d).

[.219416] Check (0x42306f) runs when a colony lands on its home territory (0x441911), when a Colonizer settles a territory that has no building of the Housing family, finished or not (0x428d62 at 0x451c0a, called at 0x451c13) and when a territory changes hands in step 7 (0x4233e6), whether or not there was a battle, so also when a Scout that is on no covert mission walks into an empty unowned territory. If the territory holds a Native Shrine, finished or not (the search 0x428d62 for a building of family 11, which only the Native Shrine has, also counts construction sites), the owner gets message 59; this repeats on every later capture. If it holds an artifact, the find runs for the owner.

[.219760] Find: n is random 1–6. The code walks the technology table in order (1 Nuclear Fusion … 35 Time Dilation), noting L, the level of the latest technology the owner knows (0 if none yet). At the n-th technology the owner doesn't know: if its level is at most L + 2 it is the gift; otherwise the gift is the nearest unknown technology before it in the table whose level is at most L + 2 (the search back stops before entry 0, Nothing, which is never given). The owner learns it at once (0x44de3b, the same as finished research, so its children open), gets message 60 naming it, and the artifact is removed. If the owner has fewer than n unknown technologies, or none qualifies, nothing is found and the artifact stays: the find runs again when the territory changes hands in step 7, with or without a battle (0x4233e6), or when a Colonizer settles it while it has no Housing-family building (0x451c0a); a Colonizer settling where such a building stands runs no check. Whether the technology is open or being researched does not matter.

### [.60497] 17. City Center cost

[.60518] Each new City Center costs its base price times the number of City Centers you already own (2nd ×1, 3rd ×2, 4th ×3, and so on), for credits, metal and energy; labor stays at 600. A colony that owns none pays half the base credits (rounded down). The count is every City Center record in a territory the colony owns now, sites still being built included, so captured ones count for their new owner (0x42958a). Each City Center keeps the count it was priced with (+0x0C), and its materials still to deliver use that stored number (0x429641), not the current count. Confirmed in code 0x4295cd: the multiplier applies to every resource in the cost table; labor comes from the building table and is never multiplied.

### [.73342] 24. Technology visibility and the Maug bonus (part)

[.80858] - Automation and Metal Replication have no hidden effect in the code: they only unlock the Automated Factory and the Replication Station, whose faster unit building and higher output come from those buildings' rates (Formulas 2).

### [.84036] 31. Construction, upgrades, research and unit building (part)

[.84229] - Construction: a site's remaining labor goes down by the construction output (25 labor a turn for each of up to 4 workers and 10 with no workers, before the race’s construction % and Fast Production; B10). The site can't take labor until its materials have arrived (B2). In the tutorial, the economy step of turn 1 sets the remaining labor of the local player’s sites to 0, whatever is left; they still need their materials and must be switched on (0x42a5f8-0x42a619). When remaining labor reaches 0 the building is finished. Its owner gets message 50 the first time (building +2 bit 0x40 is then set) and message 51 when a damaged building is finished again (F28.4); a building that was placed finished (a starting building or one of a new settlement) never had that bit, so its first repair gives message 50 (0x42a6fc-0x42a726); a City Center instead tells the local player message 54 if it is theirs and 53 if not (0x42a312). Message 53 names the owner's race; a City Center's owner gets no message when it is not the local player, and a City Center never gets bit 0x40. The finished building's bar kinds are set at once (0x429ad6 at 0x42a65c) and its shares are reset, at its first finish as after a repair: for a human colony each of bars 0–3 that has a kind gets an equal share, 100 ÷ n rounded down, and the last of them also the remainder (0x428559 at 0x42a690), and for a computer colony bar 1 gets 100%, or bar 0 when bar 1 has no kind (0x42a66b-0x42a689; details in F28.4), and the production pass goes on with its later bars under their new kinds but with the outputs worked out while it was a site, which are 0 (0x429d62): so in the turn it is finished or repaired an Art Complex makes its art draw with chance 0 (Art), and a unit-building building serves its unit queue with output 0 (0x4298d5 at 0x42a76a), which makes any queued unit whose labor is already paid off (Units).

[.84466] - Upgrade: a building can upgrade to the next building of the same family (Housing → Apartment Complex → Luxury Housing; Farm → Hydroponic Farm → Food Replicator; and so on) if you know the next one's technology (building table byte 37). Apartment Complex, Luxury Housing and Museum need none, so those upgrades are always open; a building whose only bar is the Upgrade bar, as Housing's is, upgrades by itself (P4). Defense fortifications can't upgrade. Exe 0x4285cf: an upgrade also needs the territory to have an owner (a building in an unowned territory never upgrades) and a type below 34; the family tested for the defenses is the building's own byte +0x5, and the technology is checked for the territory's current owner, not the builder. The family is the grouping number in the building table (byte 7): a building can upgrade only into the next building in the table with the same number, so the chains are Housing → Apartment Complex → Luxury Housing; Farm → Hydroponic Farm → Food Replicator; Surface Mine → Mantle Drill → Sub-Space Magnet; Nuclear Plant → Fusion Plant → Anti-Matter Plant; Factory → Automated Factory → Robotic Factory → Replication Station; University → Tech Lab → Collective Tech Lab; Culture Center → Museum; Shipyard → Hydroport; Airport → Military Airbase; Missile Base → Anti-Colony Assault Silo. A 2×2 building that upgrades into a one-square building is placed again on one square chosen by the game (code 0x4285cf, 0x42864f, 0x42a508): of the four squares it covered, the one whose own yields at 100% are highest (0x42a21d with 0x429c1e: food + wood for a farm, iron + endurium for a mine, energy for a power plant), taken in the order placed square, right, above, above-right, the first on a tie, and the placed square when all are 0. The upgrade needs 3 × (next building's labor − this building's labor), supplied by the Upgrade bar; when it's reached, the building becomes the next one (0x42a5ca), its upgrade progress goes to 0, so labor above the need is lost (0x42a5cd), and only its Upgrade bar's share is set to 0 (0x42a5d3); its bar kinds and its other shares stay as they were until the bar refresh at the end of the economy step rebuilds them (F23.1, 0x429ad6), and its later bars in the same production pass use the outputs worked out for the old building. The move to one square is made in the middle of the production pass over squares 0 to 35: when the chosen square is the one to the right of the placed square, the building now sits on a square the pass has not reached yet (0x429057 at 0x42a595), so the same pass reaches it a second time and its bars produce again, with the new building's rates, its old bar kinds and shares, an Upgrade bar share of 0 and one square's yield, and that output is added too. Only Hydroponic Farm into Food Replicator and Surface Mine into Mantle Drill can do this; Factory and University have no square yields and keep the placed square.

## See also

Blocks of other systems that name this system's rules or code:

- [.152147] system 3, World map and territories: W1 / A Colonizer on the Build Settlement mission settles its territory at the ... (names 0x42306f, Native Shrine)
- [.153048] system 3, World map and territories: W4 / Resources move between territories for a shipping fee set by the route ... (names 0x428b39)
- [.155671] system 3, Settlement grid and placement: G9 / Demolishing a building whose materials are all in (building +2 bit 0x2, ... (names 0x429641)
- [.156238] system 3, Settlement grid and placement: G12 / Starting a building (command 21, code 0x429329): the placement checks in Formulas ... (names 0x428559, 0x428b39, 0x42958a, B15)
- [.21623] system 4, Resources and transport: Credits / Taxes; trade at City Centers, factories, shipyards, airports; selling resources (0x440405, 0x42a791, ... (names 0x4979a4)
- [.21815] system 4, Resources and transport: Food / Farms (also Hydroponic Farm, Food Replicator) (0x4979a4) / — / Starvation in ... (names 0x4979a4)
- [.21897] system 4, Resources and transport: Wood / Farms (best on or near trees) (0x4979a4, 0x43c768) / — (names 0x4979a4)
- [.21940] system 4, Resources and transport: Energy / Power plants (best in swamps, cracked earth) (0x4979a4, 0x43c7ca, 0x43fa9a) / — ... (names 0x4979a4)
- [.22036] system 4, Resources and transport: Iron / Mines (best in mountains, rocky soil) (0x4979a4, 0x47f274, 0x47ff88) / — / ... (names 0x4979a4)
- [.22302] system 4, Resources and transport: Electronic parts / Universities, Tech Labs, Collective Tech Labs (0x429b9c, 0x4979a4) / Electronics (names 0x4979a4)
- [.22383] system 4, Resources and transport: Anti-matter pods / Power plants (0x429bc9, 0x4979a4, 0x498798) / Anti-Matter Containment / Needed for ... (names 0x4979a4)
- [.157539] system 4, Resources and transport: R2 / Resources a building or unit needs are taken from its territory's stockpile ... (names B8)
- [.23213] system 5, Colonists: population, labor, morale, taxes: Colonists are the workforce: you drag them onto buildings and construction sites (0x4458c0, 0x4284af), ... (names 0x4281d3, 0x4284af, 0x42879b, 0x4458c0)
- [.159232] system 5, Colonists: population, labor, morale, taxes: P2 / Only happy colonists work (code 0x440114, Formulas 28): take morale rounded up ... (names B11)
- [.159765] system 5, Colonists: population, labor, morale, taxes: P4 / Housing adds room for colonists, and spare room raises growth: growth falls ... (names 0x4280c8, 0x4285cf, B11)
- [.160168] system 5, Colonists: population, labor, morale, taxes: P5 / Unhappy colonists don't work; they stay home in the housing (P2, B11). ... (names B11)
- [.30002] system 7, Technologies: 2 / Chaos Computers / 100 / Electronics / Tech Lab (building table 0x4979a4); ... (names 0x4979a4)
- [.174879] system 11, Victory: V4 / Each City Center costs more than the last (Formulas 17). / Exe (names Formulas 17)
- [.48766] system 4, 2. Building yield: - B = the building's rate for that bar (Farm 100, Hydroponic Farm 125 ... (names 0x4979a4)
- [.583686] system 4, 2. Building yield: Exe (0x429d62, the five bars of one building; potential mode when its last argument ... (names 0x4280c8)
- [.49465] system 4, 2. Building yield: Other bar rates: Factory / Automated / Robotic / Replication: trade 20/40/60/80, steel 10/15/20/25, ... (names 0x4979a4, Native Shrine)
- [.51342] system 5, 4. Population growth and housing: - New population = pop + pop × growth % / 100; +20 extra ... (names 0x4281d3, 0x42879b, B13)
- [.541747] system 10, 14. Black-market scandals: - Scandal effects (Exe, 0x448560; table 0x4808c4, three words a row by severity): with ... (names 0x4281d3)
- [.447331] system 1, 18. Building the world map: - Leftovers: if the 20th sweep still met a free block (even one it ... (names Native Shrine)
- [.448687] system 1, 18. Building the world map: - Records (0x43c170): every territory record from 0 to the count, both included (0x43c27d; ... (names 0x43c420, F10.1)
- [.64005] system 3, 19. Water: - Placement errors the game checks, in order (0x428f5b): an ocean territory (reported as ... (names 0x428d62)
- [.470621] system 3, 19. Water: - Choosing a building (Start Construction, Select Building dialog 12800, 0x45c074, list 0x45bfc7): the ... (names 0x4295cd)
- [.239783] system 9, 20. How a battle runs: - Hit points. Battle hit points = table hit points × (full labor − ... (names 0x4295cd)
- [.613590] system 9, 20. How a battle runs: - Repeated hits. Nothing marks a building as destroyed (0x42d137 compares only damage with ... (names 0x428b39)
- [.185889] system 2, 23. End-of-turn order (answers T6): F23.1 Bar refresh (Exe, 0x440456, 0x43ff3c). Between unit upkeep and the second mission pass, ... (names 0x4281d3, 0x42879b, B13, construction site)
- [.200254] system 2, 23. End-of-turn order (answers T6): After-battle clean-up, per territory (0x4232da). Units on missions 1–6 (Spy to Mechanical Sabotage) are ... (names 0x42306f, 0x441aea, Native Shrine)
- [.207058] system 2, 23. End-of-turn order (answers T6): Production, L-4 and L-9 (0x42a92f, per territory 0x42a312). Only owned territories produce. Workers are ... (names B11)
- [.209066] system 2, 23. End-of-turn order (answers T6): Gathering materials, L-10 and L-11 (0x42a07a, 0x42a13c; "Collect Req. Res" 0x443935). Buildings are taken ... (names B8)
- [.75413] system 8, 26. Aircraft fuel: - The Military Airbase gives no extra reach of its own beyond Neutrionic Fuel, ... (names 0x4979a4)
- [.435527] system 10, 27. Mission effects: F27.6 Second-pass missions in the code (Exe, 0x451365; caught check 0x4511dc with the risk ... (names F10.1)
- [.189130] system 5, 28. Riots and defections: F28.4 Building damage (Exe, 0x440045, 0x451757, 0x448308, 0x43ff3c, 0x429ad6, 0x4280c8, 0x43f788; answers GAP-08). Damage ... (names 0x4280c8, 0x428559, 0x4285cf, 0x4295cd)
- [.85250] system 8, 31. Construction, upgrades, research and unit building: - Units: each unit-building building has a queue. Unit output pays off the labor ... (names 0x4298d5, B8)
- [.86519] system 9, 32. Upkeep and capturing territories: - If the territory holds a Native Shrine, the new owner is told it ... (names 0x42306f, F10.1, Native Shrine)
- [.295569] system 12, 33. How the original computer players work: F33.3 Which minister owns a building (Exe, 0x413b08, 0x4138ba). A building a minister orders ... (names Native Shrine)
- [.301634] system 12, 33. How the original computer players work: - Expand task forces (0x41bc04, 0x41df7a): at most one per purpose: 0x41bc04 forms none ... (names Native Shrine)
- [.312915] system 12, 33. How the original computer players work: - Square score (0x412f75): every free square, in a fixed order (0x478418), gets the ... (names Native Shrine)
- [.304622] system 12, 33. How the original computer players work: - then, for the whole colony, warheads needed → Missile Base at the launch ... (names 0x428d62)
- [.308724] system 12, 33. How the original computer players work: - Score: every turn it sets the colony-wide tax level to light (command 33, ... (names 0x4280c8)
- [.309867] system 12, 33. How the original computer players work: - Orders: research wish (F33.1); each wanted building is placed (F33.8, a Farm for ... (names 0x4280c8)
- [.310175] system 12, 33. How the original computer players work: - Staffing (0x418f43, in orders and follow-up): first farms: while its farms' food output ... (names 0x4281d3, B13)
- [.310844] system 12, 33. How the original computer players work: - Follow-up: staffs again, then sets bars on its buildings (0x4192ff, command 25): construction ... (names B3)
- [.318253] system 12, 33. How the original computer players work: - Unit orders (0x41a430, orders step), same two passes over finished War buildings, each ... (names 0x445d30, B5, B8)
- [.318809] system 12, 33. How the original computer players work: - Shipyard (both passes: in the first its own continent and the colony row ... (names B15)
- [.319346] system 12, 33. How the original computer players work: - Every queued unit must be affordable (0x41242e, checked in this order: the unit's ... (names 0x445b6b, B8)
- [.323376] system 12, 33. How the original computer players work: - Aircraft beyond reach (0x41bccf): reach = plane type − 7, +1 with Neutrionic ... (names 0x428d62)
- [.329598] system 12, 33. How the original computer players work: - Pummel (kind 12, phase 0, 0x41e6cf): with n members it looks for a ... (names 0x428d62)
- [.344005] system 12, 33. How the original computer players work: - Territory counts (0x4206f5, before each computer player p's turn, p as viewer; run ... (names 0x4281d3, 0x4295cd, 0x429641, 0x497f1c)
- [.458763] system 12, 33. How the original computer players work: - Region records (0x41f9a0, then 0x41f7ee; in the same counts, after the land groups ... (names 0x4281d3, B13)
- [.348641] system 12, 33. How the original computer players work: - All workers home (0x416c0d(p, list); every turn in all five personalities: 0x411673, 0x411979, ... (names 0x4280c8, 0x428168, 0x4459e0, B11)
- [.349131] system 12, 33. How the original computer players work: - War decision (Bob only; the first step that returns non-zero ends it): (1) ... (names 0x4295cd)
- [.351162] system 12, 33. How the original computer players work: - Razing empty territories (0x414a20(p, list), Bob, before the war decision): each colony territory ... (names 0x428d62)
- [.352202] system 12, 33. How the original computer players work: - Last staffing (0x416b34(p), Bob, after the follow-up step): Labor's worker sharing again (0x416fcd), ... (names 0x445a88, B13)
- [.355010] system 12, 33. How the original computer players work: - Build-up script (0x41483c picks, 0x4163b4 runs; Bob, after the allocation): a script is ... (names 0x445b6b)
- [.361019] system 12, 33. How the original computer players work: - William's colonizers (0x411849): for each of William's regions (records 0x4bb938) with unowned land ... (names 0x429696)
- [.366860] system 12, 33. How the original computer players work: - Opening script runner (0x417800; called every turn by each personality's turn routine). While ... (names 0x4284eb, 0x428d62, 0x445b6b)
- [.375596] system 12, 33. How the original computer players work: - So the opening scripts never form task forces of other kinds (operation 5), ... (names construction site)
- [.396294] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.4 Dialogs (Exe; 48 dialog templates; see dlglist.py). Templates and what opens them, where ... (names 12500, Building Production)
- [.404628] system 13, 37. Menus, keys and dialogs (answers GAP-20): Advice buttons: Territory Morale → Colony Upkeep: Morale; Set Tax Rates → Interface: Taxes ... (names Building Production)
- [.406075] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.8 Command codes and unused commands (Exe). Ctrl+F1 (command 961, 0x444a4a) works only in ... (names 0x4281d3)
- [.407192] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.9 Dialog contents (Exe). Territory Morale (dialog 18300; View Territory Morale button 0x433884, proc ... (names 0x4295cd, 0x429641, 12500, B5)
- [.417751] system 13, 37. Menus, keys and dialogs (answers GAP-20): While the tutorial runs, actions not called for are refused and the current message ... (names 0x433b44)
- [.845316] system 13, 37. Menus, keys and dialogs (answers GAP-20): Quirks: A refused opening of Unit Orders ends the box before it shows (EndDialog ... (names 0x497f1c)
- [.93977] system 14, Buildings: Frame 0 of every building group is the whole building (Airport, group 22: 158 ... (names 0x4979a4)
- [.95523] system 14, Buildings: 045 / Native Shrine / 11 / Settlement sprite: Native Shrine (names Native Shrine)
- [.101261] system 14, Settlement view: 099 / Rubble (1x1) / 1 / 1x1 construction site whose materials are not ... (names construction site)
- [.101330] system 14, Settlement view: 100 / Rubble (2x2) / 1 / 2x2 construction site whose materials are not ... (names construction site)
- [.102686] system 14, Interface: 001 / Building icons and race portraits / 72 / Small building icons (frames ... (names Native Shrine)
- [.103551] system 14, Interface: 021 / Scroll arrows / 2 / Minus (frame 0) and plus (frame 1) ... (names Building Production)
- [.104242] system 14, Buildings: which images each building uses: From the building table in the exe. Settlement sprite = group drawn in the ... (names Building Production, Native Shrine)
- [.105846] system 14, Buildings: which images each building uses: 34 / Native Shrine / 45 / 63 / icon 70 (names Native Shrine)
- [.175729] system 2, All actions are commands: Player actions: command types. The receiver (0x44717a) applies each command type as below. Types ... (names 0x42879b, 0x4458c0, 0x445a07)
- [.176855] system 2, All actions are commands: 23 / Queue a unit / 0x445af8 → 0x429696 / B8 (names 0x429696, 0x445af8, B8)
- [.176899] system 2, All actions are commands: 24 / Remove a unit from a queue / 0x445bb1 → 0x4297cc / B8 (names 0x4297cc, 0x445bb1, B8)
- [.176957] system 2, All actions are commands: 25 / Set a building's production bars / 0x445c3f → 0x4284eb / B3 (names 0x4284eb, 0x445c3f, B3)
- [.177021] system 2, All actions are commands: 26 / Building settings: shut down, circular queue, ship launch ocean / 0x445cf5 → ... (names 0x428525, 0x445cf5, B15, B5)
- [.177121] system 2, All actions are commands: 27 / All workers home: non-housing buildings to 0 workers, happy colonists back into ... (names 0x428168, 0x4459c0, B14)
- [.177200] system 2, All actions are commands: 29 / Move one worker between buildings / 0x4458c0 → 0x4284af / B12 (names 0x4284af, 0x4458c0, B12)
- [.177332] system 2, All actions are commands: 31 / Put idle colonists to work / 0x445a07 → 0x42879b / B13 (names 0x42879b, 0x445a07, B13)
- [.119505] system 0, Data tables in the exe: 0x4979a4 / Building table, 40-byte records, building 0–34. Bytes 0–3 name; 4–5 settlement sprite ... (names 0x4979a4, B10, Native Shrine)
- [.138408] system 0, Data tables in the exe: 0x497f1c / Building cost table, 44-byte records, building 0–34: eleven 32-bit amounts. Column 0 ... (names 0x497f1c)
- [.507554] system 16, Game header (block 2): 0x18 / 4 / 0x47fb50 / Random Events / 0 or 1 (F10.1) (names F10.1)
- [.513146] system 16, Territories (block 11): 0x1C / 4 / Flags / 0x1 the selected territory of the world view ... (names F10.1)
- [.516570] system 16, Buildings (block 9): 0x02 / 2 / Flags / 0x2 all materials received (construction site paid; labor ... (names 0x428525, B3, B5, B8)
- [.517009] system 16, Buildings (block 9): 0x05 / 1 / Family / Building table byte 7 of the type at ... (names 0x4285cf)
- [.517266] system 16, Buildings (block 9): 0x07 / 1 / Square / Anchor square 0–35 of the territory grid; set ... (names 0x42a21d)
- [.517474] system 16, Buildings (block 9): 0x0C / 2 / City Center number / City Center only: the owner's City ... (names 0x42958a, Formulas 17)
- [.517756] system 16, Buildings (block 9): 0x10 / 2 / Launch ocean / Shipyards and Hydroports (family 7): territory number ... (names 0x42922b, B15)
- [.518078] system 16, Buildings (block 9): 0x16 / 2 / Upgrade progress / Labor put into a running upgrade, compared ... (names 0x42864f)
- [.518325] system 16, Buildings (block 9): 0x19 / 5 / Bar shares / Share of bars 0–4 in % (command ... (names 0x4284eb)
- [.518781] system 16, Buildings (block 9): 0x30 / 0x2C / Materials received / 11 dwords, resource k at +0x30 + ... (names construction site)
- [.518944] system 16, Buildings (block 9): 0x5C / 0xB0 / Queue materials / 4 × 11 dwords: place j, resource ... (names 0x4297cc)
- [mghqw6rscwp.132637] system 13, U2 Main window: Dialog backgrounds and frames (session 48). Dialogs are painted with Windows drawing calls, not ... (names 12500, Building Production)
- [mghqw6rscwp.241078] system 13, U3 Menus, keys and mouse: Window procedures, keys and the mouse (session 89; menus_keys.json window_procedures). The exe has eleven ... (names 12500, Building Production)
- [mghqw6rscwp.246032] system 13, U3 Menus, keys and mouse: Key state and the message pump (session 89; menus_keys.json key_state and message_pump). The exe ... (names 0x433b44, B12)
- [mghqw6rscwp.64434] system 13, U5 Settlement view: The settlement view (view 1, 0x47fa9c) shows one territory's 6 × 6 grid (G1) ... (names B12)
- [mghqw6rscwp.64955] system 13, U5 Settlement view: U5.1 Layout. Squares are diamonds 100 wide and 50 high: square (i, j) is ... (names 0x433b44)
- [mghqw6rscwp.209191] system 14, U5 Settlement view: Building pictures (session 64). 0x449f6e(building) gives a frame record: flat buildings on → 0x489f4c ... (names 0x4295cd)
- [mghqw6rscwp.210768] system 14, U5 Settlement view: Seen copies (0x44a5fe(square, x, y), below seen level 4): a building record is made ... (names construction site)
- [mghqw6rscwp.67602] system 13, U5 Settlement view: - Moving colonists (seen level 4): a press on a building with workers picks ... (names 0x433b44, 0x4a44c7, B12)
- [mghqw6rscwp.68387] system 13, U5 Settlement view: - Double-click on the player's own building: Building Production 12500 or 12600 once all ... (names 12500, Building Production)
- [mghqw6rscwp.6822] system 13, U6 Dialogs: The exe holds 48 dialog templates; what opens each is listed in F37.4. Each ... (names 12500)
- [mghqw6rscwp.223025] system 13, U6 Dialogs: Command cases without a control, and buttons without a case (session 85; dialogs.json commands ... (names 12500, Building Production)
- [mghqw6rscwp.162112] system 13, U6.1 Setup dialogs: Ship launch site use (proc 0x455879, opened from the Building Production dialog at 0x45781a ... (names B15, Building Production)
- [mghqw6rscwp.226332] system 13, U6.2 In-game dialogs: Construction-site box (template 10400, proc 0x45b64b, opened by the building orders 0x433f8f at 0x43402c ... (names 0x4295cd, 0x429641, 0x445d30, Building Production)
- [mghqw6rscwp.20545] system 13, U6.3 Colony management dialogs: 12500 Building Production (building orders 0x433f8f, proc 0x457aaa; F37.9) — 315 × 207, MS ... (names 12500, Building Production)
- [mghqw6rscwp.22147] system 13, U6.3 Colony management dialogs: 12600 Building Production (building orders 0x433f8f, proc 0x457aaa; F37.9) — 200 × 207, MS ... (names 12500, Building Production)
- [mghqw6rscwp.72946] system 13, U6.3 Colony management dialogs: Behavior of 12500 and 12600 (proc 0x457aaa; opened by 0x433f8f: 12500 for a building ... (names 0x456fac, 12500, B3, B5)
- [mghqw6rscwp.328526] system 13, U6.3 Colony management dialogs: Text 10 of 12500 and 12600 (0x45719c, at init 0x457a01 and after Shut Down ... (names 0x4280c8, 12500)
- [mghqw6rscwp.164106] system 13, U6.3 Colony management dialogs: Bars, readouts and queue of 12500/12600 (session 53; the share rules are B3). At ... (names 0x4285cf, 0x42864f, 0x45692e, 12500)
- [mghqw6rscwp.23297] system 13, U6.3 Colony management dialogs: 12700 Build Unit (Add Unit.. in 12500, 0x4575d5, proc 0x447db0, B8; the black market's ... (names 12500, B8)
- [mghqw6rscwp.78144] system 13, U6.3 Colony management dialogs: Behavior, unit queue (proc 0x447db0, opened by Add Unit.. in 12500; init 0x447ae4, list ... (names 12500, B8)
- [mghqw6rscwp.74308] system 13, U6.3 Colony management dialogs: Behavior (0x45c497; list 0x45bfc7, details 0x45bd3c, commands 0x45c074; rules in the rules spec's section ... (names 0x4295cd, 0x497f1c, B2, Formulas 17)
- [mghqw6rscwp.117720] system 13, U6.3 Colony management dialogs: - 0x20000000 building: icon from group 001 (list 0x4844dc, 0x4589ac-0x4589b1) by building table byte ... (names Native Shrine)
- [mghqw6rscwp.381485] system 13, U7 Reports and logs: Statistics double-click (0x4584b5, from a double-click notification of list 6, 0x458617; rules spec F37.9). ... (names construction site)
- [mghqw6rscwp.259681] system 14, U10 Art by screen: Text that Windows draws (session 93; fonts.json windows_text). The exe imports no function that ... (names Building Production)
- [mghqw6rscwp.89024] system 14, U10 Art by screen: Amount arrows 53 and 63 in Trading Materials 13050; minus 53-57 and plus 63-67 ... (names 12500, Building Production)
- [mghqw6rscwp.115148] system 14, U10 Art by screen: Construction sites (0x449ed5, drawn while the building still has labor left, +0x14 ≠ 0): ... (names 0x4295cd)
- [mghqw6rscwp.92523] system 14, U10 Art by screen: Frames 0–5 show a computer, an exclamation mark, an hourglass, screens, a question mark ... (names 0x433b44)
- [mghqw6rscwp.92903] system 14, U10 Art by screen: Other dialog art: building portraits (000) in Select Building (0x45c28d), Building Production (0x456cae), the ... (names Building Production)
- [mghqw6rscwp.426338] system 13, U12 Screenshots: O069_dialog_12500.jpg / 12500 City Center Production / — / Empty unit queue / 1024 ... (names 12500)

## Data

| File | Object | Address | Spec |
| --- | --- | --- | --- |
| buildings.csv | (whole file) | 0x4979a4 0x497f1c 0x42c277 | Appendix .119505 |
| races.csv | (whole file), also read here by 0x4280c8 (listed under system 1) | 0x499184 0x41f02c 0x4b8600 | Formulas 29 |
| technologies.csv | (whole file), also read here by 0x4285cf, 0x441aea (listed under system 7) | 0x498be4 0x45ade8 0x4977a4 | Formulas 24, Appendix .526746 |
| units.csv | (whole file), also read here by 0x429696, 0x4298d5 (listed under system 8) | 0x498540 0x498798 0x430b2b | Appendix .119788 |

## Code map

Tracker rows of this system (by their Spec ref, else by their address in this system's blocks).

| Row | Address | Item | Status | Spec ref |
| --- | --- | --- | --- | --- |
| 2 | 0x4979a4 | Building table, 40-byte records x35 | Documented | Buildings (.24650), Appendix |
| 3 | 0x497f1c | Building cost table, 44-byte records x35 | Documented | Buildings (.24650), Appendix |
| 116 | 0x445af8 | Queue a unit | Documented | B8 |
| 117 | 0x445bb1 | Remove a unit from a queue | Documented | B8 |
| 118 | 0x445c3f | Set production bars | Documented | B3 |
| 119 | 0x445cf5 | Building settings: shut down, circular queue, launch ocean | Documented | B5, B15 |
| 120 | 0x4459c0 | All workers home (command 27) | Documented | B14, F33.16 |
| 121 | 0x4458c0 | Move one worker between buildings | Documented | B12 |
| 123 | 0x445a07 | Put idle colonists to work | Documented | B13 |
| 288 | 0x47ac24 | Message 50: A new %s has been built in %s. | Documented | Formulas 31 |
| 289 | 0x47ac36 | Message 51: The %s in %s has been fully repaired. | Documented | Formulas 31 |
| 291 | 0x47ac5a | Message 53: The %s colony has a new City Center! You may want to stop them from g... | Documented | Formulas 31 |
| 292 | 0x47ac6c | Message 54: We just finished a City Center in %s. The planet will be ours! | Documented | Formulas 31 |
| 295 | 0x47aca2 | Message 57: We do not have enough resources to make another %s. It has been dropp... | Documented | B8 |
| 296 | 0x47acb4 | Message 58: The %s in %s has been upgraded to a much more productive %s! | Documented | P4 |
| 297 | 0x47acc6 | Message 59: Our colonists in %s have unearthed a native shrine! | Documented | F10.1 |
| 298 | 0x47acd8 | Message 60: An ancient artifact was dug up in %s. It has given us %s technology! | Documented | F10.1 |
| 350 | 0x4a1f44 | Only four units may be queued in a building at one time. If you wish to have a continuous... | Documented | B8 |
| 351 | 0x4a2012 | You may not queue units in a building which is either shut down or under construction. | Documented | B8 |
| 352 | 0x4a2069 | You must have a unit in the build queue selected before you can delete one. | Documented | B8 |
| 353 | 0x4a2100 | You must select a unit before you may delete it. | Documented | B8 |
| 370 | 0x4a44c7 | You cannot put workers on this construction site until it gathers all the resources it nee... | Documented | B12 |
| 371 | 0x4a456a | This %s has been shut down. You cannot put workers here until you turn it back on. Doubl... | Documented | B12 |
| 372 | 0x4a468a | You cannot place colonists over empty land squares. Colonists must be put on buildings or... | Documented | B12 |
| 373 | 0x4a46f9 | Colonists may only be put on buildings that are inside the settlement. | Documented | B12 |
| 780 | 0x42306f | Check a settled, captured or home territory for a Native Shrine or artifact | Documented | F10.1, F23.4 |
| 898 | 0x4280c8 | Worker limit of a building | Documented | B11, P4 |
| 899 | 0x428168 | Function | Documented | B14 |
| 900 | 0x4281d3 | Function | Documented | B13 |
| 901 | 0x42836a | Function | Documented | B13, W5 |
| 902 | 0x4284af | Function | Documented | B12 |
| 903 | 0x4284eb | Set a building's bar shares (command 25) | Documented | B3 |
| 904 | 0x428525 | Function | Documented | B5, B15 |
| 905 | 0x428559 | Reset a building's bar shares | Documented | F28.4 |
| 906 | 0x4285cf | Can this building upgrade? | Documented | Formulas 31 |
| 907 | 0x42864f | Labor needed for an upgrade | Documented | Formulas 31 |
| 908 | 0x42868d | Function | Documented | B13 |
| 909 | 0x4286cd | Move one idle worker from housing to a building | Documented | B13 |
| 911 | 0x42879b | Function | Documented | B13 |
| 915 | 0x428b39 | Function | Not a rule |  |
| 919 | 0x428d62 | Find any building (finished or not) of a given family in a territory | Documented | F10.1 |
| 927 | 0x42922b | Function | Documented | B15 (.166551) |
| 932 | 0x42958a | Count a player's City Centers | Documented | Formulas 17 |
| 933 | 0x4295cd | Building price (City Center multiplier) | Documented | Formulas 17 |
| 934 | 0x429641 | City Center price for a given count | Documented | Formulas 17 |
| 935 | 0x429696 | Function | Documented | B8 |
| 936 | 0x4297cc | Function | Documented | B8 |
| 937 | 0x42984c | Function | Documented | B8 |
| 938 | 0x4298d5 | Function | Documented | B8, Formulas 31 |
| 945 | 0x42a21d | Function | Documented | Formulas 31 (.84466) |
| 1102 | 0x433b44 | Function | Documented | B12, F37.12 |
| 1293 | 0x43c420 | Place ancient artifacts and Native Shrines at new-game setup | Documented | F10.1 |
| 1397 | 0x441aea | FindArtifact: give a free technology | Documented | F10.1 |
| 1507 | 0x4458c0 | Function | Documented | B12 |
| 1508 | 0x44597f | Function | Documented | B12, F33.7 |
| 1509 | 0x4459c0 | Function | Documented | B14 |
| 1510 | 0x4459e0 | Function | Documented | B14 |
| 1511 | 0x445a07 | Function | Documented | B13 |
| 1512 | 0x445a88 | Function | Documented | B13, F33.16 |
| 1513 | 0x445af8 | Function | Documented | B8 |
| 1514 | 0x445b6b | Function | Documented | B8 |
| 1515 | 0x445bb1 | Function | Documented | B8 |
| 1516 | 0x445c07 | Function | Documented | B8 |
| 1517 | 0x445c3f | Function | Documented | B3 |
| 1519 | 0x445cf5 | Function | Documented | B5, B15 |
| 1520 | 0x445d30 | Function | Documented | B5, F33.14, F33.15, F33.16 |
| 1892 | 0x4556e8 | Mark the launch oceans the launch-site dialog offers | Documented | B15 |
| 1916 | 0x45692e | Function | Documented | B3 |
| 1923 | 0x456fac | Function | Documented | B3 |
