# Media of the original game

Every picture, video, sound and music track of Deadlock: Planetary Conquest v1.31, in formats that other programs read. Private reference: the remake must not ship these files.

| Place | What it holds | List |
| --- | --- | --- |
| `pictures/groups/` | 5,171 sprite frames in numbered groups (`NNN_name/frame_NNN.png`) | `pictures.csv` |
| `pictures/lists/` | 140 pictures that the program names by a frame list's address: advisor stills, planet and technology paintings, title and end pictures | `pictures.csv` |
| `pictures/fonts/` | The two bitmap fonts as sheets; the character widths are in `../data/fonts.json` | `pictures.csv` |
| `pictures/program_resources/` | 3 bitmaps and 6 icons stored in the program | `pictures.csv` |
| `palettes.json` | 18 palettes of 256 colors (red, green, blue): five planet colors, menus, still pictures | |
| `sounds/` | 107 sound effects (WAV), unchanged | `sounds_music.csv` |
| `music/` | 28 music tracks; the original's raw samples with a WAV header added | `sounds_music.csv` |
| `videos/` | 1,413 original videos (Smacker, `.SMK`), unchanged | `videos.csv` |
| `videos_mp4/` | The same videos as MP4 for viewing. The conversion loses quality; for exact pixels decode the `.SMK` file | `videos.csv` |
| `original/SPRITELG.DAT` | The original's picture file, for anything the PNG files do not answer | |
| `manuals/` | The printed manual, the guidebook, the technology chart and the text files, as they came with the game | |

## Using the pictures

- **Colors.** The PNG files are indexed: each pixel keeps the palette number that the game uses. The palette inside a file is the one the screen shows it with. To get another planet's colors, keep the pixels and take another palette from `palettes.json`. An image library that converts to full color loses the numbers: open the file in indexed mode.
- **Transparency.** Where the column `index_0_transparent` of `pictures.csv` is 1, palette number 0 is not drawn.
- **Placing.** `hot_spot_x` and `hot_spot_y` are added to the place where the program draws the frame; negative values move it left and up. A few pictures are drawn without them; the drawing rule says so.
- **Animation.** `frame_delay` and the groups' animation scripts are explained in `../data/sprite_groups.json` and `../systems/14_graphics.md`.

## Using the sounds and videos

- `sounds_music.csv`, column `game_use`: the sound's number, or when the track plays. The rules (what plays, when, how loud, at what pitch) are in `../systems/15_sound_video.md`; the numbers are in `../data/audio_video.json`.
- `videos.csv`: the clip numbers the program uses, who speaks in which situation, and the spoken text.
- The video format is described in `../SMACKER_FORMAT.md` and decoded by `../tools/smacker.py`.

The names of groups and lists are descriptions given during the research. The program knows only the numbers.
