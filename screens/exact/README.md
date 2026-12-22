# Exact screen captures

106 captures of the original game (DEADLOCK.exe v1.31, GOG), taken on 2026-12-18 straight from the screen and stored without loss: every pixel has the color the game showed. The other pictures in the screens folder were mostly saved from JPEG copies, so use these where both show the same screen.

- `index.tsv`: one row for each file: kind, size, the number of the capture in the play run's folder, and the window's title, place and size.
- Names start with the number of the dialog's template (rewrite\data\dialogs.json); names without a number are whole-window captures.
- Dialog captures show the whole dialog window with the title bar and rounded corners that Windows 11 draws. The game draws what is inside.
- Whole-window captures are 1024 x 768, the size the game switches the display to. An orange line about 4 pixels wide along the left and top edges comes from the capture session, not from the game.
- A dialog with a talking head or the Skirineen picture shows one frame of its video.

## Which saved game shows the same state

The saved games are in the folder turns of the tests. The ground's grain and the animations depend on the first random-number generator (0x4dd924), which is started from the clock and was not recorded. The column Seed gives a value that reproduces the grain exactly, found on 2026-12-18 by trying all 2^23 values (a generator state's higher bits do not matter here); set it just before the noise table is made (0x448f63). Without it only about half of the ground's pixels can match.

| Picture | Saved game | Seed | Note |
| --- | --- | --- | --- |
| settlement_view_turn1.png | new_game_human START1 | 8284856 | a tooltip covers part of the top edge |
| settlement_view_two_sites.png | new_game_human AUTOSAVE_turn1 | 8284856 | taken before the colonists were moved, so they all still stand at the City Center |
| settlement_view_turn2.png | new_game_human START2 | 8284856 | |
| settlement_view_farm_built.png | new_game_human START5 | 8153210 | |
| settlement_view_flat_buildings.png | new_game_human START5 | 8153210 | flat buildings on |
| settlement_view_tarth_landing.png | late_game_tarth START78 | 3584450 | |
| world_view_from_above.png | late_game_tarth START78 | not needed | |
| the recording battle_replay | (the battle of turn 77) | 8085146 | one more draw of this generator falls between the noise table and the smoothing (the music step 0x44f5a3); the explosion's picture row is 2 |

9800_select_race_other_player_choosing.png shows the still picture of the race, not the film. Option buttons without a label are not part of the game's design: on Windows 11 a label can be wiped when its button is clicked (UI doc U6, Dialog backgrounds and frames).
