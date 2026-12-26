# 7 Research

<!-- made by rewrite/tools/docs.py from spec rev 2867, UI doc rev 1065, tracker rev 310; do not edit: change rewrite/docs/plan.json or the source documents -->

Pseudocode of this system: [pseudocode/07_research/README.md](../pseudocode/07_research/README.md) (entry routines, call tree, build order; one file per routine in that folder).

## Overview

Thirty-five technologies in eight levels live in the technology table 0x498be4 (40-byte records; `technologies.csv`). Bytes 0-19 of each record are game state (known and visible masks, the Research list position, one progress word per player); block 6 of the save file keeps the masks and the progress words but not the list position (0x437763); bytes 20-39 are fixed data (name, level, cost, up to four technologies it leads to).

A new game resets the table (F24.1, 0x44dfdc). A technology can be researched once it is visible; learning one (0x44de3b) marks it known and makes the technologies it leads to visible, two steps ahead for a colony whose working race table row 49 is set (the Maug with Standard racial abilities; 0x44dd0e). Time Dilation opens only when all 34 others are known.

Research output from every building of a colony is pooled each turn and added to the progress of the current project; the project is learned when progress reaches its cost (Formulas 31 .84889, Formulas 24 .73745). At the start of every turn the game may pick the local player's next project itself (F24.2, 0x442b65, pick 0x44ddb9).

The player chooses projects in dialog 10250 Assign Research Project, opened from the Research Report (system 13); the turn step that adds research is in system 2, the computer players' research lists in system 12.

Read in this order: Rules (the table of technologies), then Code behavior (Formulas 24 and the research part of Formulas 31), then See also.

## Rules (spec catalog)

### [.29507] Technologies

[.29520] There are 35 technologies in 8 levels. Research points come from the research bars of Universities, Tech Labs, Collective Tech Labs and Native Shrines; cost is in research points (the code compares it with research output, F23.5) and doubles roughly each level. Levels, costs and links are Exe (technology table 0x498be4). "A or B" means either one unlocks it.

<!-- table .29692 rows .29693 .29738 .29788 .29829 .29874 .29938 .30002 .30076 .30128 .30188 .30245 .30305 .30385 .30452 .30559 .30645 .30725 .30807 .30860 .30943 .31015 .31095 .31166 .31290 .31359 .31448 .31515 .31579 .31638 .31693 .31778 .31842 .31924 .32020 .32110 .46433 -->
| Level | Technology | Cost | Requires | Unlocks |
| --- | --- | --- | --- | --- |
| 1 | Synthetic Fertilizer | 50 | — | Hydroponic Farm |
| 1 | Nuclear Fusion | 50 | — | Fusion Plant |
| 1 | Metallurgy | 50 | — | Factories make steel |
| 1 | Electronics | 50 | — | Electronic parts; Scout; Command Corps |
| 2 | Molecular Bonding | 100 | Synthetic Fertilizer | Mantle Drill |
| 2 | Chaos Computers | 100 | Electronics | Tech Lab (building table 0x4979a4); no other effect in the code: the Tech Lab’s electronic parts rate is 10 against the University’s 5, and the electronic parts bar needs Electronics (0x429b9c) |
| 2 | Automation | 100 | Metallurgy | Automated Factory |
| 2 | Hoverway | 100 | Metallurgy | Shipping through your own land territories 1 credit per unit instead of 2 (0x443ec1; R3, R5) |
| 2 | Surface-Air Missiles | 100 | Electronics | SAM Trooper |
| 2 | Fusion Cannon | 100 | Nuclear Fusion | Fusion Cannon unit |
| 2 | Shockwave Projector | 100 | Nuclear Fusion | Hydroport; Shockwave Dreadnought |
| 2 | Rocketry | 100 | Electronics | Missile Base; Scatterpack Warhead |
| 3 | Anti-Matter Containment | 250 | Fusion Cannon or Molecular Bonding | Anti-Matter Plant; anti-matter pods |
| 3 | Endurium Mining | 250 | Molecular Bonding or Fusion Cannon | Mines produce endurium |
| 3 | Energy Deflectors | 250 | Molecular Bonding or Fusion Cannon | Energy Defense |
| 3 | Artificial Intelligence | 250 | Chaos Computers or Automation | Robotic Factory |
| 3 | Starflare Bomb | 250 | Rocketry | Starflare Bomber |
| 3 | Neutrionic Fuel | 250 | Rocketry | Military Airbase; aircraft +1 territory range |
| 4 | Triidium Processing | 500 | Endurium Mining | Factories make triidium |
| 4 | Metal Replication | 500 | Chaos Computers or Automation | Replication Station |
| 4 | Cortex Scanner | 500 | Artificial Intelligence | Collective Tech Lab |
| 4 | Orbital Surveillance System | 500 | Rocketry | Anti-Colony Assault Silo; seen level 2 of every territory while no ion storm is on (0x441c6b-0x441c7f): other players’ units, their colony flags and size signs, and their populations, on the map and in the Statistics report, but a settlement view needs seen level 3 (F23.6) |
| 4 | Anti-Matter Rifle | 500 | Anti-Matter Containment | Battle Trooper |
| 4 | Ion Weapons | 500 | Anti-Matter Containment | Shockwave Carrier; Groundbreaker Warhead |
| 5 | Food Replication | 1,000 | Triidium Processing | Food Replicator |
| 5 | Sub-Space Scanner | 1,000 | Cortex Scanner | Sub-Space Magnet |
| 5 | Assault Armor | 1,000 | Cortex Scanner | Assault Trooper |
| 5 | Cloaking | 1,000 | Cortex Scanner | Supernova Spyjet |
| 5 | Anti-Matter Deflectors | 1,000 | Orbital Surveillance System | Anti-Matter Defense |
| 5 | Disruptor Beam | 1,000 | Anti-Matter Rifle | Disruptor Cannon |
| 6 | Anti-Matter Beam | 2,000 | Disruptor Beam | Holocaust Cannon; Supernova Warhead |
| 6 | Advanced Cloaking | 2,000 | Cloaking | Spy mission for infantry and Sea Transports |
| 6 | Uncloaking | 2,000 | Cloaking | Command Corps reveal cloaked units, who must then fight |
| 7 | Transporters | 5,000 | Anti-Matter Beam or Advanced Cloaking (Formulas 24) | Free shipping (no unit movement effect in the code) |
| 8 | Time Dilation | 5,000 | All 34 other technologies (Formulas 24) | +100 of every resource per settled territory and +500 credits each turn (Formulas 16) |

[.32224] - Research speed rises with better labs: University, then Tech Lab, then Collective Tech Lab. Colonies whose working race table row 49 is set (the Maug with Standard racial abilities; 0x44dd0e) see two levels ahead in the tree instead of one and start with level 2 visible (Formulas 24, F24.1). At the start of a turn the game may pick your next technology for you (F24.2).

[.32370] - The demo version limited research; this spec covers the full game (0x42fd99, 0x42fdd5, 0x44de89, 0x42fe3f).

## Code behavior (spec Formulas)

### [.54971] 10. Corrections and additions to the catalog (part)

[.55496] - Time Dilation (not "Distillation"): level 8, 5,000 research points, has no parent: it becomes visible only once all 34 other technologies are known (0x44def2-0x44df17). Its effect is in Formulas 16.

### [.73342] 24. Technology visibility and the Maug bonus

[.73388] - A technology can be researched once it is visible. Learning a technology makes every technology it leads to visible (0x44de65-0x44de9f).

[.73506] - Maug: learning a technology also makes the technologies two steps ahead visible, unless already known (0x44dea3-0x44dee3), and level-2 technologies are visible from the start of the game (0x44dfff-0x44e006), so Maug see one level further down the tree than other races. This is race table row 49 (0x4b88ae, read at 0x44dd0e), set for Maug alone with the Standard racial abilities; with None no colony has it, with All have best every colony does, and with one race for all only when that race is Maug (Formulas 29, 0x41f02c). There are no Maug-only technologies: every technology a Maug colony sees early becomes visible to the others one step later.

[.73745] - Research costs by level: 1 = 50, 2 = 100, 3 = 250, 4 = 500, 5 = 1,000, 6 = 2,000, 7 and 8 = 5,000 research points (not labor: the code adds research output to the technology's progress and compares that with the cost, 0x44df27). All 35 technologies and their links match the tech-tree table above.

[.136815] - How visibility works (code 0x44de3b): learning a technology marks it known, clears its visible bit, so it leaves the Research dialog's list (0x44de54), and makes each technology it leads to (up to four) visible unless the player already knows it (0x44de85). A technology with two parents becomes visible when either parent is learned, so every "A or B" in the tree is an or, Transporters included. An empty leads-to slot (0) is taken as technology 0, so learning a technology with fewer than four follow-ons also sets the player's visible bit on technology 0 when the player does not know technology 0 (0x44de65); nothing reads it, since every list and pick starts at technology 1 (0x44ddce-0x44ddd3), but it is saved with the technology block.

[.137091] - Time Dilation has no parent. It becomes visible only once the player knows all 34 other technologies (0x44def2-0x44df17, leads-to lists in the table 0x498be4).

[.137194] - A version-limits setting caps the highest level that can become visible: 10 in the full game, so nothing is capped; 3 in the limited (demo) mode, so only levels 1–2 (Appendix: Data tables).

[.137385] - Names as the exe's technology table (0x498be4) stores them: Surface to Air Missiles (0x499a00), Starflare Bombs (0x499a7f), Anti-Matter Rifles (0x499ab7), Disruptor Beams (0x499b20), Anti-Matter Beams (0x499b81) and Orbital Surveillance (0x499aea).

[.211730] F24.1 Technology table at a new game (Exe, 0x44dfdc; race flag 0x44dd0e). A new game resets the technology table once the working race table is built (main routine, right after 0x41f02c). No player knows any technology and every player's progress on every technology is 0. All level-1 technologies are visible to every player. Level-2 technologies are visible only to players whose race has race-table row 49 set, which with Standard racial abilities is the Maug alone (the same flag as their two-level view when learning), so a Maug colony can start researching level 2 on turn 1. Every other technology starts hidden. The reset is skipped when the game was loaded from a save (loaded-game flag 0x47fa7c, set only by the setup screen's Load Game; F23.2). ResetVariables (0x44195c), which runs before the setup screens of every game (0x4430b6; the main loop returns there after each game, 0x443455) and at the start of loading a save (0x43862f), calls the same reset before any race is set; for a new game the later call is the one that counts.

[.212611] F24.2 Automatic research choice (Exe, start-of-turn step "0.6", 0x442b65; pick 0x44ddb9). At the start of every turn, before orders, the game may choose the local player's next technology. Each human player's own machine does this for that player only; computer players never use this path. It chooses when the technology being researched is already known, which is the case on the turn after it was learned. When nothing is being researched (technology 0, as at game start), it chooses only if both hold: a lab-family building (University, Tech Lab or Collective Tech Lab) that is placed, has all its materials and is switched on exists anywhere on the planet (0x442b34; the code does not check who owns it), and the colony has already produced research points with nothing chosen, which marks the empty slot as learned (F23.5), or has that mark from defectors who brought no technology (F28.3) or from the GHOTI code. The pick is the first visible technology in the technology table's own order (Nuclear Fusion, Synthetic Fertilizer, Electronics, Metallurgy, Fusion Cannon, Shockwave Projector, Molecular Bonding, Surface to Air Missiles, Rocketry, Chaos Computers, Automation, Hoverway, Anti-Matter Containment, Energy Deflectors, Endurium Mining, Starflare Bombs, Neutrionic Fuel, Artificial Intelligence, Anti-Matter Rifles, Ion Weapons, Triidium Processing, Orbital Surveillance, Metal Replication, Cortex Scanner, Disruptor Beams, Food Replication, Anti-Matter Deflectors, Sub-Space Scanner, Assault Armor, Cloaking, Anti-Matter Beams, Advanced Cloaking, Uncloaking, Transporters, Time Dilation). If none is visible, Time Dilation is not yet known and the game is the full version (version limits key 3 gives 10, 0x44de13; always so in v1.31), it picks Time Dilation; otherwise it picks nothing. The choice is set at once on this machine (0x44dfc4) and sent as command 32 (0x445e48; the sender 0x446945 sends only in a network game), the same command as choosing in the Research dialog, so the player can change it during the turn.

### [.84036] 31. Construction, upgrades, research and unit building (part)

[.84889] - Research: research output from every building in the colony is pooled each turn and added to the technology currently being researched. Progress is stored per technology, so switching keeps what you'd done. A technology is learned when its progress reaches its cost; extra points that turn are not carried over. With no technology chosen, the points are lost. The game can choose the next technology itself at the start of a turn (F24.2).

## See also

Blocks of other systems that name this system's rules or code:

- [.21739] system 4, Resources and transport: Labor / Colonists / — / Every building and unit has a labor cost; ... (names Formulas 24)
- [.170878] system 9, Movement, combat and missions: C4 / Units on a covert mission don't fight. In the code, taking the ... (names Formulas 24)
- [.172562] system 10, Movement, combat and missions: Spy / Scouts and Supernova Spyjets; infantry of a race with the infantry-spy ability ... (names Formulas 24)
- [.173902] system 10, Movement, combat and missions: Warheads can't take any mission. The code has no separate Cloak mission: its mission ... (names Formulas 24)
- [.139729] system 1, 8. Race modifiers (exact): Where the race table lives (Exe): 54 rows at 0x499184, 16 bytes each: the ... (names F24.1)
- [.219760] system 6, 10. Corrections and additions to the catalog: Find: n is random 1–6. The code walks the technology table in order (1 ... (names 0x44de3b)
- [.206555] system 2, 23. End-of-turn order (answers T6): - L-14 (0x44df27): research, each player (Formulas 31, F23.5). (names 0x44df27)
- [.197021] system 2, 23. End-of-turn order (answers T6): F23.2 Turn loop (Exe, main routine 0x442dd1, loop 0x443188–0x443416; the step labels "0.1"–"0.8" and ... (names 0x44dfdc, F24.1, F24.2)
- [.209921] system 2, 23. End-of-turn order (answers T6): Research, L-14 (0x44df27). The colony's research points are added to its progress on the ... (names 0x44ddb9, 0x44de3b, 0x44df27, F24.2)
- [.188461] system 5, 28. Riots and defections: F28.3 Defections (Exe, 0x4401ae, 0x440114). The roll is a random number below 100 against ... (names 0x442b34, 0x44de3b, F24.2)
- [.78051] system 1, 29. Setup options from the code: - Free Orbital Surveillance (flag 0x400, 0x4415c5-0x4415d4). It is lost before the first turn: ... (names 0x44dfdc)
- [.78079] system 1, 29. Setup options from the code: - Free Nuclear Fusion, Synthetic Fertilizer, Metallurgy and Electronics (flag 0x800, 0x4415d9-0x441609). They are ... (names 0x44dfdc)
- [.83458] system 1, 29. Setup options from the code: Computer skill presets (each is a set of the flags above; skill 0x47fb58 = ... (names 0x44dfdc)
- [.294691] system 12, 33. How the original computer players work: - Starting a technology (0x4197d4): if it is level 3 or higher, no colony ... (names 0x445e48)
- [.366860] system 12, 33. How the original computer players work: - Opening script runner (0x417800; called every turn by each personality's turn routine). While ... (names 0x445e48)
- [.392849] system 13, 37. Menus, keys and dialogs (answers GAP-20): 540 / Reports: Research Report / F4 / Assign Research Project, dialog 10250 (0x43561d), ... (names 10250, Assign Research Project, Research Report)
- [.396294] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.4 Dialogs (Exe; 48 dialog templates; see dlglist.py). Templates and what opens them, where ... (names 10250, Assign Research Project)
- [.398272] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.5 Research dialog (Exe; dialog 10250 "Assign Research Project", init 0x45ac91, commands 0x45af0f; Reports: ... (names 0x442b65, 0x445e48, 0x44ddb9, 10250)
- [.401151] system 13, 37. Menus, keys and dialogs (answers GAP-20): Research Report / Yes / Yes / 0x43561d (F4) / Technology Button (names Research Report)
- [.404628] system 13, 37. Menus, keys and dialogs (answers GAP-20): Advice buttons: Territory Morale → Colony Upkeep: Morale; Set Tax Rates → Interface: Taxes ... (names 10250, Assign Research Project)
- [.406075] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.8 Command codes and unused commands (Exe). Ctrl+F1 (command 961, 0x444a4a) works only in ... (names 0x44ddb9, 0x44de3b, 0x44df27, F24.2)
- [.417470] system 13, 37. Menus, keys and dialogs (answers GAP-20): 44 / 3 / colonists moved between territories (0x43488c, the one setter that tests ... (names Research Report)
- [.111548] system 15, Race advisor situations: 17 / Research advisor: what next? / TECH / 3/3/3/3/3/3/3 / research dialog opened ... (names F24.2)
- [.278074] system 15, Skirineen trader (SK): Skirineen clips (Exe; answers GAP-26). Situation 3 plays when the black market opens by ... (names 10250)
- [.177391] system 2, All actions are commands: 32 / Choose the technology to research / 0x445e2f → 0x44dfc4 / Formulas 31 (names 0x445e2f, 0x44dfc4)
- [.138722] system 0, Data tables in the exe: 0x498be4 / Technology table, 40-byte records, technology 0–35: +0 known-by-player bits, +2 visible-to-player bits, ... (names 0x44de3b, 0x44dfdc, 0x498be4, F24.1)
- [.526746] system 16, Small blocks (1, 3, 5, 6, 7, 8): Technologies (6): for each technology 0–35 in order (record 0x498be4 + 0x28 × t), ... (names 0x498be4)
- [mghqw6rscwp.46605] system 13, U2 Main window: Research Report / button / 1 / 2 / 47 world, 0 settlement / ... (names Research Report)
- [mghqw6rscwp.5081] system 13, U3 Menus, keys and mouse: &Reports / &View Game Options (813) · — · &Combat Report F2 (801) · ... (names Research Report)
- [mghqw6rscwp.14949] system 13, U6.2 In-game dialogs: 10250 Assign Research Project (F37.5; proc 0x45b091; opened by the Research Report, 0x43561d, by ... (names 10250, Assign Research Project, Research Report)
- [mghqw6rscwp.216295] system 13, U6.2 In-game dialogs: Unabashed Sales Pitch before research (limited version only; 0x436b5b; not a rule; session 76). ... (names Assign Research Project)
- [mghqw6rscwp.15607] system 13, U6.2 In-game dialogs: 10300 Deadlock Help (F37.3; 0x43b9d9, proc 0x43b971) — 345 × 210, MS Sans Serif ... (names 10250)
- [mghqw6rscwp.140365] system 13, U6.2 In-game dialogs: Picture panel (session 49). At init (0x43b795) 0x43b6f0 makes a 148 × 148 XenoWinG ... (names 10250)
- [mghqw6rscwp.25948] system 13, U6.3 Colony management dialogs: 13000 Choose Your Poison (Diplomacy: Contact Skirineen, command 310, F8, 0x4359ac; the automatic visit ... (names 10250)
- [mghqw6rscwp.185686] system 13, U6.3 Colony management dialogs: Behavior, Skirineen technology (template 10250, proc 0x4279cc; session 56): WM_ERASEBKGND 0x43b1e0, init 0x42777d, commands ... (names 0x44ddb9, 10250, Assign Research Project)
- [mghqw6rscwp.51155] system 13, U7 Reports and logs: Research Report / 0x43561d (F4) / 10250, proc 0x45b091 / F37.5; opening it plays ... (names 10250, Research Report)
- [mghqw6rscwp.221223] system 13, U7 Reports and logs: Handlers and the Events window (session 84): OK calls the handler through its pointer ... (names 0x44ddb9, 10250, Assign Research Project)
- [mghqw6rscwp.99871] system 15, U11 Sound and video cues: Research (10250) / Opened by the player / any notification of list 6 / ... (names 10250)
- [mghqw6rscwp.100161] system 15, U11 Sound and video cues: Black market (13000), its Skirineen technology dialog (10250) and Purchase Arms / Opened, purchases, ... (names 10250)
- [mghqw6rscwp.128855] system 13, U12 Screenshots: 10250_research_assign.png / 10250 Assign Research Project / — / — / 1024 × 768 ... (names 10250, Assign Research Project)
- [mghqw6rscwp.130487] system 13, U12 Screenshots: 10250_skirineen_tech_for_sale.png / 10250 (Skirineen technology for sale) / — / Opener 0x45dc91 (procedure 0x4279cc), ... (names 10250, Assign Research Project)

## Data

| File | Object | Address | Spec |
| --- | --- | --- | --- |
| technologies.csv | (whole file) | 0x498be4 0x45ade8 0x4977a4 | Formulas 24, Appendix .526746 |
| buildings.csv | (whole file), also read here by 0x442b34 (listed under system 6) | 0x4979a4 0x497f1c 0x42c277 | Appendix .119505 |
| races.csv | (whole file), also read here by 0x44dd0e (listed under system 1) | 0x499184 0x41f02c 0x4b8600 | Formulas 29 |
| setup.json | tables.version_limits, also read here by 0x44ddb9, 0x44de3b (listed under system 1) | 0x479338 | Appendix .138917, T8 .150875 |

## Code map

Tracker rows of this system (by their Spec ref, else by their address in this system's blocks).

| Row | Address | Item | Status | Spec ref |
| --- | --- | --- | --- | --- |
| 6 | 0x498be4 | Technology table, 40-byte records x36 | Documented | Technologies, Formulas 24, Appendix |
| 124 | 0x445e2f | Choose technology to research | Documented | Formulas 31 |
| 179 | 0x44dfdc | Main routine, call 29: new game, reset technology table | Documented | F24.1, F23.2 |
| 195 | 0x442b65 | Main routine, call 45 "0.6": automatic research choice for the local player | Documented | F24.2 |
| 235 | 0x44df27 | Economy step, call 15 "L-14": research, per player (messages 46, 47) | Documented | Formulas 31, F23.5 |
| 1422 | 0x442b34 | Does any placed, paid-for lab-family building exist (any owner) | Documented | F24.2 |
| 1423 | 0x442b65 | Automatic research choice (start-of-turn step 0.6) | Documented | F24.2 |
| 1523 | 0x445e2f | Function | Documented | Formulas 31 |
| 1524 | 0x445e48 | Send command 32 (choose research) and apply it locally | Documented | F24.2 |
| 1713 | 0x44dd0e | Players with the Maug two-level tech view | Documented | Formulas 24 |
| 1716 | 0x44ddb9 | First visible technology in table order, else Time Dilation | Documented | F24.2 |
| 1717 | 0x44de3b | Learn a technology; make next ones visible | Documented | Formulas 24 |
| 1719 | 0x44dfc4 | Set the technology being researched (player +0x3a) | Documented | F24.2 |
| 1720 | 0x44dfdc | Reset technology table (new game) | Documented | F24.1 |
