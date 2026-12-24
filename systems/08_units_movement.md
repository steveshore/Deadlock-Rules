# 8 Units and movement

<!-- made by rewrite/tools/docs.py from spec rev 2855, UI doc rev 1065, tracker rev 310; do not edit: change rewrite/docs/plan.json or the source documents -->

Pseudocode of this system: [pseudocode/08_units_movement/README.md](../pseudocode/08_units_movement/README.md) (entry routines, call tree, build order; one file per routine in that folder).

## Overview

There are 20 buildable units plus the Militia; the three defense fortifications are buildings. The unit table 0x498540 (24-byte records) and the unit cost table 0x498798 (44-byte records), 25 records each, are `units.csv`: cost, technology, class, moves, upkeep, attack, defense, battle move and fire delays and range (Military units table). Units are made by the queues of unit-building buildings (Formulas 31 .85250, B8 in system 6), bought from the Skirineen trader (system 10) or given at the start: a new unit is made only where the territory's unit limits allow it (F12.3, 0x422656). The unit records of a game are block 10 of the save file (system 16).

Unit limits per territory (U1, Formulas 9): 4 infantry, Scouts or Command Corps together, 4 warheads, 2 artillery or Colonizers, 3 aircraft, 3 ships; checked when a unit moves into a territory the colony owns and when a unit is made in any territory, counting the units in that territory's defender list (0x422521, tables 0x498520 and 0x498530, `formula_tables.json` unit_limit_land and unit_limit_ocean). A Sea Transport has 3 cargo slots for units that move on land; boarding, sailing and landing are F12.2 (U2).

Movement (M1 to M6, Formulas 12, F12.1): a move order (command 19, 0x422886) is checked against the cheapest route from the territory where the unit started the turn (route search 0x4229fb) and carried out at once. A step costs 1 for aircraft and between own territories (for a ground unit only between two land territories), 2 out of a territory the colony owns or out of the start territory, and out of any other territory 5 into a neutral territory or 25 into an owned one, the colony's own included (0x422ba7-0x422bd8), so a ground or sea unit goes at most one step beyond the colony's own territories or its start territory. A clicked destination is kept and moved toward at each turn start (M6, 0x434387, 0x4345df); a warhead moves only onto the destination itself, so one whose destination is beyond its move points never moves (0x41232d).

Aircraft fuel (U3, Formulas 26): after battles, a plane that ends the turn outside its safe distance from an own Airport, Military Airbase, Fuel Depot or Shockwave Carrier crashes; the reach is 4 territories, 5 with Neutrionic Fuel (coverage 0x423210).

Orders (U10, command 17, 0x446356): each unit has a battle order, a mission and a retreat setting, and can be renamed. Disbanding (U6, command 20, 0x4227a4) refunds nothing; a Colonizer disbanded in any land territory, whoever owns it, adds 100 colonists there, which are then cut to the territory's housing limit (0x4227af-0x4227d7). Experience makes a unit veteran from 100 points and elite above 400, gained in battles and from five of the missions (U7, U9, F20.4, F27.6, 0x451067).

Battles (C1 to C8, Formulas 9, 11 and 20) are system 9, missions system 10, unit upkeep system 4 (U5), the computer players' task forces system 12, the Unit Orders dialog system 13 and unit sprites system 14. Read in this order: Rules (the Military units table, U1 to U10, M1 to M6), then Formulas 12, 26 and 9, then See also.

## Rules (spec catalog)

### [.32428] Military units

[.32443] There are 20 buildable units plus militia and the 3 defense fortifications (listed under Buildings). All figures are Exe, checked against the unit table (0x498540) and the unit cost table (0x498798). Combat speed and Shots/sec are the manual's labels; the code's values are in the table under this one. Defense is hit points: the damage a unit can take before it is destroyed. Range is in settlement squares.

<!-- table .32662 rows .32663 .32806 .32878 .32977 .33086 .33204 .33284 .33410 .33541 .33671 .33763 .33870 .34003 .34161 .34242 .34350 .34470 .34559 .34682 .34819 .34930 .35087 -->
| Unit | Built at | Credits | Labor | Other resources | Tech needed | Type | Moves | Upkeep (credits) | Attack | Defense | Combat speed | Shots/sec | Range |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Militia | (colonists) | — | — | — | — | Ground | — | — | 2 | 2 | Very slow | 1 | 1 |
| Colonizer | City Center | 50 | 5 | 10 wood, 100 colonists | — | Ground | 3 | — | 2 | 4 | Very slow | 0.75 | 1 |
| Scout | City Center | 100 | 25 | 10 metal, 1 electronic part | Electronics | Ground | 3 | — | 2 | 5 | Very slow | 1 | 1 |
| Command Corps | City Center | 250 | 25 | 5 metal, 5 electronic parts | Electronics | Ground | 3 | 1 | 2 | 5 | Ultra slow | 1 | 1 |
| Laser Squad | Factory | 35 | 30 | — | — | Ground (infantry) | 3 | — | 2 | 5 | Slow | 1 | 1 |
| SAM Trooper | Factory | 60 | 50 | 10 metal, 5 electronic parts | Surface-Air Missiles | Ground (infantry) | 3 | 1 | 4 | 12 | Slow | 1 | 1 |
| Battle Trooper | Factory | 100 | 100 | 25 metal, 8 electronic parts | Anti-Matter Rifle | Ground (infantry) | 3 | 2 | 8 | 24 | Fast | 1 | 1.3 |
| Assault Trooper | Factory | 200 | 200 | 50 metal, 10 electronic parts | Assault Armor | Ground (infantry) | 3 | 5 | 12 | 36 | Fast | 2 | 1.3 |
| Laser Cannon | Factory | 75 | 40 | 25 metal | — | Ground (artillery) | 4 | 1 | 4 | 10 | Slow | 1 | 1.3 |
| Fusion Cannon | Factory | 100 | 100 | 50 metal | Fusion Cannon | Ground (artillery) | 4 | 2 | 8 | 20 | Slow | 2 | 1.3 |
| Disruptor Cannon | Factory | 200 | 200 | 100 metal, 5 electronic parts, 10 anti-matter pods (exe adds the pods) | Disruptor Beam | Ground (artillery) | 4 | 5 | 15 | 40 | Slow | 2 | 1.67 |
| Holocaust Cannon | Factory | 500 | 400 | 250 metal, 10 electronic parts, 20 anti-matter pods | Anti-Matter Beam | Ground (artillery) | 4 | 10 | 25 | 100 | Fast | 10 | 2 |
| Sea Transport | Shipyard | 50 | 25 | 25 metal | — | Ocean | 4 | — | 5 | 25 | Slow | 1 | 1.3 |
| Shockwave Dreadnought | Shipyard | 150 | 75 | 100 metal | Shockwave Projector | Ocean | 4 | 1 | 10 | 50 | Fast | 1 | 2 |
| Shockwave Carrier | Shipyard | 350 | 100 | 200 metal, 10 anti-matter pods | Ion Weapons | Ocean | 4 | 2 | 6 | 75 | Fast | 10 | 1.67 |
| Turbo Wing Fighter | Airport | 75 | 25 | 50 metal | — | Air | 2 | 1 | 1 | 10 | Very fast | 50 | 1.3 |
| Starflare Bomber | Airport | 100 | 75 | 100 metal, 10 electronic parts | Starflare Bomb | Air | 3 | 2 | 2 | 15 | Very fast | 50 | 1.67 |
| Supernova Spyjet | Airport | 250 | 125 | 250 metal, 20 electronic parts, 10 anti-matter pods | Cloaking | Air | 4 | 5 | 4 | 25 | Very fast | 50 | 2 |
| Scatterpack Warhead | Missile Base | 100 | 50 | 25 metal | Rocketry | Air (warhead) | 3 | — | 20 | 4 | Ultra fast | — | — |
| Groundbreaker Warhead | Missile Base | 125 | 75 | 50 metal, 5 electronic parts, 10 anti-matter pods | Ion Weapons | Air (warhead) | 4 | — | 25 | 6 | Ultra fast | — | — |
| Supernova Warhead | Missile Base | 150 | 100 | 100 metal, 10 electronic parts, 20 anti-matter pods | Anti-Matter Beam | Air (warhead) | 5 | — | 30 | 8 | Ultra fast | — | — |

[.135537] Battle timing in the code (Exe, unit table bytes 21–23). Lower delays are faster. The manual's speed words map to move delay 0 ultra fast, 1 very fast, 3 fast, 4 slow, 5 very slow, 6 ultra slow. Its shots per second map to fire delay 2 = "50", 3 = "10", 4 = "2", 5 = "1", 6 = "0.75". Range is in battle sub-grid steps (3 per square); the table stores it squared.

<!-- table .135900 rows .135901 .135947 .135970 .135993 .136019 .136046 .136070 .136095 .136123 .136151 .136181 .136209 .136237 .136262 .136295 .136324 .136349 .136368 .136385 .136406 .136438 .136475 .136513 -->
| Unit | Move delay | Fire delay | Range (steps) |
| --- | --- | --- | --- |
| Laser Squad | 4 | 5 | 3 |
| SAM Trooper | 4 | 5 | 3 |
| Battle Trooper | 3 | 5 | 4 |
| Assault Trooper | 3 | 4 | 4 |
| Laser Cannon | 4 | 5 | 4 |
| Fusion Cannon | 4 | 4 | 4 |
| Disruptor Cannon | 4 | 4 | 5 |
| Holocaust Cannon | 3 | 3 | 6 |
| Turbo Wing Fighter | 1 | 2 | 4 |
| Starflare Bomber | 1 | 2 | 5 |
| Supernova Spyjet | 1 | 2 | 6 |
| Sea Transport | 4 | 5 | 4 |
| Shockwave Dreadnought | 3 | 5 | 6 |
| Shockwave Carrier | 3 | 3 | 5 |
| Command Corps | 6 | 5 | 3 |
| Militia | 5 | 5 | 3 |
| Scout | 5 | 5 | 3 |
| Colonizer | 5 | 6 | 3 |
| Warheads (all three) | 0 | — | — |
| Laser Defense | does not move | 8 | 7 |
| Energy Defense | does not move | 7 | 8 |
| Anti-Matter Defense | does not move | 6 | 9 |

<!-- table .166959 rows .166960 .166975 .167201 .167259 .167548 .167599 .167755 .168020 .168207 .168263 .168385 -->
| # | Rule | Tag |
| --- | --- | --- |
| U1 | Units per territory: 4 infantry (Militia included), Scouts, Command Corps and fortifications together; 4 warheads; 2 artillery or Colonizers; 3 aircraft; 3 ships (ocean only) (tables 0x498520 for land and 0x498530 for sea, by the unit categories of 0x430dea and 0x430b7a, read by 0x422521; unit table byte 18 holds a limit per unit type, 0 for the fortifications, that no code reads; Formulas 9). Extra units are disbanded unless moved (message 29). | Exe |
| U2 | A Sea Transport (type 12, the only unit that carries others) has 3 cargo slots, so it carries up to 3 units that move on land (unit table byte 17 = 1: infantry, artillery, Command Corps, Scouts, Colonizers) (0x4223ae, 0x42240c; F12.2). | Exe |
| U3 | Aircraft that end a turn too far from your own Airport, Military Airbase, Fuel Depot or Shockwave Carrier crash (reach by plane type in Formulas 26). Aircraft can also cross and stop in ocean territories: a move into a territory that isn't yours is refused only for a ground unit into ocean or a ship onto land (0x42293e). Aircraft alone can't take a territory; ground units must move in. | Exe |
| U4 | Warheads are destroyed at the end of every battle they join, whether or not they hit, except after a battle that reaches 750 ticks, when every attacking warhead counts as having left the field and survives (0x42c88a, F20.4). | Exe |
| U5 | If the treasury can't pay unit upkeep, every unit of the colony fights at half attack and half defense in the next turn's battles (Formulas 32). | Exe |
| U6 | Disbanding a unit refunds nothing (0x4227a4). A Colonizer disbanded in any land territory, whoever owns it, adds 100 colonists there (0x4227af-0x4227be); then, whenever the colonists are more than the housing limit (0x43f788), they are set to it, so a territory that was already over the limit loses colonists down to it (0x4227c3-0x4227d7). Disbanding a Sea Transport also disbands the units it carries (0x422811 tests for a warship too, but a warship carries none, U2). | Exe |
| U7 | Experience: veteran from 100 points, elite above 400. New units start green. Rank raises hit chance and makes spies harder to catch (Formulas 11 and 13). | Exe |
| U8 | Every Militia killed in a battle, or gone off the field after 101 failed moves, removes 100 colonists from the territory (not below 0), but only when the defenders still have units at the end; a lost territory's population goes to 0 anyway (0x42c88a, F20.4, Formulas 32). | Exe |
| U9 | Experience gain: 30–99 points per battle survived and each time a unit on Spy, Subvert, Steal Technology, Steal Resources or Poison Land acts (F27.6; none for the other missions, Mechanical Sabotage and Shaman Dance included), while below 500 (so at most 598; F20.4). Effects are in Formulas 11. | Exe |
| U10 | Unit orders (command 17, 0x446356): each unit has a battle order, a mission and a retreat setting (and, used only by computer players, a task-force number at +0x36, field 3 of the command; F12.2). Units can be renamed (command 18). The battle orders, in the code's order: Attack Normal, Berserk, Juggernaut, Attack Units Only, Attack Buildings, and attack one kind of building: farms, mines, power plants, factories, research centers, culture centers, sea ports, airports, City Centers, missile bases, shrines, fuel depots, housing, forts (list 0x4aeca8). These kinds follow the building families (Appendix: building table byte 7), so an Art Complex, which shares the power plants' family, counts as a power plant (F20.2). Berserk is offered only to infantry of a race with that ability (Human), Juggernaut only to infantry of a Juggernaut race (Tarth). Ships can only use Attack Normal. Warheads always use Attack Forts, set automatically (code 0x4563c9). The orders dialog writes these resets straight into the unit record as it opens, before OK or Cancel (0x45615a): a mission not offered goes to none (0x4562a1-0x4562b7), a battle order not offered to Attack Normal, and a warhead's order to Attack Forts (0x4563f6-0x45641b); Cancel keeps them, and no command 17 is sent for them (only OK sends one, 0x4463e1), so in a network game the other machines keep the old value until the next OK; in group orders only the clicked unit is reset. An entry is selected only when its number equals the unit's mission or order at its own pass, and a reset to none or Attack Normal comes at a later pass than entry 0, so after such a reset the list shows no selection (a warhead's Attack Forts comes later and is selected); OK then reads the item data of selection -1 with no test (0x45656b-0x456591, 0x456617-0x45663d), which Windows is taken to answer with CB_ERR (-1) (Microsoft’s CB_GETITEMDATA page says only that an error returns CB_ERR and does not name index -1; seen in play, 2026-12-18: a Laser Squad whose Suppress Population was no longer offered after a move got 0xFF in the saved game, and the list was blank again at the next opening), so unless the player picks an entry the mission or order is stored as -1 (byte 0xFF) and sent with command 17. When orders are given to a group (the orders dialog for all of a colony's units of one kind in a territory), a mission is offered only if every one of those units may take it (0x4560ad). The orders dialog (12900; opening 0x4564a2, buttons 0x456535) holds the retreat setting typed in to 0–100: the box is read as a number without sign and the read's success is not tested (0x4565d0-0x456614), so an empty box, a leading minus sign or text that is not a number gives 0: with a retreat territory such a unit heads for its edge of the field from its first move and leaves when it gets there (0x42e5ef-0x42e6be), under fire until then; without one it fights to the end. Alt held as it opens (not in the tutorial) makes it group orders: the name box reads "Group orders" and is disabled, and OK gives the order, mission and retreat to every unit of the same colony and the same stack-limit category (F12.2) in the unit's list in that territory (the territory's own units or its invaders). The battle order given is the one picked from the list built for the clicked unit alone, and it is written into each of those units with no test (0x456714-0x456755), so group orders from an infantry unit of a race with Berserk or Juggernaut (Human or Tarth with Standard racial abilities; rows 27 and 28 of the working race table, 0x456364-0x4563c6) can give Berserk or Juggernaut to the Command Corps and Scouts of the same land category (0x430dea; fortifications too belong to it, but they are never in the unit list the group orders walk, 0x4566c4-0x45675c), and at sea, where all ground units are one category (0x430b7a), also to artillery and Colonizers. For one unit, OK also takes the typed name (up to 24 characters). Missions and who can take them: see Missions. | Exe |

### [.36198] Movement, combat and missions

[.36361] Movement

<!-- table .169359 rows .169360 .169375 .169612 .169710 .169925 .170068 .450021 -->
| # | Rule | Tag |
| --- | --- | --- |
| M1 | Move points are a budget of steps per turn. A step between your own territories costs 1 (for a ground unit 2 when either of them is ocean); leaving your own ground costs more. The whole route is measured from the territory where the unit started the turn, and every step must be paid in full (F12.1). | Exe |
| M2 | World-map step cost depends on who owns the territories, not on the kind of land; only for ground units a step into or out of an ocean territory of your own costs 2 instead of 1 (Formulas 12). | Exe |
| M3 | Neutrionic Fuel gives aircraft +1 territory of fuel reach. Fuel Depots and Transporters give no unit movement bonus (Formulas 12). | Exe |
| M4 | Colonists move only from one of your territories to another of yours that has housing and room (W5); units may also enter unowned territories and those of other colonies. | Exe |
| M5 | A move order (command 19, 0x422886) is checked and carried out on the world map as soon as it is given, using the step costs in Formulas 12; an illegal move is refused. Battles are fought only at the end of the turn (Formulas 20). | Exe |
| M6 | Destinations (world view click 0x434387, turn start 0x4345df). Clicking a territory with a unit selected makes it the unit's destination (unit +0x44) and gives a move order toward it (0x412293): the unit takes this turn's step toward it, picked by the walk of the computer players' moves (0x422c72 with route flag 0, F33.15 Movement): a destination within the unit's move points is the step; otherwise the walk goes back from the destination, each pass to the best-scoring neighbor that is no farther from the start, taking the colony's own territories before unowned ones and never another colony's (except for unit type 3, Battle Trooper) or the start itself, and the step is the first territory on that walk within the move points that has room for the unit; when a pass finds no such neighbor first, the unit does not move (0x422ca0-0x422cb9, 0x422d49, 0x422dff-0x422e0d, 0x422e74-0x422e89, 0x422edc-0x422eef). With Alt held, every unit of the same colony and the same stack-limit category (F12.2) in the selected unit's list of its territory (defenders or invaders) gets the same destination and order. Clicking the unit's own territory clears its destination (only the selected unit's, even with Alt held; 0x4344b5-0x4344c9). A warhead may not be sent to another territory of its own colony ("Missiles can only be launched into neutral or enemy territories."); with Alt, such warheads are skipped. A warhead's own start-of-turn territory (+0x38) is neither refused nor skipped, so a warhead that has moved this turn can be sent back there (0x434467-0x434494, 0x43458c-0x4345a0). A warhead moves only when the step picked for it is the destination itself (0x41232d-0x412348), for a human colony as for a computer one. A warhead pays 1 per step everywhere (path mode 3, unit table byte 17) and keeps its start territory while it does not move, so one whose destination is more steps away than its move points never moves toward it: it keeps the destination, and each turn start tries again with no effect (0x43460d-0x434639). Moving the local player's aircraft to a step beyond its fuel reach asks first (a box titled "WARNING! WARNING! PLANE CRASH!": "If you move your airplane unit to this territory, it will crash at the end of the turn.Do you still feel like moving it?", OK and Cancel, 0x4123a4-0x4123b9); Cancel clears the destination. A computer colony's aircraft is refused such a step with no question, and so is a human colony's aircraft whose step is the territory it stands in (its destination is kept) (0x41236f-0x412393). The fuel reach tested is the refuel mark (+0x6d) left by the last coverage refresh, which runs only at the start of the territory refresh (0x423210 from 0x441fe0: step 7 of the end of turn, the new game and a load, F23.4), so a Shockwave Carrier moved since then still counts where it stood, while the crash check at the end of the turn uses marks worked out again. At the start of each turn's orders, every unit of a human colony that has a destination it has not reached gets a new move order toward it, in the unit order (F27.1); a unit that is at its destination after that order (or already was) has it cleared (0x43462f-0x434639), so a unit that reaches it with this step loses it at once. Computer units don't use destinations here. Destinations are not kept by a load: the unit reader sets every unit's destination to none (0x437d9a, Appendix Save file layout), so after Load Game each unit stops where it is until it is given a new one. | Exe |

## Code behavior (spec Formulas)

### [.54536] 9. Units and combat

[.54783] - Stack limits per colony and territory count groups of units together. On land (0x498520, groups 0x430dea): 4 for infantry, Scouts and Command Corps together (Militia and fortifications belong to this group too, but exist only in battles, so they take no place), 2 for artillery and Colonizers together, 3 aircraft, 4 warheads. In an ocean territory (0x498530, groups 0x430b7a): 3 ships, 9 ground units, 3 aircraft, 4 warheads. A unit has no room where its group is full (0x422521); this is tested when a unit moves into a territory of its own colony (0x422918) and when a unit is made in any territory (0x422692), counting the units in that territory’s defender list (F12.2). The units a colony has in a territory it does not own are held to the land limits at the end of the turn, at sea too, and those above a limit are disbanded (0x423885-0x4239d0). A warhead also needs a finished missile building in the territory (0x422546).

### [.58386] 12. Moving on the world map (answers M2)

[.58427] Path cost is counted in steps against the unit's move points: moving between your own territories costs 1 (for a ground unit only between two land territories, so its steps onto and off a ship cost 2, 0x422b8d-0x422b9f); aircraft always pay 1; leaving your start territory or a territory you own costs 2; a step out of any other territory (one you don't own) costs 5 into a neutral territory and 25 into an owned one, your own included, which in practice ends the move. The code also takes 1 off a step into your own territory that has a Fuel Depot, but only in path mode 1, which the computer players' route planning and the destination step (0x412293, M6, for human destinations too) use: a ground unit heading for a land territory, or for an ocean it cannot reach this turn (0x41e1c4), picks its step this way (0x4122bf-0x4122d5). The code that checks and carries out every real move (0x422886), for humans and computers alike, uses path mode 5 without the discount, so Fuel Depots give ground units no movement bonus in play, and a step picked through a depot can then be refused. A Fuel Depot's only role is refueling aircraft (Formulas 26). Transporters and Hoverway don't affect unit movement, and Juggernaut doesn't double it.

[.220904] F12.1 When a move is allowed (Exe; move order 0x422886, route search 0x422f9c and 0x4229fb, the can-move check 0x41e1c4, used by the move toward a destination 0x412293 and the computer players). A move is allowed when the cheapest route from the territory where the unit started the turn (unit +0x38) to the destination costs no more than the unit type's move points (unit table byte 16). The unit's remaining move points (+0xa) are then set to move points minus that cost. A unit given a second order in the same turn is measured again from its start territory, not from where it now stands, so it can be redirected anywhere within its budget and moving back costs nothing. Sets of reachable territories (0x422f48(start, move points, path mode, player, flag)) use the same search: the flag is cleared on every territory (0x4350f5), the player's route costs are reset to 1000 (0x422f15) and the step search 0x4229fb runs from the start with the move points as budget, setting the flag on each territory it reaches. With 0 move points (the defenses, unit types 19 to 21) no search runs at all (0x422f81, 0x422fd6): not even the start territory gets the flag or a route cost below 1000, so such a unit is never allowed a move, not even to the territory it stands in. The map's reach marks use it (0x434e2d, flag 2, F37.13), as do many computer-player routines.

[.221511] The route cost is the sum of whole step costs; a last step that costs more than what is left is not allowed. A step from territory A to a neighbor B costs: 1 for aircraft; 1 from your territory to your territory (for ground units both must be land); 2 from a territory you own or from the start territory (0x422ba7-0x422bc4); and from any other territory (one you don't own), 5 into a neutral territory and 25 into an owned one, your own included (0x422bc6-0x422bd8). The search goes on from a territory only while its cost is below the move points. Ownership is taken as it stands when the order is given. The search never enters a territory flagged 0x100 (+0x1d bit 0; 0x422ad5), whatever the unit: the unused flag, set at world creation on a territory left with no blocks (F18.2 .448687).

[.222056] So a ground or sea unit pays 2 to step out of your own ground (from any territory of yours, or from its start territory), into a neutral or an enemy territory alike, but cannot go further: from a territory you don't own, other than its start territory, every step costs 5 or 25 (0x422bc6-0x422bd8), more than any ground or sea unit's move points (at most 4). A unit with 4 move points starting in your territory can cross two more of your territories (1 each) and then enter a neutral or enemy territory (2), but not go one territory further (5 or 25). Aircraft pay 1 per step everywhere (their limit is fuel reach, Formulas 26).

[.222515] The destination must also suit the unit: a ground unit may enter an ocean territory only if you own it and it has room for that unit (0x422521, GAP-15), and ships never enter land. A move ends Repair (mission 10), and ends Suppress Population (mission 12) when the destination isn't yours (F6.1).

[.603198] The step search (0x4229fb) follows a path mode: 1 ground with the Fuel Depot discount (route planning, 0x412293), 2 sea, 3 air, 4 ground, 5 ground as the real move counts it (the move order 0x422886 and the can-move check 0x41e1c4 turn a ground unit's 1 into 5). Into an ocean territory: modes 2 and 3 always; mode 5 only from a land territory, into an ocean you own with a free transport slot (0x422521); modes 1 and 4 never. Onto land from an ocean: every mode but 2. Land to land: every mode but 2. So a ground unit aboard a ship never steps straight from one ocean territory to another; with enough move points one order can take it over its colony’s land in between, off one ship and onto another (artillery, 4 points; 0x422af6-0x422bc4); it can step onto land, or travel with its ship (0x4224ef).

[.223198] F12.2 Sea Transport loading and landing (Exe; room check 0x422521, find a transport 0x4223ae, board 0x42243d, leave ship 0x4224a2, carry cargo 0x4224ef). A Sea Transport has 3 cargo slots (unit +0x48, +0x4c, +0x50); a carried unit points to its ship at +0x48. Units on board are in the ocean territory's unit list like any other unit there.

[.223540] - Boarding: a ground unit may step from a land territory into an ocean territory only if you own that ocean territory and a Sea Transport in its unit list has a free slot (for a computer colony’s own moves only a transport of the unit’s task force counts, 0x4223c6-0x4223ee, .224930). In a move this step costs 2 and can be taken from any land territory you own or from the unit's start territory (from any other land territory it costs 25, since the ocean is yours; 0x422ba7-0x422bd8, F12.1), as long as the cheapest route from the start territory, this step included, costs no more than the unit's move points (0x4228d8-0x422912). So a ground unit can cross its own territories and board in the same move: an infantry unit (3 move points) can cross one land territory of yours (1) and board (2). The unit goes into the first free slot of the first such transport, and boarding clears its destination (unit +0x44, M6; 0x422470).

[.223866] - Sailing: when a transport moves, every unit on board moves with it into the same territory and list; their own move points are not touched (0x4224ef, 0x422518, 0x42298c).

[.224007] - Landing: a carried unit ordered onto land leaves its ship (0x4229a9-0x4229b0). From an ocean territory you own the step always costs 2. From one you do not own it costs 2 only if it is the start territory of the unit for the turn, otherwise 5 when the land territory is unowned and 25 when any colony owns it, yours included (0x422ba7-0x422bd8). The search reaches an ocean other than the start territory only by a boarding step, which needs an ocean you own (0x422afb-0x422b19), so that case does not arise and landing costs 2. An order to a land territory is searched from the territory where the unit began the turn, by land only (0x412293, 0x4122aa-0x4122f0, 0x422ae5-0x422b1e), so a unit lands across water at the earliest on the turn after it boards.

[.224289] - A ground unit can't step from one ocean territory to another, so it never crosses water except aboard a ship; ships never enter land (0x422af6, 0x422b1e, 0x422b61, 0x42294d).

[.224424] - Unit limits (checked when a unit moves into a territory you own (0x422918-0x422937) and when a unit is made in any territory, whoever owns it (0x422692-0x42269d, F12.3); 0x422521, tables 0x498520 and 0x498530; the units counted are all those in the territory's defender list (+0x76), whoever owns them, never its invaders): on land 4 of infantry, Militia, Scouts, Command Corps and fortifications together, 2 of artillery and Colonizers, 3 aircraft, 4 warheads; at sea 3 ships (Sea Transports and warships together), 3 aircraft, 4 warheads, and 9 other units (not reached by moving or making units, because a ground unit boarding a ship is checked only for a free cargo slot, but by the end-of-turn check, when 4 or more transports that carry more than 9 ground units between them enter an unowned ocean, 0x42351d). A warhead also needs a finished missile building (family 10) in the territory, at sea too: that test comes before the land or sea test (0x422539-0x422555), and an ocean territory holds no buildings, so a warhead never moves into an ocean territory of its own colony and the sea limit of 4 warheads is never reached through this check. For a unit made in a territory another colony owns, such as a ship built into another colony’s ocean, the test counts that territory’s defender list, so the owner’s units, not the maker’s. In an unowned territory nothing is counted when a unit is made: its defender list is emptied at each end-of-turn check (0x42355f-0x4235a5), and a unit that is made or moves there joins its invaders (0x422681, 0x42295b). Ships made in an unowned ocean above the limit stay until the end of the turn, when their colony takes the ocean (0x4233a6-0x4233da) and the extra ones are disbanded (0x4235b0-0x4236d4).

[.224930] - Computer players only: each computer unit belongs to a task force (unit +0x36, command 17 field 3; a human colony’s units have 0, except units won from a computer colony by Mind Control or Mechanical Sabotage, which keep their number until a saved game is loaded, 0x42cc40-0x42cc45, 0x4516a7, 0x437d9d). The computer's own moves board a ground unit only onto a transport of the same task force: while 0x412293 moves a unit, or the can-move check 0x41e1c4 tests one, that unit is recorded (0x477928), and when its colony is a computer one the transport search 0x4223ae skips transports of another task force. A refused warhead or aircraft step in 0x412293 (0x412346, 0x412391, 0x4123c8) leaves the unit recorded, so until the next 0x412293 call that ends normally, boarding checks made outside those two routines (a received move 0x44562e, a retreat) also skip transports whose task force differs from that unit's, a human colony's transports included when that unit's task force is not 0. If a computer unit boards a transport of another task force, it leaves its task force and joins the transport's (0x41d65e) when that task force's kind is Attack, Transport Units, Platform or Suicide (3, 5, 8, 14) and the unit is infantry, artillery or Command Corps (class 1, 2 or 6), or the kind is Ghosts (9) and the unit's type may take Spy missions (0x455cc5); every other kind (Spy, Reserve, Defend and the rest) never takes it, whatever its template wants (0x41d69a-0x41d6d4). The join is not checked: when no slot of that task force wants the unit's class and none is empty, 0x41c110 adds nothing and the unit is left in no task force (+0x36 = 0) and is not disbanded (0x41d6d6-0x41d6e3). Otherwise, and always when the transport is in no task force (+0x36 = 0; 0x41d669), it leaves its task force and is disbanded (command 20, 0x44575c). The boarding still goes on after such a disband (0x422463-0x42247c): the removed unit's cleared record is put into the transport's free cargo slot and linked to that transport (+0x48), so the slot stays taken by a unit that no longer exists, and the next new unit, which takes that record from the free list, starts with that ship link (0x422656 does not set +0x44 to +0x50).

[.430201] F12.3 A new unit (Exe, 0x422656; used when a queued unit is finished 0x4299a7, for a bought mercenary 0x427ff5 and for the starting Colonizer 0x44154e). The unit is made only if the territory's unit limits allow it (0x422521, F12.2: whoever owns the territory, the units counted are those in its defender list, so none in an unowned territory) and a unit record is free (0x422204). There are 560 unit records of 92 bytes (0x56545e), cleared and chained into one free list at a new game (0x42212f); a new unit takes the head of that list only when another free record follows it, so at most 559 units exist at once. A removed unit's record is cleared and put back at the head of the free list (0x42228d). After a load the free list is rebuilt as every record from the first one whose byte +6 is 0 to the last (0x422191). It joins the territory's defenders when its colony owns the territory, otherwise the invaders. It starts with full move points, battle order Attack Normal, no mission, retreat setting 100, task force 0, and its start, current and previous territory all set to that territory. Its name is "<race> <unit type> #n", where n counts every unit and building made in the territories of one owner (the counter of the territory's owner, 0x571da6 + 2 × owner, starting at 0x2800 + 0x800 × player and raised by 1 before it is read, so the first number is 0x2801 + 0x800 × player, 0x4226b5-0x4226c9; a unit made in an unowned territory, such as a mercenary ship placed in an unowned ocean, takes the next number of word 0x571da4, which starts at 0x2000; buildings take numbers from it too, Formulas 23 L-10; unit +0x0; the name uses its low 10 bits, so it wraps after 1,023).

### [.74703] 26. Aircraft fuel

[.74722] - Refuel points: your own finished Airports, Military Airbases and Fuel Depots, and your own Shockwave Carriers wherever they are (0x423251-0x423292, 0x4232ad-0x4232d3).

[.74852] - Reach of a refuel point: 4 territories, or 5 once you have Neutrionic Fuel. Distance is counted in territory steps (0x423161-0x42318c).

[.74969] - Safe distance by plane (0x4231a0-0x4231e7, 0x42337c-0x423387):

<!-- table .74994 rows .74995 .75063 .75101 .75137 -->
| Plane | Must end the turn within | Without Neutrionic Fuel | With it |
| --- | --- | --- | --- |
| Turbo Wing Fighter | reach − 2 | 2 | 3 |
| Starflare Bomber | reach − 1 | 3 | 4 |
| Supernova Spyjet | full reach | 4 | 5 |

[.75175] - A plane outside its safe distance at the end of the turn crashes and is destroyed; its owner is told it ran out of fuel (0x42337c-0x42339f, 0x42340a-0x423436).

[.75297] - A plane on a covert mission is not checked while it is among a territory’s invaders (0x423369-0x423371). The only covert mission an aircraft can be given is Spy, and only to a Supernova Spyjet (0x455cde-0x455e28). Planes among the defenders are checked whatever their mission (0x42340a-0x423436): a spying Spyjet in a territory its own colony owns, or where its colony also has a ground or sea unit that is not on a covert mission (it is moved to the defenders first, 0x4233a6-0x4233c7), crashes like any other when it is outside its safe distance.

[.75413] - The Military Airbase gives no extra reach of its own beyond Neutrionic Fuel, which it requires anyway (0x423271-0x423289, 0x423161-0x42317a, technology byte of building 26 in the table 0x4979a4).

[.82378] - When: the fuel check runs in step 7 of the end-of-turn order (Formulas 23), after battles.

[.82470] - Distance is counted in territory steps of 1 each, through any territory, land or ocean, whoever owns it, except territories flagged 0x100 (+0x1d bit 0), which the step search never enters (0x422ad5, F12.1).

[.82576] - Ownership: a Fuel Depot, Airport or Military Airbase counts only for the owner of the territory it stands in, and only while no labor is left on it (0x423251-0x423289): not under construction, and not while damage from a battle or riot is being repaired (0x42ced4). Carriers count for their own owner (0x4232ad-0x4232d3). Coverage is worked out when a game starts or is loaded (0x4430ee, 0x4387ae) and once a turn, at the start of step 7 (0x441fe0), before territories change hands in that step (0x44209f). So on the turn a territory is captured its refuel points still count for the old owner, and they count for the new owner from the next turn’s step 7.

[.82831] - Overlapping coverage: each territory takes the best (closest) coverage from any of your refuel points; points don't add together (0x4231cf-0x4231e7).

[.82962] - Fuel Depot itself: 50 credits, 50 labor, 20 energy, 25 metal; one square; no workers; no upkeep; 10 hit points (building record 0x497ddc, cost record 0x4983c0). It produces nothing and gives ground units no movement bonus (the 1 step taken off in route planning, 0x422bdb-0x422c0f, does not apply to the move itself, 0x4228a4-0x4228a9). It is not a target of Mechanical Sabotage (0x45132f-0x45133f). It has no limit of its own (the placement check limits only City Centers, 0x428faa-0x428fc3); each takes a free square, and the whole planet can hold at most 999 buildings (0x428ad8-0x428ae4).

[.83207] - Computer players use Fuel Depots to plan aircraft staging (0x41bccf). The world map, in its units display, shows a Fuel Depot icon on each territory that has a finished one and that the local player sees at level 2 or more (0x4318bf-0x4318d9, 0x4319e2-0x4319f4). Neither changes the rules above.

### [.84036] 31. Construction, upgrades, research and unit building (part)

[.85250] - Units: each unit-building building has a queue. Unit output pays off the labor of the first queued unit, then the next, in order. A finished unit appears in the territory (ships appear in the territory's linked ocean). If it can't be placed (unit limit, U1) it waits. The unit's price is paid when it is queued (B8). With a circular queue each finished unit is queued and paid for again, and if that can't be paid it is dropped from the queue with a message (message 57). The owner gets message 55 for each finished unit, message 52 when the circular queue queues it again and pays, and message 56, naming the building type, when a unit was finished this turn and, after the queue closes up and the circular queue has run, the first place's labor left (+0x28) is 0 (0x4298d5): the queue is empty, or its first unit is finished but waiting under the unit limit. Message 57 is posted for any refused re-queue (family, full queue, Colonizer colonists or payment).

## See also

Blocks of other systems that name this system's rules or code:

- [.151737] system 3, World map and territories: Ocean / Nothing: every base output is 0 (0x47f274). Ships, aircraft and warheads can ... (names Sea Transport)
- [.152147] system 3, World map and territories: W1 / A Colonizer on the Build Settlement mission settles its territory at the ... (names U6)
- [.156238] system 3, Settlement grid and placement: G12 / Starting a building (command 21, code 0x429329): the placement checks in Formulas ... (names 0x422191)
- [.22383] system 4, Resources and transport: Anti-matter pods / Power plants (0x429bc9, 0x4979a4, 0x498798) / Anti-Matter Containment / Needed for ... (names 0x498798)
- [.159603] system 5, Colonists: population, labor, morale, taxes: P3 / Housing sets how many colonists a territory holds; colonists above it are ... (names U6)
- [.160784] system 5, Colonists: population, labor, morale, taxes: P8 / Suppress Population mission (only for a unit that hasn't moved this turn, ... (names U10)
- [.27946] system 6, Buildings: Fuel Depot / 50 / 50 / 20 energy, 25 metal / — / ... (names Formulas 26)
- [.134366] system 6, Buildings: Building hit points (Exe, building table byte 38, which the battle code reads alone ... (names Formulas 26)
- [.163903] system 6, Buildings: B8 / Unit queues (commands 23 and 24; code 0x429696, 0x4297cc, 0x4298d5). Each unit-building ... (names 0x422656, U1)
- [.166172] system 6, Buildings: B13 / Putting colonists to work (0x42879b): the territory's automatic assignment runs first (0x4281d3); ... (names 0x4227a4)
- [.166551] system 6, Buildings: B15 / Building settings (command 26, 0x428525): shut down or turn on (B5), the ... (names 0x422521, Sea Transport)
- [.38030] system 9, Movement, combat and missions: Battle orders: the full list from the code is in U10. Berserk (infantry of ... (names U10)
- [.139729] system 1, 8. Race modifiers (exact): Where the race table lives (Exe): 54 rows at 0x499184, 16 bytes each: the ... (names U10)
- [.54696] system 9, 9. Units and combat: - Combat range is on a sub-grid of 3 steps per square (1.3 squares ... (names 0x498540)
- [.55017] system 6, 10. Corrections and additions to the catalog: - Costs: Fusion Plant 100 metal, Anti-Matter Plant 200 metal, Collective Tech Lab 500 ... (names 0x498798)
- [.254287] system 9, 11. Battles in detail: - Base hit chance = 100 under Juggernaut; otherwise 50 + 15 × rank ... (names U7)
- [.80120] system 10, 14. Black-market scandals: A unit costs 10 × √(strength), the root rounded down to a whole number ... (names 0x422656, F12.2, Sea Transport)
- [.426029] system 10, 14. Black-market scandals: Where a bought mercenary may land (landing dialog init 0x427181, commands 0x427211; marking 0x427018): ... (names 0x422521, F12.2, Sea Transport)
- [.810107] system 10, 14. Black-market scandals: The marking and the first pick walk the territory records from record 0, which ... (names 0x422656, Sea Transport)
- [.63146] system 3, 19. Water: - Ocean territories can't be settled (the Build Settlement mission needs a square that ... (names Formulas 26)
- [.257442] system 9, 20. How a battle runs: F20.4 Retreat and after the battle (Exe; results 0x42c88a, skip check 0x42b7cd, missile check ... (names 0x451067)
- [.257846] system 9, 20. How a battle runs: - Retreat territory, chosen when a unit joins: the first neighboring territory, in territory-number ... (names 0x422521, 0x423210, F12.1, F12.2)
- [.258307] system 9, 20. How a battle runs: - Retreat. A unit retreats once its damage reaches its retreat damage, if it ... (names 0x422886, F12.1)
- [.617646] system 9, 20. How a battle runs: - At 750 ticks (0x42f9eb), when both sides are still on the field, or ... (names 0x422318, 0x422521, F12.2)
- [.286141] system 9, 20. How a battle runs: F20.5 Border battles and who joins (Exe; per territory 0x42f5ee, border battle 0x42ef7e, setup ... (names 0x44562e)
- [.286314] system 9, 20. How a battle runs: - Where a unit came from. Every move order (command 19) carries a territory ... (names 0x412293)
- [.287643] system 9, 20. How a battle runs: - Who never joins a battle. A covert unit (missions 1–6: Spy, Subvert, Poison ... (names 0x422204, 0x422318)
- [.73179] system 2, 23. End-of-turn order (answers T6): - Captures and territory refresh (F23.4): after-battle clean-up and captures (Formulas 32), aircraft out ... (names Formulas 26)
- [.197021] system 2, 23. End-of-turn order (answers T6): F23.2 Turn loop (Exe, main routine 0x442dd1, loop 0x443188–0x443416; the step labels "0.1"–"0.8" and ... (names 0x4345df, M6)
- [.199299] system 2, 23. End-of-turn order (answers T6): - Refuel coverage is worked out for every player (0x423210, Formulas 26). (names 0x423210, Formulas 26)
- [.201624] system 2, 23. End-of-turn order (answers T6): Unit placement checks (0x42351d, for each territory from the refresh at 0x4420a5), in order. ... (names 0x4227fb, 0x430b7a, 0x430dea)
- [.209066] system 2, 23. End-of-turn order (answers T6): Gathering materials, L-10 and L-11 (0x42a07a, 0x42a13c; "Collect Req. Res" 0x443935). Buildings are taken ... (names F12.3)
- [.183219] system 10, 27. Mission effects: F27.1 Mission passes (Exe, 0x451365, called at 0x443373 and 0x4433ca). Missions are resolved in ... (names 0x422656, F12.3)
- [.183777] system 10, 27. Mission effects: F27.2 Repair (Exe, 0x4513f5). In the first pass, a unit on Repair loses all ... (names 0x42212f, 0x42228d)
- [.184701] system 10, 27. Mission effects: F27.4 Mechanical Sabotage (Exe, 0x451622, 0x4512c9, 0x45130a). It acts only in a territory owned ... (names 0x451067)
- [.435527] system 10, 27. Mission effects: F27.6 Second-pass missions in the code (Exe, 0x451365; caught check 0x4511dc with the risk ... (names 0x4227a4, 0x4227fb, 0x451067, Sea Transport)
- [.437846] system 10, 27. Mission effects: F27.7 Transfer (Exe, 0x451431; first pass; missions 13–19 are Transfer to the colony of ... (names 0x422318, Sea Transport)
- [.188461] system 5, 28. Riots and defections: F28.3 Defections (Exe, 0x4401ae, 0x440114). The roll is a random number below 100 against ... (names 0x422f48)
- [.85858] system 4, 32. Upkeep and capturing territories: Unit upkeep (step 5 of the turn): each unit's upkeep is taken from the ... (names U5)
- [.86708] system 9, 32. Upkeep and capturing territories: Related rules: visibility is F23.6, start positions F20.1, targets and buildings F20.2–F20.3, Sea Transports ... (names F12.2)
- [.88122] system 12, 33. How the original computer players work: - Minister 1, military: plans unit moves, attacks and air staging. It uses the ... (names Formulas 12)
- [.291722] system 12, 33. How the original computer players work: - Otherwise, if the personality has a research list, the first technology on it ... (names Sea Transport)
- [.301008] system 12, 33. How the original computer players work: - Only a poor site (a farm, mine or power plant site worth under ... (names 0x498798)
- [.302196] system 12, 33. How the original computer players work: - Computer task-force kinds (names from the debug dialog "AI Task Forces", dialog 9050, ... (names Sea Transport)
- [.317587] system 12, 33. How the original computer players work: - Requests (0x41ac65, 0x41b864): for every finished War building with fewer than 2 queued ... (names Sea Transport)
- [.318809] system 12, 33. How the original computer players work: - Shipyard (both passes: in the first its own continent and the colony row ... (names Sea Transport)
- [.320042] system 12, 33. How the original computer players work: - Filling task forces (0x41c2f8 'FillTaskForce'; for all of them each turn, 0x41cfcb, and ... (names F12.3, Sea Transport)
- [.322764] system 12, 33. How the original computer players work: - Movement (0x41c4b0; mode 0 all members, 1 only aircraft, transports and warships, 2 ... (names 0x412293, 0x41e1c4, 0x422521, 0x422f48)
- [.323376] system 12, 33. How the original computer players work: - Aircraft beyond reach (0x41bccf): reach = plane type − 7, +1 with Neutrionic ... (names 0x422f48)
- [.323992] system 12, 33. How the original computer players work: - Attack and Ghosts target (0x4506ff): the destination stays while it is the enemy's, ... (names 0x422f15, 0x422f48, Sea Transport)
- [.324972] system 12, 33. How the original computer players work: - Attack and Ghosts act (0x450d1b, phase 1; Attack routes with flag 1, Ghosts ... (names Sea Transport)
- [.326108] system 12, 33. How the original computer players work: - Strike (0x4505c0): with no destination (+0x10 = 0) it does nothing, not even ... (names Sea Transport)
- [.332263] system 12, 33. How the original computer players work: - Spy (kind 6, phase 1, 0x41684e): only the first slot counts (0x41685a); if ... (names 0x422f48)
- [.334299] system 12, 33. How the original computer players work: - Colonize Cont. and Transport Units (kinds 4 and 5, phase 1, 0x41da1e; slot ... (names 0x4224a2, 0x422521, Sea Transport)
- [.336404] system 12, 33. How the original computer players work: - OwnSeas (kind 13, phase 2, 0x41eaf4): +0x18 = 0; the enemy is re-chosen ... (names Sea Transport)
- [.340062] system 12, 33. How the original computer players work: - Stack-limit destination (0x41c894(p, unit, counts), from 0x41c995): T = unit +0x38; category k ... (names 0x430b7a, 0x430dea)
- [.340478] system 12, 33. How the original computer players work: - Stack-limit production check (0x41c6c3(p, counts), after 0x41c995): every land territory T of p ... (names 0x430dea, 0x44575c)
- [.341202] system 12, 33. How the original computer players work: - Warhead launch site (0x41a076(p, target); from 0x41aad4 and wanted building 0x41b55b): R = ... (names 0x422f48)
- [.461704] system 12, 33. How the original computer players work: - Unit counts (0x41ffd9, in the same counts): each unit p sees (0x41ff97, F23.6) ... (names 0x422f48)
- [.322256] system 12, 33. How the original computer players work: - Upkeep (follow-up step; War's follow-up 0x41bbb3, after its staffing 0x4170ea, runs in this ... (names 0x412293, 0x430b7a, 0x430dea, Sea Transport)
- [.89978] system 2, 34. Turn order and ties between players: Human players have no order: all of them plan at the same time (0x4363d8-0x436406 ... (names 0x4345df, M6)
- [.393524] system 13, 37. Menus, keys and dialogs (answers GAP-20): Commands with a key or a toolbar button but no menu item: arrow keys ... (names U6)
- [.394762] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.3 Help dialog (Exe; dialog 10300 "Deadlock Help", 0x43b9d9(parent, topic, entry), proc 0x43b971, display ... (names Unit Orders)
- [.396294] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.4 Dialogs (Exe; 48 dialog templates; see dlglist.py). Templates and what opens them, where ... (names Unit Orders)
- [.404628] system 13, 37. Menus, keys and dialogs (answers GAP-20): Advice buttons: Territory Morale → Colony Upkeep: Morale; Set Tax Rates → Interface: Taxes ... (names Unit Orders)
- [.406075] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.8 Command codes and unused commands (Exe). Ctrl+F1 (command 961, 0x444a4a) works only in ... (names 0x430b7a, 0x430dea, 0x44575c)
- [.417751] system 13, 37. Menus, keys and dialogs (answers GAP-20): While the tutorial runs, actions not called for are refused and the current message ... (names Unit Orders)
- [.845316] system 13, 37. Menus, keys and dialogs (answers GAP-20): Quirks: A refused opening of Unit Orders ends the box before it shows (EndDialog ... (names M6, U10, Unit Orders)
- [.848904] system 13, 37. Menus, keys and dialogs (answers GAP-20): From the code, with what was seen in play named: A building’s double-click in ... (names Unit Orders)
- [.466646] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.13 Mouse on the world map (Exe; map-area mouse messages in 0x425ebc: press 0x425a5b, ... (names 0x422f48, 0x434387, F12.3, M6)
- [.93977] system 14, Buildings: Frame 0 of every building group is the whole building (Airport, group 22: 158 ... (names 0x498540)
- [.97683] system 14, Units - battle: 221–227 / Sea Transport (one group per race, race order) / 8 / Battle ... (names Sea Transport)
- [.99274] system 14, Units - battle: 289 / Sea Transport shots / 16 / Projectile/shot sprites fired by the Sea ... (names Sea Transport)
- [.101897] system 14, Effects: 134 / Small explosion / 30 / Watched battle: a destroyed infantry unit, Command ... (names Sea Transport)
- [.102217] system 14, Effects: 138 / Warhead/blast effect / 20 / Watched battle: a warhead that detonates (0x452bd7); ... (names 0x498540)
- [.105909] system 14, Units: which images each unit uses: Battle sprite = group used in the battle view; add the owner's race for ... (names 0x498540)
- [.107033] system 14, Units: which images each unit uses: 12 / Sea Transport / 221–227 (by race) / 289 / 125–131 (by race) ... (names Sea Transport)
- [.115091] system 15, Oolan the narrator (NA): Narrator idle loops are MISC NIDLEA–E. Tutorial clips are named by the tutorial records ... (names Unit Orders)
- [.124376] system 15, Battle sounds: A unit fires / One sound per unit type (sound number = unit type ... (names Sea Transport)
- [.125096] system 15, Battle sounds: Unit destroyed: infantry (Militia included), Sea Transport, Command Corps, Scout or Colonizer (0x452b50, by ... (names 0x422886, Sea Transport)
- [.175729] system 2, All actions are commands: Player actions: command types. The receiver (0x44717a) applies each command type as below. Types ... (names 0x422886, 0x44562e, 0x4456e2, 0x44572c)
- [.176542] system 2, All actions are commands: 17 / Set a unit's battle order, mission, retreat setting or fourth field / ... (names 0x446356, U10)
- [.176631] system 2, All actions are commands: 18 / Rename a unit / 0x4463b1 / U10 (names 0x4463b1, U10)
- [.176666] system 2, All actions are commands: 19 / Move a unit / 0x44562e → 0x422886 / M5 (names 0x422886, 0x44562e, M5)
- [.176709] system 2, All actions are commands: 20 / Disband a unit / 0x44572c → 0x4227a4 / U6 (names 0x4227a4, 0x44572c, U6)
- [.138632] system 0, Data tables in the exe: 0x498798 / Unit cost table, same layout, unit 0–24 (the Colonizer's wood is in ... (names 0x498798)
- [.119788] system 0, Data tables in the exe: 0x498540 / Unit table, 24-byte records, unit 0–24. Bytes 0–3 name; 4–5 battle sprite ... (names 0x498540, Sea Transport)
- [.545481] system 0, Data tables in the exe: 0x4a1054–0x4a1a97 / String pointer block (rewrite data strings.json, string_pointers; session 76): 657 dword slots ... (names 0x4a1834, 0x4a1860)
- [.548177] system 0, Data tables in the exe: 0x476fa0, 0x476fe0, 0x477270, 0x477960, 0x47af84, 0x4aec58, 0x4aeca8, 0x4aef90, 0x480908 / Small string pointer tables ... (names 0x4aeca8)
- [.959873] system 16, What a saved game does not hold: Continent links: continents next to each continent (+0x8) and two steps away (+0xc) / ... (names Sea Transport)
- [.967083] system 16, What a saved game does not hold: Task force number of every unit (+0x36) / Set to 0 (0x437d9d). The task ... (names Sea Transport)
- [.967447] system 16, What a saved game does not hold: Destination of every unit (+0x44) / Set to 0 (0x437d98): moves over several turns ... (names M6)
- [.507689] system 16, Game header (block 2): 0x20 / 16 / 0x571da4 / Serial counters / 8 words, 0x2000 + 0x800 ... (names F12.3)
- [.513146] system 16, Territories (block 11): 0x1C / 4 / Flags / 0x1 the selected territory of the world view ... (names 0x4229fb)
- [.516440] system 16, Buildings (block 9): 0x00 / 2 / Number / Serial number from the owner's counter (Formulas 23, ... (names F12.3)
- [.519609] system 16, Units (block 10): The writer 0x437be7 counts the records in use (type byte +0x6 not 0) of ... (names 0x422191, 0x422656, F12.3, M6)
- [.520806] system 16, Units (block 10): 0x00 / 2 / Number / Serial number from the eight counters of the ... (names F12.3)
- [.521287] system 16, Units (block 10): 0x0A / 1 / Move points left / The unit's move points left, not ... (names F12.1)
- [.521402] system 16, Units (block 10): 0x0B / 25 / Name / Text, '%s %s #%d' at creation (race adjective, ... (names 0x422656, U10, Unit Orders)
- [.521534] system 16, Units (block 10): 0x24 / 1 / Order / Standing order from Unit Orders (U10) (names U10, Unit Orders)
- [.522119] system 16, Units (block 10): 0x38 / 4 / Start territory / Where the unit started the turn (F12.1) (names F12.1)
- [.522187] system 16, Units (block 10): 0x3C / 4 / Territory / The territory whose list holds the unit (0x422383, ... (names 0x422318)
- [.522362] system 16, Units (block 10): 0x44 / 4 / Destination / Territory pointer (M6); saved as an address, 0 ... (names M6)
- [.522446] system 16, Units (block 10): 0x48 / 12 / Cargo / 3 unit pointers, a transport's places (F12.2; saved ... (names F12.2)
- [.524393] system 16, Computer players (block 12): 0x1C / 4 / Value / By kind: Transport Units (kind 5), the number ... (names Sea Transport)
- [mghqw6rscwp.246032] system 13, U3 Menus, keys and mouse: Key state and the message pump (session 89; menus_keys.json key_state and message_pump). The exe ... (names 0x434387, M6, Unit Orders)
- [mghqw6rscwp.62977] system 13, U4 World map view: - Units (0x43122f, units mode): one icon per unit shown in the territory, invaders ... (names F12.2)
- [mghqw6rscwp.201727] system 13, U4 World map view: - Unit icon details (session 64). Counting (0x430f04, over the unit array in order): ... (names 0x430b7a, 0x430dea, Sea Transport)
- [mghqw6rscwp.24941] system 13, U6.3 Colony management dialogs: 12900 Unit Orders (world-map double-click 0x434fc5, also opened by the Statistics double-click 0x4584b5, call ... (names 0x4a1834, 0x4a1860, Unit Orders)
- [mghqw6rscwp.118573] system 13, U6.3 Colony management dialogs: - 0x10000000 unit (low word = unit id, 0x4454cd): icon 0x430b24(owner, type); own unit: ... (names 0x4a1834, 0x4aeca8)
- [mghqw6rscwp.381485] system 13, U7 Reports and logs: Statistics double-click (0x4584b5, from a double-click notification of list 6, 0x458617; rules spec F37.9). ... (names Unit Orders)
- [mghqw6rscwp.126812] system 13, U12 Screenshots: Captures of the running game (DEADLOCK.exe v1.31, GOG) taken with computer use on 2026-12-03 ... (names Unit Orders)
- [mghqw6rscwp.426519] system 13, U12 Screenshots: O071_dialog_12900.jpg / 12900 Unit Orders / — / — / 1024 × 768 / ... (names Unit Orders)

## Data

| File | Object | Address | Spec |
| --- | --- | --- | --- |
| formula_tables.json | tables.unit_limit_land | 0x498520 | F12.2 .224424, F23.4 .201624, F33.15 .322256 |
| formula_tables.json | tables.unit_limit_ocean | 0x498530 | F12.2 .224424, F23.4 .201624, F33.15 .322256 |
| units.csv | (whole file) | 0x498540 0x498798 0x430b2b | Appendix .119788 |
| buildings.csv | (whole file), also read here by 0x423210 (listed under system 6) | 0x4979a4 0x497f1c 0x42c277 | Appendix .119505 |
| strings.json | tables.string_pointers, also read here by 0x412293 (listed under system 13) | 0x4a1054-0x4a1a97 (657 dword slots; the strings they point to follow from 0x4a1a98) | Appendix .545481 (the block), .535609 (0x4a1148, 0x4a1410), .540420 (0x4a1300), .540970 (0x4a1314) |
| technologies.csv | (whole file), also read here by 0x423152 (listed under system 7) | 0x498be4 0x45ade8 0x4977a4 | Formulas 24, Appendix .526746 |

## Code map

Tracker rows of this system (by their Spec ref, else by their address in this system's blocks).

| Row | Address | Item | Status | Spec ref |
| --- | --- | --- | --- | --- |
| 4 | 0x498540 | Unit table, 24-byte records x25 | Documented | Military units, Appendix |
| 5 | 0x498798 | Unit cost table, 44-byte records x25 | Documented | Military units, Appendix |
| 80 | 0x4a1834 | Unit rank and speed words | Documented | Military units |
| 81 | 0x4a1860 | Unit fire-rate words | Documented | Military units |
| 88 | 0x4aeca8 | Battle order names | Documented | U10 |
| 110 | 0x446356 | Set unit battle order, mission, retreat, 4th field | Documented | U10 |
| 111 | 0x4463b1 | Rename a unit | Documented | U10 |
| 112 | 0x44562e | Move a unit | Documented | M5 |
| 113 | 0x44572c | Disband a unit | Documented | U6 |
| 293 | 0x47ac7e | Message 55: A new %s has been manufactured in %s. The unit awaits your orders. | Documented | Formulas 31 |
| 294 | 0x47ac90 | Message 56: The %s in %s is not manufacturing anything. It doesn't have any more ... | Documented | Formulas 31 |
| 375 | 0x4a47b7 | Missiles can only be launched into neutral or enemy territories. | Documented | M6 |
| 402 | 0x4aee34 | Attack Units Only | Documented | U10 |
| 475 | 0x412293 | Move a unit to a territory (player UI and computer) | Documented | F20.5, M5 |
| 683 | 0x41e1c4 | Can this unit move to this territory | Documented | F12.1 |
| 757 | 0x42212f | Function | Documented | F12.3 |
| 758 | 0x422191 | Function | Documented | F12.3 |
| 759 | 0x422204 | Function | Documented | F12.3 |
| 760 | 0x42228d | Function | Documented | F12.3 |
| 761 | 0x422318 | Move a unit between territory unit lists | Documented | F12.1 |
| 762 | 0x4223ae | Find a Sea Transport with a free cargo slot in a unit list | Documented | F12.2, U2 |
| 763 | 0x42240c | Free cargo slot of a transport | Documented | F12.2, U2 |
| 764 | 0x42243d | Board a ground unit onto a transport | Documented | F12.2 |
| 765 | 0x4224a2 | Unit leaves its ship | Documented | F12.2 |
| 766 | 0x4224ef | Move a transport's cargo with it | Documented | F12.2 |
| 767 | 0x422521 | Is there room for a unit type in this territory | Documented | F12.2 |
| 768 | 0x422656 | Create a unit in a territory | Documented | F12.3 |
| 769 | 0x42277d | Function | Not a rule |  |
| 770 | 0x4227a4 | Disband a unit (Colonizer adds 100 colonists) | Documented | U6 |
| 771 | 0x4227fb | Remove a unit and its cargo | Documented | U6 |
| 772 | 0x422886 | Move order: check route cost and move the unit | Documented | F12.1 |
| 773 | 0x4229fb | Route search step (recursive): step costs 1/2/5/25 | Documented | F12.1, Formulas 12 |
| 775 | 0x422f15 | Reset route costs for one player | Documented | F12.1 |
| 776 | 0x422f48 | Function | Documented | F12.1 |
| 777 | 0x422f9c | Route search: cheapest cost from a start territory | Documented | F12.1 |
| 782 | 0x423152 | Refuel reach of one refuel point | Documented | Formulas 26 |
| 783 | 0x423210 | Refuel coverage for every player | Documented | Formulas 26, F23.4 |
| 1046 | 0x430b7a | Unit category for ocean limits | Documented | F12.2 |
| 1051 | 0x430dea | Unit category for land limits | Documented | F12.2 |
| 1109 | 0x434387 | Function | Documented | M6, F37.12 |
| 1110 | 0x4345df | Function | Documented | M6 |
| 1499 | 0x44562e | Function | Documented | M5 |
| 1500 | 0x4456e2 | Move a unit and send command 19 | Documented | F20.5, M5 |
| 1501 | 0x44572c | Function | Documented | U6 |
| 1502 | 0x44575c | Disband a unit over the network (command 20) | Documented | F12.2 |
| 1545 | 0x446356 | Function | Documented | U10 |
| 1546 | 0x4463b1 | Function | Documented | U10 |
| 1798 | 0x451067 | Give experience | Documented | U9, F20.4 |
