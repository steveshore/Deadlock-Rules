# Screen recordings of the original game

Twelve recordings of DEADLOCK.exe v1.31 made on 2026-12-18 (Windows 11, 1024 x 768). They are the reference for movement, animation and timing, which the program's code gives only in part.

The screen was read about 48 times a second and every changed rectangle was kept without loss, so a change can be up to about 40 ms older than its time says (intro_from_start: once up to 130 ms).

## Files of a recording

- `NAME.frames`: the screen. `frames.py` rebuilds pictures (`list`, `at`, `last`, `range`); its first lines also describe the file form.
- `NAME.wav`: the sound that the computer played. **The sound file starts later than the screen file**: its first sample belongs to the time given as "first sample at" in `NAME.txt`. Recording time = time in the WAV file + that number. Silent gaps were filled in, so nothing shifts after that.
- `NAME.txt`: the log, with "time 0" on the computer's clock (not in the logs of `end_turn77_events_battle`, `world_move_orders` and `world_to_settlement`).
- `NAME.memory.tsv` (battles only): each change of the battle's memory, with the computer's clock. Recording time = clock - "time 0". `0x4bfdb8` is the battle block: seven 32-bit numbers (battle record count, turn, **battle tick**, end tick, warhead share level, attackers alive, defenders alive); `0x4d1864` is the battle random seed; `0x4bfdd4` the battle units (`../pseudocode/layouts/battle_unit.md`).

## What each one shows

Times are seconds of the recording.

| Recording | Length | Shows | Sound |
| --- | --- | --- | --- |
| `intro_from_start` | 119 | The program's start: Accolade logo, developer logo, intro, title, from about 90 the start menu | yes |
| `new_game_setup` | 240 | To 10 the late game and the save question; game options (about 30), planet type (50), world creation with each terrain color (60 to 85), each race (87 to 112), Approaching Gallius IV (113.8), landing sites (115.6 to 131), first turn with the colony leader's speech (132), research (about 176), settlement view (190), Select Building and placing two buildings (195 to 236) | yes |
| `tutorial_start` | 82 | The first three tutorial messages with race and landing site, then End Tutorial | yes |
| `advisor_clip` | 40 | Research dialog, Advice with the advisor speaking (from about 7) and then idling, back to the map | yes |
| `world_scroll_zoom` | 60 | World map: scrolling by key, centering, next and previous territory, view from above (about 22), settlement view (28), flat buildings (32) | none: the game's sound was off |
| `world_move_orders` | 60 | World map of the late game: three units given a move by dragging | at the start only |
| `world_to_settlement` | 75 | Change from the world map to a large settlement (about 12 to 69) with its people and traffic, and back | music and settlement sounds |
| `settlement_construction_turns` | 100 | A settlement with two building sites, end of turn 1 (about 8), the next stage of the farm, colonist moved by dragging, Colonizer sent, end of turn 2 | yes |
| `end_turn77_events_battle` | 99 | End of turn 77, its event boxes, the Combat Reports map (29), the battle at Weird Bird Glen | yes |
| `battle_replay` | 44 | That battle again from the first tick (2.6) to the last (9.5, tick 45) | yes |
| `battle_settlement` | 127 | End of turn 78; the attack on the settlement Swamp of Joys, tick 0 at 16.6 to tick 47 at 23.9; from about 60 the events after it | events only: the battle has no sound, the game's sound was off |
| `battle_defense_full` | 72 | The defense of Tarth Landing, tick 0 at 7.1 to tick 61 at 16.6 | yes |

`stills/`: three dialogs taken from new_game_setup that are missing in `../screens/exact/` (the Human and Uva Mosk pages of Select Your Race, and Approaching Gallius IV).

## Not part of the game

- The white Open and Save As windows are Windows' own; the saves in `../tests/turns/` were made then.
- The orange line about 4 pixels wide along the left and top edges comes from the recording session. Short jumps of the whole screen's edges about once every few seconds come from it too.

## Not recorded

Dragging the bars of the research and production dialogs, and the Skirineen dialogs (single pictures in `../screens/exact/`).
