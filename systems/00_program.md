# 0 Program structure

<!-- made by rewrite/tools/docs.py from spec rev 2821, UI doc rev 1056, tracker rev 309; do not edit: change rewrite/docs/plan.json or the source documents -->

Pseudocode of this system: [pseudocode/00_program/README.md](../pseudocode/00_program/README.md) (entry routines, call tree, build order; one file per routine in that folder).

## Overview

This system holds how the original program is built rather than what the game does (Appendix .117230): the index of data tables in the exe (.119461, each table also in its own system and data file), key code locations (.121231) and the developers' own labels for code steps (.202973), which name the main routine's calls (0x442dd1) and the economy passes.

Program plumbing is also here: the debug log DEBUG.TXT (mghqw6rscwp.188038; writers 0x430140, 0x43018d), the C runtime's fatal-message box (mghqw6rscwp.172284, 0x464b3c) and the tracker rows of support code: the C runtime library from 0x45f2bc on, DLL import stubs, the DLL loaders (0x4409db), memory helpers, debug displays and routines nothing calls. Their Code map rows say which. Two parts of the C runtime library do take part in the rules: the second random-number generator (0x4636cc sets its seed, 0x4636fc and 0x4636e0 draw; spec Formulas 30) and the quick sort (0x464ab4), whose order of equal items a rewrite must copy.

What the program does at startup and exit, screen by screen, is in system 13 (U1); the random-number generators are in system 2; the original file formats in system 16.

## Code behavior (spec Formulas)

### [.46995] Formulas from the game's code

[.47025] These rules were read out of DEADLOCK.exe (v1.31, GOG release) and written down as plain descriptions and math; no code was copied. They are tagged Exe. Where they differ from the manuals, the exe is what the game actually does.

## Program and files (spec Appendix)

### [.117230] Appendix: how the original program is built

[.117274] This section records how the original program is organized, for anyone who needs to check a rule against the code later. Addresses are virtual addresses in DEADLOCK.exe v1.31 (GOG release, 32-bit Windows, Borland build): code starts at 0x410000 (file offset 0x800), data at 0x470000 (file offset 0x56400), resources at file offset 0xa5200.

### [.119461] Data tables in the exe

<!-- table .119484 rows .119485 .119505 .138408 .138632 .138722 .138917 .119788 .120038 .120208 .120248 .120353 .120447 .120491 .120534 .120596 .531617 .532018 .532330 .533704 .534371 .534755 .535109 .535431 .535609 .535791 .537281 .537609 .537792 .538129 .538543 .538707 .120659 .120752 .120839 .120926 .120987 .121060 .540015 .540420 .540970 .541225 .545481 .548177 -->
| Address | Contents |
| --- | --- |
| 0x4979a4 | Building table, 40-byte records, building 0–34. Bytes 0–3 name; 4–5 settlement sprite group; 6 portrait/icon frame; 7 upgrade family, see Formulas 31 (Housing family 13, farms 1, mines 2, power plants and Art Complex 3, factories 4, labs 5, Culture Center and Museum 6, Shipyard and Hydroport 7, Airport and Military Airbase 8, City Center 9, missile buildings 10, Native Shrine 11, Fuel Depot 12, defenses 14); 8 worker limit (for housing, capacity in hundreds); 9 size (1 = one square, 2 = 2×2); 10–11 labor; 12–13 energy upkeep; 14–15 rate of bar 0, the construction or upgrade bar: 100 for every building (record 0 is empty), read with the other rates by the bar output routines 0x429d62 (0x429ebb) and 0x429f55 (0x42a00d; B10); 16–23 rates of bars 1–4, the production bars; 24 bar 0's code, 0 in every record (a building's own copy, +0x1e, holds 2 for construction or 0x11 for an upgrade); 25–28 what each of bars 1–4 makes (3 iron, 4 endurium, 5 research, 6 electronic parts, 7 culture, 8 art, 9 steel, 10 triidium, 11 units, 12 food, 13 wood, 14 trade, 15 energy, 16 anti-matter pods); 29–36 units it can build; 37 technology needed; 38–39 hit points |
| 0x497f1c | Building cost table, 44-byte records, building 0–34: eleven 32-bit amounts. Column 0 credits, 2 energy, 3 wood, 4 metal, 8 electronic parts, 9 anti-matter pods; columns 1, 5, 6, 7, 9 and 10 are 0 for every building (so no building costs anti-matter pods) |
| 0x498798 | Unit cost table, same layout, unit 0–24 (the Colonizer's wood is in column 3). It follows the unit table directly and is read as 0x498798 + 44 × type (0x429547, 0x447cc7); 0x4987c4, given here before session 69, is unit 1's record |
| 0x498be4 | Technology table, 40-byte records, technology 0–35: +0 known-by-player bits, +2 visible-to-player bits, +4 the Research dialog's list position (−1 when not listed, 0x45ade8), +6 research progress of players 0–6 (7 words), +0x14 name, +0x18 a text pointer that is "Huh?" (0x4977a4) in every record, with no reader found, +0x1c level, +0x1e cost, +0x20 up to four technologies it leads to. Bytes 0–0x13 are 0 in the exe (game state, F24.1); read as 0x498be4 + 40 × t (0x44de3b, reset 0x44dfdc over 0x24 records). Paintings: Technology paintings below |
| 0x479338 | Pointer to the version-limits function: full game 0x42fdf4 (keys 1–6 give 7, 5, 10, 5, 6, 1), limited mode 0x42fd99 (2, 2, 3, 2, 4, 0). Key 1 + 1 caps the number of players (0x43d1c4; full game 8, so no cap; limited 3). Key 2 is used two ways in Planet Type (0x43d678): as a count of types for the buttons, since buttons 21 + key 2 to 25 are disabled (0x43d763-0x43d788; limited: only Small and Medium stay enabled), and as the last index for the selection 0x47f3c4, which is held to the smaller of itself and key 2 (0x43d73d-0x43d75e); so in the limited version a selection of Large, Huge or Custom becomes 2, Large, whose radio button is disabled yet checked (0x43d798), and OK applies the Large preset (0x43d855). Key 3 caps the visible technology level, and the black market's technology and arms buttons work only when it is 10. Key 4 − 1 is the last Victory choice (0x43d1eb; limited: 2 or 3 Cities). Key 5 − 1 is the last computer skill (0x43d223; limited: Hog Tied to Boosted). Key 6 = 0 disables Load Game on the start menu (0x45e0c4). The pointer starts at the limited function (data value 0x42fd99), but startup always sets the full-game one before any game (0x442f8d → 0x440730, 0x4407fc); the only code that sets the limited one, 0x42fc40, is never called, and the setup receiver (0x446620) and the tamper check (0x42fe65) also set only the full-game one. So v1.31 always plays as the full game, and the limited-version branches in this spec are never reached |
| 0x498540 | Unit table, 24-byte records, unit 0–24. Bytes 0–3 name; 4–5 battle sprite group (+ race); 6–7 shot sprite group; 8–9 world-icon group (+ race for 118 and 125); 10 world-icon frame; 11 class (1 infantry, 2 artillery, 3 aircraft, 4 Sea Transport, 5 warship, 6 Command Corps, 7 Scout, 8 Colonizer, 9 warhead, 10 fortification); 12–13 labor; 14 credit upkeep; 15 technology needed; 16 move points; 17 movement type (1 ground, 2 sea, 3 air); 18 stack limit per territory (no code reads it; the limits in use are the tables 0x498520 and 0x498530); 19 attack; 20 defense; 21 move delay; 22 fire delay; 23 range squared, in sub-grid steps |
| 0x479470 | Sprite group table, 12-byte entries; +0 the group's frame list (16-byte frame records: +0 hot spot x, y, +4 width, height, +8 loaded picture, +0xc offset in SPRITELG.DAT; ends at width 0), +4 animation script, +8 frame delay word, +0xa flag word |
| 0x47a8a0 | Event message table (above) |
| 0x4a7724 | Video clip table, 8-byte entries (count, file name, transcript string number), 1,464 entries |
| 0x47853c | Race advisor situation ranges: 40 situations × 7 races, first and last clip index |
| 0x478dfc | Skirineen situation ranges (12) |
| 0x478e5c | Narrator situation ranges (6) |
| 0x4977ac | Building efficiency table, 11×11 (Formulas 2, 35) |
| 0x478418 | Automatic placement preference order (Formulas 35) |
| 0x47f934–0x47f9ab | Five dword tables in a row: 0x47f934 morale by tax level (6, Formulas 6), 0x47f94c growth % by terrain (5, Formulas 4), 0x47f960 overpopulation limit by terrain (5, Formulas 6), 0x47f974 tax rate % by tax level (6, F7.1), 0x47f98c morale by starvation counter (8, Formulas 5). Terrain = terr +0x21 (0 ocean); tax level from 0x43f579 |
| 0x47ff78, 0x47ff88 | Metal order, 4 dwords each: resource codes 7, 6, 5, 4 (triidium, endurium, steel, iron) and their metal values 10, 5, 5, 1; read by 0x4438bd and 0x443935 (R1) |
| 0x476958 | Bar code → resource, 18 dwords: bar codes 3, 4, 9, 10 → 4 (iron), 6 → 8, 8 → 10, 12 → 1, 13 → 3, 14 → 0 (money), 15 → 2, 16 → 9; −1 for 0–2, 5, 7, 11, 17. Read only by the Commerce minister (0x418055, 0x41844c; F33.12) |
| 0x480a44, 0x480a5c | Road search step costs (W4): 0x480a44, 6 dwords by settlement square kind (2, 4, 5, 8, 10, 2; read 0x448d8b); 0x480a5c, 6 words by world cell byte +5 (10, 4, 3, 2, 3, 5; read 0x448a0f) |
| 0x47f3da, 0x47f3e2 | Planet Type presets Small to Huge (F18.1): 0x47f3da, 4 words, width = height (20, 25, 35, 40); 0x47f3e2, 4 × 5 words, Oceans, Plains, Forests, Marshes, Mountains. Only the low byte of each word is read (0x43d85a, 0x43d882; Quick Start 0x43d17d, 0x43d1a5). Territory size 12 + 2 × type and the random Terrain Color (rand % 5) are in the code (0x43d896, 0x43d8a4) |
| 0x4af45c | World Creation slider rows, 8 × 14 bytes (Width, Height, Territory Size, Oceans, Plains, Forests, Marshes, Mountains; controls 16–23): words min, max, value, old value, percent flag, then the control's window (dword, set when the dialog opens, 0x45ead6). The value words are filled from the world block 0x47fb60 when the dialog opens (F18.1) |
| 0x4af074, 0x4af088, 0x4af08c, 0x4af0a4 | Game Options: computer flags by skill, 5 dwords (0x28, 0x8, 0, 0x380, 0xfc0; F29.2); Victory choice index, a dword starting at 1; City Centers to win by Victory choice, 5 dwords (2, 3, 5, 7, 10; V1); Difficulty Rating term by Victory choice, 5 words (0, 10, 25, 20, 10; 0x45917d) |
| 0x4af448 | Planet painting list by Terrain Color, 5 pointers (0x484a8c, 0x484b4c, 0x484aec, 0x484bac, 0x484c0c), read by the World Creation picture (0x45ecd7; Planet paintings) |
| 0x4a1148, 0x4a1410 | String pointers: computer skill names (6, Hog Tied to Custom; 0x433511) and the Racial Abilities choices (10, Standard abilities to All use Uva Mosk; 0x4594de) |
| 0x47fafc, 0x499bcc, 0x499c0c | Message switches, 16 dwords as the exe starts them (1, but 2 for categories 5 and 6); the tutorial's copy of the same switches (0x499bcc) and its 20-byte world block (0x499c0c), copied at 0x44d04f and 0x44d063 (F29.2) |
| 0x478f0c, 0x478f28 | Battle field cell tables, 7 dwords each by cell type (field byte >> 4: clear, rough, lightly wooded, densely wooded, rocky, worthless, water): ground move cost 2, 4, 5, 8, 10, 10, 20 (0x42de1c in cell cost 0x42dd0c; Formulas 11); move countdown change 0, 0, 0, 1, 2, 2, 4, read as a byte (0x42e90a; F20.2) |
| 0x478f4c | Battle field approach strip, 18 rows × 9 bytes, 1 where column 18 + i exists on that row (read as b[9 × row + column − 18]: 0x42dd36, 0x42df3d, 0x42e2b0, 0x42e66b; F20.1) |
| 0x47914c, 0x479182, 0x4791b8, 0x479200, 0x479248, 0x479290 | Battle start cells, separate column and row byte tables (0x42b985; F20.1): land attackers 0x47914c / 0x479182 (54 each); land defenders 0x4791b8 / 0x479200 (72); sea attackers 0x479248 and sea defenders 0x479290 (72 columns each), both with the land defenders' rows 0x479200 |
| 0x478ff0, 0x479000, 0x479010, 0x47901d, 0x4790c6 | Battle steering: path flood dx, dy (4 dwords each, 0x42ded8); aircraft veer by heading (13 bytes, 0x42e141) and turn table [heading][target direction] (13 × 13 bytes, 0x42e0ef), both in 0x42e049; ship step, 3 (dx, dy) byte pairs per heading (13 × 6 bytes, 0x42e261 in 0x42e239). Headings are unit +0x1d masks: 1 N, 2 E, 4 S, 8 W, 3 NE, 6 SE, 9 NW, 12 SW (F20.2) |
| 0x4792d8, 0x4792e7, 0x4792f7 | Special unit name strings, stored as 06 00 "venger Elite", 04 00 "trawn Respawn" and 05 00 "hermonuclear Detonation" (F20.2, F20.4) |
| 0x4a74a4, 0x4a74c4, 0x4a74e4 | Battle replay: screen dx and dy of one cell step by facing N, NE, E, SE, S, SW, W, NW, 8 dwords each in 1/256 pixel (dx 4096, 8192, 4096, 0, −4096, −8192, −4096, 0; dy −2048, 0, 2048, 4096, 2048, 0, −2048, −4096), spread over (move countdown + 1) × 0x4a74e4 frames, the countdown +0x20 being the one just set for the step, terrain or road change included (0x42e8b4-0x42e93a, 0x4522ac-0x4522c5); 0x4a74e4 = 2 frames per simulated tick (Formulas 21) |
| 0x470b10 | Computer personalities: 24-byte entries, name plus 5 code pointers (Formulas 33) |
| 0x470b88 | Computer ministers: 16-byte entries, id plus 3 code pointers (Formulas 33) |
| 0x470814 | Computer opening script; interpreted by 0x417800, 12 opcodes (Formulas 33) |
| 0x4b5250 | Aggression value per player (7 dwords; written by the setups, cleared by 0x41214f, never read) (Formulas 33) |
| 0x4b526c | Attack odds, the computer players’ diplomacy values: 7 × 7 dwords, player p toward player q (0 at a new game; changed by the “allies against humans” option, .78151, war declarations and messages, F33.15 and F33.16) |
| 0x4afbf0, 0x4af4f0, 0x4af718, 0x4afaf0, 0x4afff0, 0x4b04f0, 0x4b0508 | Palette pieces (below) |
| 0x4808e4 | Random event routines by event type 0–8, 9 code pointers (0x4487cf; F15.1): 0 none 0x447f13 (frees the slot), plague 0x447f22, earthquake 0x448271, crop plague 0x448417, ion storm 0x4483ab, faulty scan 0x44813d, celebration 0x44800e, new resources 0x4480bf, natives join 0x4481bb. Event slots 0x5749a0, 50 × 28 bytes: +0 type, +4 territory pointer (0 = pick one), +8 turns left or storm count. The slot searches 0x447e60 and 0x447eb7 take the first free slot of all 50 (cmp 0x32 at 0x447eaa, 0x447ef1), but the event step runs slots 0–24 only (0x4487be-0x4487d9, cmp 0x19), and slots 25–49 are the same bytes as the Skirineen deal log 0x574c5c (0x5749a0 + 25 × 28; the log is 7 colonies × 25 entries × 8 bytes, 0x578 bytes, cleared by 0x448525 with -1 in each entry's first 2-byte word): an event put in slot 25 or later never runs and is written over deal-log entries, and the cleared log makes slot 25 look taken (its type reads 0xffff); play fills slots 0–24 for certain in a game with Random Events off: only an event’s handler frees its slot (0x447efd), the event step then runs no handler (0x448786), and each successful Poison Land still takes a slot (0x451ad0), so from the 26th such event on a new one goes past slot 24 (before turn 9 and in the tutorial the slots likewise wait until the step runs, 0x44877d, 0x44878f). While the step runs, every event frees its slot within three event steps (a plague after 2 or 3, an ion storm after 2, every other event at once), so slots 0–24 are all taken at once only when 25 events come within those turns: the one random event of each turn, each successful Poison Land and each colonist move out of a plagued territory (a new plague, 0x43f749) |
| 0x4808a0, 0x4a1300, 0x47f2ec | Bonus kinds of the new-resources and faulty-scan events and the Shaman mission, 5 dwords = resource codes 4, 6, 2, 1, 3 (iron, endurium, energy, food, wood; 0x448107, 0x448185, 0x451813); their names in messages 85 and 79, 5 string pointers ("iron deposit", "endurium deposit", "energy deposit", "fertile plot", "hardwood grove"; 0x44811d, 0x44819b); square type each kind needs, 7 dwords by resource code (food 0 clear, energy 1 rough, wood 3 densely wooded, iron 4 rocky, endurium 2 lightly wooded; 0x43c4c0; F15.7) |
| 0x4a1314 | Earthquake damage words of message 75, 7 string pointers: "no", "almost no", then "noticeable", "sizable", "tremendous", "horrible", "catastrophic amounts of"; index 0 without damage, else damage × 100 ÷ labor built ÷ 20 + 1 (0x448386; F15.4) |
| 0x4808b4, 0x4808c4 | Black-market scandals (Formulas 14): by kind of deal (0 information, 1 resources, 2 technology, 3 units), two words each, base chance and severity: 15, 1 / 30, 1 / 40, 2 / 50, 2 (0x4485a8, 0x448624); by severity 0–4, three words each: morale lost here, morale lost in the colony's other territories, riot chance: 0, 0, 0 / 20, 0, 5 / 30, 10, 10 / 50, 25, 20 / 80, 50, 50 (0x44864d); each morale loss is a draw below the value plus the value. Race factor: race row 45 (0x4b8876 = 0x4b8600 + 14 × 45) |
| 0x4a1054–0x4a1a97 | String pointer block (rewrite data strings.json, string_pointers; session 76): 657 dword slots right before the strings they point to (from 0x4a1a98). 326 single pointers (message texts, titles, formats) and 21 pointer arrays: race names 0x4a1068, terrains 0x4a1084, resource names in four forms (0x4a1098; 0x4a10c4 lower case; 0x4a10f0 with iron = "metal"; 0x4a111c "tons of …"), skill levels 0x4a1148, square kinds 0x4a1160 and richness words 0x4a117c, OFF/ON 0x4a119c, worker jobs by bar code 0x4a11a4 (0–17) and bar products 0x4a1240 (0–16), deposit kinds 0x4a1300, damage words 0x4a1314, race descriptions 0x4a1394, Skirineen units-for-sale names 0x4a13b8 (11), racial abilities 0x4a1410, unit names 0x4a14ec (25), ranks 0x4a1834, speed words 0x4a1840 (index move delay + 1, held to 0–7) and fire-rate words 0x4a1860 (fire delay + 1, held to 0–9); the unit stats text 0x455e35 reads its other labels 0x4a1888–0x4a18b8 through edi. Four text buffers lie inside the block: the network game name 0x4a1620 (64 bytes, "Game 1", read back with GetDlgItemText count 63), the player name 0x4a1660 (32 bytes, "New Player", count 31), the save dialog's filter 0x4a178c followed by the short race names (ChCht, Cyth, Human, Maug, ReLu, Tarth, UvMsk; 6 bytes each from 0x4a17c5) and the Send Message text 0x4a1908 (80 bytes, "Type custom messages here.", edit limit 59, count 79). 62 slots are never read (no instruction and no other data names them; 0x43d9c3 takes 0x4a1a50 only as the base address of the slots after it): the race leaders' names (Sting, Masster, Commander Jameson, Mighty Maug Chief, Mind Bender, Ubergeneral Grunt, Grand Hortus; 0x4a173c), a second racial-abilities list and a world-setup list (Small to Huge, Custom, Earth like to Dry, terrain shares, Next >>, Done, time-limit labels, Terr. Size; 0x4a1958–0x4a19ec), the demo version line 0x4a1a50, three empty strings 0x4a15dc–0x4a15e4 and the messages at 0x4a12b8, 0x4a1374, 0x4a16f0, 0x4a1730, 0x4a1758, 0x4a175c, 0x4a1904, 0x4a19f0, 0x4a19f4, 0x4a1a0c and 0x4a1a8c–0x4a1a94. The "To build a %s you will need" box 0x4436ef loops over indexes 0–11 of 0x4a10f0 (11 entries), but its mask only ever sets bit 0, so index 11 is never read. |
| 0x476fa0, 0x476fe0, 0x477270, 0x477960, 0x47af84, 0x4aec58, 0x4aeca8, 0x4aef90, 0x480908 | Small string pointer tables (rewrite data strings.json, pointer_tables; session 76), each read only at its first slot: task-force kinds (16, None to Unknown Goal; 0x41d35b) running straight on into the unit class names (11, NO CLASS to FORT; 0x41d44f, by minus a wanted-unit slot); presence states (8, NO_PRESENCE to HAVE_CITY; region report 0x420fea); army list kinds (4: No, Free, Invader, Defender; copied whole at 0x421e80 for the 'pArmy = NULL' report); the seven Unabashed Sales Pitch texts (0x436b8d: limited version, once, when the technology being researched, which the handler's test makes the one just developed (message 46; never after message 47), has tech level above 1; index = one draw of the first generator 0x440696 mod 7, Formulas 30); missions (20; list fill loop 0x4562b9) running into battle orders (19; 0x45641d); minister minimums DEFENSE_MIN to LABOR_MIN (6, then −1; by building byte +0xe, 0x45728a); event names NoEvent, Plague, Earthquake, CropPlague, NoSatellite, NoBonus, HappyCol, NewBonus, NativeJoin (9), which nothing reads. Earlier notes put the army list at 0x477964; it starts at 0x477960. |

[.121125] A player record's byte +1 is its type; type 3 or more is a computer player whose personality is type − 3 (0x43635c, 0x4120bc-0x4120cf).

### [.121231] Key code locations

<!-- table .121250 rows .121251 .121275 .121379 .121436 .121511 .121573 .121672 .121761 .250765 -->
| Address | What it does |
| --- | --- |
| 0x42a970 | Pick a video: speaker (race 0–6, 7 Skirineen, 8 narrator), situation, variant (−1 = random) |
| 0x429c1e | Output of a building square (Formulas 2, 35) |
| 0x428e44, 0x428eba, 0x4294c2 | Automatic building placement (Formulas 35) |
| 0x4414c8 | Home settlement setup at game start (Formulas 35) |
| 0x453338, 0x45318c | City Center victory check and tie handling; colony elimination (Formulas 34) |
| 0x442dd1, 0x44b0d5, 0x44b346, 0x445300, 0x446dd6 | Places that show the busy cursor (Formulas 36) |
| 0x4360c6 | Build button handler (settlement view only); opens the Select Building dialog 0x3200 |
| 0x433abe | Demolish button handler; the click goes to 0x4339cd, which sends command 22 (Formulas 36) |

### [.202973] Developer labels in the code

[.203002] The exe carries the developers' own names for many steps (Exe). They change no rule, but they name the code. One routine, 0x430140, writes a label to DEBUG.TXT as "Turn N: label". Three others take a label and ignore it: 0x430296 does nothing, and the random-number routines 0x440678 (random below n) and 0x44066c (raw random) take a label as their last argument and never read it.

<!-- table .203374 rows .203375 .203407 .203726 .204177 .204330 .204457 -->
| Where | Labels | What they name |
| --- | --- | --- |
| Main routine 0x442dd1, startup (written to DEBUG.TXT) | GetDeviceCaps, FindCD, SalesPitch, PreloadSprites1, Intro, FreeSmacker, LoadSmacker, LoadWail, TestMemory, InitHelp, PreloadSprite2, StartIntroMusic, ResetVariables, GetGameOptions | Each names the call that follows it (tracker layer 3, main routine calls 10–22) |
| Main routine, turn loop (0x430296) | 0.1–0.8, then 1, 2, 4, 5, 7, 8, 9, 11, 12, 13, 14, 10, 15–23 (no 3), and 6 before the shipping messages | Start-of-turn steps 0.1–0.8; then 1 bar refresh, 2 sprites, 4–5 hint page, 7 orders, 8 square display, 9 autosave, 11–14 queue, windows and sync, 10 the unit and building order lists made again (sorted by number, no random draw; F27.1), 15 first mission pass, 16 economy, 17 battles, 18 upkeep, 19 bar refresh, 20 second mission pass, 21 territory refresh, 22 victory, 23 cursor (F23.2) |
| Economy step 0x4404a9 (0x430296) | L-1 to L-17 | One label before each pass. Every pass runs over all territories or all players before the next starts (Formulas 23 step 3, F23.5) |
| Paying for things (0x430296) | Collect Req. Res (0x443935), Collect Material (0x4440a0) | Gathering a site's missing materials |
| Random rolls (0x440678, 0x44066c) | GameSeed, Combat, Art, DoRiot, Revolt, Revolt2, Revolt3, AiTeam, FindArtifact, WaitSync, TestWaitSync, NetSyncDone, Plague, Happy, Bonus, Bonus2, NoBonus, NoBonus2, Natives, Natives2, Earthquake, Earthquake2, Crop, Scandal–Scandal5, CreateRnd, CreateRnd2, Steal Tech, AnyKnown, Give Experience, Uncloak, SpyCaught, Sabotage, Shaman, StealTechM, AddB, RemoveB, SBld, SBld2, SelRace, RaceInit, SelectInit, Place, Place2 | 51 labeled rolls in 32 routines; the label says what each roll is for (list made with a scan of every call, 2026-11-25) |

[.205019] The settings dump written to DEBUG.TXT at the start of a game (0x43018d, main routine call 26 at 0x4430fe, which opens DEBUG.TXT itself; the wrapper 0x430287 only passes one text on to 0x430140) also names the setup values the code keeps: Players, World W., World H., Humans, Cities, AI Flags, lowMem, Small Spr., netGame, Fast Prod, Music On, Sound On, Video On. Fast Prod is the Fast Production setup option (GAP-11). lowMem (0x47fa84) is set by the memory check before each start menu (0x442ca5-0x442cc6, called at 0x443070) when the physical memory in whole megabytes plus 1 is below 12, or below 20 with MPLAYER or TEN, and nothing clears it; it only makes the Combat Report free every sprite set before it shows a battle (0x43588e, 0x4358ee; UI U10.1, Sprite memory).

## Interface, art and sound (UI doc)

### [mghqw6rscwp.1215] U1 Screen flow (part)

[mghqw6rscwp.172284] Runtime-library error box (0x464b3c; not a rule; session 54). The C runtime's fatal messages (callers 0x464275 in the math-error handler, and 0x464c03; a third call, 0x464bf3, stands in 0x464bec, which nothing calls) go through 0x464b3c. In a windowed program (0x470069 set) it is a Windows MessageBox: the message as text, the program's file name (after the last \ or :) as title, stop icon (0x10) and task-modal (0x2000); on Win32s or Windows 95 (GetVersion high bit set) it is application-modal (0x1000) when the thread has no windows (0x464af4, EnumThreadWindows callback 0x464ae0). Otherwise the message goes to standard error between CR LF pairs.

#### [mghqw6rscwp.41575] U6.6 Debug and unused dialogs (part)

[mghqw6rscwp.188038] Debug log (session 57). DEBUG.TXT is opened and closed again for each write (0x46162c). At startup (main routine call 1, 0x4300e0) it is created anew (mode "w") with "Debug Messages Received" and the line "Deadlock v%d.%d%d" from the version word 0x47fb44 (bits 8 up, 4–7, 0–3). Later writes append (mode "a"): 0x430140(text), also through the wrapper 0x430287, writes "Turn %3d: " with TURN and then the text; 0x430296 takes the same argument and writes nothing. At each new game (main routine call 26, 0x43018d) it writes players (0x47fb48), world width and height (0x47fb6a, 0x47fb6b), humans (0x4333a0: players whose byte +1, signed, is not 0 and is below 3, so an unclaimed network place, −1, counts too), cities (0x47fb4c), AI flags (0x47fb5c, %lX), then Yes or No (d[0x4a1060] / d[0x4a1064]) for lowMem 0x47fa84, Small Spr. 0x47fa80, netGame 0x4dd928, Fast Prod 0x47fb54, Music On 0x47fad0, Sound On 0x47fad4 and Video On 0x47facc. Unused (no caller): 0x43029d(recv, x, send), a network status line "%c RECV: Cur: %d, (%d), Max: %d <> SEND: Cur: %d, Max: %d" ('*' when busy flag 0x47fa90 is set, else a space; the highest values kept in 0x47a230 and 0x47a22c) drawn 600 × 12 at the left of the bottom 14 pixels of the background window 0x4dd8cc, and only while that window exists and the quit flag 0x4dd918 is clear. Three more unused stubs only write a line to the log: 0x4336e7 "View Settlement stocpile not implemented" (with a hint to use the transfer map view of the empire view), 0x43391d "Viewing settlement production not implemented" and 0x43599d "View Chat Not implemented."

## See also

Blocks of other systems that name this system's rules or code:

- [.147290] system 1, Game setup: Players / Up to 7 colonies, human or computer (you plus 6 others). The ... (names 0x44717a)
- [.148811] system 2, Turn structure: T1 / Everyone gives orders in the same turn, and each order takes effect ... (names DEBUG.TXT)
- [.149529] system 2, Turn structure: T4 / Start of game: each player picks a race (command 47, 0x45bc7c), then ... (names DEBUG.TXT)
- [.150327] system 2, Turn structure: T7 / Leaving the game: a colony that surrenders, or whose player quits, is ... (names 0x44717a)
- [.150875] system 2, Turn structure: T8 / Network commands: types 2, 3, 9, 12, 49–52 and 55–59 only run ... (names 0x430287, 0x479338, DEBUG.TXT)
- [.156238] system 3, Settlement grid and placement: G12 / Starting a building (command 21, code 0x429329): the placement checks in Formulas ... (names DEBUG.TXT)
- [.158373] system 4, Resources and transport: R6 / Moving resources by hand (command 37, code 0x443bb7): an amount of one ... (names DEBUG.TXT)
- [.163903] system 6, Buildings: B8 / Unit queues (commands 23 and 24; code 0x429696, 0x4297cc, 0x4298d5). Each unit-building ... (names DEBUG.TXT)
- [.166172] system 6, Buildings: B13 / Putting colonists to work (0x42879b): the territory's automatic assignment runs first (0x4281d3); ... (names DEBUG.TXT)
- [.32370] system 7, Technologies: - The demo version limited research; this spec covers the full game (0x42fd99, 0x42fdd5, ... (names 0x42fd99)
- [.41124] system 10, Diplomacy, black market and random events: There are no treaties: diplomacy is messages, trading resources and giving away units (0x447296, ... (names 0x4455ad, 0x4455f2, 0x4468ef)
- [.279251] system 10, Diplomacy, black market and random events: - The black market also opens by itself (Exe, 0x42b445, run at the start ... (names main routine)
- [.52594] system 5, 6. Morale (answers P11): - Morale can rise by at most 10 per turn. The morale of a ... (names main routine)
- [.79735] system 10, 14. Black-market scandals: Skirineen prices (code). Information on a territory costs 25 credits (picked in the Skirineen ... (names DEBUG.TXT)
- [.80120] system 10, 14. Black-market scandals: A unit costs 10 × √(strength), the root rounded down to a whole number ... (names DEBUG.TXT)
- [.62939] system 1, 18. Building the world map: Territories record which territories they touch, land and ocean in one list (territory record ... (names 0x477270)
- [.431347] system 1, 18. Building the world map: Game Options dialog (dialog 9000; init 0x459273, commands 0x45957c). Number of Players: Two to ... (names 0x479338)
- [.448687] system 1, 18. Building the world map: - Records (0x43c170): every territory record from 0 to the count, both included (0x43c27d; ... (names DEBUG.TXT)
- [.217570] system 4, 22. Shipping costs (answers R5): F22.1 Shipping in code (Exe). Price per unit (0x443e91, route tier and player): 0 ... (names DEBUG.TXT)
- [.197021] system 2, 23. End-of-turn order (answers T6): F23.2 Turn loop (Exe, main routine 0x442dd1, loop 0x443188–0x443416; the step labels "0.1"–"0.8" and ... (names main routine)
- [.947530] system 2, 23. End-of-turn order (answers T6): The two network sync points of a turn are the same routine 0x4424e5 (called ... (names main routine)
- [.201624] system 2, 23. End-of-turn order (answers T6): Unit placement checks (0x42351d, for each territory from the refresh at 0x4420a5), in order. ... (names DEBUG.TXT)
- [.208341] system 2, 23. End-of-turn order (answers T6): Automatic shipping, L-6 (0x44427c, 0x4440a0 "Collect Material"). It runs over resources 1 to 10 ... (names main routine)
- [.211730] system 7, 24. Technology visibility and the Maug bonus: F24.1 Technology table at a new game (Exe, 0x44dfdc; race flag 0x44dd0e). A new ... (names main routine)
- [.212611] system 7, 24. Technology visibility and the Maug bonus: F24.2 Automatic research choice (Exe, start-of-turn step "0.6", 0x442b65; pick 0x44ddb9). At the start ... (names 0x446945)
- [.183219] system 10, 27. Mission effects: F27.1 Mission passes (Exe, 0x451365, called at 0x443373 and 0x4433ca). Missions are resolved in ... (names 0x464ab4)
- [.188461] system 5, 28. Riots and defections: F28.3 Defections (Exe, 0x4401ae, 0x440114). The roll is a random number below 100 against ... (names 0x461e8c)
- [.77881] system 1, 29. Setup options from the code: - Race values −20 (handicap) or +20 (advantage): the code adds the amount to ... (names main routine)
- [.78051] system 1, 29. Setup options from the code: - Free Orbital Surveillance (flag 0x400, 0x4415c5-0x4415d4). It is lost before the first turn: ... (names main routine)
- [.422294] system 1, 29. Setup options from the code: - Start menu (dialog 8900, 0x43d264; buttons in F37.4). Opening it ends any tutorial ... (names 0x479338)
- [.428165] system 2, 30. Random-number generator: The second is the runtime library's (seed 0x4b3e44, 64 bits; 0x4636fc): seed = seed ... (names 0x4636cc)
- [.496108] system 2, 30. Random-number generator: From turn 20 on, a copy check (0x42fe65) draws one number from the first ... (names 0x42fd99, 0x42fdf4, 0x479338)
- [.639921] system 12, 33. How the original computer players work: Which personality each computer gets at a new game (0x441680, 0x4417e3-0x4418c7): the computer slots ... (names DEBUG.TXT)
- [.89317] system 12, 33. How the original computer players work: No cheating. Computer players act through the same order system as human players (every ... (names 0x446945)
- [.320042] system 12, 33. How the original computer players work: - Filling task forces (0x41c2f8 'FillTaskForce'; for all of them each turn, 0x41cfcb, and ... (names DEBUG.TXT)
- [.332263] system 12, 33. How the original computer players work: - Spy (kind 6, phase 1, 0x41684e): only the first slot counts (0x41685a); if ... (names DEBUG.TXT)
- [.90040] system 2, 34. Turn order and ties between players: - During planning, each order takes effect at once on the machine where it ... (names 0x446945, 0x44717a)
- [.92616] system 13, 36. Cursors: - while sending or syncing orders in network games (at 0x445300 only when the ... (names 0x445300)
- [.393524] system 13, 37. Menus, keys and dialogs (answers GAP-20): Commands with a key or a toolbar button but no menu item: arrow keys ... (names 0x430140, 0x430287, DEBUG.TXT)
- [.394230] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.2 Menu state (Exe; 0x444592, run by the main window for WM_INITMENU, 0x4452cb, when ... (names 0x42fdf4, 0x479338)
- [.394762] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.3 Help dialog (Exe; dialog 10300 "Deadlock Help", 0x43b9d9(parent, topic, entry), proc 0x43b971, display ... (names main routine)
- [.396294] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.4 Dialogs (Exe; 48 dialog templates; see dlglist.py). Templates and what opens them, where ... (names 0x4360c6)
- [.399531] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.6 Main window and toolbar (Exe; window classes 0x4408e1; main window proc 0x445199; toolbar ... (names 0x44717a)
- [.401641] system 13, 37. Menus, keys and dialogs (answers GAP-20): Start Construction / — / Yes / 0x4360c6: Select Building, dialog 12800 / Zoom ... (names 0x4360c6)
- [.406075] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.8 Command codes and unused commands (Exe). Ctrl+F1 (command 961, 0x444a4a) works only in ... (names 0x446945)
- [.409912] system 13, 37. Menus, keys and dialogs (answers GAP-20): F37.10 Personal Settings and balloon help (Exe; dialog 13100, command 150 0x435a47, proc 0x45d73c: ... (names 0x442c84)
- [.845316] system 13, 37. Menus, keys and dialogs (answers GAP-20): Quirks: A refused opening of Unit Orders ends the box before it shows (EndDialog ... (names DEBUG.TXT)
- [.848904] system 13, 37. Menus, keys and dialogs (answers GAP-20): From the code, with what was seen in play named: A building’s double-click in ... (names 0x4360c6)
- [.597386] system 13, 37. Menus, keys and dialogs (answers GAP-20): Dropping colonists on a map cell (0x434649, W5): outside the map, or on the ... (names DEBUG.TXT)
- [.93977] system 14, Buildings: Frame 0 of every building group is the whole building (Airport, group 22: 158 ... (names 0x479470)
- [.99765] system 14, World map: 010 / Compass / 2 / Never drawn: no loader loads it, no instruction ... (names 0x479470)
- [.276379] system 15, Race advisor situations: How advisor clips play (Exe; pick 0x42a970, show 0x454851, video window 0x4542ec, idle loop ... (names 0x47853c, 0x478dfc, 0x478e5c)
- [.270416] system 14, Shared movies (MISC): Planet paintings (Exe; Planet Type dialog proc 0x43d678, start menu proc 0x45e01e; draw 0x43acea). ... (names DEBUG.TXT)
- [.123498] system 15, Assets: audio: The game plays sound through the Miles sound library (WAIL32.DLL). Video clips carry their ... (names 0x44e1db, 0x45458f)
- [.117639] system 2, All actions are commands: Every player action and every computer-player action is packaged as a command message and ... (names 0x445300, 0x446945, 0x44717a, DEBUG.TXT)
- [.858215] system 2, All actions are commands: In a network game the host passes on what it receives (0x447189-0x447214): when the ... (names 0x445300, DEBUG.TXT)
- [.175729] system 2, All actions are commands: Player actions: command types. The receiver (0x44717a) applies each command type as below. Types ... (names 0x430287, 0x44717a, DEBUG.TXT)
- [.175937] system 2, All actions are commands: Type / Action / Handler → main routine / Spec rule (names main routine)
- [.176340] system 2, All actions are commands: 14 / Diplomacy message / 0x4455ad → 0x42b204 / Diplomacy (names 0x4455ad)
- [.176396] system 2, All actions are commands: 15 / Custom chat message / 0x4455f2 → 0x42b204 / Diplomacy (names 0x4455f2)
- [.176454] system 2, All actions are commands: 16 / Diplomacy message, second form: the message queue 0x42b204 sends command 16 (0x446924) ... (names 0x4455ad, 0x4455d8, 0x445617, 0x4468ef)
- [.178301] system 2, All actions are commands: 50 / Network: random-number check (a machine other than the host compares the host's ... (names DEBUG.TXT)
- [.178743] system 2, All actions are commands: 58 / Network save: write the received blocks (unpacked by 0x410148 and written to ... (names 0x430287, DEBUG.TXT)
- [.246404] system 13, Event messages: - Priority orders the log: before the turn's messages are shown (call 44 "0.5", ... (names 0x4648d0, 0x464ab4)
- [.121855] system 16, Original file formats: - SPRITELG.DAT: raw 8-bit pixels with no header. Where each frame lives (offset, width, ... (names 0x479470)
- [.122059] system 16, Original file formats: - Palette: built at run time as 256 colors in the table at 0x4afbf0 ... (names 0x4af4f0, 0x4af718, 0x4afaf0, 0x4afbf0)
- [.498032] system 16, Save file layout: The save file is written by 0x43846e and read by 0x438579 (its call of ... (names main routine)
- [.499788] system 16, What a saved game does not hold: The twelve blocks above are all that a saved game holds (Exe). The tables ... (names main routine)
- [.515059] system 16, Buildings (block 9): The writer 0x437a58 counts the records in use (type byte +0x4 not 0) of ... (names DEBUG.TXT)
- [.519609] system 16, Units (block 10): The writer 0x437be7 counts the records in use (type byte +0x6 not 0) of ... (names DEBUG.TXT)
- [mghqw6rscwp.439538] system 13, U1 Screen flow: - First of all (0x442df1): when a window of the class XenoMainWnd already exists ... (names main routine)
- [mghqw6rscwp.1457] system 13, U1 Screen flow: - Main window, menu 100 and accelerators 400 are created (call 9, 0x440ce2); the ... (names 0x4409db, 0x45458f, 0x4af718, 0x4afbf0)
- [mghqw6rscwp.1587] system 13, U1 Screen flow: - FindCD (0x440730) looks for the game CD. In this exe (session 54) it ... (names 0x42fd99, 0x42fdf4, 0x440730, 0x479338)
- [mghqw6rscwp.229914] system 13, U1 Screen flow: Setup states and launch words (session 87; not a rule; F29.3). Setup (0x43de1c) loops ... (names 0x430140, 0x430287, 0x45f514, DEBUG.TXT)
- [mghqw6rscwp.192186] system 13, U1 Screen flow: Loading a saved game (session 57). The load command (0x4387fc: File menu 120 and ... (names 0x43be88)
- [mghqw6rscwp.439834] system 13, U1 Screen flow: After the load, a load from the start menu and a Load Game during ... (names main routine)
- [mghqw6rscwp.3804] system 13, U1 Screen flow: U1.5 After a game. DEADLOCK.PRF is written (0x43d049) and the game is closed (0x440fac(1); ... (names 0x41f1a0, 0x41f260)
- [mghqw6rscwp.124966] system 13, U1 Screen flow: Program exit (0x441073, main routine call 70; closed in session 43, U13). In order: ... (names 0x454694, main routine)
- [mghqw6rscwp.44913] system 13, U2 Main window: U2.1 Screen-size modes. Two sizes, chosen from the screen width (0x4dd8ec, GetSystemMetrics) just before ... (names main routine)
- [mghqw6rscwp.45206] system 13, U2 Main window: Global sprite set loaded (0x43be88) / 4 / 5 (names 0x43be88)
- [mghqw6rscwp.48713] system 13, U2 Main window: - A readout: a sunken box (0x44bcce) with its text (0x44fb7e). The box (x, ... (names 0x45f4c4)
- [mghqw6rscwp.239657] system 13, U3 Menus, keys and mouse: Commands in the code (session 88; menus_keys.json main_window and commands; the rules are F37.1). ... (names 0x430140, 0x430287, DEBUG.TXT)
- [mghqw6rscwp.184017] system 13, U4 World map view: - Edge scrolling while dragging (0x425762; session 56). On each tick of the map-area ... (names main routine)
- [mghqw6rscwp.62977] system 13, U4 World map view: - Units (0x43122f, units mode): one icon per unit shown in the territory, invaders ... (names 0x479470)
- [mghqw6rscwp.201727] system 13, U4 World map view: - Unit icon details (session 64). Counting (0x430f04, over the unit array in order): ... (names 0x430287, 0x479470)
- [mghqw6rscwp.234210] system 13, U6 Dialogs: Dialogs that Windows draws (session 87; dialogs.json opening.system_dialogs; rules spec F37.4). Two kinds of ... (names 0x44e1db, 0x464b3c)
- [mghqw6rscwp.170711] system 13, U6.1 Setup dialogs: Behavior (proc 0x45e01e; session 54): with MPLAYER (0x4b4cac) Load Game, Tutorial, Quick Start and ... (names 0x479338)
- [mghqw6rscwp.220914] system 13, U6.1 Setup dialogs: The box is modeless. Its window handle is kept in 0x4d2d10, the same cell ... (names main routine)
- [mghqw6rscwp.216295] system 13, U6.2 In-game dialogs: Unabashed Sales Pitch before research (limited version only; 0x436b5b; not a rule; session 76). ... (names 0x42fd99, 0x479338)
- [mghqw6rscwp.227602] system 13, U6.2 In-game dialogs: Sale offer box of the buyer (template 10400, proc 0x45541a, opened at 0x446129 by ... (names 0x430287)
- [mghqw6rscwp.57378] system 13, U6.2 In-game dialogs: Behavior (0x440f71: limited version only, and only while 0x47fa74 is 0): it opens twice ... (names 0x45f2dc)
- [mghqw6rscwp.328526] system 13, U6.3 Colony management dialogs: Text 10 of 12500 and 12600 (0x45719c, at init 0x457a01 and after Shut Down ... (names 0x4aef90)
- [mghqw6rscwp.78144] system 13, U6.3 Colony management dialogs: Behavior, unit queue (proc 0x447db0, opened by Add Unit.. in 12500; init 0x447ae4, list ... (names 0x455e35)
- [mghqw6rscwp.79047] system 13, U6.3 Colony management dialogs: Behavior, mercenaries (proc 0x427f24, opened by Purchase Arms in the black market, 0x45dc70 with ... (names 0x455e35)
- [mghqw6rscwp.24060] system 13, U6.3 Colony management dialogs: 12800 Select Building (Build button 0x4360c6, settlement view only; proc 0x45c497; the result goes ... (names 0x4360c6)
- [mghqw6rscwp.24941] system 13, U6.3 Colony management dialogs: 12900 Unit Orders (world-map double-click 0x434fc5, also opened by the Statistics double-click 0x4584b5, call ... (names 0x455e35)
- [mghqw6rscwp.102667] system 13, U6.5 Network dialogs: Re-synching Machines box (network games only; 0x44236c, proc 0x44214a; rules F23.2). While a machine ... (names 0x42fdf4, 0x479338)
- [mghqw6rscwp.41605] system 13, U6.6 Debug and unused dialogs: Commands 991–994 (0x444b09, and 0x445128 while busy) call 0x430561 with 0–3: 991 opens 9050 ... (names 0x4300e0, 0x430140, DEBUG.TXT)
- [mghqw6rscwp.42140] system 13, U6.6 Debug and unused dialogs: 5000 Minister Stats (Debug) (command 993; 0x414edb, proc 0x414dea) — 291 × 198, MS ... (names 0x414d99)
- [mghqw6rscwp.250640] system 13, U6.6 Debug and unused dialogs: How the code is read (session 90; menus_keys.json command_codes; the rule is F37.8). The ... (names 0x42fdf4, 0x479338)
- [mghqw6rscwp.381485] system 13, U7 Reports and logs: Statistics double-click (0x4584b5, from a double-click notification of list 6, 0x458617; rules spec F37.9). ... (names DEBUG.TXT)
- [mghqw6rscwp.53695] system 13, U8 Messages, advisors and help: U8.1 Message boxes (0x45a5fc(title, text, buttons, help, picture); proc 0x45a575). Every message box of ... (names 0x465959)
- [mghqw6rscwp.158626] system 14, U9 Battle screen: Sprite helpers shared by the battle view and the settlement road traffic (session 52). ... (names DEBUG.TXT)
- [mghqw6rscwp.212089] system 13, U9 Battle screen: Battle sprite placement (0x4521dc(warrior, ticks); from the battle moves 0x42e706–0x42e964 and the start 0x452dd0; ... (names 0x4a74a4, 0x4a74c4)
- [mghqw6rscwp.213681] system 13, U9 Battle screen: Building hit (0x452ab9(field building, attacker type); session 64): a sprite of group 140 (0x8c) ... (names DEBUG.TXT)
- [mghqw6rscwp.177977] system 14, U9 Battle screen: Moving-sprite list (session 55). 150 slots of 64 bytes at 0x4bce8c; free slots chain ... (names DEBUG.TXT)
- [mghqw6rscwp.86462] system 13, U9 Battle screen: U9.5 Picture buffer (0x44af6c, when play begins, 0x4427b4: the start of play 0x44279a takes ... (names 0x4a5a92)
- [mghqw6rscwp.87525] system 14, U10 Art by screen: U10.1 How the code finds a picture. Every group has a 12-byte entry in ... (names 0x479470)
- [mghqw6rscwp.262063] system 14, U10 Art by screen: SPRITELG.DAT against the frame records (session 94; sprite_groups.json). The file is 10,219,930 bytes of ... (names 0x43029d)
- [mghqw6rscwp.269696] system 14, U10 Art by screen: Data tables that hold frame records (session 96; sprite_groups.json record_tables). Outside the group table, ... (names 0x442c84)
- [mghqw6rscwp.271192] system 14, U10 Art by screen: Loading sprites (sessions 96–97; sprite_groups.json loading). SPRITELG.DAT is read in two ways. Loaders read ... (names 0x430140, 0x430287, 0x43be88, DEBUG.TXT)
- [mghqw6rscwp.273579] system 14, U10 Art by screen: Groups never drawn, and readers of the group table (sessions 95 and 97; sprite_groups.json ... (names 0x479470)
- [mghqw6rscwp.104819] system 14, U10 Art by screen: Bitmap text (0x44f70c–0x44fbc1). Two fonts are cut from sprite frames at startup (0x43be88, the ... (names 0x430287, 0x43be88, DEBUG.TXT)
- [mghqw6rscwp.115710] system 14, U10 Art by screen: Palette. The game's 256-color palette is stored in the exe: DATA 0x4afbf0, file offset ... (names 0x45458f, 0x4afbf0)
- [mghqw6rscwp.252206] system 14, U10 Art by screen: Color tables in the exe (session 92; rewrite data palette.csv lists every color, every ... (names 0x442c84, 0x45f2dc, 0x4af4f0, 0x4af718)
- [mghqw6rscwp.136242] system 14, U10 Art by screen: Drawing surfaces (session 49). The game draws into 8-bit WinG bitmaps. WING32.DLL is loaded ... (names 0x430287, DEBUG.TXT)
- [mghqw6rscwp.141343] system 14, U10 Art by screen: Sprite memory (session 49). A group's pixels are in memory when its frame records' ... (names 0x43be88, main routine)
- [mghqw6rscwp.91050] system 14, U10 Art by screen: Rough and rocky decals and the trees take a per-square variant (territory +0x1a plus ... (names DEBUG.TXT)
- [mghqw6rscwp.95749] system 15, U11 Sound and video cues: Mplayer voice chat (MPLAYER launch, 0x4b4cac, and a digital driver opened: Mpsound.dll is loaded, ... (names 0x4113e0)
- [mghqw6rscwp.159591] system 15, U11 Sound and video cues: Sound library set-up (session 52). Until the sound library is loaded, every AIL pointer ... (names 0x44e1db)
- [mghqw6rscwp.96723] system 15, U11 Sound and video cues: Title and start menus / Title (mode 1): TITLE1–4 / 0x44f579 at start-up after ... (names 0x44f579)
- [mghqw6rscwp.101182] system 15, U11 Sound and video cues: Minimized window and movie captions (closed in session 41; U13). The main window's size ... (names 0x4afbf0)
- [mghqw6rscwp.160143] system 15, U11 Sound and video cues: Video window (class XenoVideo, proc 0x453c2e; not a rule; session 53). Every movie (advisor ... (names 0x45458f, 0x4afbf0)

## Data

| File | Object | Address | Spec |
| --- | --- | --- | --- |
| data_section.json | data_section | 0x470000 | how the program is organised .117274 (data at 0x470000, file offset 0x56400) |
| data_section.json | code_constants |  |  |
| strings.json | tables.code_literals |  | Developer labels .203002; DEBUG.TXT .205019; command codes F37.8 .406075 |
| strings.json | tables.runtime_strings |  | DLNET loader: exe_facts.md (sessions 51, 76); no rule depends on this text |
| strings.json | tables.dll_function_names |  | exe_facts.md line 'SMACKW32.DLL 0x45458f'; tracker rows 153, 1380 (0x4409db) |
| strings.json | tables.path_buffers | 0x47fc6c | exe_facts.md line 'FindCD 0x440730 (GOG)' |
| setup.json | tables.version_limits, also read here by 0x42fd99, 0x42fdf4 (listed under system 1) | 0x479338 | Appendix .138917, T8 .150875 |
| strings.json | tables.string_pointers, also read here by 0x43018d, 0x455e35 (listed under system 13) | 0x4a1054-0x4a1a97 (657 dword slots; the strings they point to follow from 0x4a1a98) | Appendix .545481 (the block), .535609 (0x4a1148, 0x4a1410), .540420 (0x4a1300), .540970 (0x4a1314) |
| strings.json | tables.pointer_tables, also read here by 0x421e69 (listed under system 13) |  | Appendix .548177 (these tables), .545481 (the block); F33 .302196; F14 .173902; U10 .168385 |
| strings.json | tables.one_character_texts, also read here by 0x4300e0, 0x430140, 0x43018d (listed under system 13) |  |  |
| units.csv | (whole file), also read here by 0x455e35 (listed under system 8) | 0x498540 0x498798 0x430b2b | Appendix .119788 |

## Code map

Tracker rows of this system (by their Spec ref, else by their address in this system's blocks).

| Row | Address | Item | Status | Spec ref |
| --- | --- | --- | --- | --- |
| 22 | 0x479470 | Sprite group table | Documented | Appendix |
| 24 | 0x47853c | Race advisor situation ranges | Documented | Appendix |
| 25 | 0x478dfc | Skirineen situation ranges | Documented | Appendix |
| 26 | 0x478e5c | Narrator situation ranges | Documented | Appendix |
| 31 | 0x479338 | Version-limits function pointer | Documented | Appendix |
| 43 | 0x477270 | Continent level names (unused debug display) | Not a rule |  |
| 59 | 0x47f318 | Side-neighbor offsets (unused routine) | Not a rule |  |
| 83 | 0x4a74a4 | Sprite step dx by heading | Not a rule | Appendix |
| 84 | 0x4a74c4 | Sprite step dy by heading | Not a rule | Appendix |
| 89 | 0x4aef90 | Minister names by building minister code | Not a rule |  |
| 96 | 0x4b3534 | C runtime library data | Not a rule |  |
| 97 | 0x4b35ec | C runtime error message pointers | Not a rule |  |
| 98 | 0x4b3dfc | C runtime math error names (DOMAIN, SING, ...) | Not a rule |  |
| 99 | 0x4b3e98 | C runtime powers of ten (80-bit) | Not a rule |  |
| 100 | 0x4b3fc0 | C runtime signal handlers (runtime) | Not a rule |  |
| 101 | 0x4b3fe8 | C runtime signal numbers | Not a rule |  |
| 102 | 0x4b40c8 | C runtime days before each month | Not a rule |  |
| 151 | 0x4300e0 | Main routine, call 1: startup, open DEBUG.TXT log | Not a rule |  |
| 153 | 0x4409db | Main routine, call 3: startup, load CTL3D32.DLL (3-D dialog controls) | Not a rule |  |
| 155 | 0x446b24 | Main routine, call 5: empty routine (returns at once) | Not a rule |  |
| 160 | 0x440730 | Main routine, call 10 "FindCD": find the game CD drive | Not a rule | Appendix: Developer labels |
| 162 | 0x43be88 | Main routine, call 12 "PreloadSprites1": load global sprites | Not a rule | Appendix: Developer labels |
| 164 | 0x454694 | Main routine, call 14 "FreeSmacker": unload video library | Not a rule | Appendix: Developer labels |
| 165 | 0x45458f | Main routine, call 15 "LoadSmacker": load video library | Not a rule | Appendix: Developer labels |
| 166 | 0x44e1db | Main routine, call 16 "LoadWail": load sound library | Not a rule | Appendix: Developer labels |
| 167 | 0x442c84 | Main routine, call 17 "TestMemory": check available memory | Not a rule | Appendix: Developer labels |
| 169 | 0x43be88 | Main routine, call 19 "PreloadSprite2": load global sprites (again) | Not a rule | Appendix: Developer labels |
| 170 | 0x44f579 | Main routine, call 20 "StartIntroMusic" | Not a rule | Appendix: Developer labels |
| 176 | 0x43018d | Main routine, call 26: new game, write game settings to DEBUG.TXT | Not a rule | Appendix: Developer labels |
| 337 | 0x4705e8 | Unable to load function %s from Mpsound.dll | Not a rule |  |
| 338 | 0x4771f4 | Too many Allocations to record! | Not a rule |  |
| 339 | 0x4772b2 | A continent connection was illegal. THIS IS A FATAL ERROR: The game will crash! (sorry fo... | Not a rule |  |
| 389 | 0x4a514a | This demo has the following restrictions... --> Only the most basic technologies can be r... | Not a rule |  |
| 391 | 0x4a5a92 | There is not enough memory to run the game. Try playing Deadlock in a lower screen resolu... | Not a rule |  |
| 393 | 0x4a5c83 | The Deadlock CD-ROM cannot be found. Please insert it in your CD-ROM drive and re-start t... | Not a rule |  |
| 399 | 0x4a6bcd | The game files have been corrupted or tampered with. Deadlock can not run in this state. ... | Not a rule |  |
| 404 | 0x4b36fd | Too many open files | Not a rule |  |
| 405 | 0x4b3748 | Not enough memory | Not a rule |  |
| 406 | 0x4b38f6 | Read-only file system | Not a rule |  |
| 454 | 0x4113e0 | Function | Not a rule |  |
| 518 | 0x414d99 | Function | Not a rule |  |
| 541 | 0x415fe8 | Function | Not a rule |  |
| 561 | 0x41731a | Function | Not a rule |  |
| 562 | 0x417361 | Function | Not a rule |  |
| 563 | 0x417493 | Function | Not a rule |  |
| 564 | 0x4175e0 | Function | Not a rule |  |
| 691 | 0x41e988 | Function | Not a rule |  |
| 696 | 0x41f1a0 | Function | Not a rule |  |
| 697 | 0x41f260 | Function | Not a rule |  |
| 700 | 0x41f376 | Function | Not a rule |  |
| 704 | 0x41f55a | Function | Not a rule |  |
| 705 | 0x41f603 | Function | Not a rule |  |
| 724 | 0x4207d9 | Function | Not a rule |  |
| 725 | 0x420914 | Function | Not a rule |  |
| 726 | 0x420af4 | Function | Not a rule |  |
| 727 | 0x420c81 | Function | Not a rule |  |
| 728 | 0x421053 | Function | Not a rule |  |
| 753 | 0x421e68 | Function | Not a rule |  |
| 754 | 0x421e69 | Function | Not a rule |  |
| 755 | 0x421f23 | Function | Not a rule |  |
| 929 | 0x429495 | Function | Not a rule |  |
| 1017 | 0x42fd99 | Version limits, limited mode | Documented | Appendix: Data tables (0x479338), Game setup |
| 1018 | 0x42fdf4 | Version limits, full game | Documented | Appendix: Data tables (0x479338), Game setup |
| 1022 | 0x4300e0 | Function | Not a rule | UI U6.6 |
| 1023 | 0x430140 | Function | Not a rule |  |
| 1024 | 0x43018d | Function | Not a rule | UI U6.6 |
| 1025 | 0x430287 | Function | Not a rule |  |
| 1027 | 0x43029d | Function | Not a rule | UI U6.6 |
| 1029 | 0x43042e | Function | Not a rule | UI U13 |
| 1030 | 0x43043d | Function | Not a rule | UI U13 |
| 1031 | 0x43044d | Function | Not a rule | UI U13 |
| 1035 | 0x4305c6 | Function | Not a rule |  |
| 1149 | 0x4360c6 | Build button handler (Select Building dialog 0x3200) | Not a rule | Appendix: Key code locations |
| 1212 | 0x438a75 | Function | Not a rule |  |
| 1220 | 0x439194 | Function | Not a rule |  |
| 1222 | 0x439382 | Function | Not a rule |  |
| 1285 | 0x43bf7e | Function | Not a rule |  |
| 1380 | 0x4409db | Function | Not a rule |  |
| 1429 | 0x442c7a | Function | Not a rule |  |
| 1438 | 0x44364a | Function | Not a rule |  |
| 1483 | 0x445300 | Send a command | Documented | Appendix; Formulas 36 |
| 1495 | 0x4455ad | Function | Documented | Appendix |
| 1496 | 0x4455d8 | Function | Documented | Appendix |
| 1497 | 0x4455f2 | Function | Documented | Appendix |
| 1498 | 0x445617 | Function | Documented | Appendix |
| 1559 | 0x4468ef | Function | Documented | Appendix |
| 1560 | 0x446924 | Function | Documented | Appendix |
| 1561 | 0x446945 | Send a command (short form) | Documented | Appendix |
| 1565 | 0x446b24 | Function | Not a rule |  |
| 1579 | 0x44717a | Command receiver: applies every command | Documented | Appendix |
| 1781 | 0x4502f2 | Function | Not a rule |  |
| 1909 | 0x455e35 | Function | Documented | UI U6.2 |
| 2067 | 0x45f2bc | Function | Not a rule |  |
| 2068 | 0x45f2dc | Function | Not a rule |  |
| 2069 | 0x45f300 | Function | Not a rule |  |
| 2070 | 0x45f34c | Function | Not a rule |  |
| 2071 | 0x45f37c | Function | Not a rule |  |
| 2072 | 0x45f3b8 | Function | Not a rule |  |
| 2073 | 0x45f3e4 | Function | Not a rule |  |
| 2074 | 0x45f400 | Function | Not a rule |  |
| 2075 | 0x45f44c | Function | Not a rule |  |
| 2076 | 0x45f480 | Function | Not a rule |  |
| 2077 | 0x45f4c4 | Function | Not a rule |  |
| 2078 | 0x45f514 | Function | Not a rule |  |
| 2079 | 0x45f574 | Function | Not a rule |  |
| 2080 | 0x45f5a0 | Function | Not a rule |  |
| 2081 | 0x45f5cc | Function | Not a rule |  |
| 2082 | 0x45f5d3 | Function | Not a rule |  |
| 2083 | 0x45f5ec | Function | Not a rule |  |
| 2084 | 0x45f652 | Function | Not a rule |  |
| 2085 | 0x45f74c | Function | Not a rule |  |
| 2086 | 0x45f85b | Function | Not a rule |  |
| 2087 | 0x45f8a5 | Function | Not a rule |  |
| 2088 | 0x45f8d2 | Function | Not a rule |  |
| 2089 | 0x45f993 | Function | Not a rule |  |
| 2090 | 0x45fa17 | Function | Not a rule |  |
| 2091 | 0x45fa64 | Function | Not a rule |  |
| 2092 | 0x45fa9e | Function | Not a rule |  |
| 2093 | 0x45fca4 | Function | Not a rule |  |
| 2094 | 0x45fcd1 | Function | Not a rule |  |
| 2095 | 0x45fd22 | Function | Not a rule |  |
| 2096 | 0x45fd61 | Function | Not a rule |  |
| 2097 | 0x45fdaf | Function | Not a rule |  |
| 2098 | 0x45fe1f | Function | Not a rule |  |
| 2099 | 0x45fe58 | Function | Not a rule |  |
| 2100 | 0x45fede | Function | Not a rule |  |
| 2101 | 0x45ff3a | Function | Not a rule |  |
| 2102 | 0x4600ee | Function | Not a rule |  |
| 2103 | 0x4601fc | Function | Not a rule |  |
| 2104 | 0x46020f | Function | Not a rule |  |
| 2105 | 0x46022c | Function | Not a rule |  |
| 2106 | 0x4604fb | Function | Not a rule |  |
| 2107 | 0x460567 | Function | Not a rule |  |
| 2108 | 0x4605ac | Function | Not a rule |  |
| 2109 | 0x460752 | Function | Not a rule |  |
| 2110 | 0x4607c4 | Function | Not a rule |  |
| 2111 | 0x460802 | Function | Not a rule |  |
| 2112 | 0x460a73 | Function | Not a rule |  |
| 2113 | 0x460ad3 | Function | Not a rule |  |
| 2114 | 0x460b09 | Function | Not a rule |  |
| 2115 | 0x460b11 | Function | Not a rule |  |
| 2116 | 0x460b30 | Function | Not a rule |  |
| 2117 | 0x460b49 | Function | Not a rule |  |
| 2118 | 0x460b66 | Function | Not a rule |  |
| 2119 | 0x460bb2 | Function | Not a rule |  |
| 2120 | 0x460bc3 | Function | Not a rule |  |
| 2121 | 0x460c01 | Function | Not a rule |  |
| 2122 | 0x460d78 | Function | Not a rule |  |
| 2123 | 0x460ed4 | Function | Not a rule |  |
| 2124 | 0x460f1a | Function | Not a rule |  |
| 2125 | 0x460f3f | Function | Not a rule |  |
| 2126 | 0x460f93 | Function | Not a rule |  |
| 2127 | 0x460fb8 | Function | Not a rule |  |
| 2128 | 0x460fcc | Function | Not a rule |  |
| 2129 | 0x460feb | Function | Not a rule |  |
| 2130 | 0x4610a4 | Function | Not a rule |  |
| 2131 | 0x4610cc | Function | Not a rule |  |
| 2132 | 0x4610d8 | Function | Not a rule |  |
| 2133 | 0x461174 | Function | Not a rule |  |
| 2134 | 0x461190 | Function | Not a rule |  |
| 2135 | 0x4611a0 | Function | Not a rule |  |
| 2136 | 0x4611ec | Function | Not a rule |  |
| 2137 | 0x461206 | Function | Not a rule |  |
| 2138 | 0x46121b | Function | Not a rule |  |
| 2139 | 0x461224 | Function | Not a rule |  |
| 2140 | 0x461239 | Function | Not a rule |  |
| 2141 | 0x46126c | Function | Not a rule |  |
| 2142 | 0x461274 | Function | Not a rule |  |
| 2143 | 0x46127c | Function | Not a rule |  |
| 2144 | 0x461284 | Function | Not a rule |  |
| 2145 | 0x46128c | Function | Not a rule |  |
| 2146 | 0x46130c | Function | Not a rule |  |
| 2147 | 0x4613a0 | Function | Not a rule |  |
| 2148 | 0x461428 | Function | Not a rule |  |
| 2149 | 0x461488 | Function | Not a rule |  |
| 2150 | 0x461498 | Function | Not a rule |  |
| 2151 | 0x461558 | Function | Not a rule |  |
| 2152 | 0x461600 | Function | Not a rule |  |
| 2153 | 0x46162c | Function | Not a rule |  |
| 2154 | 0x461658 | Function | Not a rule |  |
| 2155 | 0x461678 | Function | Not a rule |  |
| 2156 | 0x461748 | Function | Not a rule |  |
| 2157 | 0x461788 | Function | Not a rule |  |
| 2158 | 0x4618b8 | Function | Not a rule |  |
| 2159 | 0x4618ec | Function | Not a rule |  |
| 2160 | 0x461948 | Function | Not a rule |  |
| 2161 | 0x4619ac | Function | Not a rule |  |
| 2162 | 0x461a30 | Function | Not a rule |  |
| 2163 | 0x461a60 | Function | Not a rule |  |
| 2164 | 0x461a94 | Function | Not a rule |  |
| 2165 | 0x461af8 | Function | Not a rule |  |
| 2166 | 0x461b0c | Function | Not a rule |  |
| 2167 | 0x461bd8 | Function | Not a rule |  |
| 2168 | 0x461ccc | Function | Not a rule |  |
| 2169 | 0x461d1c | Function | Not a rule |  |
| 2170 | 0x461ddc | Function | Not a rule |  |
| 2171 | 0x461e00 | Function | Not a rule |  |
| 2172 | 0x461e8c | Function | Not a rule |  |
| 2173 | 0x461eb0 | Function | Not a rule |  |
| 2174 | 0x461f88 | Function | Not a rule |  |
| 2175 | 0x461fb8 | Function | Not a rule |  |
| 2176 | 0x461fe0 | Function | Not a rule |  |
| 2177 | 0x462014 | Function | Not a rule |  |
| 2178 | 0x4626bc | Function | Not a rule |  |
| 2179 | 0x462704 | Function | Not a rule |  |
| 2180 | 0x46271c | Function | Not a rule |  |
| 2181 | 0x4627a8 | Function | Not a rule |  |
| 2182 | 0x462814 | Function | Not a rule |  |
| 2183 | 0x462944 | Function | Not a rule |  |
| 2184 | 0x4629fc | Function | Not a rule |  |
| 2185 | 0x462adc | Function | Not a rule |  |
| 2186 | 0x462b1c | Function | Not a rule |  |
| 2187 | 0x462b84 | Function | Not a rule |  |
| 2188 | 0x462ba0 | Function | Not a rule |  |
| 2189 | 0x462d78 | Function | Not a rule |  |
| 2190 | 0x462ddc | Function | Not a rule |  |
| 2191 | 0x462df0 | Function | Not a rule |  |
| 2192 | 0x462e38 | Function | Not a rule |  |
| 2193 | 0x462e54 | Function | Not a rule |  |
| 2194 | 0x462e9c | Function | Not a rule |  |
| 2195 | 0x462eb8 | Function | Not a rule |  |
| 2196 | 0x462ef4 | Function | Not a rule |  |
| 2197 | 0x462f34 | Function | Not a rule |  |
| 2198 | 0x462f64 | Function | Not a rule |  |
| 2199 | 0x462fdc | Function | Not a rule |  |
| 2200 | 0x4631cc | Function | Not a rule |  |
| 2203 | 0x463240 | Function | Not a rule |  |
| 2204 | 0x463254 | Function | Not a rule |  |
| 2205 | 0x46327c | Function | Not a rule |  |
| 2206 | 0x463282 | Function | Not a rule |  |
| 2207 | 0x463294 | Function | Not a rule |  |
| 2208 | 0x4632ac | Function | Not a rule |  |
| 2209 | 0x4632d4 | Function | Not a rule |  |
| 2210 | 0x463304 | Function | Not a rule |  |
| 2211 | 0x463328 | Function | Not a rule |  |
| 2212 | 0x46333c | Function | Not a rule |  |
| 2213 | 0x463364 | Function | Not a rule |  |
| 2214 | 0x463394 | Function | Not a rule |  |
| 2215 | 0x4633d0 | Function | Not a rule |  |
| 2216 | 0x46342c | Function | Not a rule |  |
| 2217 | 0x463454 | Function | Not a rule |  |
| 2218 | 0x46354c | Function | Not a rule |  |
| 2219 | 0x4635c0 | Function | Not a rule |  |
| 2220 | 0x4635dc | Function | Not a rule |  |
| 2221 | 0x46360c | Function | Not a rule |  |
| 2222 | 0x46362c | Function | Not a rule |  |
| 2223 | 0x463680 | Function | Not a rule |  |
| 2224 | 0x4636b0 | Function | Not a rule |  |
| 2225 | 0x4636cc | Function | Documented | Formulas 30 |
| 2228 | 0x463748 | Function | Not a rule |  |
| 2229 | 0x463780 | Function | Not a rule |  |
| 2230 | 0x463a00 | Function | Not a rule |  |
| 2231 | 0x463e88 | Function | Not a rule |  |
| 2232 | 0x463f10 | Function | Not a rule |  |
| 2233 | 0x4641e0 | Function | Not a rule |  |
| 2234 | 0x46428c | Function | Not a rule |  |
| 2235 | 0x464404 | Function | Not a rule |  |
| 2236 | 0x46453c | Function | Not a rule |  |
| 2237 | 0x4645d4 | Function | Not a rule |  |
| 2238 | 0x464678 | Function | Not a rule |  |
| 2239 | 0x464760 | Function | Not a rule |  |
| 2240 | 0x464770 | Function | Not a rule |  |
| 2241 | 0x464780 | Function | Not a rule |  |
| 2242 | 0x4647ec | Function | Not a rule |  |
| 2243 | 0x464840 | Function | Not a rule |  |
| 2244 | 0x464880 | Function | Not a rule |  |
| 2245 | 0x4648a8 | Function | Not a rule |  |
| 2246 | 0x4648d0 | Function | Not a rule | Appendix: Event messages |
| 2247 | 0x464ab4 | Function | Not a rule |  |
| 2248 | 0x464af4 | Function | Not a rule | UI U1.5 |
| 2249 | 0x464b3c | Function | Not a rule | UI U1.5 |
| 2250 | 0x464bec | Function | Not a rule |  |
| 2251 | 0x464bfc | Function | Not a rule |  |
| 2252 | 0x464c58 | Function | Not a rule |  |
| 2253 | 0x464c6c | Function | Not a rule |  |
| 2254 | 0x464c80 | Function | Not a rule |  |
| 2255 | 0x464cd8 | Function | Not a rule |  |
| 2256 | 0x464cf0 | Function | Not a rule |  |
| 2257 | 0x464d28 | Function | Not a rule |  |
| 2258 | 0x464d78 | Function | Not a rule |  |
| 2259 | 0x464d7c | Function | Not a rule |  |
| 2260 | 0x464e54 | Function | Not a rule |  |
| 2261 | 0x464e74 | Function | Not a rule |  |
| 2262 | 0x464fe4 | Function | Not a rule |  |
| 2263 | 0x465008 | Function | Not a rule |  |
| 2264 | 0x465068 | Function | Not a rule |  |
| 2265 | 0x4650e4 | Function | Not a rule |  |
| 2266 | 0x4650e8 | Function | Not a rule |  |
| 2267 | 0x4650ec | Function | Not a rule |  |
| 2268 | 0x465198 | Function | Not a rule |  |
| 2269 | 0x4652fc | Function | Not a rule |  |
| 2270 | 0x465374 | Function | Not a rule |  |
| 2271 | 0x465514 | Function | Not a rule |  |
| 2272 | 0x465628 | Function | Not a rule |  |
| 2273 | 0x4657a0 | Function | Not a rule |  |
| 2274 | 0x4657eb | Import stub KERNEL32.DLL!GetModuleFileNameA | Not a rule |  |
| 2275 | 0x4657f1 | Import stub KERNEL32.DLL!FindResourceA | Not a rule |  |
| 2276 | 0x4657f7 | Import stub KERNEL32.DLL!VirtualFree | Not a rule |  |
| 2277 | 0x4657fd | Import stub KERNEL32.DLL!SetConsoleCtrlHandler | Not a rule |  |
| 2278 | 0x465803 | Import stub KERNEL32.DLL!RtlUnwind | Not a rule |  |
| 2279 | 0x465809 | Import stub KERNEL32.DLL!GlobalFree | Not a rule |  |
| 2280 | 0x46580f | Import stub KERNEL32.DLL!lstrcatA | Not a rule |  |
| 2281 | 0x465815 | Import stub KERNEL32.DLL!GetLogicalDrives | Not a rule |  |
| 2282 | 0x46581b | Import stub KERNEL32.DLL!VirtualAlloc | Not a rule |  |
| 2283 | 0x465821 | Import stub KERNEL32.DLL!GetFileType | Not a rule |  |
| 2284 | 0x465827 | Import stub KERNEL32.DLL!ReadFile | Not a rule |  |
| 2285 | 0x46582d | Import stub KERNEL32.DLL!CreateFileA | Not a rule |  |
| 2286 | 0x465833 | Import stub KERNEL32.DLL!GetVersion | Not a rule |  |
| 2287 | 0x465839 | Import stub KERNEL32.DLL!lstrcpyA | Not a rule |  |
| 2288 | 0x46583f | Import stub KERNEL32.DLL!FreeLibrary | Not a rule |  |
| 2289 | 0x465845 | Import stub KERNEL32.DLL!GetProcAddress | Not a rule |  |
| 2290 | 0x46584b | Import stub KERNEL32.DLL!_lopen | Not a rule |  |
| 2291 | 0x465851 | Import stub KERNEL32.DLL!WriteFile | Not a rule |  |
| 2292 | 0x465857 | Import stub KERNEL32.DLL!GetFileAttributesA | Not a rule |  |
| 2293 | 0x46585d | Import stub KERNEL32.DLL!UnhandledExceptionFilter | Not a rule |  |
| 2294 | 0x465863 | Import stub KERNEL32.DLL!GetLastError | Not a rule |  |
| 2295 | 0x465869 | Import stub KERNEL32.DLL!SetErrorMode | Not a rule |  |
| 2296 | 0x46586f | Import stub KERNEL32.DLL!LoadLibraryA | Not a rule |  |
| 2297 | 0x465875 | Import stub KERNEL32.DLL!GetEnvironmentStrings | Not a rule |  |
| 2298 | 0x46587b | Import stub KERNEL32.DLL!LoadResource | Not a rule |  |
| 2299 | 0x465881 | Import stub KERNEL32.DLL!GetStdHandle | Not a rule |  |
| 2300 | 0x465887 | Import stub KERNEL32.DLL!GetVersionExA | Not a rule |  |
| 2301 | 0x46588d | Import stub KERNEL32.DLL!DeleteFileA | Not a rule |  |
| 2302 | 0x465893 | Import stub KERNEL32.DLL!GetCurrentThreadId | Not a rule |  |
| 2303 | 0x465899 | Import stub KERNEL32.DLL!GetStartupInfoA | Not a rule |  |
| 2304 | 0x46589f | Import stub KERNEL32.DLL!GetCommandLineA | Not a rule |  |
| 2305 | 0x4658a5 | Import stub KERNEL32.DLL!GetTimeZoneInformation | Not a rule |  |
| 2306 | 0x4658ab | Import stub KERNEL32.DLL!lstrlenA | Not a rule |  |
| 2307 | 0x4658b1 | Import stub KERNEL32.DLL!lstrcmpA | Not a rule |  |
| 2308 | 0x4658b7 | Import stub KERNEL32.DLL!_lread | Not a rule |  |
| 2309 | 0x4658bd | Import stub KERNEL32.DLL!GetModuleHandleA | Not a rule |  |
| 2310 | 0x4658c3 | Import stub KERNEL32.DLL!_llseek | Not a rule |  |
| 2311 | 0x4658c9 | Import stub KERNEL32.DLL!_lclose | Not a rule |  |
| 2312 | 0x4658cf | Import stub KERNEL32.DLL!ExitProcess | Not a rule |  |
| 2313 | 0x4658d5 | Import stub KERNEL32.DLL!GlobalMemoryStatus | Not a rule |  |
| 2314 | 0x4658db | Import stub KERNEL32.DLL!CreateProcessA | Not a rule |  |
| 2315 | 0x4658e1 | Import stub KERNEL32.DLL!GetLocalTime | Not a rule |  |
| 2316 | 0x4658e7 | Import stub KERNEL32.DLL!FindClose | Not a rule |  |
| 2317 | 0x4658ed | Import stub KERNEL32.DLL!SetHandleCount | Not a rule |  |
| 2318 | 0x4658f3 | Import stub KERNEL32.DLL!SetFilePointer | Not a rule |  |
| 2319 | 0x4658f9 | Import stub KERNEL32.DLL!RaiseException | Not a rule |  |
| 2320 | 0x4658ff | Import stub KERNEL32.DLL!FindFirstFileA | Not a rule |  |
| 2321 | 0x465905 | Import stub KERNEL32.DLL!GlobalAlloc | Not a rule |  |
| 2322 | 0x46590b | Import stub KERNEL32.DLL!CloseHandle | Not a rule |  |
| 2323 | 0x465911 | Import stub KERNEL32.DLL!GetDriveTypeA | Not a rule |  |
| 2324 | 0x465917 | Import stub USER32.DLL!LoadStringA | Not a rule |  |
| 2325 | 0x46591d | Import stub USER32.DLL!LoadBitmapA | Not a rule |  |
| 2326 | 0x465923 | Import stub USER32.DLL!RegisterClassA | Not a rule |  |
| 2327 | 0x465929 | Import stub USER32.DLL!InvalidateRect | Not a rule |  |
| 2328 | 0x46592f | Import stub USER32.DLL!MoveWindow | Not a rule |  |
| 2329 | 0x465935 | Import stub USER32.DLL!GetWindowLongA | Not a rule |  |
| 2330 | 0x46593b | Import stub USER32.DLL!GetUpdateRect | Not a rule |  |
| 2331 | 0x465941 | Import stub USER32.DLL!KillTimer | Not a rule |  |
| 2332 | 0x465947 | Import stub USER32.DLL!LoadCursorA | Not a rule |  |
| 2333 | 0x46594d | Import stub USER32.DLL!LoadIconA | Not a rule |  |
| 2334 | 0x465953 | Import stub USER32.DLL!MapWindowPoints | Not a rule |  |
| 2335 | 0x465959 | Import stub USER32.DLL!MessageBoxA | Not a rule |  |
| 2336 | 0x46595f | Import stub USER32.DLL!GetSystemMetrics | Not a rule |  |
| 2337 | 0x465965 | Import stub USER32.DLL!LoadMenuA | Not a rule |  |
| 2338 | 0x46596b | Import stub USER32.DLL!GetKeyState | Not a rule |  |
| 2339 | 0x465971 | Import stub USER32.DLL!GetDlgItemTextA | Not a rule |  |
| 2340 | 0x465977 | Import stub USER32.DLL!GetDlgItemInt | Not a rule |  |
| 2341 | 0x46597d | Import stub USER32.DLL!GetDC | Not a rule |  |
| 2342 | 0x465983 | Import stub USER32.DLL!GetCursorPos | Not a rule |  |
| 2343 | 0x465989 | Import stub USER32.DLL!GetClientRect | Not a rule |  |
| 2344 | 0x46598f | Import stub USER32.DLL!GetActiveWindow | Not a rule |  |
| 2345 | 0x465995 | Import stub USER32.DLL!FindWindowA | Not a rule |  |
| 2346 | 0x46599b | Import stub USER32.DLL!EnumThreadWindows | Not a rule |  |
| 2347 | 0x4659a1 | Import stub USER32.DLL!EndPaint | Not a rule |  |
| 2348 | 0x4659a7 | Import stub USER32.DLL!EndDialog | Not a rule |  |
| 2349 | 0x4659ad | Import stub USER32.DLL!EnableWindow | Not a rule |  |
| 2350 | 0x4659b3 | Import stub USER32.DLL!EnableMenuItem | Not a rule |  |
| 2351 | 0x4659b9 | Import stub USER32.DLL!DrawMenuBar | Not a rule |  |
| 2352 | 0x4659bf | Import stub USER32.DLL!DispatchMessageA | Not a rule |  |
| 2353 | 0x4659c5 | Import stub USER32.DLL!DestroyWindow | Not a rule |  |
| 2354 | 0x4659cb | Import stub USER32.DLL!DefWindowProcA | Not a rule |  |
| 2355 | 0x4659d1 | Import stub USER32.DLL!CreateWindowExA | Not a rule |  |
| 2356 | 0x4659d7 | Import stub USER32.DLL!CheckRadioButton | Not a rule |  |
| 2357 | 0x4659dd | Import stub USER32.DLL!CheckMenuItem | Not a rule |  |
| 2358 | 0x4659e3 | Import stub USER32.DLL!CheckDlgButton | Not a rule |  |
| 2359 | 0x4659e9 | Import stub USER32.DLL!BeginPaint | Not a rule |  |
| 2360 | 0x4659ef | Import stub USER32.DLL!SetActiveWindow | Not a rule |  |
| 2361 | 0x4659f5 | Import stub USER32.DLL!SendDlgItemMessageA | Not a rule |  |
| 2362 | 0x4659fb | Import stub USER32.DLL!SetScrollPos | Not a rule |  |
| 2363 | 0x465a01 | Import stub USER32.DLL!DestroyMenu | Not a rule |  |
| 2364 | 0x465a07 | Import stub USER32.DLL!SetMenu | Not a rule |  |
| 2365 | 0x465a0d | Import stub USER32.DLL!SetScrollRange | Not a rule |  |
| 2366 | 0x465a13 | Import stub USER32.DLL!UpdateWindow | Not a rule |  |
| 2367 | 0x465a19 | Import stub USER32.DLL!DrawTextA | Not a rule |  |
| 2368 | 0x465a1f | Import stub USER32.DLL!SetFocus | Not a rule |  |
| 2369 | 0x465a25 | Import stub USER32.DLL!ShowScrollBar | Not a rule |  |
| 2370 | 0x465a2b | Import stub USER32.DLL!SetWindowPos | Not a rule |  |
| 2371 | 0x465a31 | Import stub USER32.DLL!SetWindowLongA | Not a rule |  |
| 2372 | 0x465a37 | Import stub USER32.DLL!SetTimer | Not a rule |  |
| 2373 | 0x465a3d | Import stub USER32.DLL!TranslateAcceleratorA | Not a rule |  |
| 2374 | 0x465a43 | Import stub USER32.DLL!SetForegroundWindow | Not a rule |  |
| 2375 | 0x465a49 | Import stub USER32.DLL!GetAsyncKeyState | Not a rule |  |
| 2376 | 0x465a4f | Import stub USER32.DLL!ShowWindow | Not a rule |  |
| 2377 | 0x465a55 | Import stub USER32.DLL!SetDlgItemTextA | Not a rule |  |
| 2378 | 0x465a5b | Import stub USER32.DLL!SetDlgItemInt | Not a rule |  |
| 2379 | 0x465a61 | Import stub USER32.DLL!GetDlgItem | Not a rule |  |
| 2380 | 0x465a67 | Import stub USER32.DLL!SetCursor | Not a rule |  |
| 2381 | 0x465a6d | Import stub USER32.DLL!TranslateMessage | Not a rule |  |
| 2382 | 0x465a73 | Import stub USER32.DLL!SendMessageA | Not a rule |  |
| 2383 | 0x465a79 | Import stub USER32.DLL!GetParent | Not a rule |  |
| 2384 | 0x465a7f | Import stub USER32.DLL!ReleaseDC | Not a rule |  |
| 2385 | 0x465a85 | Import stub USER32.DLL!wsprintfA | Not a rule |  |
| 2386 | 0x465a8b | Import stub USER32.DLL!PostQuitMessage | Not a rule |  |
| 2387 | 0x465a91 | Import stub USER32.DLL!GetWindowRect | Not a rule |  |
| 2388 | 0x465a97 | Import stub USER32.DLL!PostMessageA | Not a rule |  |
| 2389 | 0x465a9d | Import stub USER32.DLL!IsDialogMessageA | Not a rule |  |
| 2390 | 0x465aa3 | Import stub USER32.DLL!PeekMessageA | Not a rule |  |
| 2391 | 0x465aa9 | Import stub USER32.DLL!LoadAcceleratorsA | Not a rule |  |
| 2392 | 0x465aaf | Import stub USER32.DLL!SetWindowTextA | Not a rule |  |
| 2395 | 0x465ac1 | Import stub ADVAPI32.DLL!RegCloseKey | Not a rule |  |
| 2396 | 0x465ac7 | Import stub ADVAPI32.DLL!RegQueryValueExA | Not a rule |  |
| 2397 | 0x465acd | Import stub ADVAPI32.DLL!RegOpenKeyExA | Not a rule |  |
| 2398 | 0x465ad3 | Import stub GDI32.DLL!CreatePalette | Not a rule |  |
| 2399 | 0x465ad9 | Import stub GDI32.DLL!CreateDIBitmap | Not a rule |  |
| 2400 | 0x465adf | Import stub GDI32.DLL!CreateCompatibleDC | Not a rule |  |
| 2401 | 0x465ae5 | Import stub GDI32.DLL!CreateBrushIndirect | Not a rule |  |
| 2402 | 0x465aeb | Import stub GDI32.DLL!CreateBitmap | Not a rule |  |
| 2403 | 0x465af1 | Import stub GDI32.DLL!BitBlt | Not a rule |  |
| 2404 | 0x465af7 | Import stub GDI32.DLL!StretchBlt | Not a rule |  |
| 2405 | 0x465afd | Import stub GDI32.DLL!SetTextColor | Not a rule |  |
| 2406 | 0x465b03 | Import stub GDI32.DLL!SetBkMode | Not a rule |  |
| 2407 | 0x465b09 | Import stub GDI32.DLL!SelectPalette | Not a rule |  |
| 2408 | 0x465b0f | Import stub GDI32.DLL!SelectObject | Not a rule |  |
| 2409 | 0x465b15 | Import stub GDI32.DLL!SelectClipRgn | Not a rule |  |
| 2410 | 0x465b1b | Import stub GDI32.DLL!Rectangle | Not a rule |  |
| 2411 | 0x465b21 | Import stub GDI32.DLL!RealizePalette | Not a rule |  |
| 2412 | 0x465b27 | Import stub GDI32.DLL!PatBlt | Not a rule |  |
| 2413 | 0x465b2d | Import stub GDI32.DLL!MoveToEx | Not a rule |  |
| 2414 | 0x465b33 | Import stub GDI32.DLL!LineTo | Not a rule |  |
| 2415 | 0x465b39 | Import stub GDI32.DLL!GetSystemPaletteEntries | Not a rule |  |
| 2416 | 0x465b3f | Import stub GDI32.DLL!GetStockObject | Not a rule |  |
| 2417 | 0x465b45 | Import stub GDI32.DLL!GetNearestPaletteIndex | Not a rule |  |
| 2418 | 0x465b4b | Import stub GDI32.DLL!GetDeviceCaps | Not a rule |  |
| 2419 | 0x465b51 | Import stub GDI32.DLL!GdiFlush | Not a rule |  |
| 2420 | 0x465b57 | Import stub GDI32.DLL!DeleteObject | Not a rule |  |
| 2421 | 0x465b5d | Import stub GDI32.DLL!DeleteDC | Not a rule |  |
| 2422 | 0x465b63 | Import stub GDI32.DLL!CreateSolidBrush | Not a rule |  |
| 2423 | 0x465b69 | Import stub GDI32.DLL!CreateRectRgn | Not a rule |  |
| 2424 | 0x465b6f | Import stub GDI32.DLL!CreatePen | Not a rule |  |
| 2425 | 0x465b75 | Import stub WINMM.DLL!waveOutGetNumDevs | Not a rule |  |
| 2426 | 0x465b7b | Import stub WINMM.DLL!waveOutGetDevCapsA | Not a rule |  |
| 2427 | 0x465b81 | Import stub WINMM.DLL!timeGetTime | Not a rule |  |
| 2428 | 0x465b87 | Import stub COMDLG32.DLL!GetSaveFileNameA | Not a rule |  |
| 2429 | 0x465b8d | Import stub COMDLG32.DLL!GetOpenFileNameA | Not a rule |  |
| 2442 | 0x4afbf0 | Live palette table, 256 entries of blue, green, red, 0 | Not a rule | Appendix, UI U10.1 |
| 2443 | 0x4af4f0 | World-building colors, 128 entries | Not a rule | Appendix, UI U10.1 |
| 2444 | 0x4af718 | Menu colors, 236 entries | Not a rule | Appendix, UI U10.1 |
| 2445 | 0x4afaf0 | Advisor still colors, 64 entries | Not a rule | Appendix, UI U10.1 |
| 2446 | 0x4afff0 | Planet color tables, 5 x 64 entries | Not a rule | Appendix, UI U10.1 |
| 2447 | 0x4b04f0 | Game colors, low piece, 6 entries | Not a rule | Appendix, UI U10.1 |
| 2448 | 0x4b0508 | Game colors, high piece, 112 entries | Not a rule | Appendix, UI U10.1 |
| 2497 | 0x410000 | Program entry point | Not a rule |  |
| 2498 | 0x41006e | Export __GetExceptDLLinfo | Not a rule |  |
| 2502 | 0x454cca | Function | Not a rule |  |
| 2503 | 0x454f22 | Function | Not a rule |  |
| 2504 | 0x46027b | Function | Not a rule |  |
| 2505 | 0x460aac | Function | Not a rule |  |
| 2506 | 0x460ab9 | Function | Not a rule |  |
| 2507 | 0x460ac6 | Function | Not a rule |  |
| 2508 | 0x460f14 | Function | Not a rule |  |
| 2509 | 0x460f8d | Function | Not a rule |  |
| 2510 | 0x4611b4 | Function | Not a rule |  |
| 2511 | 0x4611c0 | Function | Not a rule |  |
| 2512 | 0x4611d8 | Function | Not a rule |  |
| 2513 | 0x461200 | Function | Not a rule |  |
| 2514 | 0x461265 | Function | Not a rule |  |
| 2515 | 0x461d60 | Function | Not a rule |  |
| 2516 | 0x461e64 | Function | Not a rule |  |
| 2517 | 0x461ed4 | Function | Not a rule |  |
| 2518 | 0x462670 | Function | Not a rule |  |
| 2519 | 0x462698 | Function | Not a rule |  |
| 2520 | 0x462c34 | Function | Not a rule |  |
| 2521 | 0x462dbc | Function | Not a rule |  |
| 2522 | 0x4631e8 | Function | Not a rule |  |
| 2523 | 0x463288 | Function | Not a rule |  |
| 2524 | 0x46328e | Function | Not a rule |  |
| 2525 | 0x46343c | Function | Not a rule |  |
| 2526 | 0x463448 | Function | Not a rule |  |
| 2527 | 0x463654 | Function | Not a rule |  |
| 2528 | 0x463a18 | Function | Not a rule |  |
| 2529 | 0x463a30 | Function | Not a rule |  |
| 2530 | 0x463ef8 | Function | Not a rule |  |
| 2531 | 0x4644d8 | Function | Not a rule |  |
| 2532 | 0x464500 | Function | Not a rule |  |
| 2533 | 0x464ae0 | Function | Not a rule |  |
| 2534 | 0x464c14 | Function | Not a rule |  |
| 2535 | 0x464c7c | Function | Not a rule |  |
| 2536 | 0x464d08 | Function | Not a rule |  |
| 2537 | 0x464d18 | Function | Not a rule |  |
| 2538 | 0x464dd0 | Function | Not a rule |  |
| 2539 | 0x465384 | Function | Not a rule |  |
| 2540 | 0x46538c | Function | Not a rule |  |
