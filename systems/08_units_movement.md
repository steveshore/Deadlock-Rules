# 8 Units and movement

<!-- made by rewrite/tools/docs.py from spec rev 2398, UI doc rev 917, tracker rev 304; do not edit: change rewrite/docs/plan.json or the source documents -->

Pseudocode of this system: [pseudocode/08_units_movement/README.md](../pseudocode/08_units_movement/README.md) (entry routines, call tree, build order; one file per routine in that folder).

## Overview

There are 20 buildable units plus the Militia; the three defense fortifications are buildings. The unit table 0x498540 (24-byte records) and the unit cost table 0x498798 (44-byte records), 25 records each, are `units.csv`: cost, technology, class, moves, upkeep, attack, defense, battle move and fire delays and range (Military units table). Units are made by the queues of unit-building buildings (Formulas 31 .85250, B8 in system 6), bought from the Skirineen trader (system 10) or given at the start: a new unit is made only where the territory's unit limits allow it (F12.3, 0x422656). The unit records of a game are block 10 of the save file (system 16).

Unit limits per territory (U1, Formulas 9): 4 infantry, Scouts or Command Corps together, 4 warheads, 2 artillery or Colonizers, 3 aircraft, 3 ships; checked when a unit moves into a territory the colony owns and when a unit is made in any territory, counting the units in that territory's defender list (0x422521, tables 0x498520 and 0x498530, `formula_tables.json` unit_limit_land and unit_limit_ocean). A Sea Transport has 3 cargo slots for units that move on land; boarding, sailing and landing are F12.2 (U2).

Movement (M1 to M6, Formulas 12, F12.1): a move order (command 19, 0x422886) is checked against the cheapest route from the territory where the unit started the turn (route search 0x4229fb) and carried out at once. A step costs 1 for aircraft and between own territories (for a ground unit only between two land territories), 2 out of a territory the colony owns or out of the start territory, and out of any other territory 5 into a neutral territory or 25 into an owned one, the colony's own included (0x422ba7-0x422bd8), so a ground or sea unit goes at most one step beyond the colony's own territories or its start territory. A clicked destination is kept and moved toward at each turn start (M6, 0x434387, 0x4345df); a warhead moves only onto the destination itself, so one whose destination is beyond its move points never moves (0x41232d).

Aircraft fuel (U3, Formulas 26): after battles, a plane that ends the turn outside its safe distance from an own Airport, Military Airbase, Fuel Depot or Shockwave Carrier crashes; the reach is 4 territories, 5 with Neutrionic Fuel (coverage 0x423210).

Orders (U10, command 17, 0x446356): each unit has a battle order, a mission and a retreat setting, and can be renamed. Disbanding (U6, command 20, 0x4227a4) refunds nothing; a Colonizer disbanded in any land territory, whoever owns it, adds 100 colonists there, which are then cut to the territory's housing limit (0x4227af-0x4227d7). Experience makes a unit veteran from 100 points and elite above 400, gained per battle or mission (U7, U9, 0x451067).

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
| Disruptor Cannon | Factory | 200 | 200 | 100 metal, 5 electronic parts, 10 anti-matter pods (exe adds the pods) | Disruptor Beam | Ground (artillery) | 4 | 5 | 15 | 40 | Slow | 2 | 1.6 |
| Holocaust Cannon | Factory | 500 | 400 | 250 metal, 10 electronic parts, 20 anti-matter pods | Anti-Matter Beam | Ground (artillery) | 4 | 10 | 25 | 100 | Fast | 10 | 2 |
| Sea Transport | Shipyard | 50 | 25 | 25 metal | — | Ocean | 4 | — | 5 | 25 | Slow | 1 | 1.3 |
| Shockwave Dreadnought | Shipyard | 150 | 75 | 100 metal | Shockwave Projector | Ocean | 4 | 1 | 10 | 50 | Fast | 1 | 2 |
| Shockwave Carrier | Shipyard | 350 | 100 | 200 metal, 10 anti-matter pods | Ion Weapons | Ocean | 4 | 2 | 6 | 75 | Fast | 10 | 1.6 |
| Turbo Wing Fighter | Airport | 75 | 25 | 50 metal | — | Air | 2 | 1 | 1 | 10 | Very fast | 50 | 1.3 |
| Starflare Bomber | Airport | 100 | 75 | 100 metal, 10 electronic parts | Starflare Bomb | Air | 3 | 2 | 2 | 15 | Very fast | 50 | 1.6 |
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
| U6 | Disbanding a unit refunds nothing (0x4227a4). A Colonizer disbanded in any land territory, whoever owns it, adds 100 colonists there (0x4227af-0x4227be); then, whenever the colonists are more than the housing limit (0x43f788), they are set to it, so a territory that was already over the limit loses colonists down to it (0x4227c3-0x4227d7). Disbanding a Sea Transport or warship also disbands the units it carries. | Exe |
| U7 | Experience: veteran from 100 points, elite above 400. New units start green. Rank raises hit chance and makes spies harder to catch (Formulas 11 and 13). | Exe |
| U8 | Every Militia killed in a battle, or gone off the field after 101 failed moves, removes 100 colonists from the territory (not below 0), but only when the defenders still have units at the end; a lost territory's population goes to 0 anyway (0x42c88a, F20.4, Formulas 32). | Exe |
| U9 | Experience gain: 30–99 points per battle survived or mission completed, while below 500 (so at most 598; F20.4). Effects are in Formulas 11. | Exe |
| U10 | Unit orders (command 17, 0x446356): each unit has a battle order, a mission and a retreat setting (and, used only by computer players, a task-force number at +0x36, field 3 of the command; F12.2). Units can be renamed (command 18). The battle orders, in the code's order: Attack Normal, Berserk, Juggernaut, Attack Units Only, Attack Buildings, and attack one kind of building: farms, mines, power plants, factories, research centers, culture centers, sea ports, airports, City Centers, missile bases, shrines, fuel depots, housing, forts (list 0x4aeca8). These kinds follow the building families (Appendix: building table byte 7), so an Art Complex, which shares the power plants' family, counts as a power plant (F20.2). Berserk is offered only to infantry of a race with that ability (Human), Juggernaut only to infantry of a Juggernaut race (Tarth). Ships can only use Attack Normal. Warheads always use Attack Forts, set automatically (code 0x4563c9). The orders dialog writes these resets straight into the unit record as it opens, before OK or Cancel (0x45615a): a mission not offered goes to none (0x4562a1-0x4562b7), a battle order not offered to Attack Normal, and a warhead's order to Attack Forts (0x4563f6-0x45641b); Cancel keeps them, and no command 17 is sent for them (only OK sends one, 0x4463e1), so in a network game the other machines keep the old value until the next OK; in group orders only the clicked unit is reset. An entry is selected only when its number equals the unit's mission or order at its own pass, and a reset to none or Attack Normal comes at a later pass than entry 0, so after such a reset the list shows no selection (a warhead's Attack Forts comes later and is selected); OK then reads the item data of selection -1 with no test (0x45656b-0x456591, 0x456617-0x45663d), which Windows is taken to answer with CB_ERR (-1) (Microsoft’s CB_GETITEMDATA page says only that an error returns CB_ERR and does not name index -1; seen in play, 2026-12-18: a Laser Squad whose Suppress Population was no longer offered after a move got 0xFF in the saved game, and the list was blank again at the next opening), so unless the player picks an entry the mission or order is stored as -1 (byte 0xFF) and sent with command 17. When orders are given to a group (the orders dialog for all of a colony's units of one kind in a territory), a mission is offered only if every one of those units may take it (0x4560ad). The orders dialog (12900; opening 0x4564a2, buttons 0x456535) holds the retreat setting typed in to 0–100: the box is read as a number without sign and the read's success is not tested (0x4565d0-0x456614), so an empty box, a leading minus sign or text that is not a number gives 0, a unit that leaves the field at its first move. Alt held as it opens (not in the tutorial) makes it group orders: the name box reads "Group orders" and is disabled, and OK gives the order, mission and retreat to every unit of the same colony and the same stack-limit category (F12.2) in the unit's list in that territory (the territory's own units or its invaders). The battle order given is the one picked from the list built for the clicked unit alone, and it is written into each of those units with no test (0x456714-0x456755), so group orders from an infantry unit of a race with Berserk or Juggernaut (Human or Tarth with Standard racial abilities; rows 27 and 28 of the working race table, 0x45037a, 0x4503a7) can give Berserk or Juggernaut to the Command Corps, Scouts and fortifications of the same land category (0x430dea). For one unit, OK also takes the typed name (up to 24 characters). Missions and who can take them: see Missions. | Exe |

### [.36198] Movement, combat and missions

[.36361] Movement

<!-- table .169359 rows .169360 .169375 .169612 .169710 .169925 .170068 .450021 -->
| # | Rule | Tag |
| --- | --- | --- |
| M1 | Move points are a budget of steps per turn. A step between your own territories costs 1; leaving your own ground costs more. The whole route is measured from the territory where the unit started the turn, and every step must be paid in full (F12.1). | Exe |
| M2 | World-map step cost depends on who owns the territories, not on terrain (Formulas 12). | Exe |
| M3 | Neutrionic Fuel gives aircraft +1 territory of fuel reach. Fuel Depots and Transporters give no unit movement bonus (Formulas 12). | Exe |
| M4 | Colonists move only from one of your territories to another of yours that has housing and room (W5); units can enter any territory. | Exe |
| M5 | A move order (command 19, 0x422886) is checked and carried out on the world map as soon as it is given, using the step costs in Formulas 12; an illegal move is refused. Battles are fought only at the end of the turn (Formulas 20). | Exe |
| M6 | Destinations (world view click 0x434387, turn start 0x4345df). Clicking a territory with a unit selected makes it the unit's destination (unit +0x44) and gives a move order toward it (0x412293): the unit takes this turn's step toward it, picked by the walk of the computer players' moves (0x422c72 with route flag 0, F33.15 Movement): a destination within the unit's move points is the step; otherwise the walk goes back from the destination, each pass to the best-scoring neighbor that is no farther from the start, taking the colony's own territories before unowned ones and never another colony's (except for unit type 3, Battle Trooper) or the start itself, and the step is the first territory on that walk within the move points that has room for the unit; when a pass finds no such neighbor first, the unit does not move (0x422ca0-0x422cb9, 0x422d49, 0x422dff-0x422e0d, 0x422e74-0x422e89, 0x422edc-0x422eef). With Alt held, every unit of the same colony and the same stack-limit category (F12.2) in the selected unit's list of its territory (defenders or invaders) gets the same destination and order. Clicking the unit's own territory clears its destination (only the selected unit's, even with Alt held; 0x4344b5-0x4344c9). A warhead may not be sent to another territory of its own colony ("Missiles can only be launched into neutral or enemy territories."); with Alt, such warheads are skipped. A warhead's own start-of-turn territory (+0x38) is neither refused nor skipped, so a warhead that has moved this turn can be sent back there (0x434467-0x434494, 0x43458c-0x4345a0). A warhead moves only when the step picked for it is the destination itself (0x41232d-0x412348), for a human colony as for a computer one. A warhead pays 1 per step everywhere (path mode 3, unit table byte 17) and keeps its start territory while it does not move, so one whose destination is more steps away than its move points never moves toward it: it keeps the destination, and each turn start tries again with no effect (0x43460d-0x434639). Moving the local player's aircraft to a step beyond its fuel reach asks first (a box titled "WARNING! WARNING! PLANE CRASH!": "If you move your airplane unit to this territory, it will crash at the end of the turn.Do you still feel like moving it?", Yes and No, 0x4123a4-0x4123b9); No clears the destination. A computer colony's aircraft is refused such a step with no question, and so is a human colony's aircraft whose step is the territory it stands in (its destination is kept) (0x41236f-0x412393). The fuel reach tested is the refuel mark (+0x6d) left by the last coverage refresh, which runs only at the start of the territory refresh (0x423210 from 0x441fe0: step 7 of the end of turn, the new game and a load, F23.4), so a Shockwave Carrier moved since then still counts where it stood, while the crash check at the end of the turn uses marks worked out again. At the start of each turn's orders, every unit of a human colony that has a destination it has not reached gets a new move order toward it, in the unit order (F27.1); a unit that is at its destination after that order (or already was) has it cleared (0x43462f-0x434639), so a unit that reaches it with this step loses it at once. Computer units don't use destinations here. Destinations are not kept by a load: the unit reader sets every unit's destination to none (0x437d9a, Appendix Save file layout), so after Load Game each unit stops where it is until it is given a new one. | Exe |

## Code behavior (spec Formulas)

### [.54536] 9. Units and combat

[.54783] - Stack limits per colony and territory count groups of units together. On land (0x498520, groups 0x430dea): 4 for infantry, militia, Scouts and Command Corps together, 2 for artillery and Colonizers together, 3 aircraft, 4 warheads. In an ocean territory (0x498530, groups 0x430b7a): 3 ships, 9 ground units, 3 aircraft, 4 warheads. A unit has no room where its group is full (0x422521); this is tested when a unit moves into a territory of its own colony (0x422918) and when a unit is made in any territory (0x422692), counting the units in that territory’s defender list (F12.2). The units a colony has in a territory it does not own are held to the land limits at the end of the turn, at sea too, and those above a limit are disbanded (0x423885-0x4239d0). A warhead also needs a finished missile building in the territory (0x422546).

### [.58386] 12. Moving on the world map (answers M2)

[.58427] Path cost is counted in steps against the unit's move points: moving between your own territories costs 1 (for a ground unit only between two land territories, so its steps onto and off a ship cost 2, 0x422b8d-0x422b9f); aircraft always pay 1; leaving your start territory or a territory you own costs 2; a step out of any other territory (one you don't own) costs 5 into a neutral territory and 25 into an owned one, your own included, which in practice ends the move. The code also takes 1 off a step into your own territory that has a Fuel Depot, but only in path mode 1, which the computer players' route planning and the destination step (0x412293, M6, for human destinations too) use: a ground unit heading for a land territory picks its step this way (0x4122bf-0x4122d5). The code that checks and carries out every real move (0x422886), for humans and computers alike, uses path mode 5 without the discount, so Fuel Depots give ground units no movement bonus in play, and a step picked through a depot can then be refused. A Fuel Depot's only role is refueling aircraft (Formulas 26). Transporters and Hoverway don't affect unit movement, and Juggernaut doesn't double it.

[.220904] F12.1 When a move is allowed (Exe; move order 0x422886, route search 0x422f9c and 0x4229fb, the can-move check 0x41e1c4, used by the move toward a destination 0x412293 and the computer players). A move is allowed when the cheapest route from the territory where the unit started the turn (unit +0x38) to the destination costs no more than the unit type's move points (unit table byte 16). The unit's remaining move points (+0xa) are then set to move points minus that cost. A unit given a second order in the same turn is measured again from its start territory, not from where it now stands, so it can be redirected anywhere within its budget and moving back costs nothing. Sets of reachable territories (0x422f48(start, move points, path mode, player, flag)) use the same search: the flag is cleared on every territory (0x4350f5), the player's route costs are reset to 1000 (0x422f15) and the step search 0x4229fb runs from the start with the move points as budget, setting the flag on each territory it reaches. With 0 move points (the defenses, unit types 19 to 21) no search runs at all (0x422f81, 0x422fd6): not even the start territory gets the flag or a route cost below 1000, so such a unit is never allowed a move, not even to the territory it stands in. The map's reach marks use it (0x434e2d, flag 2, F37.13), as do many computer-player routines.

[.221511] The route cost is the sum of whole step costs; a last step that costs more than what is left is not allowed. A step from territory A to a neighbor B costs: 1 for aircraft; 1 from your territory to your territory (for ground units both must be land); 2 from a territory you own or from the start territory (0x422ba7-0x422bc4); and from any other territory (one you don't own), 5 into a neutral territory and 25 into an owned one, your own included (0x422bc6-0x422bd8). The search goes on from a territory only while its cost is below the move points. Ownership is taken as it stands when the order is given. The search never enters a territory flagged 0x100 (+0x1d bit 0; 0x422ad5), whatever the unit: the unused flag, set at world creation on a territory left with no blocks (F18.2 .448687).

[.222056] So a ground or sea unit pays 2 to step out of your own ground (from any territory of yours, or from its start territory), into a neutral or an enemy territory alike, but cannot go further: from a territory you don't own, other than its start territory, every step costs 5 or 25 (0x422bc6-0x422bd8), more than any ground or sea unit's move points (at most 4). A unit with 4 move points starting in your territory can cross two more of your territories (1 each) and then enter a neutral or enemy territory (2), but not go one territory further (5 or 25). Aircraft pay 1 per step everywhere (their limit is fuel reach, Formulas 26).

[.222515] The destination must also suit the unit: a ground unit may enter an ocean territory only if you own it and it has room for that unit (0x422521, GAP-15), and ships never enter land. A move ends Repair (mission 10), and ends Suppress Population (mission 12) when the destination isn't yours (F6.1).

[.603198] The step search (0x4229fb) follows a path mode: 1 ground with the Fuel Depot discount (route planning, 0x412293), 2 sea, 3 air, 4 ground, 5 ground as the real move counts it (the move order 0x422886 and the can-move check 0x41e1c4 turn a ground unit's 1 into 5). Into an ocean territory: modes 2 and 3 always; mode 5 only from a land territory, into an ocean you own with a free transport slot (0x422521); modes 1 and 4 never. Onto land from an ocean: every mode but 2. Land to land: every mode but 2. So a ground unit aboard a ship never steps from one ocean territory to another by its own move order; it can step onto land, or travel with its ship (0x4224ef).

[.223198] F12.2 Sea Transport loading and landing (Exe; room check 0x422521, find a transport 0x4223ae, board 0x42243d, leave ship 0x4224a2, carry cargo 0x4224ef). A Sea Transport has 3 cargo slots (unit +0x48, +0x4c, +0x50); a carried unit points to its ship at +0x48. Units on board are in the ocean territory's unit list like any other unit there.

[.223540] - Boarding: a ground unit may step from a land territory into an ocean territory only if you own that ocean territory and a Sea Transport in its unit list has a free slot. In a move this step costs 2 and can be taken from any land territory you own or from the unit's start territory (from any other land territory it costs 25, since the ocean is yours; 0x422ba7-0x422bd8, F12.1), as long as the cheapest route from the start territory, this step included, costs no more than the unit's move points (0x4228d8-0x422912). So a ground unit can cross its own territories and board in the same move: an infantry unit (3 move points) can cross one land territory of yours (1) and board (2). The unit goes into the first free slot of the first such transport, and boarding clears its destination (unit +0x44, M6; 0x422470).

[.223866] - Sailing: when a transport moves, every unit on board moves with it into the same territory and list; their own move points are not touched (0x4224ef, 0x422518, 0x42298c).

[.224007] - Landing: a carried unit ordered onto land leaves its ship (0x4229a9-0x4229b0). From an ocean territory you own the step always costs 2. From one you do not own it costs 2 only if it is the start territory of the unit for the turn, otherwise 5 when the land territory is unowned and 25 when any colony owns it, yours included (0x422ba7-0x422bd8). The search reaches an ocean other than the start territory only by a boarding step, which needs an ocean you own (0x422afb-0x422b19), so that case does not arise and landing costs 2. An order to a land territory is searched from the territory where the unit began the turn, by land only (0x412293, 0x4122aa-0x4122f0, 0x422ae5-0x422b1e), so a unit lands across water at the earliest on the turn after it boards.

[.224289] - A ground unit can't step from one ocean territory to another, so it never crosses water except aboard a ship; ships never enter land (0x422af6, 0x422b1e, 0x422b61, 0x42294d).

[.224424] - Unit limits (checked when a unit moves into a territory you own (0x422918-0x422937) and when a unit is made in any territory, whoever owns it (0x422692-0x42269d, F12.3); 0x422521, tables 0x498520 and 0x498530; the units counted are all those in the territory's defender list (+0x76), whoever owns them, never its invaders): on land 4 of infantry, Militia, Scouts, Command Corps and fortifications together, 2 of artillery and Colonizers, 3 aircraft, 4 warheads; at sea 3 ships (Sea Transports and warships together), 3 aircraft, 4 warheads, and 9 other units (never reached in play, because a ground unit boarding a ship is checked only for a free cargo slot). A warhead also needs a finished missile building (family 10) in the territory, at sea too: that test comes before the land or sea test (0x422539-0x422555), and an ocean territory holds no buildings, so a warhead never moves into an ocean territory of its own colony and the sea limit of 4 warheads is never reached through this check. For a unit made in a territory another colony owns, such as a ship built into another colony’s ocean, the test counts that territory’s defender list, so the owner’s units, not the maker’s. In an unowned territory nothing is counted when a unit is made: its defender list is emptied at each end-of-turn check (0x42355f-0x4235a5), and a unit that is made or moves there joins its invaders (0x422681, 0x4228fa). Ships made in an unowned ocean above the limit stay until the end of the turn, when their colony takes the ocean (0x4233a6-0x4233da) and the extra ones are disbanded (0x4235b0-0x4236d4).

[.224930] - Computer players only: each computer unit belongs to a task force (unit +0x36, command 17 field 3; human units always have 0). The computer's own moves board a ground unit only onto a transport of the same task force: while 0x412293 moves a unit, or the can-move check 0x41e1c4 tests one, that unit is recorded (0x477928), and when its colony is a computer one the transport search 0x4223ae skips transports of another task force. A refused warhead or aircraft step in 0x412293 (0x412346, 0x412391, 0x4123c8) leaves the unit recorded, so until the next 0x412293 call that ends normally, boarding checks made outside those two routines (a received move 0x44562e, a retreat) also skip transports whose task force differs from that unit's, a human colony's transports included when that unit's task force is not 0. If a computer unit boards a transport of another task force, it leaves its task force and joins the transport's (0x41d65e) when that task force's kind is Attack, Transport Units, Platform or Suicide (3, 5, 8, 14) and the unit is infantry, artillery or Command Corps (class 1, 2 or 6), or the kind is Ghosts (9) and the unit's type may take Spy missions (0x455cc5); every other kind (Spy, Reserve, Defend and the rest) never takes it, whatever its template wants (0x41d69a-0x41d6d4). The join is not checked: when no slot of that task force wants the unit's class and none is empty, 0x41c110 adds nothing and the unit is left in no task force (+0x36 = 0) and is not disbanded (0x41d6d6-0x41d6e3). Otherwise, and always when the transport is in no task force (+0x36 = 0; 0x41d669), it leaves its task force and is disbanded (command 20, 0x44575c). The boarding still goes on after such a disband (0x422463-0x42247c): the removed unit's cleared record is put into the transport's free cargo slot and linked to that transport (+0x48), so the slot stays taken by a unit that no longer exists, and the next new unit, which takes that record from the free list, starts with that ship link (0x422656 does not set +0x44 to +0x50).

[.430201] F12.3 A new unit (Exe, 0x422656; used when a queued unit is finished 0x4299a7, for a bought mercenary 0x427ff5 and for the starting Colonizer 0x44154e). The unit is made only if the territory's unit limits allow it (0x422521, F12.2: whoever owns the territory, the units counted are those in its defender list, so none in an unowned territory) and a unit record is free (0x422204). There are 560 unit records of 92 bytes (0x56545e), cleared and chained into one free list at a new game (0x42212f); a new unit takes the head of that list only when another free record follows it, so at most 559 units exist at once. A removed unit's record is cleared and put back at the head of the free list (0x42228d). After a load the free list is rebuilt as every record from the first one whose byte +6 is 0 to the last (0x422191). It joins the territory's defenders when its colony owns the territory, otherwise the invaders. It starts with full move points, battle order Attack Normal, no mission, retreat setting 100, task force 0, and its start, current and previous territory all set to that territory. Its name is "<race> <unit type> #n", where n counts every unit and building made in the territories of one owner (the counter of the territory's owner, 0x571da6 + 2 × owner, starting at 0x2800 + 0x800 × player, 0x4226b5; a unit made in an unowned territory, such as a mercenary ship placed in an unowned ocean, takes the next number of word 0x571da4, which starts at 0x2000; buildings take numbers from it too, Formulas 23 L-10; unit +0x0; the name uses its low 10 bits, so it wraps after 1,023).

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

[.82576] - Ownership: a Fuel Depot, Airport or Military Airbase counts only for the owner of the territory it stands in, and only while no labor is left on it (0x423251-0x423289): not under construction, and not while damage from a battle or riot is being repaired (0x42ced4). Carriers count for their own owner (0x4232ad-0x4232d3). Coverage is worked out once a turn, at the start of step 7 (0x441fe0), before territories change hands in that step (0x44209f). So on the turn a territory is captured its refuel points still count for the old owner, and they count for the new owner from the next turn’s step 7.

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
- [.158645] system 4, Resources and transport: R7 / Selling to another colony (commands 38–40, code 0x443c1e): the seller drags resources ... (names U6)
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
- [.80120] system 10, 14. Black-market scandals: A unit costs 10 × √(strength), where strength = attack × defense × hit ... (names 0x422656, F12.2, Sea Transport)
- [.426029] system 10, 14. Black-market scandals: Where a bought mercenary may land (landing dialog init 0x427181, commands 0x427211; marking 0x427018): ... (names 0x422521, F12.2, Sea Transport)
- [.810107] system 10, 14. Black-market scandals: The marking and the first pick walk the territory records from record 0, which ... (names 0x422656, Sea Transport)
- [.448687] system 1, 18. Building the world map: - Records (0x43c170): every territory record from 0 to the count, both included (0x43c27d; ... (names U4)
- [.63146] system 3, 19. Water: - Ocean territories can't be settled (the Build Settlement mission needs a square that ... (names Formulas 26)
- [.257442] system 9, 20. How a battle runs: F20.4 Retreat and after the battle (Exe; results 0x42c88a, skip check 0x42b7cd, missile check ... (names 0x451067)
- [.257846] system 9, 20. How a battle runs: - Retreat territory, chosen when a unit joins: the first neighboring territory, in territory-number ... (names 0x422521, 0x423210, F12.1, F12.2)
- [.258307] system 9, 20. How a battle runs: - Retreat. A unit retreats once its damage reaches its retreat damage, if it ... (names 0x422886, F12.1)
- [.617646] system 9, 20. How a battle runs: - At 750 ticks (0x42f9eb), when both sides are still on the field, or ... (names 0x422318, 0x422521, F12.2)
- [.286141] system 9, 20. How a battle runs: F20.5 Border battles and who joins (Exe; per territory 0x42f5ee, border battle 0x42ef7e, setup ... (names 0x44562e)
- [.286314] system 9, 20. How a battle runs: - Where a unit came from. Every move order (command 19) carries a territory ... (names 0x412293)
- [.287643] system 9, 20. How a battle runs: - Who never joins a battle. A covert unit (missions 1–6: Spy, Subvert, Poison ... (names 0x422204, 0x422318)
- [.65958] system 9, 21. How battles are shown (Combat Report): Battles are calculated instantly at the end of the turn; nothing is recorded frame ... (names U7, U9)
- [.73179] system 2, 23. End-of-turn order (answers T6): - Captures and territory refresh (F23.4): after-battle clean-up and captures (Formulas 32), aircraft out ... (names Formulas 26)
- [.197021] system 2, 23. End-of-turn order (answers T6): F23.2 Turn loop (Exe, main routine 0x442dd1, loop 0x443188–0x443416; the step labels "0.1"–"0.8" and ... (names 0x4345df, M6, U6)
- [.199299] system 2, 23. End-of-turn order (answers T6): - Refuel coverage is worked out for every player (0x423210, Formulas 26). (names 0x423210, Formulas 26)
- [.201624] system 2, 23. End-of-turn order (answers T6): Unit placement checks (0x42351d, for each territory from the refresh at 0x4420a5), in order. ... (names 0x4227fb, 0x430b7a, 0x430dea)
- [.209066] system 2, 23. End-of-turn order (answers T6): Gathering materials, L-10 and L-11 (0x42a07a, 0x42a13c; "Collect Req. Res" 0x443935). Buildings are taken ... (names F12.3)
- [.241982] system 2, 23. End-of-turn order (answers T6): What the levels allow: at 1 or more the territory's owner (or its terrain, ... (names U4)
- [.214625] system 11, 25. Victory, elimination and surrender (answers V5, V6): F25.1 Surrender prompt (Exe, start-of-turn steps "0.7" 0x442929 and "0.8" 0x4428d6). Each player's home ... (names U1)
- [.628731] system 11, 25. Victory, elimination and surrender (answers V5, V6): Elimination in a network game (0x45318c, T8). A colony of player type 1, 2 ... (names U1)
- [.938308] system 11, 25. Victory, elimination and surrender (answers V5, V6): F25.5 The game’s end after a win or a defeat (Exe). The victory check ... (names U7)
- [.183219] system 10, 27. Mission effects: F27.1 Mission passes (Exe, 0x451365, called at 0x443373 and 0x4433ca). Missions are resolved in ... (names 0x422656, F12.3)
- [.183777] system 10, 27. Mission effects: F27.2 Repair (Exe, 0x4513f5). In the first pass, a unit on Repair loses all ... (names 0x42212f, 0x42228d)
- [.184701] system 10, 27. Mission effects: F27.4 Mechanical Sabotage (Exe, 0x451622, 0x4512c9, 0x45130a). It acts only in a territory owned ... (names 0x451067)
- [.435527] system 10, 27. Mission effects: F27.6 Second-pass missions in the code (Exe, 0x451365; caught check 0x4511dc with the risk ... (names 0x4227a4, 0x4227fb, 0x451067, U6)
- [.437846] system 10, 27. Mission effects: F27.7 Transfer (Exe, 0x451431; first pass; missions 13–19 are Transfer to the colony of ... (names 0x422318, Sea Transport)
- [.188461] system 5, 28. Riots and defections: F28.3 Defections (Exe, 0x4401ae, 0x440114). The roll is a random number below 100 against ... (names 0x422f48)
- [.422007] system 1, 29. Setup options from the code: - Start: launched with MPLAYER on the command line (0x442e1d), setup starts at state ... (names U1)
- [.422294] system 1, 29. Setup options from the code: - Start menu (dialog 8900, 0x43d264; buttons in F37.4). Opening it ends any tutorial ... (names U1)
- [.423684] system 1, 29. Setup options from the code: - Multi-Player Setup (dialog 8975, 0x43d43f): Start New Game or Join Game, over Network ... (names U1)
- [.729853] system 2, 30. Random-number generator: Sounds, music and battle playback draw from the first generator as follows. Every battle ... (names U9)
- [.740024] system 2, 30. Random-number generator: Animation scripts draw from the first generator too: in each animation step (0x421ac3, called ... (names U10)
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
- [.323992] system 12, 33. How the original computer players work: - Attack and Ghosts target (0x4506ff): the destination stays while it is the enemy's, ... (names 0x422f15, 0x422f48)
- [.324972] system 12, 33. How the original computer players work: - Attack and Ghosts act (0x450d1b, phase 1; Attack routes with flag 1, Ghosts ... (names Sea Transport)
- [.326108] system 12, 33. How the original computer players work: - Strike (0x4505c0): with no destination (+0x10 = 0) it does nothing, not even ... (names Sea Transport)
- [.332263] system 12, 33. How the original computer players work: - Spy (kind 6, phase 1, 0x41684e): only the first member counts; if it ... (names 0x422f48)
- [.334299] system 12, 33. How the original computer players work: - Colonize Cont. and Transport Units (kinds 4 and 5, phase 1, 0x41da1e; slot ... (names 0x4224a2, 0x422521, Sea Transport)
- [.336404] system 12, 33. How the original computer players work: - OwnSeas (kind 13, phase 2, 0x41eaf4): +0x18 = 0; the enemy is re-chosen ... (names Sea Transport)
- [.340062] system 12, 33. How the original computer players work: - Stack-limit destination (0x41c894(p, unit, counts), from 0x41c995): T = unit +0x38; category k ... (names 0x430b7a, 0x430dea)
- [.340478] system 12, 33. How the original computer players work: - Stack-limit production check (0x41c6c3(p, counts), after 0x41c995): every land territory T of p ... (names 0x430dea, 0x44575c)
- [.341202] system 12, 33. How the original computer players work: - Warhead launch site (0x41a076(p, target); from 0x41aad4 and wanted building 0x41b55b): R = ... (names 0x422f48)
- [.461704] system 12, 33. How the original computer players work: - Unit counts (0x41ffd9, in the same counts): each unit p sees (0x41ff97, F23.6) ... (names 0x422f48)
- [.322256] system 12, 33. How the original computer players work: - Upkeep (follow-up step; War's follow-up 0x41bbb3, after its staffing 0x4170ea, runs in this ... (names 0x412293, 0x430b7a, 0x430dea, Sea Transport)
- [.89978] system 2, 34. Turn order and ties between players: Human players have no order: all of them plan at the same time (0x4363d8-0x436406 ... (names 0x4345df, M6)
- [.92704] system 13, 36. Cursors: - Demolishing buildings (Exe; button 0x433abe, click 0x4339cd, building at a square 0x43392c; answers ... (names U8)
- [.393524] system 13, 37. Menus, keys and dialogs (answers GAP-20): Commands with a key or a toolbar button but no menu item: arrow keys ... (names U6)
- [.394230] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.2 Menu state (Exe; 0x444592, run by the main window for WM_INITMENU, 0x4452cb, when ... (names U3)
- [.394762] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.3 Help dialog (Exe; dialog 10300 "Deadlock Help", 0x43b9d9(parent, topic, entry), proc 0x43b971, display ... (names U6, Unit Orders)
- [.396294] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.4 Dialogs (Exe; 48 dialog templates; see dlglist.py). Templates and what opens them, where ... (names U6, Unit Orders)
- [.399531] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.6 Main window and toolbar (Exe; window classes 0x4408e1; main window proc 0x445199; toolbar ... (names U2)
- [.404628] system 13, 37. Menus, keys and dialogs (answers GAP-20): Advice buttons: Territory Morale → Colony Upkeep: Morale; Set Tax Rates → Interface: Taxes ... (names Unit Orders)
- [.406075] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.8 Command codes and unused commands (Exe). Ctrl+F1 (command 961, 0x444a4a) works only in ... (names 0x430b7a, 0x430dea, 0x44575c)
- [.407192] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.9 Dialog contents (Exe). Territory Morale (dialog 18300; View Territory Morale button 0x433884, proc ... (names U6)
- [.417751] system 13, 37. Menus, keys and dialogs (answers GAP-20): While the tutorial runs, actions not called for are refused and the current message ... (names U6, Unit Orders)
- [.845316] system 13, 37. Menus, keys and dialogs (answers GAP-20): Quirks: A refused opening of Unit Orders ends the box before it shows (EndDialog ... (names M6, U10, Unit Orders)
- [.848904] system 13, 37. Menus, keys and dialogs (answers GAP-20): From the code, with what was seen in play named: A building’s double-click in ... (names Unit Orders)
- [.466646] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.13 Mouse on the world map (Exe; map-area mouse messages in 0x425ebc: press 0x425a5b, ... (names 0x422f48, 0x434387, F12.3, M6)
- [.846200] system 13, 37. Menus, keys and dialogs (answers GAP-20): Quirks: Only a release inside the map-area window reaches the release routine 0x425e9b: the ... (names U3)
- [.93650] system 14, Sprite groups: The original stores all sprites in SPRITELG.DAT as 293 numbered groups (5,171 frames, 8-bit ... (names U10)
- [.93977] system 14, Buildings: Frame 0 of every building group is the whole building (Airport, group 22: 158 ... (names 0x498540)
- [.97683] system 14, Units - battle: 221–227 / Sea Transport (one group per race, race order) / 8 / Battle ... (names Sea Transport)
- [.99274] system 14, Units - battle: 289 / Sea Transport shots / 16 / Projectile/shot sprites fired by the Sea ... (names Sea Transport)
- [.101594] system 14, Effects: 104–110 / World-map settlement markers (one group per race, race order; entry 0x479950 + ... (names U4)
- [.101897] system 14, Effects: 134 / Small explosion / 30 / Watched battle: a destroyed infantry unit, Command ... (names Sea Transport)
- [.102217] system 14, Effects: 138 / Warhead/blast effect / 20 / Watched battle: a destroyed warhead (0x452bd7); also ... (names 0x498540)
- [.105909] system 14, Units: which images each unit uses: Battle sprite = group used in the battle view; add the owner's race for ... (names 0x498540)
- [.107033] system 14, Units: which images each unit uses: 12 / Sea Transport / 221–227 (by race) / 289 / 125–131 (by race) ... (names Sea Transport)
- [.124376] system 15, Battle sounds: A unit fires / One sound per unit type (sound number = unit type ... (names Sea Transport)
- [.125096] system 15, Battle sounds: Unit destroyed: infantry (Militia included), Sea Transport, Command Corps, Scout or Colonizer (0x452b50, by ... (names 0x422886, Sea Transport)
- [.175729] system 2, All actions are commands: Player actions: command types. The receiver (0x44717a) applies each command type as below. Types ... (names 0x422886, 0x44562e, 0x4456e2, 0x44572c)
- [.176542] system 2, All actions are commands: 17 / Set a unit's battle order, mission, retreat setting or fourth field / ... (names 0x446356, U10)
- [.176631] system 2, All actions are commands: 18 / Rename a unit / 0x4463b1 / U10 (names 0x4463b1, U10)
- [.176666] system 2, All actions are commands: 19 / Move a unit / 0x44562e → 0x422886 / M5 (names 0x422886, 0x44562e, M5)
- [.176709] system 2, All actions are commands: 20 / Disband a unit / 0x44572c → 0x4227a4 / U6 (names 0x4227a4, 0x44572c, U6)
- [.247584] system 13, Event messages: - Advisor video: a shown message plays its advisor video 3 times in 5 ... (names U7)
- [.138632] system 0, Data tables in the exe: 0x498798 / Unit cost table, same layout, unit 0–24 (the Colonizer's wood is in ... (names 0x498798)
- [.119788] system 0, Data tables in the exe: 0x498540 / Unit table, 24-byte records, unit 0–24. Bytes 0–3 name; 4–5 battle sprite ... (names 0x498540, Sea Transport)
- [.545481] system 0, Data tables in the exe: 0x4a1054–0x4a1a97 / String pointer block (rewrite data strings.json, string_pointers; session 76): 657 dword slots ... (names 0x4a1834, 0x4a1860)
- [.548177] system 0, Data tables in the exe: 0x476fa0, 0x476fe0, 0x477270, 0x477960, 0x47af84, 0x4aec58, 0x4aeca8, 0x4aef90, 0x480908 / Small string pointer tables ... (names 0x4aeca8)
- [.205019] system 0, Developer labels in the code: The settings dump written to DEBUG.TXT at the start of a game (0x43018d, main ... (names U10)
- [.122059] system 16, Original file formats: - Palette: built at run time as 256 colors in the table at 0x4afbf0 ... (names U10)
- [.959873] system 16, What a saved game does not hold: Continent links: continents next to each continent (+0x8) and two steps away (+0xc) / ... (names Sea Transport)
- [.967447] system 16, What a saved game does not hold: Destination of every unit (+0x44) / Set to 0 (0x437d98): moves over several turns ... (names M6)
- [.507689] system 16, Game header (block 2): 0x20 / 16 / 0x571da4 / Serial counters / 8 words, 0x2000 + 0x800 ... (names F12.3)
- [.513146] system 16, Territories (block 11): 0x1C / 4 / Flags / 0x4 barred for landing or launching, 0x10 ancient ... (names 0x4229fb)
- [.569331] system 16, Territories (block 11): 0x24 / 2 / Picker value / Written only by the debug territory displays ... (names U4)
- [.569931] system 16, Territories (block 11): 0x36 / 1 / Unhappy icons / Stored by step 7 from 0x440114 (0x442089, ... (names U5)
- [.516440] system 16, Buildings (block 9): 0x00 / 2 / Number / Serial number from the owner's counter (Formulas 23, ... (names F12.3)
- [.519609] system 16, Units (block 10): The writer 0x437be7 counts the records in use (type byte +0x6 not 0) of ... (names 0x422191, 0x422656, F12.3, M6)
- [.520806] system 16, Units (block 10): 0x00 / 2 / Number / Serial number from the owner's counter (game header ... (names F12.3)
- [.521287] system 16, Units (block 10): 0x0A / 1 / Move points left / The unit's move points left, not ... (names F12.1)
- [.521402] system 16, Units (block 10): 0x0B / 25 / Name / Text, '%s %s #%d' at creation (race adjective, ... (names 0x422656, U10, Unit Orders)
- [.521534] system 16, Units (block 10): 0x24 / 1 / Order / Standing order from Unit Orders (U10) (names U10, Unit Orders)
- [.522119] system 16, Units (block 10): 0x38 / 4 / Start territory / Where the unit started the turn (F12.1) (names F12.1)
- [.522187] system 16, Units (block 10): 0x3C / 4 / Territory / The territory whose list holds the unit (0x422383, ... (names 0x422318)
- [.522362] system 16, Units (block 10): 0x44 / 4 / Destination / Territory pointer (M6); saved as an address, 0 ... (names M6)
- [.522446] system 16, Units (block 10): 0x48 / 12 / Cargo / 3 unit pointers, a transport's places (F12.2; saved ... (names F12.2)
- [.524393] system 16, Computer players (block 12): 0x1C / 4 / Value / By kind: Transport Units (kind 5), the number ... (names Sea Transport)
- [.525338] system 16, Small blocks (1, 3, 5, 6, 7, 8): Id block (1): 0x7A bytes built on the stack by 0x4373dc and checked by ... (names U1)
- [.529233] system 16, Territory squares: 0x19 / 1 / Remembered race / Building race byte +6, from the same ... (names U5)
- [mghqw6rscwp.1427] system 13, U1 Screen flow: U1.1 Startup (once per run). (names U1)
- [mghqw6rscwp.1457] system 13, U1 Screen flow: - Main window, menu 100 and accelerators 400 are created (call 9, 0x440ce2); the ... (names U2)
- [mghqw6rscwp.2356] system 13, U1 Screen flow: U1.2 Start menu and setup (each game). The setup chain of F29.3 (0x43de1c): start ... (names U1, U6)
- [mghqw6rscwp.229914] system 13, U1 Screen flow: Setup states and launch words (session 87; not a rule; F29.3). Setup (0x43de1c) loops ... (names U6)
- [mghqw6rscwp.192186] system 13, U1 Screen flow: Loading a saved game (session 57). The load command (0x4387fc: File menu 120 and ... (names U4, U6)
- [mghqw6rscwp.150351] system 13, U1 Screen flow: Waiting for Game (0x43cc73; not a rule; session 50). Opened on a joining computer ... (names U3)
- [mghqw6rscwp.2781] system 13, U1 Screen flow: U1.3 New-game screens (0x441680, main-routine call 23), in this order. (names U1)
- [mghqw6rscwp.3151] system 13, U1 Screen flow: U1.4 Each turn, as the player sees it. (names U1)
- [mghqw6rscwp.3804] system 13, U1 Screen flow: U1.5 After a game. DEADLOCK.PRF is written (0x43d049) and the game is closed (0x440fac(1); ... (names U1, U2)
- [mghqw6rscwp.124966] system 13, U1 Screen flow: Program exit (0x441073, main routine call 70; closed in session 43, U13). In order: ... (names U1, U6)
- [mghqw6rscwp.153491] system 13, U2 Main window: Child windows (0x442586; not a rule; session 51). When play begins, for a new ... (names U1, U9)
- [mghqw6rscwp.183129] system 13, U2 Main window: Map-area window (class XenoBackground, proc 0x425ebc; not a rule; session 56). Like the picture ... (names U4, U9)
- [mghqw6rscwp.156676] system 13, U2 Main window: Toolbar messages (proc 0x44c61f; not a rule; session 52). While the program is busy ... (names U2)
- [mghqw6rscwp.155303] system 13, U2 Main window: Main window messages (proc 0x445199; not a rule; session 51). Create (0x444374): the game ... (names U3)
- [mghqw6rscwp.44913] system 13, U2 Main window: U2.1 Screen-size modes. Two sizes, chosen from the screen width (0x4dd8ec, GetSystemMetrics) just before ... (names U2)
- [mghqw6rscwp.45250] system 13, U2 Main window: The stats bar uses its own test at 0x424d4c: wider than 1,000 px (strictly) ... (names U2)
- [mghqw6rscwp.45443] system 13, U2 Main window: U2.2 Toolbar records (Exe; lists 0x480c84 world, 0x4810a4 settlement, 0x4814f4 battle, picked by view ... (names U2)
- [mghqw6rscwp.48092] system 13, U2 Main window: U2.3 Toolbar layout and drawing (0x44bf9e, run on every change). With H the toolbar ... (names U2)
- [mghqw6rscwp.48528] system 13, U2 Main window: - A button: an outline (0x44bde4: palette 0, not clipped, with its four corner ... (names U2)
- [mghqw6rscwp.49338] system 13, U2 Main window: - A button shows pressed (flag 1) while the pointer is over it and ... (names U2)
- [mghqw6rscwp.119302] system 14, U2 Main window: Framed panel 0x439fda(x, y, w, h, inside) (closed in session 43; U13): a one-pixel ... (names U2)
- [mghqw6rscwp.138819] system 13, U2 Main window: Dialog item helpers (session 49). Percent bar 0x43a79a(dc, rect, color, percent, text): two one-pixel ... (names U10, U3, U6)
- [mghqw6rscwp.154073] system 13, U2 Main window: Dialog placement and default button (session 51). Most dialogs are placed by 0x441339: x ... (names U6)
- [mghqw6rscwp.138268] system 14, U2 Main window: Line helpers (session 49). 0x43a48b(x, y, length, color) and 0x43a4f8 (vertical) are the clipped ... (names U4, U5, U9)
- [mghqw6rscwp.49426] system 13, U2 Main window: U2.4 Stats bar (layout 0x424d2f; screen parts 0x477ed4, 32 bytes each: on flag, framed ... (names U2)
- [mghqw6rscwp.50025] system 13, U2 Main window: Part 0, World Map, is the rest of the map area. The satellite map ... (names U3)
- [mghqw6rscwp.179761] system 13, U2 Main window: Morale part (part 2, 0x4245b5; not a rule; session 56). Nothing is drawn while ... (names U2)
- [mghqw6rscwp.312590] system 13, U2 Main window: Research part (part 3, 0x4242c8; not a rule). Nothing is drawn while 0x47faf0 is ... (names U10, U2)
- [mghqw6rscwp.4398] system 13, U3 Menus, keys and mouse: U3.1 Menu bar, top to bottom. An underlined letter is shown here after &; ... (names U3)
- [mghqw6rscwp.5962] system 13, U3 Menus, keys and mouse: U3.2 Keys (accelerator table 400). (names U3)
- [mghqw6rscwp.241078] system 13, U3 Menus, keys and mouse: Window procedures, keys and the mouse (session 89; menus_keys.json window_procedures). The exe has eleven ... (names U6)
- [mghqw6rscwp.246032] system 13, U3 Menus, keys and mouse: Key state and the message pump (session 89; menus_keys.json key_state and message_pump). The exe ... (names 0x434387, M6, U10, U3)
- [mghqw6rscwp.134699] system 13, U3 Menus, keys and mouse: U3.3 Picture on the pointer (record 0x4d1e20, 40 bytes; session 49). (names U3)
- [mghqw6rscwp.134768] system 13, U3 Menus, keys and mouse: A pick-up on the map (F37.13: colonists, a resource, a unit, Demolish, and the ... (names U5)
- [mghqw6rscwp.58226] system 13, U4 World map view: The world view (view 0, 0x47fa9c) fills the map area left of the stats ... (names U2)
- [mghqw6rscwp.58731] system 13, U4 World map view: U4.1 View size, scrolling and centering. (names U4)
- [mghqw6rscwp.58772] system 13, U4 World map view: - View size (world view: top-down 0x431e61, isometric 0x43317b; settlement view 0x44b0d5, U5.1; session ... (names U5)
- [mghqw6rscwp.59435] system 13, U4 World map view: - Centering (0x43532a, world view only): the origin is set so that a cell ... (names U1, U4)
- [mghqw6rscwp.60127] system 13, U4 World map view: U4.2 Top-down view (0x431c82). Square cells, 32 × 32. (names U4)
- [mghqw6rscwp.60322] system 13, U4 World map view: - For each visible cell, in order: the inner 30 × 30 made two ... (names U4)
- [mghqw6rscwp.61214] system 13, U4 World map view: - Then for each territory in use (cell count +0x7e not 0, not an ... (names U4)
- [mghqw6rscwp.61406] system 13, U4 World map view: U4.3 Isometric view (0x432dfc). Cell (x, y) is a diamond 64 wide and 32 ... (names U4)
- [mghqw6rscwp.204546] system 13, U4 World map view: - Pass order (0x432dfc; session 64). On surface 1 the view rectangle (stats-bar record ... (names U4)
- [mghqw6rscwp.124263] system 13, U4 World map view: - The diamond routines (0x432064 plain, 0x432622 highlighted; closed in session 43, U13) walk ... (names U4, U9)
- [mghqw6rscwp.62103] system 13, U4 World map view: - Then the same overlays as the top-down view (U4.4), placed at the isometric ... (names U4)
- [mghqw6rscwp.62235] system 13, U4 World map view: U4.4 Territory overlays (both views). Each is placed from a cell of the territory's ... (names U4)
- [mghqw6rscwp.62977] system 13, U4 World map view: - Units (0x43122f, units mode): one icon per unit shown in the territory, invaders ... (names F12.2)
- [mghqw6rscwp.201727] system 13, U4 World map view: - Unit icon details (session 64). Counting (0x430f04, over the unit array in order): ... (names 0x430b7a, 0x430dea, Sea Transport)
- [mghqw6rscwp.111313] system 13, U4 World map view: U4.5 Overview map (0x44b794(x, y, scale, mode, backdrop); not a rule). It draws every ... (names U4)
- [mghqw6rscwp.147337] system 14, U4.6 World picture: - Shading (0x43ea14; bar 0–100% by pixel row). Row by row, each row from ... (names U2)
- [mghqw6rscwp.148900] system 14, U4.6 World picture: - Packing (0x43f039; skipped after Cancel). The heights become bytes 0–31 (height × 127 ... (names U1, U4, U9)
- [mghqw6rscwp.64955] system 13, U5 Settlement view: U5.1 Layout. Squares are diamonds 100 wide and 50 high: square (i, j) is ... (names U4, U5, U9)
- [mghqw6rscwp.199579] system 13, U5 Settlement view: Opening and size (0x44b0d5(stats bar flag 0x47faf0, cell x, y); session 64). It runs ... (names U2, U4, U5)
- [mghqw6rscwp.65542] system 13, U5 Settlement view: U5.2 Drawing order (0x44a66f). Squares are drawn back to front by diagonal, square index ... (names U5)
- [mghqw6rscwp.65791] system 13, U5 Settlement view: - Ground: the road piece of each square (0x449e13, group 012, frame (links & ... (names U10)
- [mghqw6rscwp.65996] system 13, U5 Settlement view: - Square by square: the moving sprites of list 0x4bce88 up to a depth ... (names U4)
- [mghqw6rscwp.207135] system 13, U5 Settlement view: - Both passes in full (0x44a66f; session 64). Nothing is drawn without the settlement ... (names U5)
- [mghqw6rscwp.66395] system 13, U5 Settlement view: - The buildings' colonist icons (0x44ac60, U5.4) are not a step of this routine: ... (names U5)
- [mghqw6rscwp.104197] system 14, U5 Settlement view: Animation tick (0x436220; called on the game timer path 0x425801 while 0x4bf68c is set ... (names U9)
- [mghqw6rscwp.66449] system 13, U5 Settlement view: U5.3 Flat buildings (Show Flat Buildings, F, 412; 0x480b10, start 0; toggled by 0x44aea1 ... (names U5)
- [mghqw6rscwp.66930] system 13, U5 Settlement view: U5.4 Colonist icons (0x44ac60, 0x44ab43; P5). Per building: its workers (+0x18), then for Housing ... (names U5)
- [mghqw6rscwp.274626] system 14, U5 Settlement view: What the settlement sprites' scripts show (session 95; rewrite data sprite_groups.json, animation scripts; U10.1). ... (names U10)
- [mghqw6rscwp.67250] system 13, U5 Settlement view: U5.5 Mouse and placement (map part only; press 0x433e99, double-click 0x434052). (names U5)
- [mghqw6rscwp.67602] system 13, U5 Settlement view: - Moving colonists (seen level 4): a press on a building with workers picks ... (names U10)
- [mghqw6rscwp.67903] system 13, U5 Settlement view: - Placing a building: Start Construction (toolbar id 12) opens Select Building 12800 (U6); ... (names U6)
- [mghqw6rscwp.68387] system 13, U5 Settlement view: - Double-click on the player's own building: Building Production 12500 or 12600 once all ... (names U6)
- [mghqw6rscwp.234210] system 13, U6 Dialogs: Dialogs that Windows draws (session 87; dialogs.json opening.system_dialogs; rules spec F37.4). Two kinds of ... (names U8)
- [mghqw6rscwp.365698] system 13, U6.1 Setup dialogs: Pick prompt (0x45c6c7, at the init 0x45c91e and each time the turn to pick ... (names U1)
- [mghqw6rscwp.16394] system 13, U6.2 In-game dialogs: 10400 3 Button Dialog (message box with three buttons, 0x45a5fc, proc 0x45a575, U8.1; uses ... (names U1, U6, U8)
- [mghqw6rscwp.226332] system 13, U6.2 In-game dialogs: Construction-site box (template 10400, proc 0x45b64b, opened by the building orders 0x433f8f at 0x43402c ... (names U10)
- [mghqw6rscwp.18638] system 13, U6.2 In-game dialogs: 18400 Deadlock Sales Pitch (limited version at startup, U1; 0x440f71, proc 0x440e56) — 278 ... (names U1)
- [mghqw6rscwp.24941] system 13, U6.3 Colony management dialogs: 12900 Unit Orders (world-map double-click 0x434fc5, also opened by the Statistics double-click 0x4584b5, call ... (names 0x4a1834, 0x4a1860, Unit Orders)
- [mghqw6rscwp.117720] system 13, U6.3 Colony management dialogs: - 0x20000000 building: icon from group 001 (list 0x4844dc, 0x4589ac-0x4589b1) by building table byte ... (names U10)
- [mghqw6rscwp.118248] system 13, U6.3 Colony management dialogs: - 0x04000000 technologies (byte 1, and the low byte when non-zero): their names, one ... (names U10)
- [mghqw6rscwp.118573] system 13, U6.3 Colony management dialogs: - 0x10000000 unit (low word = unit id, 0x4454cd): icon 0x430b24(owner, type); own unit: ... (names 0x4a1834, 0x4aeca8)
- [mghqw6rscwp.29026] system 13, U6.3 Colony management dialogs: 13700 Global Production (command 351, 0x43366e, which nothing sends, so the dialog never opens ... (names U3)
- [mghqw6rscwp.32089] system 13, U6.3 Colony management dialogs: 14200 Budget Allocation (command 352, 0x43362a, which nothing sends, so the dialog never opens ... (names U3)
- [mghqw6rscwp.68769] system 13, U6.5 Network dialogs: Behavior (0x45b0fc): Play on TEN (15) and Play on Mplayer (16) are disabled when ... (names U1)
- [mghqw6rscwp.168068] system 13, U6.5 Network dialogs: Waiting for More Players box (template 10400, modal, proc 0x45a6cc; not a rule except ... (names U8)
- [mghqw6rscwp.79324] system 13, U6.5 Network dialogs: Behavior (proc 0x410074; modeless, handle 0x4d2d10; T8): it shows the progress of sending a ... (names U6)
- [mghqw6rscwp.102667] system 13, U6.5 Network dialogs: Re-synching Machines box (network games only; 0x44236c, proc 0x44214a; rules F23.2). While a machine ... (names U8)
- [mghqw6rscwp.250640] system 13, U6.6 Debug and unused dialogs: How the code is read (session 90; menus_keys.json command_codes; the rule is F37.8). The ... (names U4, U8)
- [mghqw6rscwp.50472] system 13, U7 Reports and logs: Four reports open from the toolbar (U2.2), the Reports menu (U3.1) and keys F2–F5; ... (names U2, U3, U6)
- [mghqw6rscwp.50764] system 13, U7 Reports and logs: Combat Report / 0x4357dc (F2) / 9875 retitled as the territory picker, proc 0x457f11; ... (names U2)
- [mghqw6rscwp.51256] system 13, U7 Reports and logs: Events Report / 0x4371e8 (F5) / 10100, proc 0x458f68 / U7.1 (names U7)
- [mghqw6rscwp.51315] system 13, U7 Reports and logs: Current Events / 0x43727e, each turn (U1.4); also from the battle-report handler 0x436aaf with ... (names U1, U7)
- [mghqw6rscwp.381485] system 13, U7 Reports and logs: Statistics double-click (0x4584b5, from a double-click notification of list 6, 0x458617; rules spec F37.9). ... (names Unit Orders)
- [mghqw6rscwp.51403] system 13, U7 Reports and logs: U7.1 Event Log (dialog 10100). With an empty log, a message box opens instead: ... (names U7)
- [mghqw6rscwp.52198] system 13, U7 Reports and logs: U7.2 Current Events (dialog 10150, one message at a time): (names U7)
- [mghqw6rscwp.53695] system 13, U8 Messages, advisors and help: U8.1 Message boxes (0x45a5fc(title, text, buttons, help, picture); proc 0x45a575). Every game message box ... (names U6, U8)
- [mghqw6rscwp.54300] system 13, U8 Messages, advisors and help: - Buttons value bits, in order: 1 Advice (result 9), 2 Cancel (2), 4 ... (names U8)
- [mghqw6rscwp.55780] system 13, U8 Messages, advisors and help: U8.2 Event pictures and advisor video. Each event message has a picture and an ... (names U7, U8)
- [mghqw6rscwp.56299] system 13, U8 Messages, advisors and help: U8.3 Help. Three ways in, all ending in the Deadlock Help dialog (10300, F37.3: ... (names U8)
- [mghqw6rscwp.56418] system 13, U8 Messages, advisors and help: - Balloon help (F37.10): a balloon opens beside the cursor after it rests for ... (names U2)
- [mghqw6rscwp.56564] system 13, U8 Messages, advisors and help: - Right-click help (F37.7): on the map area, the stats bar parts (U2.4) and ... (names U2)
- [mghqw6rscwp.80891] system 13, U9 Battle screen: The battle view (view 2, 0x47fa9c) replays one battle of this turn's list (F21, ... (names U2, U5, U7)
- [mghqw6rscwp.81356] system 13, U9 Battle screen: U9.1 Entering (0x452e86, with a battle record of list 0x4d03c4; a record of 0 ... (names U9)
- [mghqw6rscwp.82004] system 13, U9 Battle screen: - The replay flag 0x478f44 is set, the field is set up from the ... (names U2)
- [mghqw6rscwp.82270] system 13, U9 Battle screen: - The window is laid out again (0x4253ce), which builds the field (U9.2); the ... (names U9)
- [mghqw6rscwp.82431] system 13, U9 Battle screen: U9.2 The field (0x44b346, called by the window layout 0x424d2f while the view is ... (names U9)
- [mghqw6rscwp.82688] system 13, U9 Battle screen: - Size: a fixed 600 × 400 picture (0x44b01c; less if the picture buffer ... (names U5, U9)
- [mghqw6rscwp.83271] system 13, U9 Battle screen: - Ground (0x44aed7): the picture is drawn from the world picture around the territory's ... (names U4, U5)
- [mghqw6rscwp.84315] system 13, U9 Battle screen: U9.3 Playback (0x452f95, run on each tick of the map-area window's 66 ms timer ... (names U9)
- [mghqw6rscwp.84773] system 13, U9 Battle screen: - Every sprite takes one animation step (0x421ac3(1)), the field is drawn with the ... (names U5)
- [mghqw6rscwp.331380] system 13, U9 Battle screen: Road traffic depth (0x451e85, after every placing and every move of a road walker, ... (names U5)
- [mghqw6rscwp.212089] system 13, U9 Battle screen: Battle sprite placement (0x4521dc(warrior, ticks); from the battle moves 0x42e706–0x42e964 and the start 0x452dd0; ... (names U5)
- [mghqw6rscwp.85465] system 13, U9 Battle screen: U9.4 Toolbar buttons on screen (rules in F37.6). (names U9)
- [mghqw6rscwp.85515] system 13, U9 Battle screen: - Replay Battle (0x452ff6): Exit, then Entering again with the same record (U9.1), so ... (names U9)
- [mghqw6rscwp.85639] system 13, U9 Battle screen: - End Battle (0x453013): runs the remaining ticks with nothing drawn until the end ... (names U9)
- [mghqw6rscwp.86176] system 13, U9 Battle screen: - Exit Battle Report (0x452f5a): stops the Juggernaut engine loops (0x4529e9), clears the replay ... (names U2)
- [mghqw6rscwp.86462] system 13, U9 Battle screen: U9.5 Picture buffer (0x44af6c, when play begins, 0x4427b4: the start of play 0x44279a takes ... (names U9)
- [mghqw6rscwp.87525] system 14, U10 Art by screen: U10.1 How the code finds a picture. Every group has a 12-byte entry in ... (names U10)
- [mghqw6rscwp.261956] system 14, U10 Art by screen: 0x481a5c / group 010 / 7 / 13 × 11 / Satellite Map race ... (names U4)
- [mghqw6rscwp.88183] system 14, U10 Art by screen: 0x483fcc / group 017 / 22 / 32 × 32 / Small event pictures: ... (names U7)
- [mghqw6rscwp.88263] system 14, U10 Art by screen: 0x48423c / group 007 / 9 / 148 × 148 / Advisor still when ... (names U8)
- [mghqw6rscwp.260925] system 14, U10 Art by screen: 0x484c6c / the list above / 7 / 200 × 248 / Race still ... (names U6)
- [mghqw6rscwp.104819] system 14, U10 Art by screen: Bitmap text (0x44f70c–0x44fbc1). Two fonts are cut from sprite frames at startup (0x43be88, the ... (names U2, U4)
- [mghqw6rscwp.252206] system 14, U10 Art by screen: Color tables in the exe (session 92; rewrite data palette.csv lists every color, every ... (names U2)
- [mghqw6rscwp.136242] system 14, U10 Art by screen: Drawing surfaces (session 49). The game draws into 8-bit WinG bitmaps. WING32.DLL is loaded ... (names U1, U4)
- [mghqw6rscwp.143006] system 14, U10 Art by screen: Still screens (session 49). 0x43ca91(frames, palette table, ms, text; the text, when given, is ... (names U1)
- [mghqw6rscwp.88621] system 14, U10 Art by screen: U10.2 Main window (U2). (names U10, U2)
- [mghqw6rscwp.88679] system 14, U10 Art by screen: Toolbar button icons, bar 32 high / 004 (0x48368c), 22 × 22 / toolbar ... (names U2)
- [mghqw6rscwp.88767] system 14, U10 Art by screen: Toolbar button icons, larger bar / 005 (0x48188c), 30 × 30 / toolbar record ... (names U2)
- [mghqw6rscwp.88854] system 14, U10 Art by screen: Disabled button overlay / 003 frame 0 (picture pointer 0x484314): the hatch tile / ... (names U2)
- [mghqw6rscwp.88945] system 14, U10 Art by screen: Turn countdown digits / 011 (0x48353c) / 0–9; 10–19 under 10 seconds / U2.2, ... (names U2)
- [mghqw6rscwp.89024] system 14, U10 Art by screen: Amount arrows 53 and 63 in Trading Materials 13050; minus 53-57 and plus 63-67 ... (names U6)
- [mghqw6rscwp.89089] system 14, U10 Art by screen: U10.3 World map view (U4). The map ground is the world picture (U4.6), not ... (names U10, U4)
- [mghqw6rscwp.89208] system 14, U10 Art by screen: Roads between own territories / 013 / by the cell's road links and road ... (names U4)
- [mghqw6rscwp.89296] system 14, U10 Art by screen: Building icons on a territory / 019 (entry 0x479554) / 0 Shipyard or Hydroport, ... (names U4)
- [mghqw6rscwp.89447] system 14, U10 Art by screen: Crop plague over the Food slot (territory flag 0x40); plague over the settlement marker’s ... (names U4)
- [mghqw6rscwp.89501] system 14, U10 Art by screen: Unit icons / 118–124 (foot units) or 125–131 (other units) + race; 132 warheads ... (names U4)
- [mghqw6rscwp.89630] system 14, U10 Art by screen: Rank badge / 017 (entry 0x47953c) / rank − 1 (ranks 1 and 2) ... (names U4)
- [mghqw6rscwp.89705] system 14, U10 Art by screen: Stockpile icons / 008 (0x48276c) / Food 2, Energy 1, Wood 0, Iron 9, ... (names U4)
- [mghqw6rscwp.89849] system 14, U10 Art by screen: Settlement marker / F23.6 (its paragraph What the levels allow) and the rules spec ... (names U4)
- [mghqw6rscwp.89908] system 14, U10 Art by screen: Pointer while moving colonists / 086 + race (entry 0x479878) / — / U5.5 (names U5)
- [mghqw6rscwp.89979] system 14, U10 Art by screen: U10.4 Settlement view (U5). The ground is the settlement picture (U5.1). (names U10, U5)
- [mghqw6rscwp.90086] system 14, U10 Art by screen: Road pieces / 012 / by the square's road links / U5.2, W4 (names U5)
- [mghqw6rscwp.90143] system 14, U10 Art by screen: Rough squares (type 1), ground pass / 101 / 2–3 on territory terrain 0, ... (names U5)
- [mghqw6rscwp.90264] system 14, U10 Art by screen: Rocky squares (type 4), ground pass / 101 / 8–11 / U5.2 (names U5)
- [mghqw6rscwp.90319] system 14, U10 Art by screen: Lightly wooded squares (type 2), with the buildings / 102 / 0–1, or 2–3 ... (names U5)
- [mghqw6rscwp.90430] system 14, U10 Art by screen: Densely wooded squares (type 3), with the buildings / 102 / 4–5, or 6–7 ... (names U5)
- [mghqw6rscwp.90541] system 14, U10 Art by screen: Bonus square icon / 008 through table 0x480be4 / food 2, energy 1, wood ... (names U5)
- [mghqw6rscwp.90641] system 14, U10 Art by screen: Building / 022–085 (building table; per race for housing, Art Complex and City Center) ... (names U5)
- [mghqw6rscwp.90753] system 14, U10 Art by screen: Flat building / 002 / 0 one square, 1 two squares wide / U5.3 (names U5)
- [mghqw6rscwp.90814] system 14, U10 Art by screen: Colonist figures / 086–092 (086 + race) / state 1 = unhappy / U5.4 (names U5)
- [mghqw6rscwp.90880] system 14, U10 Art by screen: Demolish pointer / 016 (entry 0x479530) / 0 / U5.5 (names U5)
- [mghqw6rscwp.90930] system 14, U10 Art by screen: Building portraits and icons in the panels / 000, 001 / building table byte ... (names U6)
- [mghqw6rscwp.91050] system 14, U10 Art by screen: Rough and rocky decals and the trees take a per-square variant (territory +0x1a plus ... (names U10)
- [mghqw6rscwp.91309] system 14, U10 Art by screen: U10.5 Battle screen (U9). The field uses the settlement passes of U10.4. Loaded for ... (names U10, U9)
- [mghqw6rscwp.91816] system 14, U10 Art by screen: U10.6 Dialog pictures (U6, U8). Owner-drawn picture controls and message boxes show a 64 ... (names U10, U3, U6, U8)
- [mghqw6rscwp.92087] system 14, U10 Art by screen: 3 / 0x481b0c / Multi-Player Setup 8975 (and 22 other sites) / U6.5 (names U6)
- [mghqw6rscwp.92153] system 14, U10 Art by screen: 5 / 0x481b2c / Deadlock Sales Pitch 18400 (and 5 other sites) / U6.2 (names U6)
- [mghqw6rscwp.92221] system 14, U10 Art by screen: 9 / 0x481b6c / Oolan's Advice box from Transfer Materials (and 24 other sites) ... (names U6)
- [mghqw6rscwp.92306] system 14, U10 Art by screen: 14 / 0x481bbc / Transfer Materials 14100 (and 7 other sites) / U6.3 (names U6)
- [mghqw6rscwp.92373] system 14, U10 Art by screen: 15 / 0x481bcc / Trading Materials 13050; the square information box (0x433e75) / U6.3, ... (names U5, U6)
- [mghqw6rscwp.92464] system 14, U10 Art by screen: 19 / 0x481c0c / About Deadlock 10000 (its only site) / U6.2 (names U6)
- [mghqw6rscwp.92523] system 14, U10 Art by screen: Frames 0–5 show a computer, an exclamation mark, an hourglass, screens, a question mark ... (names U10)
- [mghqw6rscwp.95330] system 15, U11 Sound and video cues: A video is playing (movie window 0x4a75fc or advisor box 0x4a75f8) / Every playing ... (names U8)
- [mghqw6rscwp.95599] system 15, U11 Sound and video cues: The game window loses focus / The same pause, reason 2; on reactivation the ... (names U2)
- [mghqw6rscwp.95749] system 15, U11 Sound and video cues: Mplayer voice chat (MPLAYER launch, 0x4b4cac, and a digital driver opened: Mpsound.dll is loaded, ... (names U3)
- [mghqw6rscwp.96064] system 15, U11 Sound and video cues: Video Playback On is off / The advisor box shows the advisor's still (0x4546ad) ... (names U10)
- [mghqw6rscwp.101433] system 15, U11 Sound and video cues: The main window is minimized (0x48005c = 1, set by the size handler 0x44455b) ... (names U2)
- [mghqw6rscwp.96723] system 15, U11 Sound and video cues: Title and start menus / Title (mode 1): TITLE1–4 / 0x44f579 at start-up after ... (names U1)
- [mghqw6rscwp.96835] system 15, U11 Sound and video cues: Select Your Race / none (music stopped first) / 0x44f592 at 0x4417a5 / U1.3 (names U1)
- [mghqw6rscwp.96910] system 15, U11 Sound and video cues: World map, settlement view, dialogs / Race theme (mode 2) / 0x44f52c when a ... (names U1)
- [mghqw6rscwp.97067] system 15, U11 Sound and video cues: Battle screen / Combat (mode 3): COMBAT1–3 / 0x44f557 at battle start (0x452f4a), so ... (names U9)
- [mghqw6rscwp.97154] system 15, U11 Sound and video cues: Program exit / stopped / 0x44f592 at 0x440fd0 / U1.5 (names U1)
- [mghqw6rscwp.97594] system 15, U11 Sound and video cues: Settlement view / Laser, Energy or Anti Matter Defense test-fires in its idle animation ... (names U5)
- [mghqw6rscwp.97776] system 15, U11 Sound and video cues: Settlement view / View left (world view, battle) / Ambience slots stopped / 0x44f3c6 ... (names U9)
- [mghqw6rscwp.97888] system 15, U11 Sound and video cues: World map / any / none / — / U4 (names U4)
- [mghqw6rscwp.97918] system 15, U11 Sound and video cues: Battle / Battle starts / Battle cries 36–45 (one per Berserk unit) / 0x452815 ... (names U9)
- [mghqw6rscwp.98019] system 15, U11 Sound and video cues: Battle / A unit fires / Unit type − 1 (sounds 0–23) / 0x45232f ... (names U9)
- [mghqw6rscwp.98098] system 15, U11 Sound and video cues: Battle / Mind Blast / Mind Control cast / 32 mindblas / 33 mindcons ... (names U9)
- [mghqw6rscwp.98824] system 15, U11 Sound and video cues: Battle / Battle report closed / Juggernaut loops stopped / 0x4529e9 from 0x452f5a / ... (names U9)
- [mghqw6rscwp.99068] system 15, U11 Sound and video cues: Start-up / Program start / MISC INTRO1, then INTRO2 (L or H by Use ... (names U1)
- [mghqw6rscwp.99198] system 15, U11 Sound and video cues: Select Your Race (9800) / A race button is chosen / RACE_CH … RACE_UV ... (names U6)
- [mghqw6rscwp.99368] system 15, U11 Sound and video cues: Approaching Gallius IV (9850) / World built for a new game (0x439737) or a ... (names U10, U6)
- [mghqw6rscwp.99637] system 15, U11 Sound and video cues: Main window / Orders step of turn 1 / Race advisor STAR greeting, pop-up ... (names U1)
- [mghqw6rscwp.99726] system 15, U11 Sound and video cues: Current Events / Each message shown / Race advisor clip of the message's situation ... (names U8)
- [mghqw6rscwp.99871] system 15, U11 Sound and video cues: Research (10250) / Opened by the player / any notification of list 6 / ... (names U6)
- [mghqw6rscwp.100029] system 15, U11 Sound and video cues: Research / Opened from messages 46, 47, 60, 65 or a Skirineen purchase / ... (names U6)
- [mghqw6rscwp.100161] system 15, U11 Sound and video cues: Black market (13000), its Skirineen technology dialog (10250) and Purchase Arms / Opened, purchases, ... (names U6)
- [mghqw6rscwp.100358] system 15, U11 Sound and video cues: Deadlock Help / Advice (10300) / Topic opened; help screen from the Help toolbar ... (names U8)
- [mghqw6rscwp.100593] system 15, U11 Sound and video cues: Diplomacy message received / Insult, Threaten, Brag, Complain, Custom / Sender's race, situations 35–39 ... (names U6)
- [mghqw6rscwp.100968] system 15, U11 Sound and video cues: End of game / Messages 92–94, surrender accepted / Victory (33) or defeat (34) ... (names U1)
- [mghqw6rscwp.101069] system 15, U11 Sound and video cues: Show Video (10510, TOUCHE) / Show Video clicked / The selected clip of the ... (names U6)
- [mghqw6rscwp.101182] system 15, U11 Sound and video cues: Minimized window and movie captions (closed in session 41; U13). The main window's size ... (names U10)
- [mghqw6rscwp.126812] system 13, U12 Screenshots: Captures of the running game (DEADLOCK.exe v1.31, GOG) taken with computer use on 2026-12-03 ... (names U10, Unit Orders)
- [mghqw6rscwp.128943] system 13, U12 Screenshots: menu_file.png / File menu (U8) / — / — / 1024 × 768 / ... (names U8)
- [mghqw6rscwp.129010] system 13, U12 Screenshots: menu_map.png / Map menu (U8) / — / — / 1024 × 768 / ... (names U8)
- [mghqw6rscwp.129075] system 13, U12 Screenshots: menu_reports.png / Reports menu (U8) / — / — / 1024 × 768 / ... (names U8)
- [mghqw6rscwp.129148] system 13, U12 Screenshots: menu_diplomacy.png / Diplomacy menu (U8) / — / — / 1024 × 768 / ... (names U8)
- [mghqw6rscwp.129225] system 13, U12 Screenshots: menu_taxes.png / Taxes menu (U8) / — / — / 1024 × 768 / ... (names U8)
- [mghqw6rscwp.129294] system 13, U12 Screenshots: menu_help.png / Help menu (U8) / — / — / 1024 × 768 / ... (names U8)
- [mghqw6rscwp.426519] system 13, U12 Screenshots: O071_dialog_12900.jpg / 12900 Unit Orders / — / — / 1024 × 768 / ... (names Unit Orders)

## Data

| File | Object | Address | Spec |
| --- | --- | --- | --- |
| formula_tables.json | tables.unit_limit_land | 0x498520 | F12.2 .224424, F23.4 .201624, F33.15 .322256 |
| formula_tables.json | tables.unit_limit_ocean | 0x498530 | F12.2 .224424, F23.4 .201624, F33.15 .322256 |
| units.csv | (whole file) | 0x498540 0x498798 | Appendix .119788 |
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
