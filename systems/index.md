# Docs by game system

<!-- made by rewrite/tools/docs.py from spec rev 2821, UI doc rev 1056, tracker rev 309 -->

Each system has a docs file here and a pseudocode folder (one file per routine) whose README gives its entry routines, call tree and build order (column Pseudocode). Record layouts (the structures the routines read and write, one page each): [pseudocode/layouts/](../pseudocode/layouts/), list in [pseudocode/layouts/README.md](../pseudocode/layouts/README.md).

| System | File | Pseudocode | Blocks | Tracker rows | Built |
| --- | --- | --- | --- | --- | --- |
| 0 Program structure | 00_program.md | [00_program/README.md](../pseudocode/00_program/README.md) | 73 | 497 | yes |
| 1 Setup and world creation | 01_setup_world.md | [01_setup_world/README.md](../pseudocode/01_setup_world/README.md) | 143 | 103 | yes |
| 2 Turn flow, timers, random numbers, network | 02_turn_flow.md | [02_turn_flow/README.md](../pseudocode/02_turn_flow/README.md) | 130 | 171 | yes |
| 3 Territories, settlement grid, squares, roads | 03_territories.md | [03_territories/README.md](../pseudocode/03_territories/README.md) | 63 | 57 | yes |
| 4 Economy (output, shipping, taxes, trade, upkeep) | 04_economy.md | [04_economy/README.md](../pseudocode/04_economy/README.md) | 79 | 67 | yes |
| 5 Colonists (growth, morale, riots, workers) | 05_colonists.md | [05_colonists/README.md](../pseudocode/05_colonists/README.md) | 41 | 26 | yes |
| 6 Buildings and construction | 06_buildings.md | [06_buildings/README.md](../pseudocode/06_buildings/README.md) | 66 | 69 | yes |
| 7 Research | 07_research.md | [07_research/README.md](../pseudocode/07_research/README.md) | 53 | 14 | yes |
| 8 Units and movement | 08_units_movement.md | [08_units_movement/README.md](../pseudocode/08_units_movement/README.md) | 108 | 48 | yes |
| 9 Battles | 09_battles.md | [09_battles/README.md](../pseudocode/09_battles/README.md) | 135 | 95 | yes |
| 10 Missions, spying, black market, events, diplomacy | 10_missions_events.md | [10_missions_events/README.md](../pseudocode/10_missions_events/README.md) | 109 | 129 | yes |
| 11 Victory and elimination | 11_victory.md | [11_victory/README.md](../pseudocode/11_victory/README.md) | 31 | 22 | yes |
| 12 Computer players | 12_computer_players.md | [12_computer_players/README.md](../pseudocode/12_computer_players/README.md) | 168 | 296 | yes |
| 13 Interface (screens, dialogs, menus, keys) | 13_interface.md | [13_interface/README.md](../pseudocode/13_interface/README.md) | 1234 | 658 | yes |
| 14 Graphics (palette, sprites, fonts, drawing) | 14_graphics.md | [14_graphics/README.md](../pseudocode/14_graphics/README.md) | 336 | 146 | yes |
| 15 Sound and video | 15_sound_video.md | [15_sound_video/README.md](../pseudocode/15_sound_video/README.md) | 303 | 98 | yes |
| 16 Files (save/load, settings, original file formats) | 16_files.md | [16_files/README.md](../pseudocode/16_files/README.md) | 296 | 43 | yes |

Left out: 130 blocks (plan.json out_reasons). Tracker rows not yet placed: 0. The resolved gaps GAP-01 to GAP-31 are left out with the Open questions section.

| Rule | Block | System |
| --- | --- | --- |
| B1 | .162057 | 6 |
| B2 | .162290 | 6 |
| B3 | .162508 | 6 |
| B4 | .162898 | 6 |
| B5 | .163286 | 6 |
| B6 | .163490 | 6 |
| B7 | .163619 | 6 |
| B8 | .163903 | 6 |
| B9 | .165133 | 6 |
| B10 | .165243 | 6 |
| B11 | .165373 | 6 |
| B12 | .166011 | 6 |
| B13 | .166172 | 6 |
| B14 | .166369 | 6 |
| B15 | .166551 | 6 |
| C1 | .170326 | 9 |
| C2 | .170571 | 9 |
| C3 | .170704 | 9 |
| C4 | .170878 | 9 |
| C5 | .171149 | 9 |
| C6 | .171373 | 9 |
| C7 | .171776 | 9 |
| C8 | .172000 | 9 |
| F6.1 | .186473 | 5 |
| F7.1 | .216044 | 4 |
| F10.1 | .218638 | 6 |
| F11.1 | .252185 | 9 |
| F11.2 | .255044 | 9 |
| F12.1 | .220904 | 8 |
| F12.2 | .223198 | 8 |
| F12.3 | .430201 | 8 |
| F15.1 | .190189 | 10 |
| F15.2 | .190828 | 10 |
| F15.3 | .191532 | 10 |
| F15.4 | .191838 | 10 |
| F15.5 | .192342 | 10 |
| F15.6 | .192623 | 10 |
| F15.7 | .192842 | 10 |
| F15.8 | .193495 | 10 |
| F18.1 | .229273 | 1 |
| F18.2 | .445891 | 1 |
| F20.1 | .232031 | 9 |
| F20.2 | .234442 | 9 |
| F20.3 | .239371 | 9 |
| F20.4 | .257442 | 9 |
| F20.5 | .286141 | 9 |
| F22.1 | .217570 | 4 |
| F22.2 | .225940 | 4 |
| F23.1 | .185889 | 2 |
| F23.2 | .197021 | 2 |
| F23.3 | .198867 | 9 |
| F23.4 | .199220 | 2 |
| F23.5 | .206794 | 2 |
| F23.6 | .241003 | 2 |
| F24.1 | .211730 | 7 |
| F24.2 | .212611 | 7 |
| F25.1 | .214625 | 11 |
| F25.2 | .216969 | 11 |
| F25.3 | .438872 | 11 |
| F25.4 | .505985 | 11 |
| F25.5 | .938308 | 11 |
| F27.1 | .183219 | 10 |
| F27.2 | .183777 | 10 |
| F27.3 | .184355 | 10 |
| F27.4 | .184701 | 10 |
| F27.5 | .185301 | 10 |
| F27.6 | .435527 | 10 |
| F27.7 | .437846 | 10 |
| F28.1 | .187654 | 5 |
| F28.2 | .187894 | 5 |
| F28.3 | .188461 | 5 |
| F28.4 | .189130 | 5 |
| F29.1 | .227583 | 1 |
| F29.2 | .247763 | 1 |
| F29.3 | .421835 | 1 |
| F33.1 | .291462 | 12 |
| F33.2 | .294953 | 12 |
| F33.3 | .295569 | 12 |
| F33.4 | .296082 | 12 |
| F33.5 | .296520 | 12 |
| F33.6 | .297342 | 12 |
| F33.7 | .298781 | 12 |
| F33.8 | .300247 | 12 |
| F33.9 | .302473 | 12 |
| F33.10 | .303941 | 12 |
| F33.11 | .305243 | 12 |
| F33.12 | .305974 | 12 |
| F33.13 | .308430 | 12 |
| F33.14 | .311612 | 12 |
| F33.15 | .316686 | 12 |
| F33.16 | .347449 | 12 |
| F37.1 | .390109 | 13 |
| F37.2 | .394230 | 13 |
| F37.3 | .394762 | 13 |
| F37.4 | .396294 | 13 |
| F37.5 | .398272 | 13 |
| F37.6 | .399531 | 13 |
| F37.7 | .403551 | 13 |
| F37.8 | .406075 | 13 |
| F37.9 | .407192 | 13 |
| F37.10 | .409912 | 13 |
| F37.11 | .412799 | 13 |
| F37.12 | .414072 | 13 |
| F37.13 | .466646 | 13 |
| G1 | .153924 | 3 |
| G2 | .154058 | 3 |
| G3 | .154136 | 3 |
| G4 | .154349 | 3 |
| G5 | .154608 | 3 |
| G6 | .154801 | 3 |
| G7 | .155319 | 3 |
| G8 | .155555 | 3 |
| G9 | .155671 | 3 |
| G10 | .155931 | 3 |
| G12 | .156238 | 3 |
| M1 | .169375 | 8 |
| M2 | .169612 | 8 |
| M3 | .169710 | 8 |
| M4 | .169925 | 8 |
| M5 | .170068 | 8 |
| M6 | .450021 | 8 |
| P1 | .159154 | 5 |
| P2 | .159232 | 5 |
| P3 | .159603 | 5 |
| P4 | .159765 | 5 |
| P5 | .160168 | 5 |
| P6 | .160290 | 5 |
| P7 | .160476 | 5 |
| P8 | .160784 | 5 |
| P9 | .161078 | 5 |
| P10 | .161327 | 5 |
| P11 | .161618 | 5 |
| R1 | .156939 | 4 |
| R2 | .157539 | 4 |
| R3 | .157807 | 4 |
| R4 | .158054 | 4 |
| R5 | .158175 | 4 |
| R6 | .158373 | 4 |
| R7 | .158645 | 4 |
| T1 | .148811 | 2 |
| T2 | .149157 | 2 |
| T3 | .149413 | 2 |
| T4 | .149529 | 2 |
| T5 | .149923 | 2 |
| T6 | .150145 | 2 |
| T7 | .150327 | 2 |
| T8 | .150875 | 2 |
| U1 | .166975 | 8 |
| U2 | .167201 | 8 |
| U3 | .167259 | 8 |
| U4 | .167548 | 8 |
| U5 | .167599 | 8 |
| U6 | .167755 | 8 |
| U7 | .168020 | 8 |
| U8 | .168207 | 8 |
| U9 | .168263 | 8 |
| U10 | .168385 | 8 |
| V1 | .174451 | 11 |
| V2 | .174626 | 11 |
| V3 | .174702 | 11 |
| V4 | .174879 | 11 |
| V5 | .174947 | 11 |
| V6 | .175155 | 11 |
| W1 | .152147 | 3 |
| W2 | .152846 | 3 |
| W3 | .152914 | 3 |
| W4 | .153048 | 3 |
| W5 | .153158 | 3 |
| W6 | .153558 | 3 |
