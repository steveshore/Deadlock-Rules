# 5 Colonists (growth, morale, riots, workers)

<!-- made by rewrite/tools/docs.py from spec rev 2855, UI doc rev 1065, tracker rev 310; do not edit: change rewrite/docs/plan.json or the source documents -->

Pseudocode of this system: [pseudocode/05_colonists/README.md](../pseudocode/05_colonists/README.md) (entry routines, call tree, build order; one file per routine in that folder).

## Overview

Colonists live in territories and are counted in icons of 100 (P1). A territory's housing sets how many it holds: 500 per Housing, 1,000 per Apartment Complex, 1,500 per Luxury Housing, times the owner's housing factor, row 18 of the working race table 0x4b8600 (ChCh-t 200% with Standard racial abilities), a flat 400 for one unfinished or damaged, never above 5,000 (Formulas 4, 0x43f788). Colonists above the room are removed in the growth pass at the end of turn (0x43f847), not at once.

Growth runs each turn in economy pass L-12 (0x43f847): the terrain's growth % (`formula_tables.json` growth_by_terrain) falls as the territory fills, times the race growth modifier, doubled by Fast Production; message 45 says when a territory is full (Formulas 4).

Morale is a running percentage per territory, updated in pass L-13 (0x43fef6, one territory 0x43fd2c): taxes, overpopulation, starvation, units on Patrol, units on Suppress Population (F6.1), culture output and art objects add up, and morale rises by at most 10 a turn; the morale of a colony whose working race table row 21 (riot threshold) is 0 is fixed at 80 (the Cyth with Standard racial abilities, 0x43fd67; Formulas 6; the tables tax_morale, overpopulation_limit and starvation_morale).

Only happy colonists work. The split 0x440114 takes morale rounded up to the next 10 and adds a quarter of what is left to 100: the happy icons are the population times that share ÷ 10,000, rounded down, at least 1, and the unhappy icons are the population ÷ 100 less the happy ones, never below 0 (P2); unhappy ones stay home in the housing and show the unhappy colonist figures (P5). Which buildings get the workers is B11 to B14 in system 6.

Pass L-15 (0x4401ae) then handles riots and defections (F28.1): in every owned territory with colonists a defection roll first, a random number below 100 from the second generator ('Revolt', 0x4401e5), made also where no unit is on Suppress Population, though it succeeds only below their total S, so only there can colonists defect (F28.3); otherwise, only when morale is not rising, a (riot threshold − morale)% chance of a riot below the race's threshold, a warning when that roll fails or morale is below twice the threshold (F28.2). A riot kills colonists and damages buildings (0x440045); damage is labor still to do, repaired as construction (F28.4, system 6).

Tax levels are set colony-wide and per territory (P10); what taxes yield is system 4. The race values (growth modifier, housing factor, riot threshold) are Formulas 8 in system 1; scandals that cut morale are system 10; the settlement view's colonist icons (U5.4) and the Territory Morale dialog 18300 are system 13.

Read in this order: Rules (the colonists table), then Formulas 4, 6 and 28, then See also.

## Rules (spec catalog)

### [.23169] Colonists: population, labor, morale, taxes

[.23213] Colonists are the workforce: you drag them onto buildings and construction sites (0x4458c0, 0x4284af), or let the game put the idle ones to work (0x445a07, 0x42879b, 0x4281d3). Only happy ones work; a territory with colonists always has at least one happy colonist icon (0x440114).

<!-- table .159138 rows .159139 .159154 .159232 .159603 .159765 .160168 .160290 .160476 .160784 .161078 .161327 .161618 -->
| # | Rule | Tag |
| --- | --- | --- |
| P1 | Population is counted in icons of 100 colonists (W5, Formulas 28). | Exe |
| P2 | Only happy colonists work (code 0x440114, Formulas 28): take morale rounded up to the next 10, add a quarter of what is left to 100; the happy icons are the population times that share ÷ 10,000, rounded down, and at least 1 when the territory has colonists (0x440149-0x440177); the unhappy icons are the population ÷ 100, rounded down, less the happy icons, never below 0 (0x440179-0x4401a4). The share is thus taken of the colonists, not of whole icons: 1,299 colonists at a share of 77% have 10 happy icons and 2 unhappy ones, where 77% of their 12 icons would give 9. So even at 0 morale a quarter of the colonists work. More workers on a building or site means more output or faster building, up to its worker limit (B11). | Exe |
| P3 | Housing sets how many colonists a territory holds; colonists above it are removed at the end of turn, in the population growth pass (0x43f87e-0x43f88a; Formulas 4), so a territory that loses housing or receives defectors keeps them until then; disbanding a Colonizer there also cuts the population to the housing at once (U6). Lose all housing and the territory has no colonists after that pass. | Exe |
| P4 | Housing adds room for colonists, and spare room raises growth: growth falls as a territory fills up (Formulas 4). Housing upgrades itself to Apartment Complex, then Luxury Housing: neither needs a technology (building table byte 37 = 0), so in an owned territory every Housing and Apartment Complex gets the Upgrade bar as its only bar, at 100% (0x4285cf, 0x429ad6). Its workers are the colonists living there and its worker limit is its room in icons (5 or 10, times row 18 of the working race table 0x4b8600, so doubled for the ChCh-t with Standard racial abilities; B11, 0x4280c8, 0x428149). Each turn it adds the Formulas 2 output for them × the race's upgrade % (race-table row 17: 100 for every race; the ±20 computer race values are undone before the first turn, 0x41f02c at 0x44310d) / 100, doubled by Fast Production; 10 a turn with nobody at home. Housing → Apartment Complex needs 120, Apartment Complex → Luxury Housing 150 (Formulas 31), so a full Housing upgrades in 2 turns. Message 58 reports it (0x42a5c5). | Exe |
| P5 | Unhappy colonists don't work; they stay home in the housing (P2, B11). In the settlement view each Housing shows the happy colonists at home, then unhappy ones up to its free room (0x44ac60, 0x44ab43). Unhappy icons play the second animation of the race's colonist figures (groups 086–092, sprite state 1, 0x4218ad); happy ones play the first. The red outline seen in play is that animation's art, not something the code draws. | Exe |
| P6 | Morale goes down with: high taxes, food running out, overpopulation, units on Patrol in the territory, black-market scandals, and rival Subvert missions (Formulas 6, 14, 27). | Exe |
| P7 | Morale goes up with lower taxes, culture output (up to +25 a turn) and art objects (+2 each, up to +10), and rises by at most 10 a turn (Formulas 6). Overpopulation only costs morale; culture and low taxes can make up for it. | Exe |
| P8 | Suppress Population mission (only for a unit that hasn't moved this turn, U10): adds a morale bonus, and each turn gives the same chance that a group of colonists defects to a rival, possibly taking a technology (Formulas 6, 28). The bonus is the total attack of the units on the mission there, and it lasts until the mission ends (F6.1, F28.3). | Exe |
| P9 | Riots from unhappiness depend on morale only: below the race's riot threshold there is a (threshold − morale)% chance each turn of a riot that kills colonists and damages buildings (Formulas 28). There is no such roll in a turn when the morale total worked out for the next turn is above the present morale (0x44032e-0x440339), or when the defection roll of the territory succeeds, even if then nobody leaves (0x4401f2, F28.1). Black-market scandals start riots whatever the morale is (0x4486b6-0x4486f2). Starvation leads to riots only through its morale penalty. | Exe |
| P10 | Tax levels: none, minimal, light, moderate, heavy, oppressive. The colony-wide level is set with command 33 (0x435d3e). Each territory can be set only one step above or below it (command 34, 0x4335f3 accepts −1, 0 or +1; Formulas 7). | Exe |
| P11 | Morale is a running percentage per territory (Formulas 6). The happy and unhappy colonist icons follow the split in P2, and the settlement view uses the same code for your own territories (0x44ac60), so at 95% morale every icon is happy. Checked in play (GAP-29, a Tarth save, turns 72–73): a territory of 50 colonists at 90% morale showed 4 unhappy (92% happy = 46 icons), and none once morale reached 91%; the toolbar's happy and unhappy counts are totals over all your territories. Growth, morale and tax formulas are in Formulas 4, 6 and 7. | Exe |

## Code behavior (spec Formulas)

### [.50836] 4. Population growth and housing

[.50870] - Housing capacity: 500 per Housing, 1,000 per Apartment Complex, 1,500 per Luxury Housing, times the owner's race housing factor (an unowned territory counts 100%; row 18 of the working race table 0x4b8600, 0x43f80d: with Standard racial abilities ChCh-t 200%, every other race 100%; 0x43f788). A Housing, Apartment Complex or Luxury Housing counts only when finished: its materials are in (building +2 bit 0x2) and no labor is left. Until then, and while it is damaged (F28.4), each counts a flat 400, not multiplied by the race factor. Hard cap 5,000.

[.51046] - Growth per turn:

<!-- code .51064 -->
```
\text{growth \%} = G_{\text{terrain}} \times \left(100 - \frac{\text{pop}/\text{capacity} \times 100}{2}\right) \times \frac{R_{\text{growth}}}{10{,}000}
```

[.51219] - G = 12% plains, 10% forest, 7% swamp, 7% mountains (table 0x47f94c by terrain, 0 for ocean; 0x43f896). The race growth modifier is row 19 of the working race table 0x4b8600 (0x43f8d9): with Standard racial abilities ChCh-t 150%, others 100%. Fast Production doubles it.

[.51342] - New population = pop + pop × growth % / 100; +20 extra when the growth % is above 0 and the new population is under 100; at least +25 if nothing changed; never above capacity. Colonists above capacity are removed in this pass: the new population is then the capacity (0x43f87e-0x43f88a). Outside this pass only a disbanded Colonizer cuts the population to capacity (0x4227c3-0x4227d7), and the command code FRODO sets it to capacity (F37.8), so a territory that loses housing or receives defectors keeps the excess until this pass. When the population changes and ends at or above capacity, the owner gets message 45 (0x43f995). Exe 0x43f847: every division rounds toward zero, and at population = capacity the factor is still 50, so only the cap stops growth. After storing the new population and re-staffing (0x4281d3), it puts new ÷ 100 − (old − 100) idle colonists to work by pass 1 (0x42879b, B13) when that number is above 0, so only while the old population is below about 100 + new ÷ 100; it is not one worker per 100 new colonists. Territory +0x32 (Growth %) is then set to (new − old) × 100 ÷ old, low 16 bits, for every owned territory with colonists, after the cap.

### [.51930] 6. Morale (answers P11)

[.51954] Morale is a running percentage per territory. Each turn (0x43fd2c):

<!-- code .52011 -->
```
M_{new} = \min\left(M + 10,\; \text{clamp}_{0..100}(M + T + O + F - P + S + C + A)\right)
```

[.52102] - T, tax: none +10, minimal +5, light 0, moderate −2, heavy −5, oppressive −10 (table 0x47f934 by tax level 0–5, 0x43fd9a).

[.52181] - O, overpopulation: if pop exceeds the terrain limit (2,000 plains, 1,500 forest, 1,000 swamp or mountains; times row 18 of the working race table 0x4b8600, so double for the ChCh-t with Standard racial abilities (0x43fdaf); table 0x47f960 by terrain, 0 for ocean, 0x43fda8), (limit − pop) × 25 / pop, no worse than −20.

[.52354] - F, food: the starvation penalty of Formulas 5 (0x47f98c, 0x43fe03).

[.52394] - P: 1 for each unit on Patrol in the territory's defender list (+0x76, 0x43fd06), whatever its owner; units in the invader list (+0x7a) do not count. S (0x43fcd5) counts the same list only.

[.52442] - S: the total attack of the units on Suppress Population in the territory (F6.1); the same number is the % chance colonists defect (F28.3).

[.52538] - C: the territory's culture output this turn (the sum of its culture bars, Formulas 2), up to +25 (code 0x43fd2c). A fully staffed Culture Center at 100% makes 10. A: 2 per art object, up to +10.

[.52594] - Morale can rise by at most 10 per turn. The morale of a territory whose owner has row 21 (riot threshold) of the working race table 0x4b8600 equal to 0 is fixed at 80 (the Cyth with Standard racial abilities, every colony with All have best, none with None, with One race for all every colony when that race is the Cyth, else none; 0x43fd67, 0x43fd72). Exe 0x43fd2c: the components are summed in 32 bits, but only the low 16 bits, signed, are kept before the 0–100 limit (0x43fe7a; no effect in play); a territory with no owner forecasts 100. The update 0x43fef6 runs in every economy step (0x4405e1) and once more each time the main routine starts a game from the setup screens, new or loaded (0x443127, before the turn loop), so morale can rise by up to 10 then as well.

[.186473] F6.1 Suppress Population (Exe, 0x43fcd5, 0x423c2d, 0x42297b). S is the sum, over every unit on Suppress Population in the territory, of that unit's attack as the battle code works it out: base attack, doubled under Berserk or Juggernaut, plus the race's attack modifier for its class, halved if its colony is unpaid, and at least 1 (0x423c2d is the attack the battle fire routine uses for damage, F11.1). S is added every turn the units stay on the mission, so the bonus is permanent while it lasts, though morale still rises at most 10 a turn. The mission has no time limit: it ends when the unit moves into a territory its colony doesn't own (moving between your own territories keeps it), when it gets another order, when it is damaged in a battle (the end of the turn puts every damaged unit that is not on a covert mission on Repair, 0x4234f4-0x423505), or when its orders dialog is opened after it has moved, even if closed with Cancel (0x4562a6-0x4562b3); the group orders dialog, opened with Alt for all units of its kind, does the same to the unit it was opened with as soon as any unit of the group has moved, because the mission is then not offered (0x4560ad); the other units keep theirs until OK is pressed. Message 4 ("We are suppressing the colonists…") is never posted. The cost of suppression is the defection chance.

[.52663] Riots: each race has a riot threshold (20, Maug 30, Cyth 0, so never) (race table row 21, 0x4992d4). Nothing happens when the morale forecast is above the current morale (0x44032e-0x440339) or when the defection roll under Suppress Population succeeds that turn (0x4401de-0x4401f4). Otherwise, below the threshold there is a (threshold − morale)% chance each turn of a riot (0x440381-0x44038f). A riot kills 50 colonists per unhappy colonist icon, and each building is also damaged with a chance of (100 − morale) ÷ 4 + 1 percent (0x440391, 0x440045). Without a riot there is a warning (0x4403b0). From the threshold up to below twice the threshold the message says the colonists "are getting very unhappy" (0x4403c5-0x4403f7).

### [.76751] 28. Riots and defections

[.76777] - Riots: below the race's riot threshold (row 21 of the working race table 0x4b8600; with Standard racial abilities morale 20, Maug 30, Cyth 0, so never), each turn has a (threshold − morale)% chance of a riot. A colony whose threshold is 0 (the Cyth with Standard racial abilities) never riots, even after a scandal's cut takes its morale below 0 (.541747): the morale update just before the riot checks in the economy step (0x4405e1, then 0x440627) sets that colony’s morale back to 80 (0x43fd67). Otherwise the colonists only complain, and below twice the threshold they are "getting very unhappy". A riot kills 50 colonists for each unhappy icon, and each building in the territory is damaged with a chance of ((100 − morale) ÷ 4, rounded down, + 1)% (code 0x4401ae, 0x440045). A damaged building gains damage equal to half its labor cost, up to its full labor cost; building damage is counted in labor points, as with Mechanical Sabotage (Formulas 27). Unhappy icons here: take morale rounded up to the next 10, add a quarter of what is left to 100; the happy icons are the population times that share ÷ 10,000, rounded down (at least 1 when there are colonists), and the unhappy icons are the population ÷ 100, rounded down, less the happy icons, never below 0 (code 0x440114). This is the same split as P2, and the settlement view and the toolbar's counts use it too (P11, 0x44ac60).

[.76989] - Defections happen only where your units are on Suppress Population. The chance each turn is S% (F6.1). A group of 1 + a random number below the larger of 100 and 100 × unhappy icons colonists (never leaving fewer than 50 behind; F28.3) moves to a nearby rival colony, and may hand it a technology it lacks.

[.77260] - Skirineen scandals can also start riots: see Formulas 14.

[.187654] F28.1 Order of the checks (Exe, 0x4401ae; run for each settled territory at the end of the economy step). First the defection roll (F28.3): a random number below 100 from the second generator (‘Revolt’, 0x4401e5), drawn in every territory that has an owner and colonists (0x4401ba-0x4401ca), whether or not a unit there is on Suppress Population; with none there S is 0 and the roll fails. If the roll succeeds (draw below S), the riot checks are skipped there that turn even when nobody moves: when no receiving territory is found, or when the group is cut to 0 or less (50 colonists or fewer; 0x440250-0x44025c); the 'Revolt2' draw is still made and the receiver still searched. Only when the roll fails do the riot checks run (F28.2).

[.187894] F28.2 When riots can happen (Exe, 0x4401ae, 0x43fd2c). The riot checks run only when the territory's morale is not rising this turn: the new morale total, before the 0–100 and +10 limits, must be no higher than the current morale. Then, below the riot threshold, a (threshold − morale)% roll starts a riot (message 62, then building damage, message 61 for each building hit); a failed roll gives warning message 67. Between the threshold and twice the threshold the warning is message 66. A territory whose morale is climbing never riots or warns, however low it is.

[.188461] F28.3 Defections (Exe, 0x4401ae, 0x440114). The roll is a random number below 100 against S. The group size is 1 + a random number below the larger of 100 and 100 × unhappy icons (unhappy icons from the split at 0x440114), cut so that at least 50 colonists stay. The receiving territory is chosen by 0x43ff99: a route search from this territory for its owner (0x422f48, range 500, mode 3), then, among territories in use, not an unusable slot and owned by another colony, the one reached at the lowest cost below 1,000, the first in map order on a tie. If there is none, nobody defects. The colonists move into that territory, and its colony may also learn a technology it lacks (0x450fc8, 0x44de3b). When 0x450fc8 finds none it returns 0 and 0x44de3b still runs, with technology 0, whose record holds only zeros besides its name and text: that only sets the gaining colony's known bit on technology 0 and repeats the Time Dilation test every learning makes, so no message comes, but that bit has two effects: with nothing being researched and a lab with its materials in and switched on anywhere on the planet, finished or not, whoever owns it, the automatic choice of F24.2 picks a technology at the next turn start although the colony made no research points (0x442b34, 0x442b93-0x442bb6), and a later theft from that colony can end on technology 0 and give nothing (0x450ff2-0x45101e); message 64 is posted only for a technology found. The colonists are added with a 16-bit add and no housing or 5,000 limit; the next growth step cuts the receiver to its housing capacity (Formulas 4). The losing colony gets message 63. The gaining colony gets message 65, and message 64 when a technology comes too; the code passes each of these the other one's text arguments, and for the local player the text is built when the message is posted (0x437021, formatter 0x461e8c, when the message’s switch is on). Message 65, posted first (0x4402da), gives its first %s the number of colonists, 1 to 32,717, as the address of a text, so the formatter reads memory at that low address (0x4623b3-0x4623b7); Windows 11 lets a program read nothing there (asked of the running game on 2026-12-18: addresses 0 to 0xffff are free and unreadable, and the lowest address a program can use is 0x10000), so for a local player with the message’s switch on the read is an access violation and the game stops before message 64 (from this and the code; no defection was played). Message 64 (0x440305), if the game gets there, reads ‘(number) colonists have defected from the (technology) colony. They joined our colonists at (null).’, where the number is the address of the losing colony’s race name in the table 0x4a1068 (4856504 ChCh’t, 4856511 Cyth, 4856516 Human, 4856522 Maug, 4856527 Re’lu, 4856533 Tarth, 4856539 Uva Mosk) and (null) is what the formatter writes for a text argument of 0 (0x4623a6-0x4623ac).

[.189130] F28.4 Building damage (Exe, 0x440045, 0x451757, 0x448308, 0x43ff3c, 0x429ad6, 0x4280c8, 0x43f788; answers GAP-08). Damage is stored as labor still to do, in the same field a construction site uses. A riot adds half the building's labor cost; sabotage and earthquakes add 50 at a time. Damage never goes above the building's full labor cost, and nothing destroys a building however often it is hit. From the next bar refresh (F23.1) a damaged building is a construction site again: a single construction bar at 100%, no other output, at most 4 workers, and a damaged Housing building holds only 400 colonists. Its workers repair it with construction labor (25 per worker and 10 a turn with no workers, B10); its materials are not charged again. When the labor left reaches 0 it works again, with its bars reset (0x429ad6, then 0x428559 at 0x42a690), so a custom split is lost. For a human colony each of bars 0–3 that has a kind gets 100 ÷ n rounded down and the last of them also the remainder (33, 33, 34), the Upgrade bar among them when an upgrade is open; bar 4 (the units bar of the factories, Shipyard, Hydroport, Airport, Military Airbase and City Center) keeps its site share of 0; with none of bars 0–3 in use, bar 0 gets the 100. The units bar of the Anti-Colony Assault Silo, and of a Missile Base with no upgrade open, is the only bar and gets 100 as well (0x429bfe-0x429c08). A Missile Base whose upgrade is open (0x4285cf) ends with 100 on the Upgrade bar and 0 on the units bar (0x429b15-0x429b28, 0x429bfe-0x429c0c, 0x428583-0x4285c4), so it builds no warhead until the shares are changed. A computer colony (player type 3 or more) gets 100% on bar 1 when bar 1 has a kind, else on bar 0 (0x42a66b). A building at full damage is simply a site that needs its whole labor again. Riot details (0x440045): each building is rolled once, at its anchor square (the only square holding its pointer), in grid order, one 'DoRiot' draw below 100 each, a hit when the draw is at most (100 − morale) ÷ 4 rounded toward zero, compared without sign (0x440086-0x440092): a morale of 101 to 103 gives 0, a hit only on a draw of 0, and from 104 up the bound is below 0 and is read as a huge number, so every building is hit; a morale above 100 reaches this only in a scandal’s riot, after the scandal’s cut has wrapped the morale byte to a high value (.541747, 0x4486f2); the damage becomes labor left + half the full labor cost (rounded down), at most the full labor cost (the building table's labor word, 0x4295cd); a building still under construction is hit the same way, and message 61 is posted for every building hit, even one already at full damage. The colonists killed are taken off the population as a 16-bit subtraction with no floor at 0; neither caller can take more than the population (a riot at most half of it, a scandal (random below colonists + 3) ÷ 4).

## See also

Blocks of other systems that name this system's rules or code:

- [.18928] system 3, World map and territories: The planet is split into irregular territories that grow block by block from random ... (names 0x47f960)
- [.151371] system 3, World map and territories: Plains (0x47f274, 0x47f960, 0x47f94c) / Food (base 800), large population / Energy (base 150); ... (names 0x47f94c, 0x47f960)
- [.151471] system 3, World map and territories: Forest (0x47f274, 0x47f960, 0x47f94c, 0x47f338) / Wood (base 800); moderate everything else; most densely ... (names 0x47f94c, 0x47f960)
- [.151609] system 3, World map and territories: Mountains / Iron (base 800) / Wood (200), food (400), energy (150) (0x47f274) / ... (names 0x47f94c, 0x47f960)
- [.151675] system 3, World map and territories: Swamp (0x47f274, 0x47f960, 0x47f94c) / Energy (base 600) / Iron (200), wood (250) / ... (names 0x47f94c, 0x47f960)
- [.152846] system 3, World map and territories: W2 / Hard cap: room for 5,000 colonists in any territory; it is applied ... (names Formulas 4)
- [.163903] system 6, Buildings: B8 / Unit queues (commands 23 and 24; code 0x429696, 0x4297cc, 0x4298d5). Each unit-building ... (names F28.4)
- [.166172] system 6, Buildings: B13 / Putting colonists to work (0x42879b): the territory's automatic assignment runs first (0x4281d3); ... (names 0x43f847, Formulas 4, P2)
- [.166369] system 6, Buildings: B14 / All workers home (command 27, 0x428168): every building in the territory that ... (names P2)
- [.167755] system 8, Military units: U6 / Disbanding a unit refunds nothing (0x4227a4). A Colonizer disbanded in any land ... (names 0x43f788)
- [.173340] system 10, Movement, combat and missions: Patrol / Any unit except warheads / Better chance to catch spies; −1 morale ... (names Formulas 6)
- [.173453] system 10, Movement, combat and missions: Suppress Population / Any unit except warheads that hasn't moved this turn (0x455d08, 0x455df6) ... (names P8)
- [.39638] system 1, Races: Cyth / Morale is fixed at 80 and they never riot, so heavy taxes ... (names riot threshold)
- [.41940] system 10, Diplomacy, black market and random events: - Each deal can cause a scandal; the chance depends only on the kind ... (names F28.4)
- [.583686] system 4, 2. Building yield: Exe (0x429d62, the five bars of one building; potential mode when its last argument ... (names 0x43f788)
- [.51624] system 4, 5. Food and energy: - A starvation counter goes up 1 (max 7) each turn food runs out ... (names 0x47f98c)
- [.53032] system 4, 7. Taxes: - Rate: none 0%, minimal 40%, light 75%, moderate 100%, heavy 125%, oppressive 150%. ... (names P10)
- [.53958] system 1, 8. Race modifiers (exact): Riot threshold (morale %) (0x4992d4) / 20 / none / 20 / 30 / ... (names Riot threshold)
- [.139729] system 1, 8. Race modifiers (exact): Where the race table lives (Exe): 54 rows at 0x499184, 16 bytes each: the ... (names riot threshold)
- [.55767] system 10, 10. Corrections and additions to the catalog: - The exe also holds messages for tidal waves, solar flares, hurricanes, a sea ... (names Formulas 28)
- [.222515] system 8, 12. Moving on the world map (answers M2): The destination must also suit the unit: a ground unit may enter an ocean ... (names F6.1)
- [.541747] system 10, 14. Black-market scandals: - Scandal effects (Exe, 0x448560; table 0x4808c4, three words a row by severity): with ... (names 0x43fd2c, 0x440045, F28.3, F28.4)
- [.191838] system 10, 15. Random events: F15.4 Earthquake (Exe, 0x448271). Needs a territory with colonists. Each building there has a ... (names F28.4)
- [.240486] system 9, 20. How a battle runs: - After the battle. Each building with damage that was not removed adds min(damage, ... (names F28.4)
- [.206424] system 2, 23. End-of-turn order (answers T6): - L-12 (0x43f847): population growth, then workers reassigned (Formulas 4). (names 0x43f847, Formulas 4)
- [.206499] system 2, 23. End-of-turn order (answers T6): - L-13 (0x43fef6): morale, every territory (Formulas 6). (names 0x43fef6, Formulas 6)
- [.206617] system 2, 23. End-of-turn order (answers T6): - L-15 (0x4401ae): riots and defections, each territory (Formulas 28). (names 0x4401ae, Formulas 28)
- [.185889] system 2, 23. End-of-turn order (answers T6): F23.1 Bar refresh (Exe, 0x440456, 0x43ff3c). Between unit upkeep and the second mission pass, ... (names F28.4)
- [.199372] system 2, 23. End-of-turn order (answers T6): - For each territory from 1 up (the loop runs to the territory count ... (names 0x440114, P2)
- [.200254] system 2, 23. End-of-turn order (answers T6): After-battle clean-up, per territory (0x4232da). Units on missions 1–6 (Spy to Mechanical Sabotage) are ... (names riot threshold)
- [.241982] system 2, 23. End-of-turn order (answers T6): What the levels allow: at 1 or more the territory's owner (or its terrain, ... (names 0x43f788, 0x440114)
- [.212611] system 7, 24. Technology visibility and the Maug bonus: F24.2 Automatic research choice (Exe, start-of-turn step "0.6", 0x442b65; pick 0x44ddb9). At the start ... (names F28.3)
- [.183219] system 10, 27. Mission effects: F27.1 Mission passes (Exe, 0x451365, called at 0x443373 and 0x4433ca). Missions are resolved in ... (names Formulas 6)
- [.184701] system 10, 27. Mission effects: F27.4 Mechanical Sabotage (Exe, 0x451622, 0x4512c9, 0x45130a). It acts only in a territory owned ... (names F28.4)
- [.435527] system 10, 27. Mission effects: F27.6 Second-pass missions in the code (Exe, 0x451365; caught check 0x4511dc with the risk ... (names Formulas 28)
- [.77462] system 1, 29. Setup options from the code: - None: every race uses a neutral column (100% everywhere, no special abilities; riot ... (names riot threshold)
- [.77597] system 1, 29. Setup options from the code: - All have best: every race gets the best value of all seven races ... (names riot threshold)
- [.84229] system 6, 31. Construction, upgrades, research and unit building: - Construction: a site's remaining labor goes down by the construction output (25 labor ... (names F28.4)
- [.84466] system 6, 31. Construction, upgrades, research and unit building: - Upgrade: a building can upgrade to the next building of the same family ... (names P4)
- [.86273] system 9, 32. Upkeep and capturing territories: - The territory changes owner, and its population drops to 0: the colonists don't ... (names riot threshold)
- [.312915] system 12, 33. How the original computer players work: - Square score (0x412f75): every free square, in a fixed order (0x478418), gets the ... (names P2)
- [.308430] system 12, 33. How the original computer players work: F33.13 Labor minister (Exe; score 0x41956e, orders 0x419696, follow-up 0x41970e). Its food need is ... (names riot threshold)
- [.308724] system 12, 33. How the original computer players work: - Score: every turn it sets the colony-wide tax level to light (command 33, ... (names 0x43f788)
- [.308995] system 12, 33. How the original computer players work: - Territory step (0x418b83), for each territory: D = the morale change from overpopulation, ... (names 0x43f788, Formulas 6)
- [.310175] system 12, 33. How the original computer players work: - Staffing (0x418f43, in orders and follow-up): first farms: while its farms' food output ... (names 0x43fd2c)
- [.319461] system 12, 33. How the original computer players work: - Bars (0x41afa1, command 25), per War building, from 100% to share: construction 100% ... (names riot threshold)
- [.344005] system 12, 33. How the original computer players work: - Territory counts (0x4206f5, before each computer player p's turn, p as viewer; run ... (names 0x440114, P2, Territory Morale)
- [.345165] system 12, 33. How the original computer players work: - Extra defenses (0x413bae(p); every turn from the routines of Senator Bob, Psycho Psusie ... (names 0x440114, P2)
- [.348641] system 12, 33. How the original computer players work: - All workers home (0x416c0d(p, list); every turn in all five personalities: 0x411673, 0x411979, ... (names P2)
- [.357738] system 12, 33. How the original computer players work: - Unit missions (0x413ee2(p); all five personalities, after colonists to small territories): every unit ... (names 0x43fd2c, riot threshold)
- [.396294] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.4 Dialogs (Exe; 48 dialog templates; see dlglist.py). Templates and what opens them, where ... (names Territory Morale)
- [.401462] system 13, 37. Menus, keys and dialogs (answers GAP-20): View Territory Morale / Yes / Yes / 0x433884 (F37.9) / Morale Button (names Territory Morale)
- [.404628] system 13, 37. Menus, keys and dialogs (answers GAP-20): Advice buttons: Territory Morale → Colony Upkeep: Morale; Set Tax Rates → Interface: Taxes ... (names Territory Morale)
- [.406075] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.8 Command codes and unused commands (Exe). Ctrl+F1 (command 961, 0x444a4a) works only in ... (names 0x43f788)
- [.407192] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.9 Dialog contents (Exe). Territory Morale (dialog 18300; View Territory Morale button 0x433884, proc ... (names 0x43fd2c, Formulas 6, Territory Morale)
- [.416730] system 13, 37. Menus, keys and dialogs (answers GAP-20): 30 / 2 / settlement view / 5024 press Morale / View Territory Morale (names Territory Morale)
- [.597386] system 13, 37. Menus, keys and dialogs (answers GAP-20): Dropping colonists on a map cell (0x434649, W5): outside the map, or on the ... (names 0x43f788)
- [.100553] system 14, Settlement view: 086–092 / Colonist figures (one group per race, race order) / 19/22/19/17/20/19/17 / Colonist ... (names Colonist figures)
- [.177465] system 2, All actions are commands: 33 / Set the colony-wide tax level / 0x445e6d → 0x435d3e / P10 (names P10)
- [.177527] system 2, All actions are commands: 34 / Set a territory's tax adjustment (−1, 0 or +1) / 0x445eba → ... (names P10)
- [.441024] system 13, Event messages: - Never posted: messages 4, 11, 12, 35, 36, 37, 68, 77, 78, 80–83, ... (names F6.1)
- [.531617] system 0, Data tables in the exe: 0x47f934–0x47f9ab / Five dword tables in a row: 0x47f934 morale by tax level (6, ... (names 0x47f934, 0x47f94c, 0x47f960, 0x47f98c)
- [.513419] system 16, Territories (block 11): 0x26 / 1 / Tax adjustment / Added to the colony's tax level (P10) (names P10)
- [.513521] system 16, Territories (block 11): 0x29 / 1 / Starvation / Index into 0x47f98c (morale) (names 0x47f98c)
- [.569931] system 16, Territories (block 11): 0x36 / 1 / Unhappy icons / Stored by step 7 from 0x440114 (0x442089, ... (names 0x440114)
- [mghqw6rscwp.439834] system 13, U1 Screen flow: After the load, a load from the start menu and a Load Game during ... (names 0x43fef6)
- [mghqw6rscwp.46905] system 13, U2 Main window: View Territory Morale / button / 1 / 14 / 0 world, 30 settlement ... (names Territory Morale)
- [mghqw6rscwp.179761] system 13, U2 Main window: Morale part (part 2, 0x4245b5; not a rule; session 56). Nothing is drawn while ... (names 0x440114, F28.3)
- [mghqw6rscwp.64434] system 13, U5 Settlement view: The settlement view (view 1, 0x47fa9c) shows one territory's 6 × 6 grid (G1) ... (names P11, P5)
- [mghqw6rscwp.66449] system 13, U5 Settlement view: U5.3 Flat buildings (Show Flat Buildings, F, 412; 0x480b10, start 0; toggled by 0x44aea1 ... (names Colonist figures)
- [mghqw6rscwp.66930] system 13, U5 Settlement view: U5.4 Colonist icons (0x44ac60, 0x44ab43; P5). Per building: its workers (+0x18), then for Housing ... (names 0x440114, P5)
- [mghqw6rscwp.274626] system 14, U5 Settlement view: What the settlement sprites' scripts show (session 95; rewrite data sprite_groups.json, animation scripts; U10.1). ... (names Colonist figures)
- [mghqw6rscwp.221750] system 13, U6 Dialogs: Esc and the close box (session 85). Every template except 9800 Select Your Race ... (names Territory Morale)
- [mghqw6rscwp.117459] system 13, U6.3 Colony management dialogs: - 0x40000000 territory (low byte): the owner's race portrait (frame 63 + race), or ... (names 0x43f788, 0x440114)
- [mghqw6rscwp.37588] system 13, U6.4 Options dialogs: 18300 Territory Morale (View Territory Morale button 0x433884, proc 0x4336f6; F37.9) — 172 × ... (names Territory Morale)
- [mghqw6rscwp.90814] system 14, U10 Art by screen: Colonist figures / 086–092 (086 + race) / state 1 = unhappy / U5.4 (names Colonist figures)
- [mghqw6rscwp.92523] system 14, U10 Art by screen: Frames 0–5 show a computer, an exclamation mark, an hourglass, screens, a question mark ... (names Territory Morale)
- [mghqw6rscwp.131032] system 13, U12 Screenshots: 18300_territory_morale_014f10.png / 18300 Territory Morale / 10 / 0x433864 / 1024 × 768 / ... (names Territory Morale)

## Data

| File | Object | Address | Spec |
| --- | --- | --- | --- |
| formula_tables.json | tables.tax_morale | 0x47f934 | Formulas 6 .52102 |
| formula_tables.json | tables.growth_by_terrain | 0x47f94c | Formulas 4 .51219 |
| formula_tables.json | tables.overpopulation_limit | 0x47f960 | Formulas 6 .52181 |
| formula_tables.json | tables.starvation_morale | 0x47f98c | Formulas 5 .51624 |
| buildings.csv | (whole file), also read here by 0x440045 (listed under system 6) | 0x4979a4 0x497f1c 0x42c277 | Appendix .119505 |
| races.csv | (whole file), also read here by 0x43f788, 0x43f847, 0x43fd2c, 0x4401ae (listed under system 1) | 0x499184 0x41f02c 0x4b8600 | Formulas 29 |
| technologies.csv | (whole file), also read here by 0x4401ae (listed under system 7) | 0x498be4 0x45ade8 0x4977a4 | Formulas 24, Appendix .526746 |

## Code map

Tracker rows of this system (by their Spec ref, else by their address in this system's blocks).

| Row | Address | Item | Status | Spec ref |
| --- | --- | --- | --- | --- |
| 10 | 0x47f934 | Morale by tax level | Documented | Formulas 6 |
| 11 | 0x47f94c | Growth % by terrain | Documented | Formulas 4 |
| 12 | 0x47f960 | Overpopulation limit by terrain | Documented | Formulas 6 |
| 181 | 0x43fef6 | Main routine, call 31: morale update, all territories | Documented | Formulas 6 |
| 233 | 0x43f847 | Economy step, call 13 "L-12": population growth and worker reassignment (message 45) | Documented | Formulas 4, F23.5 |
| 234 | 0x43fef6 | Economy step, call 14 "L-13": morale update, all territories | Documented | Formulas 6 |
| 236 | 0x4401ae | Economy step, call 16 "L-15": riots and defections, each territory | Documented | Formulas 28, F28.1-F28.4 |
| 242 | 0x47a8e8 | Message 4: We are suppressing the colonists in %s. Most of the malcontents have ... | Documented | F6.1 |
| 283 | 0x47abca | Message 45: %s cannot support any more colonists. Either this territory needs mor... | Documented | Formulas 4 |
| 299 | 0x47acea | Message 61: Riots have broken out in %s. The mobs have damaged our %s! | Documented | F28.2, F28.4 |
| 300 | 0x47acfc | Message 62: There are fierce riots happening in %s. The madness has killed %d col... | Documented | F28.2, Formulas 14 |
| 301 | 0x47ad0e | Message 63: %d suppressed colonists from %s have defected. They have joined the %... | Documented | F28.3 |
| 302 | 0x47ad20 | Message 64: %d colonists have defected from the %s colony. They joined our coloni... | Documented | F28.3 |
| 303 | 0x47ad32 | Message 65: The %s defectors brought us a gift -- %s technology! | Documented | F28.3 |
| 304 | 0x47ad44 | Message 66: The colonists in %s are getting very unhappy with you. | Documented | F28.2 |
| 305 | 0x47ad56 | Message 67: Riots may soon start in %s. Do something quickly! | Documented | F28.2 |
| 1350 | 0x43f788 | Housing capacity of a territory | Documented | Formulas 4, F28.4 |
| 1351 | 0x43f847 | Population growth of all territories | Documented | Formulas 4, F23.5 |
| 1359 | 0x43fcd5 | Suppression total of a territory | Documented | F6.1 |
| 1360 | 0x43fd06 | Count units on Patrol in a territory | Documented | Formulas 6 |
| 1361 | 0x43fd2c | Morale of one territory | Documented | Formulas 6, F6.1, F28.2 |
| 1362 | 0x43fef6 | Morale update, all territories | Documented | Formulas 6 |
| 1364 | 0x43ff99 | Defection target territory | Documented | F28.3 (.188461) |
| 1365 | 0x440045 | Riot effects: colonists killed, buildings damaged | Documented | Formulas 28, F28.4 |
| 1366 | 0x440114 | Happy and unhappy colonist icons | Documented | Formulas 28, F28.3, P11 |
| 1367 | 0x4401ae | Riots and defections of one territory | Documented | Formulas 28, F28.1-F28.3 |
