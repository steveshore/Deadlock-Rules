# 1 Setup and world creation

<!-- made by rewrite/tools/docs.py from spec rev 2867, UI doc rev 1065, tracker rev 310; do not edit: change rewrite/docs/plan.json or the source documents -->

Pseudocode of this system: [pseudocode/01_setup_world/README.md](../pseudocode/01_setup_world/README.md) (entry routines, call tree, build order; one file per routine in that folder).

## Overview

Setup (F29.3, the setup chain 0x43de1c, main-routine call 22) is a chain of screens, each returning the next: the start menu, Game Options, Planet Type and World Creation, with the network screens for a multi-player game. The options (Game setup; F18.1 presets and limits, F29.2 defaults) are kept between games in DEADLOCK.PRF, read at start-up (0x43cb4e), read again when the start menu's Load Game loads no game (0x43ddcd), and written each time a game's turn loop ends (0x43d049 at 0x44341c), not when the program is left from the setup screens; its layout is system 16. The tutorial (0x44d018) sets its own options.

Computer skill (Formulas 29) is a preset of computer flags (`setup.json` skill_flags, table 0x4af074): race values -20 or +20, no research but what the opening script starts, double credits and stock, double population, free Orbital Surveillance, four free technologies, all computers allied. The race values, the Orbital Surveillance and the four technologies are given at the new-game setup (0x4414c8) and undone before the first turn, when the main routine rebuilds the working race table (0x41f02c at 0x44310d) and resets the technology table (0x44dfdc at 0x44311b); the other flags keep their effect. The Racial abilities option builds the working race table 0x4b8600 from the race table 0x499184 (0x41f02c; `races.csv`; Races, Formulas 8): each race its own column, the neutral column, the best of all seven, or one race for all.

A new game (0x441680, main-routine call 23, after ResetVariables 0x44195c) first has each player pick a race (T4, system 2; Select Your Race 0x45bcef at 0x4417aa), whose random draws move the second generator before the build draws world seed 1 afresh (0x439769), and then builds the world map (F18.2, 0x439737 at 0x4417b9; Formulas 18): territory count, seeds, growth, leftovers, terrain, oceans, checks and clean-up, then names and records (0x43c170), all drawn from the runtime generator seeded with the world seeds (0x47fb60; the generators are system 2). It then rolls each territory's 36 settlement squares and bonus icons (Formulas 3, 0x43c64d; the squares themselves are system 3).

After the build each player picks a landing territory (F29.1, 0x45c66a, through 0x45cd1c at 0x4417d1): players pick in turn from a random first picker; a human may not land on an ocean, an owned territory or one next to an owned one unless no other is left; computer players pick the best-scoring legal territory (0x45cb34). The starting colony (Formulas 29, Formulas 35) gets 400 colonists, 500 credits, the starting stock, a Colonizer and a City Center and Housing placed by the fixed spiral order (`formula_tables.json` placement_order, 0x478418; 0x4294c2).

Read in this order: Game setup and F29.3, F18.1 and F29.2, Formulas 29 with Races and Formulas 8, Formulas 18 and F18.2, Formulas 3, F29.1, Formulas 35, then See also. The setup dialogs themselves are system 13, the planet paintings system 14, the intro and landing movies system 15.

## Rules (spec catalog)

### [.16948] Game setup

[.16959] The host picks these before the game starts. The Tag column says which are confirmed in the code (0x459273, 0x45957c, 0x4466d8, 0x44653c).

<!-- table .147266 rows .147267 .147290 .147465 .147527 .147573 .147712 .147799 .148023 .148107 .148236 .148439 .148701 -->
| Option | Choices | Tag |
| --- | --- | --- |
| Players | Up to 7 colonies, human or computer (you plus 6 others). The code has exactly 7 player slots; the command receiver ignores any other player number (0x44717a). | Exe |
| Victory | City Centers needed to win: 2, 3, 5, 7 or 10 (Game Options radio buttons, table 0x4af08c; the limited version allows only 2 or 3, version limits key 4) | Exe |
| Random events | On or off (Formulas 15) | Exe |
| Fast production | Doubles production, population growth and tax income (Formulas 2, 4, 7). | Exe |
| Computer skill | Preset levels, or custom advantages and handicaps (Formulas 29) | Exe |
| Last-player timer | Once every colony but one has ended its turn, the last one has X seconds; when they run out, every colony's turn not yet done is ended at once (T2). A colony that leaves the game does not start the countdown (T2). Computer colonies count (0x4361eb), but Game Options switches the timer off and disables its controls in a single-player game (0x45932d-0x459358), so a single-player game set up there is played without it; a loaded saved game takes the setting stored in it (0x437661). X is 3–960 seconds, default 60 (F18.1). | Exe |
| Auto end turn | Every turn ends after X seconds (T2). X is 3–960 seconds, default 30 (F18.1). | Exe |
| Racial abilities | Standard, none, all races get the best abilities, or all races share one race's abilities (Formulas 29) | Exe |
| Planet size | Small to huge, or custom width, height and average territory size (bigger territories = fewer of them); at most 40×40 blocks and 104 territories (Formulas 18). Preset values: GAP-11. | Exe |
| Terrain mix | Sliders for plains, forests, mountains, swamps and oceans. The ocean slider sets ocean territories as a share of the territories that have blocks, counted before any becomes ocean (0x4394dc-0x43950c), always leaving at least players + 1 land territories (Formulas 18). The ocean slider goes up to 75% (slider table 0x4af45c, F18.1). | Exe |
| Planet color | Cosmetic only: it changes the palette (Appendix: Original file formats) | Exe |

### [.39162] Races

[.39168] Each of the 7 races has economic strengths, a special unit ability and a weakness. All Exe: every strength and weakness below is a row of the race table (Formulas 8), and the table shows the races as they are with Standard racial abilities. The game reads each rule from the colony’s column of the working race table 0x4b8600, which the Racial abilities option fills at game start (0x41f02c, Formulas 29), so with None, All have best or one race for all a strength, ability or weakness belongs to other races.

<!-- table .39298 rows .39299 .39358 .39638 .39859 .40009 .40340 .40587 .40758 -->
| Race | Strengths | Special missions and orders | Weaknesses |
| --- | --- | --- | --- |
| ChCh-t | Fast population growth; builds units at 110% and constructs at 120%; units move faster in combat; territories can hold twice as many before overpopulation (cap still 5,000) | Scouts: Steal Resources (75% of one of the territory's stockpiles, usually the largest) | Poor researchers (75%); weak infantry (−1 defense); pay 70% tax |
| Cyth | Morale is fixed at 80 and they never riot, so heavy taxes are safe (riot threshold 0: the morale step sets 80, 0x43fd67) | Command Corps: Mind Blast (long-range, automatic in battle; not against buildings, fortifications or warheads). Scouts: Poison Land (burns half the territory's stored food once; F27.5) | Pay 75% tax |
| Human | 150% trade income; 125% tax income; 150% art objects; shipping 1 credit cheaper per unit | Infantry: Berserk order | More likely to suffer black-market scandals |
| Maug | Fast research; extra technologies available; faster electronic parts; builds units slightly faster; units good at catching spies | Scouts: Mechanical Sabotage (destroys the oldest artillery or aircraft there or captures a warhead, which then normally strikes that same territory; with none, damages a mine, power plant, Art Complex, factory, Missile Base or Anti-Colony Assault Silo; F27.4) | Riot below 30% morale instead of 20%, so they riot more often |
| Re'Lu | See the whole planet, world and settlement views (not cloaked units) | Command Corps: Mind Control (close range; enemy units switch sides for good). Scouts: Subvert (a rival territory's morale −20, not below 0; 0x451a20) | Artillery −1 defense; fortifications −1 attack and −1 defense |
| Tarth | Infantry +1 attack and +1 defense; artillery +2 defense; fortifications +1 attack and +1 defense; farms make much more food | Infantry: Juggernaut order | Spies are caught three times as often (base 30 instead of 10); ships −1 attack and −2 defense |
| Uva Mosk | 150% iron, endurium, wood and energy; 125% food | All infantry can Spy. Command Corps: Shaman (50% chance to reveal a bonus square) | Pay 80% tax |

[.40942] - Q: None left; bonus sizes are in Formulas 8.

## Code behavior (spec Formulas)

### [.49967] 3. Map generation (answers G11)

[.50000] - Each square is water if more than 10 of the 25 pixels under it on the world map are sea (picture bytes 0x40 to 0x47, byte & 0xf8 = 0x40; 0x43c29e). The 25 pixels of a square are the 5 × 5 from picture column 32 × marker cell column + 5 × square column and picture row 32 × marker cell row + 5 × square row, to the right and down.

[.50092] - Each land square's type is picked at random from 10 slots per territory type (Exe: grid roll 0x43c563, roll "SBld", table 0x47f338; run for every territory in use by 0x43c64d at new-game setup): Plains 6 clear, 1 rough, 2 lightly wooded, 1 rocky. Forest 2 clear, 1 rough, 2 lightly wooded, 4 densely wooded, 1 rocky. Swamp 1 clear, 6 rough, 3 lightly wooded. Mountains 2 clear, 2 rough, 1 lightly wooded, 5 rocky.

[.50390] - Each land square has a 1 in 16 chance of a bonus icon (roll "SBld2", table 0x47f2d8), matched to its type: clear → food, rough → energy, lightly wooded → endurium, densely wooded → wood, rocky → iron.

[.50561] - Every land territory is rolled twice (0x43c563 at 0x43c6aa, then again at 0x43c6c4): the first roll's draws are used up and its squares are overwritten by the second. When the first roll gives fewer than 8 land squares (0x43c6bb), every sea pixel under the grid is turned to land first (0x43c2f7: a byte 0x40 to 0x47 becomes 0x30 to 0x37, its low three bits kept), so the second roll gives 36 land squares and no water squares. Only a new game does this (0x43c6be, from 0x4398d2): when a load redraws the picture (0x438753-0x438778), that sea is back in it. This changes the picture only, since the squares are saved. Ocean territories are rolled once, and every slot of their row is unusable. The squares are worked through in order, 0 to 35, and each square’s bonus draw follows its type draw at once; a water square (more than 10 sea pixels) makes no draw (0x43c5d9-0x43c5e4), and a square with an unusable slot, as any with at most 10 sea pixels in an ocean territory, makes the type draw (0x43c5ed) but no bonus draw (0x43c60b-0x43c611). The count of squares with at most 10 sea pixels is kept at +0x5cf (0x43c608), for an ocean territory too.

[.50652] - The values of one territory never enter those of another: a square reads only the 36 squares of its own territory, and squares off the grid count as the fixed "edge" type (0x43c39e-0x43c406). A square is water when more than 10 of 25 sample points under it are sea on the world picture (0x43c29e, 0x43c5d4-0x43c5de). Because the picture is made from the heights of all nearby blocks (0x43e296, 0x43e9e9), a neighboring ocean or a river can turn squares into water. The rest of the picture counts too: the square types and bonuses are rolled (0x43c5ed, 0x43c61a) right after the picture from the same random stream, which is not seeded again in between (0x4398b5, 0x4398bb, 0x4398d2), and how many draws the picture makes depends on its patches, heights and shading (0x43eaa4, 0x43eb4b-0x43eb57). So a world seed gives the original’s squares only when the whole picture is made with the same draws in the same order (UI U4.6). A water square counts 300 for food and 25 for energy, and 0 for wood, iron and endurium (0x43c745, 0x43c7db), so water raises the food of the squares around it and lowers their other output, energy included.

### [.53349] 8. Race modifiers (exact)

<!-- table .53375 rows .53376 .53438 .53480 .53546 .53591 .53645 .53688 .53737 .53788 .53843 .53913 .53958 .54016 .54076 .54119 .54170 .54236 -->
| Modifier | ChCh-t | Cyth | Human | Maug | Re'Lu | Tarth | Uva Mosk |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Food (0x499244) | 100 | 100 | 100 | 100 | 100 | 150 | 125 |
| Wood, iron, endurium, energy (0x499254, 0x4991b4, 0x4991c4, 0x499274) | 100 | 100 | 100 | 100 | 100 | 100 | 150 |
| Research (0x4991d4) | 75 | 100 | 100 | 150 | 100 | 100 | 100 |
| Electronic parts (0x4991e4) | 100 | 100 | 100 | 150 | 100 | 100 | 100 |
| Trade (0x499264) | 100 | 100 | 150 | 100 | 100 | 100 | 100 |
| Art objects (0x499204) | 100 | 100 | 150 | 100 | 100 | 100 | 100 |
| Unit building (0x499234) | 110 | 100 | 100 | 125 | 100 | 100 | 100 |
| Population growth (0x4992b4) | 150 | 100 | 100 | 100 | 100 | 100 | 100 |
| Housing and overpopulation limit (0x4992a4) | 200 | 100 | 100 | 100 | 100 | 100 | 100 |
| Tax income (0x4992c4) | 70 | 75 | 125 | 100 | 100 | 100 | 80 |
| Riot threshold (morale %) (0x4992d4) | 20 | none | 20 | 30 | 20 | 20 | 20 |
| Infantry attack / defense (0x4992f4, 0x499304) | 0 / −1 | 0 | 0 | 0 | 0 | +1 / +1 | 0 |
| Artillery defense (0x499364) | 0 | 0 | 0 | 0 | −1 | +2 | 0 |
| Ship attack / defense (0x499394, 0x4993a4) | 0 | 0 | 0 | 0 | 0 | −1 / −2 | 0 |
| Fortification attack / defense (0x4993d4, 0x4993e4) | 0 | 0 | 0 | 0 | −1 / −1 | +1 / +1 | 0 |
| Black-market scandal chance (0x499454) | 100 | 100 | 150 | 100 | 100 | 100 | 100 |

[.54301] Other race rows, now named: construction speed (ChCh-t 120%); spy caught base (10, Tarth 30); spy catching bonus (Maug +10); steal technology success 20% (all races); Shaman success 50% (Uva Mosk); mind blast damage (Cyth) and mind control range (Re'Lu); Berserk (Human) and Juggernaut (Tarth); see everything (Re'Lu); shipping −1 (Human); Maug two-level tech view; the mission abilities (Subvert, Poison Land, Sabotage, Steal Resources, infantry Spy); and a hit-chance row that is 0 for every race. The race option at setup (Formulas 29) can replace this whole table.

[.139729] Where the race table lives (Exe): 54 rows at 0x499184, 16 bytes each: the seven races in race order, then a neutral value that the "None" racial-abilities option uses. At game start the code copies the chosen values into a working table at 0x4b8600 (code 0x41f02c). Every value in the table above matches. The other rows hold: Cyth mind blast damage 3; Re'Lu mind control range 9 (stored squared, in sub-grid steps, so 1 square); ChCh-t move delay −1 in battle (their "units move faster in combat"); Human Berserk bonus 100 (%, read only for infantry on the Berserk order); flags for Tarth Juggernaut and the Maug two-level tech view (both traced in code; the Maug flag is row 49 and also opens level 2 at game start, F24.1); and the one-race flags, each read in code (row: reader): 41 Re'Lu Subvert (0x455d62), 46 Re'Lu see everything (0x441ca4, F23.6), 48 Uva Mosk infantry Spy (0x455c8a), 50 Cyth Poison Land (0x455d41), 51 Uva Mosk Shaman 50% (0x455dbd, success 0x4517f1), 52 Maug Sabotage (0x455d83), 53 ChCh-t Steal Resources (0x455da4); mission rules in U10's table. Rows 0–17 are the production rates, indexed by bar type (0x429ea5, 0x429ff7). One row, 22 (ChCh-t 10, Cyth 0, Human 10, Maug 15, Re'Lu 10, Tarth 10, Uva Mosk 10, neutral 10; half the riot threshold), is copied into the working table but never read, so it has no effect.

### [.61178] 18. Building the world map

[.61205] The world is a grid of blocks, at most 40×40 (0x4af45c), and each block is 32×32 pixels on the world picture (0x43f131-0x43f14a). Width, height and territory size come from the Planet Size options. The game builds the map in steps (0x439737): clear the grid (0x438c49), place a starting block for each territory (0x438ca2), grow the territories (0x438ed2), give terrain and oceans (0x439469), clean up (0x4395c0), fill the territory records (0x43c170), then draw the picture (0x43f115) and work out the square values (0x43c64d). Only filling the records can fail; the game then starts over with a new random seed (0x439893).

[.61449] - Territory count = width × height ÷ territory size (territory size at least 12 blocks), at least 2 × players + 1, at most 104 (0x439787, 0x4397dd).

[.61576] - Seeds: each territory starts as a random free rectangle of 4×3 or 4×4 blocks (up to 121 tries; if it can't fit, the count drops by one, that territory number keeps no blocks and the last number is not seeded, 0x438cbb; F18.2).

[.61714] - Growth: random free blocks join a neighboring territory, picked in a random direction. Territories over 28 blocks accept a block only 1 time in 6; none can pass 48 blocks. A second sweep (up to 20 passes) fills gaps next to any territory under 48. Leftover blocks first join the last territory, whose count starts again from 0, and past 48 more they form new territories (F18.2).

[.62025] - Terrain: each territory gets one terrain type by a roll against the Terrain sliders (plains, forest, swamp, mountains). The type is purely random; no rule places swamps by water (0x43949c, 0x4394da).

[.62205] - Oceans: the target number of ocean territories = the Ocean slider % of the territories that have blocks (territories 1 to the count, less any that has the not-in-play flag, +0x1D bit 0; 0x4394dc-0x4394fc), rounded down, at most that number minus players minus 1, so at least players + 1 stay land (0x43950c-0x439557). Up to 20 times the game picks a random territory and a random size from 1 to the number still missing, and floods outward through neighbors until that size is reached (0x43955a-0x4395b7, 0x4393e7). There can be fewer oceans than the target.

[.62495] - Checks: every territory with blocks, oceans included, needs two blocks side by side that each have all eight neighboring blocks in the same territory (0x43c080-0x43c12f). Its 6×6 settlement grid is taken from the block below the left one of the two (0x43c02e, 0x43c56f-0x43c595). A territory without such a place means a fresh map. Land masses and seas ("continents") are then numbered and their connections recorded (0x41fac4, 0x41fbd8); this never makes the map fail (0x43c285-0x43c294).

[.62755] - Drawing: a height map is made from a base height and random bumps for the ground kind of each block (0x43e296, table 0x47f6e0), which makes the coasts irregular; the settlement areas are leveled (0x43ed8d) and rivers are cut (0x43e5b1). A pixel is sea when its height is 0 or less (0x43e9e9). Land is colored by its height and slope (0x43e85b) with random ground patches (0x43e0b1) and shading (0x43e88c, 0x43ea14), not by distance from the coast. Planet color only changes the palette (0x43965c).

[.62939] Territories record which territories they touch, land and ocean in one list (territory record +0x5c0, 0x439225), and which continents lie next to them (+0x5d0) and which land continents lie next to those seas, their own included (+0x5d4, 0x41fbd8). Before the turn of each computer player the game works out from this a level for every player on every continent (0x4204d7, 0x420332; names at 0x477270): 0 no presence, 1 on adjacent land (owns a territory, seen by the player at work, on a continent two steps away; 0x4203df-0x4203e5, 0x42041d-0x420433), 2 have port territory (owns a territory, seen by the player at work, that shares a sea with it, on this or another continent; +0x5d4, 0x4203df-0x420413), 3 have port (with a Shipyard or Hydroport there), 4 have ship (ground or sea units on a neighboring continent), 5 on continent (units there), 6 settled continent (Housing there), 7 have city (a City Center there). Computer players use it to plan expansion.

[.229273] F18.1 Planet Type presets and setup limits (Exe; Planet Type dialog 0x43d7fc, presets also applied by Quick Start at 0x43d13b, in the limited version only; World Creation dialog 0x45ead6 and 0x45eb74; Game Options 0x45957c). Width and height are in map blocks (32 pixels each). Medium is selected by default (0x47f3c4 = 1). Each preset also picks one of the five Terrain Colors at random (first generator, modulo 5, 0x43d89f), before the memory check (0x43d8b3), so going back from the memory warning to Planet Type and accepting again draws again. The Territories column gives the formula above (at most 104), which is the count the world build starts from: it seeds territories 1 to the count, and each seed that finds no room lowers the count by one and leaves its number without blocks (0x438cbb), so the last numbers are not seeded; leftover blocks can add territories (0x439121; F18.2). A built world therefore has a count of its own (in one Medium world recorded at turn 1 the count is 36, and 7 of the 36 territories have no blocks).

<!-- table .229680 rows .229681 .229785 .229830 .229876 .229921 -->
| Planet Type | Width × height | Territory size | Oceans | Plains | Forests | Marshes | Mountains | Territories |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Small | 20 × 20 | 12 | 20 | 30 | 15 | 15 | 20 | 33 |
| Medium | 25 × 25 | 14 | 25 | 25 | 15 | 15 | 20 | 44 |
| Large | 35 × 35 | 16 | 30 | 25 | 14 | 14 | 17 | 76 |
| Huge | 40 × 40 | 18 | 35 | 20 | 17 | 12 | 16 | 88 |

[.229965] Custom opens World Creation, whose sliders allow width 20–40, height 20–40, territory size 12–20, Oceans 0–75 and each terrain 0–100 (slider table 0x4af45c). The five sliders Oceans, Plains, Forests, Marshes and Mountains always total 100: moving one keeps the sliders above it, limits it to what is left, and rescales the sliders below it in proportion to fill the rest (moving Mountains rescales all the others, with no maximum test, so Oceans can then pass 75: from Oceans 75 and Mountains 25, moving Mountains to 0 gives Oceans 100, 0x45e8ab-0x45e8cb): each gets its value at the press × what is left ÷ their total at the press, rounded down (0 each when that total was 0), and the remainder goes to Mountains, also when Mountains is the slider moved, so Mountains can end above the pointer, and with every other terrain at 0 dragging Mountains always leaves it at 100 (0x45e8a7–0x45e8fe). Before any preset is applied the exe holds 25 × 25, territory size 12, and 30, 25, 15, 10, 20. The Planet Type offered can be limited by the version (game option 2, 0x43d73d-0x43d788; for Quick Start 0x43d152).

[.230556] Timers (Game Options): "Last Player has … seconds" and "Auto End turn in … seconds" are each switched on by a check box and are held to 3–960 seconds when the dialog is closed with OK (0x459624, 0x45967b; an empty or non-numeric box reads as 0, so 3 seconds). Exe defaults: both off, Last Player 60 seconds (check box 0x33, seconds 0x32; 0x47fb80, 0x47fb84) and Auto End 30 seconds (check box 0x34, seconds 0x31; 0x47fb78, 0x47fb7c). Random Events is on and Fast Production off by default.

[.431347] Game Options dialog (dialog 9000; init 0x459273, commands 0x45957c). Number of Players: Two to Seven (0x47fb48). Victory Condition: 2, 3, 5, 7 or 10 Cities. Computer Skill Level: Hog Tied to Supercharged, or Custom (Custom Difficulty Settings; leaving it any way but Cancel sets Custom). Rules Options: Random Events, Fast Production. Advanced Options: the two timers. Racial Abilities: Standard abilities, No abilities, All have best, or All use one race (ChCht, Cyth, Human, Maug, Relu, Tarth, Uva Mosk; 0x4a1410). A radio button or check box takes effect when clicked; OK only reads the racial abilities and the timer seconds, so Cancel (back to the start menu) keeps every other change. The timers exclude each other: switching one on switches the other off. On opening: in a single-player game Last Player is switched off and its controls disabled; in a network game of the full version Fast Production is switched on; in a network game (0x47fab0 not −1) with TEN or MPLAYER (0x47fabc, 0x4b4cac) and neither timer on, Auto End is switched on at 240 seconds (0x459284-0x4592ce); a preset skill copies its computer flags again. The victory choice is matched against 2, 3, 5 and 7 only, so a target of 10 read from DEADLOCK.PRF shows and becomes 3 Cities the first time the dialog opens (index 0x4af088 starts at 1). The full version removes the demo note and its frame (text 61 and control 60, 0x459311-0x459328); the limited version disables the choices above its limits (0x479338 row), and also Custom (enabled only when version key 5 is 6, 0x45954e-0x459562) and Fast Production, which it switches off (0x459537-0x459549); it holds the players to version key 1 itself (2) but disables the player radios only from 30 + key 1 (Four), so Three stays enabled while the count is held to 2 (0x45935d-0x4593a0), unlike Quick Start's cap of key 1 + 1 (.138917); never reached in v1.31. A "Current Difficulty Rating" (0x45915c, display only) is shown: 5 × players + 0, 10, 25, 20 or 10 for 2, 3, 5, 7 or 10 Cities − 5; + 5 each for the custom options extra people, extra starting resources and Orbital Surveillance; + 10 each for +20% production, start with technology and computers ally; − 5 for −20% production, − 10 for no research, − 5 for Fast Production; held to 0–100%.

[.445891] F18.2 Building the world map as the code runs it (Exe; 0x439737, with the progress box Approaching Gallius IV, dialog 9850, at 10, 25, 75, 90 and 100%). Every random number here comes from the runtime generator (F30, 0x4636fc), seeded with world seed 1 (0x47fb60: a fresh draw of the 32-bit variant, 0 to 32,767, 0x4636e0, which also seeds the generator with that value, 0x439772); the drawing step reseeds it with world seed 2 (0x47fb64). Where the seeds come from: at program start the generator is seeded from the clock (0x443059, time); ResetVariables (0x44195c, before the start menu of every game, and again at the start of loading a saved game, 0x43862f, whose header then replaces the game seed, 0x4375d8, while the draw has still moved the generator on) draws the game seed (0x4ed504, roll "GameSeed"); game setup (0x441680, which then builds the world at 0x4417b9) reseeds the generator with the game seed (with 0 in the tutorial) and, outside the tutorial, draws world seed 1 and then world seed 2 (0x4416ed, 0x4416f7). World seed 1 is replaced by a fresh draw when the build starts (0x439769, and on each failed build), so the world follows from the game seed and from every draw of the same generator between the world seed draws and the build: the race dialog (0x4417aa, 0x45bcef) draws when it opens (roll "RaceInit": the first picker, 0x45bb12, only in a network game, since a single-player game takes the local player without a draw, 0x45baed-0x45bb05; then always the first preselected race, 0x45bb33), for each race a computer colony picks and for the preselected race of each next picker (roll "SelRace", 0x45b783; 0x45ba29, 0x45b91e), and in a network game the sync 0x44252a runs twice before the first of these draws, before the dialog (0x45bcf3) and as it opens (0x45ba95), with one draw of the host each time (roll "WaitSync", 0x44243a) and one of every other machine (0x4466a6); a network game takes the host's game seed and its whole world settings block (world seeds, territory count, size, color, terrain shares and territory size, 0x4465f6) from its setup message (0x44653c, 0x44658e). Blocks are the cells of a 40 × 40 grid (0x4ee59e, 10 bytes each), all free at first (0x438c49); only the first width × height are used.

[.446382] - Count: width × height ÷ the larger of territory size and 12, at least 2 × players + 1, at most 104 (0x439787-0x4397dd).

[.446483] - Seeds (0x438ca2), territories 1 to count in order: a 4 × 3 (odd draw) or 4 × 4 (even draw) block rectangle at a random spot inside the map, drawn in the order shape, column, row (0x438cc7, 0x438d06, 0x438d25); it is kept only when all its blocks are free, else all three are drawn again, 121 tries in all. A territory that finds no room lowers the count by one and the next one is tried; the numbers are not closed up, so that territory keeps no blocks (it is flagged unused in the records step) and the last number is not seeded (0x438cbb, 0x439814).

[.446789] - Growth (0x438ed2). First, width × height random blocks are drawn, for each the column (0x438f02) and then the row (0x438f1b); each that is free looks at its four neighbors (up, down, right, left), starting from a random one of them, and joins the first that belongs to a territory which accepts it: a territory over 28 blocks accepts 1 time in 6, one of 48 blocks never (0x438dbe; the draw is made for a territory of 48 blocks too, before the test for 48). Then up to 20 sweeps go over the map row by row, and each free block joins the first neighbor territory below 48 blocks, again starting from a random side (0x438e61); the sweeps stop after one that met no free block.

[.447331] - Leftovers: if the 20th sweep still met a free block (even one it then filled: the sweep flag is cleared on meeting a free block, 0x439018, and only that flag is tested, 0x4390b8), the last territory's block count is set to 0 and, row by row, each free block joins it; once that count reaches 48 a new territory is added (count + 1, with no check against the limit of 104; the records hold 112, 0x439121; so the count can pass 104, and the records step then makes it the highest territory number + 1, 0x43c1af, but it never reaches 112: on a map of at most 40 x 40 blocks that needs 104 seeds of 12 blocks with at least 337 of the 352 blocks they leave still free after the sweeps, and fewer or larger seeds need still more, while the first sweep alone fills more than 15 of them, since every free block beside a territory below 48 blocks joins it) and takes the next blocks. So the last territory can grow past 48 blocks here (up to 48 more than it had). Its block list (+0x80, four bytes a block, 0x438b0f, 0x438b94) has room for 48 before the settlement squares (+0x140), so blocks past the 48th are listed over its first squares, and the square cut (0x43c64d) later writes over those list entries: the 49th to 96th entries lie over squares 0 to 5, eight entries a square, and the lists are built only at world creation (0x438b0f, 0x438b94). From then on every reader that walks the whole list takes square bytes as block addresses: the satellite map’s borders and fills (0x44b434, 0x44b58f) and the save writer (0x437e16-0x437e23) read through them, the road clear at step 7 of every turn (0x448c4e) writes 0 at each such address + 6 (0x448c60), and loading a saved game writes block addresses over squares 0 to 5 (0x437f41). The square cut does not write the building field (+0x14) of a square, so in a new game the entry over square 0’s building field (the 54th block, record +0x154) keeps the address of its block: square 0 counts as built on (0x429019), and the refresh at the end of the turn reads the block as a building record (0x441ffe); the same holds for squares 1 to 5 when the list reaches their fields (the 62nd, 70th, 78th, 86th and 94th block). Address 0 comes from the 49th entry, which lies over the first four bytes of square 0 and is 0 when that square is clear land: those accesses reach the first bytes of memory, which Windows never maps: an access violation, whose outcome is decided outside the exe; the square cut does not write the bytes +0x10 to +0x1f of a square either, so the 53rd, 55th and 56th entries (and the same places of squares 1 to 5) still hold their block’s address after it. Later writes change them: the 56th at the territory refresh, which also runs once before turn 1 (0x4430ee, 0x442060-0x44206d); the 53rd at a road rebuild in the territory (+0x10, 0x448edc), which the setup itself makes when it places a building there, for a landing colony or a Native Shrine (0x4294c2, 0x429534); the 55th at the refresh or at the copy of the squares’ display values (0x42f361), but only when the 54th entry, read as the square’s building, gives a building of one square (0x441ffe-0x44202f, 0x42f37d-0x42f3a1). The other entries give addresses made of square values.

[.447618] - Terrain (0x439469), territory by territory: its block list (0x438b0f) and its neighbor set (0x439225: territories touching it on a side, bit set at +0x5c0), then a roll of 0–99, made for a territory without blocks too (0x43949c): Plains when the roll is at most the Plains slider, else Forest when it is at most Plains + Forests, then Swamp, then Mountains, and Plains when the roll is above all four.

[.447970] - Oceans: the target is Ocean slider × (territories with blocks that are not flagged unused, +0x1c bit 0x100; 0x4394dc-0x4394fc) ÷ 100 (the flag is set only by the records step, so it matters only on a retry after a failed records step, which leaves it on the territory that failed and on those that had no blocks; the records are cleared before each game, 0x441a09), at most that same number of territories − players − 1 (0x43951e-0x43953d), at least 0. Up to 20 tries while some target remains: a size of 1 + a random number below the remaining target, and a start chosen among territories 0 to count − 1 (0 has no land, so that try makes nothing, and the last territory is never a start; a territory without blocks can be one, and it still counts toward the target, 0x4393ff-0x43940e). From the start, land territories turn into ocean one by one, depth first through the neighbor set, until the size is reached (0x4393e7); the territories made are taken off the target.

[.448510] - Clean-up (0x4395c0): a free block still left inside the map logs "Unassigned tile at (x, y)" with both seeds; every free block, inside or outside the map, goes to territory 0.

[.448687] - Records (0x43c170): every territory record from 0 to the count, both included (0x43c27d; the count is first raised to the highest territory number in the grid + 1 when that is larger, 0x43c1af, so the last record has no blocks), is cleared but its terrain; it gets a name (0x44e07e: a random one of 252 names for its terrain, or "<terrain> #n" when that name is taken, n counting the territories of that terrain so far, this one included (0x44e08e); one draw, 0x4636fc mod 252, and no second try. Names are marked used per list entry (lists 0x499e66–0x49bbed, header 0x49bbee), and six names stand in two entries of their list (Plains: Great Plains, Windy Plains, Open Prairie, Low Prairie, Rumble Prairie; Forest: New Sherwood), so two territories can share one of them. 0x44e038 clears the marks and the five counters 0x499e5c before the loop), its block list (the blocks row by row from the top, each row from the left, 0x438bad-0x438c33) and each block's border mask (0x438b94, which works out each mask with 0x438960; 0x43bf04 then sets them again from the list; world cell byte +4: bit 1 the block above, 2 left, 4 below, 8 right, 0x10 up-left, 0x20 up-right, 0x40 down-left, 0x80 down-right, set when that block belongs to another territory; the checks toward row or column 0 stop at the edge, those toward the far side only at 40, the grid's full size (so on a map 40 blocks wide, as Huge, the check to the right of column 39 reads the first block of the next row, and on a map 40 blocks high those below row 39 read past the grid into territory record 0, 0x4f241e); the top-down view draws a border line or corner for each set bit, 0x431484, and the isometric view draws the borders from it when they are on, 0x4329c5), its neighbor set and its inland spot (0x43c080): the first block, in list order, that lies at x 1 to width − 3 and y 1 to height − 1, has all eight neighbors in the same territory, and has a block to its right that also has; the spot is the block up and left of it (+0x75), and the marker cell (+0x74) is the block one column right and two rows down from the spot, which is the block below the one found (0x43c02e). Any territory with blocks, ocean ones included, that has no such spot fails the map at once: its own name is already drawn (0x43c221), the records after it draw none (0x43c23f-0x43c256), and the build starts again at its first step (0x43989a to 0x439769): a new world seed 1 is drawn from the generator and seeds it, and everything from the territory count on is worked out again. A territory with no blocks is flagged unused (+0x1c bit 0x100). Then continents are numbered by flooding land and sea separately, from 0 up in one series for both, each new one starting at the lowest territory from 1 up that has no number yet (0x41facf, 0x41fb06-0x41fbba) (0x41fac4; from the 32nd on each new one also logs "Error: Too many continents on the world." to DEBUG.TXT (0x41fba4-0x41fbaf), and the numbering goes on past 31 although the continent block 0x4b8f78 holds 32 records; the landing score adds no continent value for numbers 32 and up (0x45cc32); with 32 or more the build never finishes, because the link step below shifts its continent masks right keeping the sign bit, so once continent 31 (bit 31) is in a mask its loops do not end (0x41fd6b-0x41fe2d); when a flood reaches a territory in use that already has a continent number, "A continent connection was illegal" is logged and the numbering stops with 0 continents (0x41fb64-0x41fb8a, 0x43c28a)) and their links are worked out (0x41fbd8): a continent is land unless it holds ocean territories (record +2), it notes its terrain kinds (+4: swamp 1, mountains 2, forest 4, plains 8), the continents next to it (+8) and those two steps away (+0xc, not itself; worked out only for land continents, so a sea continent's stays 0, 0x41fd3a); each territory notes the other continents next to it (+0x5d0; for land, the seas it borders), and each land territory the continents next to those (+0x5d4: the land across its seas, its own continent included), the world picture is drawn with world seed 2 (0x43f115; steps in UI U4.6), each territory's settlement squares are cut and rolled (0x43c64d; Formulas 1 and 3; it also resets the shrine count 0x4dd7f0, but shrines and artifacts are placed only after the colonies land, F10.1, 0x43c420) and the Terrain Color palette is loaded (0x43965c). The square rolls take the generator where the picture left it, so they follow from world seed 2 and the picture's draws, whose number depends on the map, in this order: terrain codes (0x43eba3) territory by territory in number order, each through its block list (0x43ebb6-0x43ec94): one per block of a plains or forest territory, then, for each land territory with a marker cell, one per block of the 3 × 3 around it that lies on the map; heights (0x43e296) four per bump, block by block, with bumps per block by terrain code (0x47f6e4: ocean 40, swamp 10, forest 2, plains 1, code 4 25, mountains 150); none for pads (0x43ed8d) and base colors (0x43e9e9); patches (0x43e0b1), five passes over the blocks, per block and pass one draw for the count, a second when the first is even (a count of 0 then becomes one empty patch), and per patch two for its place, one for its size and one for its strength when half of each is not 0, and one per pixel of its square that lies in the picture, row by row from the top and each row from the left, the square running from the patch point − size ÷ 2 (rounded down) to the point + size ÷ 2 − 1 on each axis (0x43dfe8, 0x43e022); shading (0x43ea14), per pixel, one when its color band is 0x38 and a second when that one is a multiple of 6, then one for light at height 0 or below or two above it, the first for the up difference and the second for the right difference (0x43e88c; 0x43e8cc, 0x43e8e5), and one more when the slope band is 0x20 and the shade above 2; rivers (0x43e5b1) one per pixel whose height is exactly 1. Quitting during the picture (0x438944) stops it early.

### [.77319] 29. Setup options from the code

[.77351] Racial abilities option (the Racial abilities setup option):

[.77406] - Standard: each race uses its own column of Formulas 8.

[.77462] - None: every race uses a neutral column (100% everywhere, no special abilities; riot threshold 20, spy base 10, steal technology 20%) (0x41f09c-0x41f0c6, race table 0x499184 column +0xe).

[.77597] - All have best: every race gets the best value of all seven races on every row (Exe, 0x41f0cd): the highest, at least 0, except six rows that take the lowest, at most 100: riot threshold (row 21, so 0: nobody riots), the unread row 22, battle move delay (40, so −1), spy caught base (42, so 10), black-market scandal chance (45, so 100) and the shipping change (47, so −1). So every race has every special ability: Mind Blast and Mind Control, Berserk and Juggernaut, every mission, seeing everything and the two-level technology view.

[.77743] - One race for all: every player uses the abilities of one chosen race (option value 3 + race number, column option − 3 of the race table; 0x41f164). None (option 1) copies the neutral column, Standard (0) each race's own column. Any other value (possible only from a damaged DEADLOCK.PRF, whose byte is read back sign-extended) matches no choice and leaves the working race table all 0 (0x41f04b–0x41f064).

[.77814] Computer advantages (custom computer skill), each an on/off flag (flags 0x47fb5c, toggled at 0x459101; applied to computer colonies only, 0x44155e-0x441561):

[.77881] - Race values −20 (handicap) or +20 (advantage): the code adds the amount to race-table rows 0–17 (the production, research, trade, art, unit-building and construction percentages) and to the tax row. Housing, growth, riot, spying and combat rows don't change (code 0x441497). The column changed is the computer's player number, not its race (0x441570, 0x441584 pass the slot): the amount goes to the race whose number equals that slot, so every player of that race, human or computer, gets it, and the computer itself gets it only when its race number equals its slot. These amounts do not last: after the new-game setup the main routine rebuilds the working race table 0x4b8600 from the race table 0x499184 (0x41f02c, called at 0x44310d), so the game is played with the values of the Racial abilities option alone; flags 0x8 and 0x100 are read nowhere else but in the Difficulty Rating and the debug log.

[.296851] - Computer players don't research (the check box "AI doesn't research techs", a disadvantage like the −20 race values; F33.4). In play the flag 0x20 is read at two places only: the Tech minister’s orders (0x419edc) and the wish for a research building (0x4199e7); besides that only the Difficulty Rating counts it (−10, 0x4591f7-0x459206) and the debug log writes it. The opening script does not ask for it: its research step (0x417b0a) starts the script’s technologies all the same (F33.16).

[.77935] - Double starting credits and every starting stockpile, plus a free Laser Defense (flag 0x80, 0x441589-0x4415ab).

[.78002] - Double starting population, plus extra Housing (flag 0x200, 0x4415b0-0x4415c1).

[.78051] - Free Orbital Surveillance (flag 0x400, 0x4415c5-0x4415d4). It is lost before the first turn: the main routine then resets the technology table of a new game (0x44dfdc, called at 0x44311b), which clears every known bit, and works out the seen levels again after that (0x441d36 at 0x44312c).

[.78079] - Free Nuclear Fusion, Synthetic Fertilizer, Metallurgy and Electronics (flag 0x800, 0x4415d9-0x441609). They are lost before the first turn in the same way (0x44dfdc at 0x44311b), so the computer plays without them.

[.78151] - All computer players ally against the humans (0x44160e-0x441671: in the attack odds table 0x4b526c each computer player's row gets 1 toward every computer slot, itself included, and -1 toward every other slot, humans and empty slots alike; the humans' rows are left as they were).

[.78198] Starting territory (code): renamed "<race name> Landing" (0x4414f3-0x441506); 400 colonists; 100 food, 75 wood, 100 energy, 150 iron; a Housing, a City Center and a Colonizer. Every player starts with 500 credits (code 0x441746).

[.227583] F29.1 Choosing landing territories (Exe; landing screen 0x45c66a, marking 0x45c58c, computer pick 0x45cb34, command 46 0x45ccc4).

[.227714] - Order: players pick one at a time. The first picker is random ("SelectInit", 0x45c9bc) in a single-player game and in a network game the colony that picked its race last: entry players − 1 (0x45c9d3) of the race-pick order 0x57f2c4 (filled by 0x45b834 as the race screen takes the slots in turn from its random first picker), so the slot before that first picker (landing init 0x45c91e). This holds only when every slot is still in the game: a player who left before the race screen (player type 0) gets no turn there and no entry, so the end of the list stays 0, player 0 lands first, and the landing round ends at player 0’s own entry (0x45c7d0-0x45c7df): the colonies before player 0 in the list get no landing pick. When player 0 itself is the one that left, the empty last entry stands for it: it is taken for a computer (type 0, 0x45c844-0x45c84c) and gets the best territory first, which bars that territory and its neighbors, every other colony still gets its pick, and the territory is unowned again before turn 1 (0x4420ba, 0x441fa5). When player 0 and another player have left, two empty entries follow each other, so the round ends right after player 0’s turn (0x45c7b8-0x45c7df) and no other colony gets a pick; in the runs of the original’s code with five players the host then crashed in turn 1. The code first sets a start by computer skill (slot 0, players ÷ 2, 3 × players ÷ 4), but each case falls through to the random roll, so skill has no effect; the turn then passes backwards through that race-pick order (0x45c7b5; the order is the slots in turn, so this is backwards through the slots), wrapping round.

[.227875] - Where a human may land: before each pick, every ocean territory, every territory a colony owns, and every territory next to an owned one is marked as barred (flag +0x1c bit 0x4). If that leaves no unowned land territory, the marking is redone barring only ocean and owned territories. A human can select only an unbarred territory, and only on the machine whose colony is picking: on every other machine, and on every machine while a computer colony picks, OK is disabled (0x45c769-0x45c774) and a map click only updates the balloon (0x45c900-0x45c914); the first one in map order (an unowned land territory in use, 0x45c62d) is selected when the pick starts (0x4af4d4, mark +0x1c bit 0x2; 0x45c66a), so OK without a click lands there. Only the picking machine's dialog checks the bar: the receiver of command 46 (0x45ccc4) applies the territory it is sent with no check of the bar or of whose turn it is. When the local colony's pick ends the round, the picker (0x57f5e4) stays the local colony and OK stays enabled until the next one-second tick closes the screen (0x45c7df-0x45c7e9, 0x45c810), so a second OK in that time (a double click on OK) sends command 46 again, which every machine applies, passing the turn to pick on once more (0x45c7b5); a map click in that time can still move the selection (0x45c8e5 tests only the picker), and that second OK then gives the colony a second territory and makes it the home territory, while the first stays the colony’s too (0x45ccc4 writes the new owner and home territory and clears nothing; the map press selects any unbarred territory in use, 0x45ef4b-0x45ef82, and a double click there posts OK, 0x45ef8e). Windows hands over a waiting click or posted message before the timer’s tick, which it makes only when no other message waits (Microsoft’s WM_TIMER page), so these act whenever they come before the tick. The screen shows, for the territory under the pointer, its name, "Terrain Type: (terrain)", its building sites (0x41f3e0) and adjacent land territories (0x41f40a), then "Can't Land: Owned by (race)", "Can't Land: Ocean Territory", "Can't Land: Adjacent to enemy colony." or "We may land here."

[.228350] - Computer players (player type 3 or more, or 0) pick at the next tick of the landing screen's one-second timer (0x45c808, timer set at 0x45c95a), one colony a tick, each machine applying the pick itself and not through command 46 (0x45c865-0x45c8bc; the pick draws no random number); the screen closes at the tick after the last pick. They pick with the same rule: an unowned land territory with no neighbor owned by another colony; if there is none, the neighbor rule is dropped for this and every later computer pick. If there is still none, the result -1 is not tested: the colony's home territory becomes -1 and its number is written into a byte of the world cell table 0x6ae bytes before territory record 0 (0x4f1d70) (0x45c89e-0x45c8bc; the same in the fallback below, 0x45cd78-0x45cd8b). The ocean cap of F18.2 leaves at least one land territory more than there are players (0x43951e-0x43953d), so only extra human picks such as the double OK above can use them up (from the code: every pick takes one unowned land territory, the human one an unbarred territory, 0x45ef51, the computer one through 0x45cb34, which takes only land with blocks and both marker cells, 0x45cbdb-0x45cc1d, as every territory with blocks has after a successful build). The territory with the highest score wins, the first in map order on a tie. Score = terrain (plains 8, forest 8, mountains 5, swamp 3) + building sites in its grid + neighboring land territories + 10 if it borders ocean + 5 if it borders mountains + 4 if it borders swamp + 3 if it borders forest + its continent's value (word +0x16, worked out at the start of each computer pick by 0x41f462): territories on the continent ÷ (those owned by any colony + 1), rounded down, + the continent's terrain mask (swamp 1, mountains 2, forest 4, plains 8, added for each terrain present on it). If the landing screen cannot start its timer ("Couldn't get a timer.") it closes at once (its init still draws the first picker, "SelectInit", in a single-player game, 0x45c9c7), and every colony in slot order is given this computer pick as owner and home territory (0x45cd1c); if the screen cannot be made at all (the dialog call returns -1), no colony is given one (0x45cd57); the neighbor rule is dropped only for a colony that has no territory meeting it.

[.78323] Grid fairness (answers G11): the only balancing rule is the 8-land-square minimum in Formulas 3 and 19. There is no other fairness adjustment.

[.83458] Computer skill presets (each is a set of the flags above; skill 0x47fb58 = 0–4 in table order, and picking one copies its flags 0x4af074[skill] to 0x47fb5c, 0x459719). Custom is skill 5: the Custom Difficulty dialog (18200) sets the flags, and closing it any way but Cancel sets skill 5 (0x4597ed). The race values, the free Orbital Surveillance and the four free technologies are undone before the first turn (0x41f02c at 0x44310d, 0x44dfdc at 0x44311b; Computer advantages above), so Hindered plays as Fair Fight, Hog Tied only stops research (but for what an opening script starts, .296082), Boosted keeps only the doubled credits, stocks and colonists with the Laser Defense and the extra Housing, and Supercharged keeps those and the alliance:

<!-- table .83517 rows .83518 .83558 .83673 .83702 .83724 .83859 .84002 -->
| Preset | What the computer players get |
| --- | --- |
| Hog Tied | Race values −20%, and they research only what their opening script starts (flag 0x20, the custom option "AI doesn't research techs"; F33.4) |
| Hindered | Race values −20% |
| Fair Fight | Nothing |
| Boosted | Race values +20%, double starting credits and resources with a Laser Defense, double starting population with extra Housing |
| Supercharged | Everything in Boosted, plus free Orbital Surveillance, the four free technologies, and all computers allied against the humans |
| Custom | Pick the flags yourself |

[.397667] Custom Difficulty Settings (Exe; dialog 18200, proc 0x459008): check box n stands for bit n − 10 of the computer flags 0x47fb5c, and a click flips that bit at once: −20% production 0x8 (box 13), AI doesn't research techs 0x20 (box 15), Computers Ally vs. Humans 0x40 (box 16), Extra Starting Resources 0x80 (box 17), +20% production 0x100 (box 18), Start with extra people 0x200 (box 19), Have Orbital Surveillance 0x400 (box 20), Start with Technology 0x800 (box 21). The dialog opens showing the current flags; Cancel puts back the flags it opened with, OK keeps the changes, Advice shows Oolan's note.

[.247763] F29.2 Setup defaults and DEADLOCK.PRF (Exe; load 0x43cfc9 and 0x43ce4f, save 0x43d049 and 0x43ccf8; answers GAP-11). The setup screens show the current option values. The exe starts with 3 players (0x47fb48), 5 City Centers to win (0x47fb4c), Random Events on, Fast Production off, computer skill 0 = Hog Tied (0x47fb58), both timers off (Last Player 60 seconds, Auto End 30 seconds) and racial abilities option 0. The skill sets the computer flags from table 0x4af074: Hog Tied 0x28, Hindered 0x8, Fair Fight 0, Boosted 0x380, Supercharged 0xfc0.

[.248312] - These values are replaced by DEADLOCK.PRF from the game folder at startup (main-routine call 13, 0x43cb4e) and again when Load Game is chosen on the start menu but no game is loaded (0x43ddcd, F29.3). The file is used only if 134 bytes can be read from it (0x43cfc9 reads 0x86 bytes into 0x4dd7f4 and checks the count, so a longer file is accepted and the rest ignored), it starts with "DEAD" and has version 0x131 (0x47fb44); otherwise the settings stay as they are, at start-up the defaults and after Load Game the emptied world settings of .422294 (a wrong version makes 0x43ce4f refill the buffer from the current settings, though the reader still returns 1).

[.248611] - The game writes DEADLOCK.PRF each time a game is left (main-routine call 68, 0x44341c, after the turn loop), not when the program is closed from the setup screens (0x4430ce jumps past it). It holds the player name, players, City Centers target, Random Events, Fast Production, computer skill, both timers and their seconds, racial abilities, the world settings (width, height, the five terrain sliders, territory size), the 16 message switches and several interface settings (0x47fac4–0x47faf4, 0x47fb3c, 0x47fb40). One of these, 0x47fadc, is written but never read back.

[.249059] - The settings are written when a game’s turn loop ends (0x44341c), so each time a game is left; quitting from the setup screens skips the write (0x4430ce to 0x44345b). They are read back at startup (0x43cb85), so the setup screens then open with the last game's settings. The computer advantage flags (0x47fb5c) are not stored; only the computer skill is (0x43ce4f). The GOG install supplies a DEADLOCK.PRF of its own (its file list goggame-galaxyFileList.ini names it), so the first game too can open with stored settings instead of the defaults in the exe.

[.249177] - A game launched from Mplayer takes these options from the registry instead (0x410b80), with at most 7 players; only the game master reads them. The value DEADLOCK_OPTIONS (68 bytes; the size read back is not checked, so a shorter value is accepted and the bytes it lacks keep whatever the stack held, 0x410b60-0x410b82; a longer one cannot be read) under HKEY_LOCAL_MACHINE\Software\Mpath\Mplayer\TEMP holds, as dwords in this order: City Centers to win, computer skill, a number added to the network library's player count (0x574970) to give the players, Random Events, Fast Production, Auto End on, Last Player on, Auto End seconds, Last Player seconds, racial abilities, the Planet Type painting (0x47f3c4), the computer flags (0x47fb5c); then 20 bytes copied to 0x47fb60 (world seeds and size, F18.2). If it cannot be read, a message box "Mplayer Launch Error" says "Unable to load Deadlock on Mplayer game options from registry! Please make sure MPDLEXT.DLL exists in the Deadlock directory. If not, you must re-install Deadlock." and the program quits.

[.249289] - The tutorial's setup (0x44d018, F37.12) sets its own: 2 players, 5 City Centers, Random Events on, computer flags 0x8 (in play 0x28: game setup 0x441680 runs afterwards as for any new game and, the skill being 0 = Hog Tied, copies that preset's flags at 0x4416ca, so the tutorial's computer player researches only what its opening script starts (operation 6, .366860) (its race values −20% are undone before the first turn, 0x41f02c at 0x44310d)), timers off, Video Playback on (0x44d0cc), racial abilities Standard (0x47fb88 = 0: each race its own column, .77406), a fixed world (0x499c0c: 25 × 25, territory size 12, Oceans 10, Plains 35, Forests 25, Marshes 10, Mountains 20, Terrain Color 0 = Earth like; the same 20 bytes set both world seeds to 0x12345678 and the territory count to 0, and since the tutorial's game setup draws no world seeds, 0x4416e4, world seed 2 stays 0x12345678) and the default message switches (0x499bcc). It also shows the stats bar (View Stats Bar 0x47faf0 = 0, a DEADLOCK.PRF setting, 0x44d083). Fast Production is not set, so the tutorial keeps the setting from DEADLOCK.PRF or the last Game Options.

[.421835] F29.3 Order of the setup screens (Exe; main-routine call 22, 0x43de1c). Setup is a chain of screens; each returns the next one (states 0–19; 0 quits, 18 starts the game).

[.422007] - Start: launched with MPLAYER on the command line (0x442e1d), setup starts at state 19 (0x410aff), which starts the network (NetInitialize, 0x5748e0, at 0x410b2d; on failure setup returns 0 and the program quits) and then: the game master (0x574920 returns 1) reads the options from the registry (F29.2) and opens the session to wait for players (state 12, 0x43d9b2); every other computer waits in the Waiting for Game box (0x43cc73, UI U1.2) and starts when the game arrives (0x4dd928), else quits; with TEN, the TEN connection opens (connection kind LAN, 0x47fab0 = 0, and network game 0 chosen, 0x47f3c8 = 0, then NetInitialize(0, 0x10) at 0x43de4b; on failure a message box titled "Netbios Error" says "Couldn't initialize connection.", then quit) and the game goes to Game Options when hosting, else to joining (0x43dd46); otherwise the start menu.

[.422294] - Start menu (dialog 8900, 0x43d264; buttons in F37.4). Opening it ends any tutorial (0x44d0f5) and resets the connection settings. Quick Start starts a game with the current settings (0x43d13b; the limited version, which never runs in this exe (UI U1.1), first caps them to its limits, 0x479338: it applies the capped Planet Type's preset without drawing a Terrain Color, takes the City Centers target from the capped victory choice, copies the capped skill's computer flags and switches Fast Production off); Tutorial starts the tutorial (F37.12); New Game opens Game Options; Load Game opens the load dialog (0x43ddcd, 0x4387fc): a loaded game starts, otherwise DEADLOCK.PRF is read again (F29.2) and the start menu returns. Before the dialog the 20 world-setting bytes 0x47fb60-0x47fb73 are set to 0xff (0x43ddd0); a usable file restores only the size, the terrain sliders and the territory size, so the world seeds, the territory count and the Terrain Color stay 0xff; the seeds are drawn and the territory count is set when the next game is made (0x4416ed, 0x4416f7, 0x439769, 0x4397b4), the Terrain Color only by Planet Type or World Creation; with no usable file (missing, shorter than 134 bytes, not starting with “DEAD”, or of another version) the read restores nothing (a missing file only refills the file buffer 0x4dd7f4 from the current settings, 0x43ccf8; a wrong version is refused by 0x43ce4f), so the width, the height, the five terrain shares and the territory size stay 255 as well, beyond the World Creation ranges (.229965), until Planet Type or World Creation sets them; a Quick Start then builds the world with Terrain Color 0xff, for which the palette loader loads no planet colors (0x43965c); New Game with Planet Type Custom leaves it 0xff too, since only the presets draw a Terrain Color (0x43d89f-0x43d8ad) and OK with Custom goes on without one (0x43d851 -> 0x43d8c3): World Creation then takes -1 as its Terrain Color (0x57f80c, copied sign-extended at 0x45eae9), checks no color radio (0x45eb35), and its picture's WM_DRAWITEM (0x45ecc9) reads the list pointer before table 0x4af448, at 0x4af444, whose bytes give 0x6f (the tail of a string), plus 0x20 unless Small Sprites is on, so the picture draw 0x43acea reads the frame record's +8 at address 0x97 or 0x77 (0x43acf9) before its null test: an access violation (from the code; not run); Exit Game quits. Launched with PLAYONTEN, the menu is not opened: setup goes on to the Multi-Player Setup state, which then does not open its dialog either; it runs the Play on TEN command (0x43d455) and returns to the start-menu state, so the two states alternate (0x43d264, 0x43d43f) and no setup screen appears.

[.422853] - Game Options (dialog 9000, 0x43d526): OK opens Planet Type; Cancel returns to the start menu (with TEN, quits).

[.422966] - Planet Type (dialog 9700, 0x43d7fc): Small to Huge apply the preset (F18.1) and a random Terrain Color; Custom opens World Creation (dialog 9750, 0x43d8e4), whose OK keeps its sliders and Terrain Color (0x45eb98) and whose Cancel returns to Planet Type keeping none of them; Planet Type's Cancel returns to Game Options.

[.423207] - Memory check (0x43c89c): when the world has more than 900 blocks (width × height) and the computer has less than 11 MB of memory (19 MB with MPLAYER or TEN; the test is whole megabytes + 1 below 12 or 20, 0x43c8d0, and the box shows that number), the game says the world is probably too large and asks whether to go back for a smaller one; Yes returns to Planet Type or World Creation. Then a single-player game starts; a network host instead opens the session "Game 1" (the buffer 0x4a1620, which a name typed in Enter Name replaces, up to 62 characters, 0x43d618) and waits for players (0x43d9b2, dialog 10400, proc 0x45a6cc) until as many have joined as the game's player count (under MPLAYER as many as the network library counts, 0x45a8d1-0x45a8ef) or the game master selects OK, then sends the setup to the joined computers (0x4466d8) and starts (state 15); Cancel returns to Multi-Player Setup, but quits with MPLAYER or TEN (0x43dd14-0x43dd2c); any other result, which only a box that cannot be made gives (-1), starts the game without sending the setup (0x43dd3a).

[.423684] - Multi-Player Setup (dialog 8975, 0x43d43f): Start New Game or Join Game, over Network (LAN) or Modem / Serial Link (Modem first opens its configuration, dialog 9100, 0x43d4e7). Start New Game asks for a name (dialog 8980, 0x43d642), then Game Options; Join Game opens Join a Network Game (dialog 9200, 0x43d93d), then connects (0x43dd46) and starts: with no game chosen (0x47f3c8 = -1) it returns to Multi-Player Setup; the result of NetEnterGame is not read, so a failed join still waits in the Waiting for Game box (0x43cc73) until a game arrives; if the program is closing when that wait ends, setup quits (0x43ddb2). Join a Network Game lists the games announced within the last 7 seconds (0x459d68); joining one whose version differs in more than the last digit (v1.3x for v1.31; 0x45a21c) is refused with "Version Control Error". Cancel returns to the start menu; Play on Mplayer quits (0x47faa4). Only the start menu's button 11 opens this dialog, and that button is hidden and disabled and no code shows or enables it, so a player can't open Multi-Player Setup, nor Enter Name, the modem configuration and Join a Network Game, which are reached only from it; a network game then starts only from an MPLAYER or TEN launch (the list of states by launch word is in UI U1.2). The screens themselves still work: on Windows 11 (2026-12-18), with the hidden button’s command sent to the start menu from outside the game, all four opened, Start New Game over Network (LAN) reached the Waiting for More Players box, and Join Game opened the list of games. In the one try, Cancel in Join a Network Game hid that box but did not return to Multi-Player Setup: the Initializing Network box stayed and the game was still busy more than a minute later, when it was stopped.

[.424262] - Game Style (dialog 8950, 0x43d3c2: Single Player to Game Options, Multi-player to Multi-Player Setup, E-mail to "Not Implemented.") is never opened: no screen leads to it.

### [.91280] 35. Automatic placement of starting buildings

[.91326] Starting territory: the game places a Housing and a City Center for you, plus a Colonizer, 400 colonists and the starting stock (Formulas 29). The "double population" advantage adds another Housing; the "double resources" advantage adds a Laser Defense.

[.91580] New settlement: founding one with a Colonizer auto-places one Housing, but only when the territory has no building of the Housing family yet (Housing, Apartment Complex or Luxury Housing, finished or not; 0x451c05-0x451c2e, message 22); otherwise nothing is placed and message 23 is sent (0x451c35).

[.91651] How a spot is chosen:

[.91674] - The game tries the 36 squares in a fixed order, spiraling out from the center of the 6×6 grid (rank 0 is the first tried) (order table 0x478418, loop 0x428f11-0x428f4e):

<!-- table .91799 rows .91800 .91845 .91877 .91907 .91935 .91963 .91995 -->
|  | Col 1 | Col 2 | Col 3 | Col 4 | Col 5 | Col 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Row 1 | 32 | 24 | 16 | 17 | 25 | 33 |
| Row 2 | 26 | 14 | 4 | 5 | 15 | 27 |
| Row 3 | 18 | 6 | 0 | 1 | 7 | 20 |
| Row 4 | 19 | 8 | 2 | 3 | 9 | 21 |
| Row 5 | 28 | 13 | 10 | 11 | 12 | 29 |
| Row 6 | 34 | 30 | 22 | 23 | 31 | 35 |

[.92028] - It takes the first legal spot whose footprint covers no bonus square (0x428f13-0x428f3e; legal 0x428f5b, bonus 0x428e44).

[.92099] - If every legal spot covers a bonus square, it takes the last legal spot in this order (0x428eba keeps the latest one it passes); with no legal spot, none is placed.

[.92174] Legal: the territory is land; the normal placement checks pass (Formulas 19); a shipyard needs a coast; only one City Center per territory.

## See also

Blocks of other systems that name this system's rules or code:

- [.149157] system 2, Turn structure: T2 / Optional timers: Auto End starts a countdown at both network sync points ... (names F18.1)
- [.149529] system 2, Turn structure: T4 / Start of game: each player picks a race (command 47, 0x45bc7c), then ... (names 0x45c7b5, 0x45ccc4, F29.1, Select Your Race)
- [.149923] system 2, Turn structure: T5 / Starting colony: 1 City Center, 1 Housing (both placed automatically, Formulas 35), ... (names Formulas 29, Formulas 35)
- [.150875] system 2, Turn structure: T8 / Network commands: types 2, 3, 9, 12, 49–52 and 55–59 only run ... (names 0x47fb60)
- [.18928] system 3, World map and territories: The planet is split into irregular territories that grow block by block from random ... (names 0x438ed2, 0x439469)
- [.152147] system 3, World map and territories: W1 / A Colonizer on the Build Settlement mission settles its territory at the ... (names Formulas 35)
- [.153048] system 3, World map and territories: W4 / Resources move between territories for a shipping fee set by the route ... (names 0x4294c2, 0x43c02e, 0x43c170, 0x43eba3)
- [.153558] system 3, World map and territories: W6 / Each territory's terrain is rolled at random against the Terrain sliders; nothing ... (names Formulas 18)
- [.154801] system 3, Settlement grid and placement: G6 / Square types: flat land (food), next to water (very good food), light ... (names 0x47f2d8)
- [.22465] system 4, Resources and transport: Art objects / Art Complex: each turn one object is made when a random ... (names 0x4b8600)
- [.157807] system 4, Resources and transport: R3 / Shipping is charged per unit of resource moved, at a price set ... (names 0x4b8600)
- [.159765] system 5, Colonists: population, labor, morale, taxes: P4 / Housing adds room for colonists, and spare room raises growth: growth falls ... (names 0x41f02c, 0x4b8600)
- [.165243] system 6, Buildings: B10 / Labor is not a fixed amount per worker: a construction site has ... (names 0x4b8600)
- [.165373] system 6, Buildings: B11 / Worker limits (code 0x4280c8, 0x4281d3): a building takes up to its table ... (names 0x4b8600)
- [.166172] system 6, Buildings: B13 / Putting colonists to work (0x42879b): the territory's automatic assignment runs first (0x4281d3); ... (names 0x4294c2)
- [.171373] system 9, Movement, combat and missions: C6 / Chance to hit depends on the target's ground (road +25, cover −25), ... (names 0x4b8600, Formulas 8)
- [.279251] system 10, Diplomacy, black market and random events: - The black market also opens by itself (Exe, 0x42b445, run at the start ... (names 0x44195c)
- [.583686] system 4, 2. Building yield: Exe (0x429d62, the five bars of one building; potential mode when its last argument ... (names 0x4b8600)
- [.50870] system 5, 4. Population growth and housing: - Housing capacity: 500 per Housing, 1,000 per Apartment Complex, 1,500 per Luxury Housing, ... (names 0x4b8600)
- [.51219] system 5, 4. Population growth and housing: - G = 12% plains, 10% forest, 7% swamp, 7% mountains (table 0x47f94c by ... (names 0x4b8600)
- [.52181] system 5, 6. Morale (answers P11): - O, overpopulation: if pop exceeds the terrain limit (2,000 plains, 1,500 forest, 1,000 ... (names 0x4b8600)
- [.52594] system 5, 6. Morale (answers P11): - Morale can rise by at most 10 per turn. The morale of a ... (names 0x4b8600)
- [.216044] system 4, 7. Taxes: F7.1 Tax as the code computes it (Exe, L-3 0x440405, per territory 0x43f5dc). Every ... (names 0x4b8600)
- [.218638] system 6, 10. Corrections and additions to the catalog: F10.1 Native Shrines and ancient artifacts (Exe; placement 0x43c420, check 0x42306f, find 0x441aea). Placement ... (names 0x428eba, 0x4294c2)
- [.252185] system 9, 11. Battles in detail: F11.1 Unit battle values (Exe; attack 0x423c2d, defense 0x423d6c, move delay 0x423eab, fire delay ... (names Formulas 8)
- [.254421] system 9, 11. Battles in detail: - Mind Blast applies when the unit is a Command Corps (type 15), its ... (names Formulas 29, Racial abilities)
- [.221511] system 8, 12. Moving on the world map (answers M2): The route cost is the sum of whole step costs; a last step that ... (names F18.2)
- [.59058] system 10, 13. Spying: - S spy race: row 42 of the working race table 0x4b8600 for the ... (names 0x4b8600, Select Your Race)
- [.59302] system 10, 14. Black-market scandals: - Chance per deal (%) = base × race factor ÷ 100, rounded down; ... (names 0x4b8600)
- [.190189] system 10, 15. Random events: F15.1 Event step (Exe, 0x448774, 0x447eb7; answers GAP-09 with F15.2–F15.8). After turn 8 with ... (names 0x44195c)
- [.63299] system 3, 19. Water: - Water squares in a settlement: the 6×6 grid is cut from the coastline ... (names 0x43c29e)
- [.63529] system 3, 19. Water: - A land territory with fewer than 8 land squares has all the sea ... (names Formulas 3)
- [.63913] system 3, 19. Water: - Shipyards and Hydroports can only be built in a territory that borders an ... (names 0x428ddf)
- [.286314] system 9, 20. How a battle runs: - Where a unit came from. Every move order (command 19) carries a territory ... (names 0x439737)
- [.72209] system 4, 22. Shipping costs (answers R5): - Humans pay 1 less per unit, never below 0 (race table row 47, ... (names 0x41f02c, Formulas 29)
- [.197021] system 2, 23. End-of-turn order (answers T6): F23.2 Turn loop (Exe, main routine 0x442dd1, loop 0x443188–0x443416; the step labels "0.1"–"0.8" and ... (names 0x441680)
- [.241456] system 2, 23. End-of-turn order (answers T6): - 3: one of the player's units is among the territory's invaders (units in ... (names 0x4b8600)
- [.73506] system 7, 24. Technology visibility and the Maug bonus: - Maug: learning a technology also makes the technologies two steps ahead visible, unless ... (names 0x41f02c, Formulas 29)
- [.211730] system 7, 24. Technology visibility and the Maug bonus: F24.1 Technology table at a new game (Exe, 0x44dfdc; race flag 0x44dd0e). A new ... (names 0x41f02c, 0x44195c)
- [.75537] system 10, 27. Mission effects: Every covert mission first checks whether the unit is caught (Formulas 13); a caught ... (names 0x4b8600)
- [.435527] system 10, 27. Mission effects: F27.6 Second-pass missions in the code (Exe, 0x451365; caught check 0x4511dc with the risk ... (names 0x41f3e0, 0x4294c2, Select Your Race)
- [.76777] system 5, 28. Riots and defections: - Riots: below the race's riot threshold (row 21 of the working race table ... (names 0x4b8600)
- [.571044] system 16, 29. Setup options from the code: - Layout of DEADLOCK.PRF (Exe; filled by 0x43ccf8, applied by 0x43ce4f; written with CREATE_ALWAYS ... (names 0x43ce4f)
- [.428165] system 2, 30. Random-number generator: The second is the runtime library's (seed 0x4b3e44, 64 bits; 0x4636fc): seed = seed ... (names 0x47fb60)
- [.639921] system 12, 33. How the original computer players work: Which personality each computer gets at a new game (0x441680, 0x4417e3-0x4418c7): the computer slots ... (names 0x441680)
- [.89317] system 12, 33. How the original computer players work: No cheating. Computer players act through the same order system as human players (every ... (names Formulas 29)
- [.291584] system 12, 33. How the original computer players work: - The Tech minister's orders choose research (0x419ef7) on every turn on which the ... (names 0x4af074)
- [.296082] system 12, 33. How the original computer players work: F33.4 The Hog Tied flag (Exe; computer flag 0x20: the Hog Tied preset, or ... (names Formulas 29)
- [.300863] system 12, 33. How the original computer players work: - Affordable but no site anywhere: the computer forms an Expand task force for ... (names 0x428eba, Formulas 35)
- [.312915] system 12, 33. How the original computer players work: - Square score (0x412f75): every free square, in a fixed order (0x478418), gets the ... (names 0x478418)
- [.341202] system 12, 33. How the original computer players work: - Warhead launch site (0x41a076(p, target); from 0x41aad4 and wanted building 0x41b55b): R = ... (names 0x428eba)
- [.344005] system 12, 33. How the original computer players work: - Territory counts (0x4206f5, before each computer player p's turn, p as viewer; run ... (names 0x41f462)
- [.349131] system 12, 33. How the original computer players work: - War decision (Bob only; the first step that returns non-zero ends it): (1) ... (names 0x428eba)
- [.364794] system 12, 33. How the original computer players work: - Setup (Exe; personality table 0x470b10; setups Senator Bob 0x4115ba, William the Cool 0x4117b0, ... (names 0x44195c)
- [.460592] system 12, 33. How the original computer players work: - Personality changes (0x414f00(p); each computer turn right after the territory counts, from 0x4362ca; ... (names 0x41f462)
- [.366860] system 12, 33. How the original computer players work: - Opening script runner (0x417800; called every turn by each personality's turn routine). While ... (names F18.2)
- [.394230] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.2 Menu state (Exe; 0x444592, run by the main window for WM_INITMENU, 0x4452cb, when ... (names 0x44d018)
- [.396294] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.4 Dialogs (Exe; 48 dialog templates; see dlglist.py). Templates and what opens them, where ... (names Select Your Race)
- [.404628] system 13, 37. Menus, keys and dialogs (answers GAP-20): Advice buttons: Territory Morale → Colony Upkeep: Morale; Set Tax Rates → Interface: Taxes ... (names Select Your Race)
- [.409912] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.10 Personal Settings and balloon help (Exe; dialog 13100, command 150 0x435a47, proc 0x45d73c: ... (names F29.2)
- [.411938] system 13, 37. Menus, keys and dialogs (answers GAP-20): Balloon help (0x4263d3, run on the ticks of the game timers, F37.6; window XenoBalloonWnd ... (names F29.1)
- [.414072] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.12 Tutorial (Exe; start menu Tutorial button 0x43d2f7 → setup 0x44d018; step machine 0x44d4c6, ... (names 0x44d018, F29.2)
- [.178113] system 2, All actions are commands: 46 / Choose the home (landing) territory / 0x446843 → 0x45ccc4 / T4 (names 0x45ccc4)
- [.245134] system 13, Event messages: - Category = the Message Viewing Options switch the message belongs to (dialog 14500). ... (names F29.2)
- [.120596] system 0, Data tables in the exe: 0x478418 / Automatic placement preference order (Formulas 35) (names 0x478418, Formulas 35)
- [.534371] system 0, Data tables in the exe: 0x47f3da, 0x47f3e2 / Planet Type presets Small to Huge (F18.1): 0x47f3da, 4 words, width ... (names 0x47f3da, F18.1)
- [.534755] system 0, Data tables in the exe: 0x4af45c / World Creation slider rows, 8 × 14 bytes (Width, Height, Territory Size, ... (names 0x47fb60, F18.1)
- [.535109] system 0, Data tables in the exe: 0x4af074, 0x4af088, 0x4af08c, 0x4af0a4 / Game Options: computer flags by skill, 5 dwords (0x28, ... (names 0x4af074, F29.2)
- [.535791] system 0, Data tables in the exe: 0x47fafc, 0x499bcc, 0x499c0c / Message switches, 16 dwords as the exe starts them (1, ... (names F29.2)
- [.541225] system 0, Data tables in the exe: 0x4808b4, 0x4808c4 / Black-market scandals (Formulas 14): by kind of deal (0 information, 1 ... (names 0x4b8600)
- [.121436] system 0, Key code locations: 0x428e44, 0x428eba, 0x4294c2 / Automatic building placement (Formulas 35) (names 0x428e44, 0x428eba, 0x4294c2, Formulas 35)
- [.121511] system 0, Key code locations: 0x4414c8 / Home settlement setup at game start (Formulas 35) (names 0x4414c8, Formulas 35)
- [.122059] system 16, Original file formats: - Palette: built at run time as 256 colors in the table at 0x4afbf0 ... (names 0x43965c)
- [.653540] system 16, Save file layout: No block writer or reader compares the byte count that WriteFile or ReadFile hands ... (names 0x47fb60)
- [.498833] system 16, Save file layout: 3 / World seeds / 0x43768a / 0x14 bytes from 0x47fb60 (world seeds 0x47fb60, ... (names 0x47fb60)
- [.499012] system 16, Save file layout: 5 / Race table / 0x437721 / 0x2F4 bytes from the working race table ... (names 0x4b8600)
- [.959873] system 16, What a saved game does not hold: Continent links: continents next to each continent (+0x8) and two steps away (+0xc) / ... (names 0x41fbd8)
- [.960712] system 16, What a saved game does not hold: Number of territories of each continent (+0x6) / 0x4b8f7e + 0x14E × continent / ... (names 0x41f462)
- [.964436] system 16, What a saved game does not hold: Cleared or set again by every load (the reset 0x44195c that runs before the ... (names 0x44195c)
- [.967909] system 16, What a saved game does not hold: Working race table / Load from the start menu: built again from the racial ... (names 0x41f02c)
- [.968122] system 16, What a saved game does not hold: Interface settings and display state are not part of a saved game, and a ... (names F29.2)
- [.507214] system 16, Game header (block 2): 0x04 / 4 / 0x4ed504 / Game seed / F18.2 (names F18.2)
- [.507605] system 16, Game header (block 2): 0x1C / 4 / 0x47fb58 / Computer skill / 0 Hog Tied to 4 ... (names F29.1)
- [.508573] system 16, Game header (block 2): 0x54 / 4 / 0x47fb88 / Racial abilities / Setup option (Formulas 29) (names Formulas 29, Racial abilities)
- [.508998] system 16, Player records (block 4): The block is player count × 0x1092 bytes from 0x4ed50c (writer 0x4376c6, reader 0x4376ed), ... (names 0x4ee59e)
- [.512370] system 16, Territories (block 11): The writer 0x437dbe saves territories 1 to the territory count (0x47fb68); territory 0 is ... (names 0x4ee59e)
- [.513075] system 16, Territories (block 11): 0x00 / 0x1A / Name / Text (0x44e07e) (names 0x44e07e)
- [.513968] system 16, Territories (block 11): 0x74 / 1 / Marker cell / Index into the cell list (+0x80) of ... (names 0x43c02e)
- [.515059] system 16, Buildings (block 9): The writer 0x437a58 counts the records in use (type byte +0x4 not 0) of ... (names 0x4294c2)
- [.522741] system 16, Computer players (block 12): The writer 0x4380d8 first checks every task force (0x41c0b8: a member slot whose unit ... (names 0x44195c)
- [.525990] system 16, Small blocks (1, 3, 5, 6, 7, 8): World seeds (3): 0x14 bytes from 0x47fb60, written by 0x43768a and read back to ... (names 0x43965c, 0x47fb60, F18.2)
- [.526488] system 16, Small blocks (1, 3, 5, 6, 7, 8): Race table (5): the working race table 0x4b8600 as made at game start from ... (names 0x4b8600)
- [.527719] system 16, Small blocks (1, 3, 5, 6, 7, 8): World cells (8): width × height cells (block 3), row by row, 10 bytes ... (names 0x4ee59e, F18.2)
- [mghqw6rscwp.1230] system 13, U1 Screen flow: The program runs startup once, then loops: start menu → setup screens → new-game ... (names F29.3)
- [mghqw6rscwp.1880] system 13, U1 Screen flow: - Intro (0x43cb4e): DEADLOCK.PRF is read (F29.2), then video MISC\INTRO1L plays (MISC\INTRO1H when Use ... (names 0x43cb4e, F29.2)
- [mghqw6rscwp.2356] system 13, U1 Screen flow: U1.2 Start menu and setup (each game). The setup chain of F29.3 (0x43de1c): start ... (names 0x43de1c, F29.3)
- [mghqw6rscwp.229914] system 13, U1 Screen flow: Setup states and launch words (session 87; not a rule; F29.3). Setup (0x43de1c) loops ... (names 0x43de1c, F29.3)
- [mghqw6rscwp.192186] system 13, U1 Screen flow: Loading a saved game (session 57). The load command (0x4387fc: File menu 120 and ... (names 0x43965c, 0x44195c, 0x47fb60)
- [mghqw6rscwp.439834] system 13, U1 Screen flow: After the load, a load from the start menu and a Load Game during ... (names 0x41f02c, 0x43ddcd)
- [mghqw6rscwp.150351] system 13, U1 Screen flow: Waiting for Game (0x43cc73; not a rule; session 50). Opened on a joining computer ... (names F29.3)
- [mghqw6rscwp.2781] system 13, U1 Screen flow: U1.3 New-game screens (0x441680, main-routine call 23), in this order. (names 0x441680)
- [mghqw6rscwp.2853] system 13, U1 Screen flow: - Select Your Race (dialog 9800, 0x45bcef; T4). (names Select Your Race)
- [mghqw6rscwp.2900] system 13, U1 Screen flow: - Approaching Gallius IV (dialog 9850): the progress box while the world is built, ... (names 0x439737, F18.2)
- [mghqw6rscwp.3028] system 13, U1 Screen flow: - Select Your Landing Site (template 9875, 0x45cd1c; F29.1). (names 0x45cd1c, F29.1)
- [mghqw6rscwp.157365] system 13, U2 Main window: Button state (session 52). When a settlement view opens outside the tutorial (0x44b0d5 calls ... (names 0x44195c)
- [mghqw6rscwp.132637] system 13, U2 Main window: Dialog backgrounds and frames (session 48). Dialogs are painted with Windows drawing calls, not ... (names Select Your Race)
- [mghqw6rscwp.154073] system 13, U2 Main window: Dialog placement and default button (session 51). Most dialogs are placed by 0x441339: x ... (names 0x45c91e)
- [mghqw6rscwp.237018] system 13, U3 Menus, keys and mouse: Menu and key table in the code (session 88; data file menus_keys.json). The main ... (names 0x44195c)
- [mghqw6rscwp.238645] system 13, U3 Menus, keys and mouse: Menu state in the code (session 88; menus_keys.json menu_state; the rule is F37.2). The ... (names 0x44d018)
- [mghqw6rscwp.247925] system 13, U3 Menus, keys and mouse: Keys in the battle view (session 90; menus_keys.json battle_keys; the rule is F37.1). The ... (names 0x44195c, 0x44d018)
- [mghqw6rscwp.59435] system 13, U4 World map view: - Centering (0x43532a, world view only): the origin is set so that a cell ... (names 0x438b0f, 0x438b94)
- [mghqw6rscwp.190283] system 13, U4 World map view: - What a point on a territory's 4 × 3 info block hits (0x43417e(x, ... (names 0x43c02e)
- [mghqw6rscwp.144036] system 14, U4.6 World picture: World picture (0x43f115; session 50). It is more than a picture: its sea and ... (names 0x439737, 0x47fb60, F18.2)
- [mghqw6rscwp.145164] system 14, U4.6 World picture: - Cell kinds (0x43eba3, cell byte +5, W4): 0 ocean, 1 swamp, 2 forest, ... (names 0x43eba3)
- [mghqw6rscwp.65996] system 13, U5 Settlement view: - Square by square: the moving sprites of list 0x4bce88 up to a depth ... (names 0x47f2d8)
- [mghqw6rscwp.221750] system 13, U6 Dialogs: Esc and the close box (session 85). Every template except 9800 Select Your Race ... (names Select Your Race)
- [mghqw6rscwp.243564] system 13, U6 Dialogs: Keys in dialogs (session 89; menus_keys.json dialog_keys). None of the 63 dialog procedures (60 ... (names Select Your Race)
- [mghqw6rscwp.7322] system 13, U6.1 Setup dialogs: 8900 Deadlock: Planetary Conquest (start menu, setup state 2, 0x43d264; proc 0x45e01e) — 222 ... (names 0x43d264, F29.3)
- [mghqw6rscwp.7902] system 13, U6.1 Setup dialogs: 9000 Game Options (setup; setup state 8, 0x43d526; proc 0x459805) — 364 × 204, ... (names 0x43d526, F29.2)
- [mghqw6rscwp.166950] system 13, U6.1 Setup dialogs: Behavior (proc 0x459805; session 53): init 0x459273 and commands 0x45957c (what they set and ... (names 0x45957c, F18.1)
- [mghqw6rscwp.9752] system 13, U6.1 Setup dialogs: 9700 Planet Type (setup state 9, 0x43d7fc; proc 0x43d678) — 192 × 123, MS ... (names 0x43d7fc, F18.1)
- [mghqw6rscwp.10212] system 13, U6.1 Setup dialogs: 9750 World Creation (setup state 10, 0x43d8e4; proc 0x45ec40) — 247 × 196, MS ... (names 0x43d8e4, F18.1)
- [mghqw6rscwp.171453] system 13, U6.1 Setup dialogs: Sliders (session 54; rules F18.1): at init (0x45eb54) controls 16–23 get the window procedure ... (names 0x45e724, F18.1)
- [mghqw6rscwp.445773] system 13, U6.1 Setup dialogs: Buttons of 9750 (0x45eb74): OK (1) copies the chosen Terrain Color (0x57f80c) to 0x47fb6c ... (names 0x45eb74)
- [mghqw6rscwp.11275] system 13, U6.1 Setup dialogs: 9800 Select Your Race (0x45bcef, proc 0x45bbe9; T4) — 241 × 250, MS Sans ... (names Select Your Race)
- [mghqw6rscwp.12045] system 13, U6.1 Setup dialogs: 9850 Approaching Gallius IV (world-building progress; modeless, opened at 0x439762 for a new game, ... (names 0x439737, F18.2)
- [mghqw6rscwp.12447] system 13, U6.1 Setup dialogs: 9875 Select Your Landing Site (0x45cd1c, proc 0x45ca9b; F29.1) — 222 × 255, MS ... (names 0x45cd1c, F29.1)
- [mghqw6rscwp.365698] system 13, U6.1 Setup dialogs: Pick prompt (0x45c6c7, at the init 0x45c91e and each time the turn to pick ... (names 0x45c66a, 0x45c7b5, 0x45c91e, 0x45cd1c)
- [mghqw6rscwp.12985] system 13, U6.1 Setup dialogs: 8 / text / / 7, 205, 209, 19 / landing-site text (F29.1) (names F29.1)
- [mghqw6rscwp.38177] system 13, U6.5 Network dialogs: 8975 Multi-Player Setup (setup state 4, 0x43d43f; proc 0x45b0fc; F29.3) — 232 × 136, ... (names 0x43d43f, F29.3)
- [mghqw6rscwp.68769] system 13, U6.5 Network dialogs: Behavior (0x45b0fc): Play on TEN (15) and Play on Mplayer (16) are disabled when ... (names F29.3)
- [mghqw6rscwp.39095] system 13, U6.5 Network dialogs: 8980 Enter Name (setup state 7, 0x43d642; proc 0x43d569; F29.3) — 166 × 74, ... (names 0x43d569, 0x43d642, F29.3)
- [mghqw6rscwp.39401] system 13, U6.5 Network dialogs: 9100 Modem/Serial Link Configuration (setup state 6, 0x43d4e7; proc 0x459ce7; F29.3) — 271 × ... (names 0x43d4e7, F29.3)
- [mghqw6rscwp.40666] system 13, U6.5 Network dialogs: 9200 Join a Network Game (setup state 11, 0x43d93d; proc 0x459d68; F29.3) — 178 ... (names 0x43d93d, F29.3)
- [mghqw6rscwp.70891] system 13, U6.5 Network dialogs: Behavior (0x459d68): on opening it clears the game list (20 slots of 0x52 bytes ... (names 0x43c89c, F29.3)
- [mghqw6rscwp.215213] system 13, U6.5 Network dialogs: Host start failure boxes (setup state 12, 0x43d9b2; not a rule; session 76). Unless ... (names 0x43d9b2)
- [mghqw6rscwp.168068] system 13, U6.5 Network dialogs: Waiting for More Players box (template 10400, modal, proc 0x45a6cc; not a rule except ... (names 0x410aff, F29.3)
- [mghqw6rscwp.102667] system 13, U6.5 Network dialogs: Re-synching Machines box (network games only; 0x44236c, proc 0x44214a; rules F23.2). While a machine ... (names Select Your Race)
- [mghqw6rscwp.43629] system 13, U6.6 Debug and unused dialogs: 8950 Game Style (setup state 3, 0x43d3c2, opener 0x43d3fa; proc 0x43d323; F29.3) — 218 ... (names 0x43d13b, 0x43d264, 0x43d323, 0x43d3c2)
- [mghqw6rscwp.260925] system 14, U10 Art by screen: 0x484c6c / the list above / 7 / 200 × 248 / Race still ... (names Select Your Race)
- [mghqw6rscwp.252206] system 14, U10 Art by screen: Color tables in the exe (session 92; rewrite data palette.csv lists every color, every ... (names 0x410aff, 0x43965c, 0x43d264, 0x43d7fc)
- [mghqw6rscwp.96835] system 15, U11 Sound and video cues: Select Your Race / none (music stopped first) / 0x44f592 at 0x4417a5 / U1.3 (names Select Your Race)
- [mghqw6rscwp.99068] system 15, U11 Sound and video cues: Start-up / Program start / MISC INTRO1, then INTRO2 (L or H by Use ... (names 0x43cb4e)
- [mghqw6rscwp.99198] system 15, U11 Sound and video cues: Select Your Race (9800) / A race button is chosen / RACE_CH … RACE_UV ... (names Select Your Race)
- [mghqw6rscwp.99368] system 15, U11 Sound and video cues: Approaching Gallius IV (9850) / World built for a new game (0x439737) or a ... (names 0x439737)
- [mghqw6rscwp.277285] system 15, U11 Sound and video cues: Movie size, place, frames and closing (session 103; rewrite data audio_video.json, video_rules). Every movie ... (names 0x439737, Select Your Race)
- [mghqw6rscwp.126812] system 13, U12 Screenshots: Captures of the running game (DEADLOCK.exe v1.31, GOG) taken with computer use on 2026-12-03 ... (names F29.3)
- [mghqw6rscwp.127920] system 13, U12 Screenshots: 9800_select_race.png / 9800 Select Your Race / — / — / 1024 × 768 ... (names Select Your Race)

## Data

| File | Object | Address | Spec |
| --- | --- | --- | --- |
| formula_tables.json | tables.placement_order | 0x478418 | Formulas 35 .91799, F33.8 .312915 |
| races.csv | (whole file) | 0x499184 0x41f02c 0x4b8600 | Formulas 29 |
| setup.json | tables.planet_type_presets |  | F18.1 .229273, table .229680 |
| setup.json | tables.terrain_color_paintings | 0x4af448 | UI paintings .270416 |
| setup.json | tables.world_creation_sliders | 0x4af45c | F18.1 .229965 |
| setup.json | tables.skill_flags | 0x4af074 | F29.2 .247763, presets .83458, flag bits .397667 |
| setup.json | tables.skill_names | 0x4a1148 |  |
| setup.json | tables.racial_abilities_names | 0x4a1410 | Game Options .431347 |
| setup.json | tables.version_limits | 0x479338 | Appendix .138917, T8 .150875 |
| setup.json | tables.setup_defaults |  | F29.2 .247763, timers .230556 |
| setup.json | tables.message_switches | 0x47fafc | Message categories .245134 |
| setup.json | tables.tutorial_setup |  | F29.2 .249289, F37.12 |
| strings.json | tables.territory_names |  | F18.2 .448687; Appendix save layout .513075 (name field 0x1a bytes) |
| audio_video.json | tables.video_calls, also read here by 0x43cb4e (listed under system 15) |  | Assets: Videos .110006, .247584 |
| audio_video.json | tables.video_rules, also read here by 0x43cb4e (listed under system 15) |  | Assets: Videos .110006, .276379 |
| buildings.csv | (whole file), also read here by 0x428e44, 0x428eba, 0x4294c2, 0x4414c8 (listed under system 6) | 0x4979a4 0x497f1c 0x42c277 | Appendix .119505 |
| dialogs.json | opening, also read here by 0x43ddcd, 0x43de1c, 0x45c91e (listed under system 13) |  |  |
| dialogs.json | control_calls, also read here by 0x45c91e (listed under system 13) |  |  |
| dialogs.json | message_box, also read here by 0x43de1c (listed under system 13) |  |  |
| palette.csv | (whole file), also read here by 0x410aff, 0x43965c, 0x43d264, 0x43d7fc, 0x43de1c (listed under system 14) | 0x4afbf0 0x4af4f0 0x457ba2 |  |
| save_layout.json | records, also read here by 0x43ddcd (listed under system 16) |  |  |
| save_layout.json | settings_file, also read here by 0x43cb4e, 0x43ce4f, 0x43ddcd (listed under system 16) |  |  |
| setup.json | tables.victory_cities, also read here by 0x43d13b (listed under system 11) | 0x4af08c | V1 .174451, Game Options .431347 |
| strings.json | tables.string_pointers, also read here by 0x43c89c, 0x43cb4e, 0x43d569, 0x4414c8, 0x44e07e, 0x45c91e, 0x45cda6 (listed under system 13) | 0x4a1054-0x4a1a97 (657 dword slots; the strings they point to follow from 0x4a1a98) | Appendix .545481 (the block), .535609 (0x4a1148, 0x4a1410), .540420 (0x4a1300), .540970 (0x4a1314) |
| strings.json | tables.code_literals, also read here by 0x43cb4e, 0x43d4d3, 0x44e07e, 0x45c91e (listed under system 0) |  | Developer labels .203002; DEBUG.TXT .205019; command codes F37.8 .406075 |
| technologies.csv | (whole file), also read here by 0x4414c8 (listed under system 7) | 0x498be4 0x45ade8 0x4977a4 | Formulas 24, Appendix .526746 |
| units.csv | (whole file), also read here by 0x4414c8 (listed under system 8) | 0x498540 0x498798 0x430b2b | Appendix .119788 |

## Code map

Tracker rows of this system (by their Spec ref, else by their address in this system's blocks).

| Row | Address | Item | Status | Spec ref |
| --- | --- | --- | --- | --- |
| 7 | 0x499184 | Race table, 54 rows x (7 races + neutral) | Documented | Formulas 8, 29 |
| 8 | 0x4b8600 | Working race table (copied at game start) | Documented | Formulas 8 |
| 16 | 0x478418 | Automatic placement order | Documented | Formulas 35 |
| 53 | 0x47d4bc | World growth neighbor offsets | Documented | F18.2 |
| 58 | 0x47f2d8 | Bonus kind by square type | Documented | Formulas 3 |
| 60 | 0x47f3da | Planet Type presets (size, terrain words) | Documented | F18.1 |
| 61 | 0x47f4cc | Mountain roll table (3 x 3) | Documented | W4 |
| 76 | 0x499e5c | Territory name counters by terrain (runtime) | Documented | F18.2 |
| 77 | 0x49bbee | Territory name lists by terrain | Documented | F18.2 |
| 91 | 0x4af074 | Computer skill preset flags | Documented | F29.2, Appendix |
| 94 | 0x4af298 | Landing score by terrain | Documented | F29.1 |
| 171 | 0x44195c | Main routine, call 21 "ResetVariables": clear game records, seed random numbers ("GameSeed") | Documented | F24.1, F23.2, Appendix: Developer labels |
| 172 | 0x43de1c | Main routine, call 22 "GetGameOptions": game options dialog | Documented | F29.3 |
| 173 | 0x441680 | Main routine, call 23: new game, per-player setup (500 credits) | Documented | Formulas 29, F23.2, F33.16, F18.2 |
| 178 | 0x41f02c | Main routine, call 28: build working race table from setup option | Documented | Formulas 8, 29 |
| 336 | 0x470156 | Unable to load Deadlock on Mplayer game options from registry! Please make sure MPDLEXT.D... | Not a rule | F29.2 |
| 340 | 0x477321 | Error: Too many continents on the world. | Not a rule |  |
| 355 | 0x4a26d9 | The game you have attempted to join is a different version of Deadlock. You must have mat... | Documented | F29.3 |
| 358 | 0x4a34da | The Uva Mosk produce more energy, iron, endurium, and wood than any other race. Their foo... | Not a rule |  |
| 366 | 0x4a419d | Can't Land: Ocean Territory | Documented | F29.1 |
| 367 | 0x4a41b9 | Can't Land: Adjacent to enemy colony. | Documented | F29.1 |
| 368 | 0x4a41f1 | Can't Land: Owned by %s | Documented | F29.1 |
| 436 | 0x410aff | Function | Documented | F29.3 |
| 695 | 0x41f02c | Build working race table from setup option | Documented | Formulas 8, 29 |
| 701 | 0x41f3e0 | Count building sites in a territory's grid | Documented | F29.1 |
| 702 | 0x41f40a | Count neighboring land territories | Documented | F29.1 |
| 703 | 0x41f462 | Function | Documented | F29.1 (.228350) |
| 710 | 0x41fac4 | Function | Documented | F18.2 |
| 711 | 0x41fbd8 | Function | Documented | F18.2 |
| 921 | 0x428ddf | Does a territory border a territory of a given terrain | Documented | F29.1 |
| 922 | 0x428e44 | Automatic building placement | Documented | Formulas 35 |
| 923 | 0x428eba | Automatic building placement | Documented | Formulas 35 |
| 930 | 0x4294c2 | Automatic building placement (place by type) | Documented | Formulas 35, F23.5 |
| 1211 | 0x438960 | Function | Documented | F18.2 |
| 1213 | 0x438b0f | Function | Documented | F18.2 |
| 1214 | 0x438b94 | Function | Documented | F18.2 |
| 1215 | 0x438c49 | Function | Not a rule |  |
| 1216 | 0x438ca2 | Function | Documented | F18.2 |
| 1217 | 0x438dbe | Function | Documented | F18.2 |
| 1218 | 0x438e61 | Function | Documented | F18.2 |
| 1219 | 0x438ed2 | Function | Documented | F18.2 |
| 1221 | 0x439225 | Function | Documented | F18.2 |
| 1223 | 0x4393e7 | Function | Documented | F18.2 |
| 1224 | 0x439469 | Function | Documented | F18.2 |
| 1225 | 0x4395c0 | Function | Documented | F18.2 |
| 1226 | 0x43965c | Function | Not a rule | F18.2, UI U10.1 |
| 1227 | 0x439737 | Function | Documented | F18.2 |
| 1283 | 0x43bf04 | Function | Documented | F18.2 |
| 1284 | 0x43bf4a | Function | Not a rule |  |
| 1286 | 0x43bfed | Function | Documented | F18.2 |
| 1287 | 0x43c02e | Function | Not a rule | W4 |
| 1288 | 0x43c080 | Function | Documented | F18.2 |
| 1289 | 0x43c170 | Function | Documented | W4, F18.2 |
| 1290 | 0x43c29e | Function | Documented | Formulas 3 (.50000) |
| 1291 | 0x43c2f7 | Function | Documented | Formulas 3 (.50561) |
| 1296 | 0x43c563 | Function | Documented | Formulas 3 (.50092) |
| 1298 | 0x43c89c | Function | Not a rule | F29.3 |
| 1301 | 0x43cb4e | Intro videos and load DEADLOCK.PRF | Documented | F29.2, F37.10 |
| 1304 | 0x43ce4f | Set the options from a DEADLOCK.PRF record | Documented | F29.2 |
| 1308 | 0x43d135 | Function | Not a rule | F29.3 |
| 1309 | 0x43d13b | Apply Planet Type preset and setup limits (no dialog) | Documented | F18.1, F29.3 |
| 1310 | 0x43d264 | Function | Not a rule | F29.3 |
| 1311 | 0x43d323 | Function | Not a rule | F29.3, UI U6.6 |
| 1312 | 0x43d3c2 | Function | Not a rule | F29.3, UI U6.6, UI U1.2 |
| 1313 | 0x43d43f | Function | Not a rule | F29.3, UI U1.2, UI U6.5 |
| 1314 | 0x43d4d3 | Function | Not a rule | F29.3, UI U6.6 |
| 1315 | 0x43d4e7 | Function | Not a rule | F29.3 |
| 1316 | 0x43d526 | Function | Not a rule | F29.3 |
| 1317 | 0x43d569 | Function | Not a rule | F29.3 |
| 1318 | 0x43d642 | Function | Not a rule | F29.3 |
| 1320 | 0x43d7fc | Planet Type dialog: apply preset or open World Creation | Documented | F18.1 |
| 1321 | 0x43d8e4 | Function | Not a rule | F29.3 |
| 1322 | 0x43d93d | Function | Not a rule | F29.3 |
| 1323 | 0x43d9b2 | Function | Not a rule | F29.3 |
| 1324 | 0x43dd46 | Function | Not a rule | F29.3 |
| 1325 | 0x43ddcd | Start menu Load Game (setup state 14): load a game, or read DEADLOCK.PRF again when none is loaded | Documented | F29.2, F29.3, F23.2 |
| 1326 | 0x43de0a | Function | Not a rule | F29.3 |
| 1327 | 0x43de10 | Function | Not a rule | F29.3 |
| 1328 | 0x43de16 | Function | Not a rule | F29.3 |
| 1329 | 0x43de1c | Function | Not a rule | F29.3 |
| 1338 | 0x43eba3 | Function | Documented | W4 |
| 1393 | 0x441497 | Computer advantage: adjust race values by +/-20 | Documented | Formulas 29 |
| 1394 | 0x4414c8 | Home settlement setup at game start | Documented | T5, Formulas 29, 35 |
| 1395 | 0x441680 | New game: per-player setup (500 credits) | Documented | Formulas 29, F18.2 |
| 1396 | 0x44195c | ResetVariables: clear game records, reset technology table | Documented | F24.1 |
| 1705 | 0x44d018 | Fixed setup, probably the tutorial | Documented | F29.2, F37.12, F37.2 |
| 1721 | 0x44e038 | Function | Not a rule |  |
| 1722 | 0x44e07e | Function | Documented | F18.2 |
| 1951 | 0x45957c | Game Options dialog handler | Documented | F18.1 |
| 2001 | 0x45c58c | Mark territories barred for landing (flag bit 0x4) | Documented | F29.1 |
| 2002 | 0x45c62d | First territory a human may land on | Documented | F29.1 |
| 2003 | 0x45c66a | Prepare a landing pick: strict marking, else relaxed | Documented | F29.1 |
| 2005 | 0x45c7b5 | Function | Not a rule | F29.1 |
| 2006 | 0x45c808 | Landing timer: computer players pick automatically | Documented | F29.1 |
| 2008 | 0x45c91e | Function | Documented | F29.1 |
| 2011 | 0x45cb34 | Computer landing pick: best-scoring legal territory | Documented | F29.1 |
| 2012 | 0x45ccc4 | Command 46: set a player's home territory | Documented | T4, F29.1 |
| 2013 | 0x45cd1c | Function | Documented | F29.1 (.228350) |
| 2014 | 0x45cda6 | Landing screen hover text | Documented | F29.1 |
| 2052 | 0x45e724 | World Creation sliders: Oceans..Mountains total 100 | Documented | F18.1 |
| 2058 | 0x45eb74 | World Creation dialog: OK copies sliders to world parameters | Documented | F18.1 |
| 2487 | 0x4ee59e | World cells, 40 x 40 x 10 bytes, rows of 0x190 (run-time cells) | Documented | F18.2, Appendix Save file layout |
| 2494 | 0x47fb60 | World settings record, 20 bytes (save block 3) | Documented | F18.2, Appendix Save file layout |
