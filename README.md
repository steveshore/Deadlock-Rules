# Deadlock Documentation

Everything gathered about Deadlock: Planetary Conquest (Accolade, 1996) for writing an exact remake as a web game. It comes from DEADLOCK.exe v1.31 (GOG; SHA-256 starts c60867df). The program's code is the source of truth for every rule here.

This folder is self-contained. It is written for an AI that has never seen the project. To start a new session, give it the text of `STARTING_PROMPT.md`.

Document revisions: rules spec 2867, Original UI Spec 1065, tracker 310, Remake decisions 305. Put together on 2026-12-18; corrected against the code on 2026-12-19 and from 2026-12-22 to 2026-12-26.

## The goal, and three rules

1. **The first version of the remake reproduces the original**: rules, results, random numbers, screens, controls and timing, but with the original's errors corrected (decided 2026-12-23; every error and its correction is listed in `rules/`). Other improvements come in later versions.
2. **Do not invent.** When something is not written here, say so and name what is missing. Do not fill the gap from memory of this or any other game.
3. **The original pictures, videos and sounds are private reference.** The finished remake must not ship them (`rules/remake_decisions_rev305.md`, decided 2026-11-24). Use them to compare with and to redraw from.

## What is where

| Folder or file | What it holds | Size |
| --- | --- | --- |
| `STARTING_PROMPT.md` | The text that starts a new AI session on this folder | |
| `systems/` | **Read this first for any topic.** One document for each of 17 game systems, with every rule, screen and table of that system. Start at `systems/index.md` | 2 MB |
| `pseudocode/` | One file for each routine of the original program that the remake needs: what it does, its inputs, what it reads and writes, its random draws, and its steps. `routines.tsv` is the index of all 2,063 routines; `layouts/` describes the records in memory | 11 MB |
| `data/` | The game's own tables as JSON and CSV: buildings, units, technologies, races, formulas, text, dialogs, menus and keys, events, palette, fonts, sprites, the save-file layout | 4 MB |
| `tests/` | Known inputs and outputs of 338 routines, taken from the original code, and fifty whole turns played in the original game (`tests/turns/`) | 48 MB |
| `screens/` | Pictures of the original's screens; the exact ones are in `screens/exact/` | 55 MB |
| `recordings/` | Twelve exact screen recordings with their timing: battles, movement, turn ends, intro, setup screens | 824 MB |
| `media/` | All pictures, videos, sounds and music of the original in usable formats, with CSV lists | 795 MB |
| `rules/` | The source documents that `systems/` is built from, as whole files for searching, the decisions about the remake, and the list of the original's errors with their corrections | 4 MB |
| `worked_examples/` | Python programs written from this folder alone: whole turns, battles and the computer players' orders worked out, and screens drawn, equal to the original's | |
| `tools/` | The scripts that made and check the data, the tests and the media | 2 MB |
| `review/` | What is still open, and how the test harness works | |
| `game_files.md` | Every file of the original game: what it is, what reads it, where it is described | |
| `SMACKER_FORMAT.md` | The video format of the original's `.SMK` files | |

## Find what you need

| Question | Go to |
| --- | --- |
| How does a rule work? | `systems/index.md`, then that system's document |
| What are the exact steps, rounding and order? | The routine named in the rule by its address (`0x4.....`): find the address in `pseudocode/routines.tsv` (column File) |
| What are the numbers of a building, unit, technology or race? | `data/buildings.csv`, `units.csv`, `technologies.csv`, `races.csv`; `data/README.md` describes the columns |
| In what order does a turn happen? | `systems/02_turn_flow.md`, rule F23.2 |
| How do the random numbers work? | `systems/02_turn_flow.md`, "Formulas 30" (two generators; battles have a third sequence of their own) |
| What does a screen look like? | `screens/exact/index.tsv`; the layout in numbers is in `data/dialogs.json` (by dialog number) and `systems/13_interface.md` |
| What does a menu item, key or button do? | `data/menus_keys.json`, `systems/13_interface.md` |
| How fast does something move, or when does a sound play? | `recordings/README.md`, then `systems/14_graphics.md` and `systems/15_sound_video.md` |
| Which picture or sound is this? | `media/README.md` and its CSV lists |
| How long is a dialog unit in pixels? | 7/4 across and 13/8 down, rounded to the nearest pixel (`systems/14_graphics.md`, block mghqw6rscwp.259681) |
| Which saved game belongs to a picture? | `screens/exact/README.md`, last section |
| What is in a saved game? | `data/save_layout.json`, `systems/16_files.md` |
| Is my port of a routine right? | `tests/README.md` |
| Is my whole turn right? | `tests/turns/README.md` |
| Is this step an error of the original, and what does the remake do? | `rules/original_errors.md` (search for the address), `rules/remake_decisions_rev305.md` |
| Is this a known gap? | `review/open_items.tsv`, `review/PLAY_CHECKLIST.md` |

Files in `rules/` and `systems/` are long, with one block or table row on each line. Search them for a word, a rule id or an address, then read the whole paragraph around the hit. Do not load them whole.

## The ids you will meet

| Form | Meaning |
| --- | --- |
| `F23.2` | A rule of the rules spec: section F23, rule 2. "Formulas 23" is the same section |
| `U6.1` | A rule of the Original UI Spec |
| `.197021` or `[.197021]` | A block of the rules spec. The number stands at the start of the block's line; for a row of a table in `systems/` it is in the comment above the table |
| `mghqw6rscwp.1215` | A block of the Original UI Spec |
| `0x442dd1` | An address in DEADLOCK.exe: a routine, an instruction inside one, or a piece of memory |
| `T3-0xADDR-NN` | A vector file: the NN-th file of test vectors of the routine at that address (so far each has one, 01) |
| `GAP-11`, `UI-GAP-..` | A question that was open once; the text beside it gives the answer |
| `O057` | An item of `review/open_items.tsv` |
| Dialog `9800` | The number of a dialog in the program; the key in `data/dialogs.json` and the start of the names in `screens/` |
| Exe | Confirmed in the program's code |

Words such as "session 144", "Steve", `s181` and `exe_facts.md` belong to the history of the research. They are not needed and point to nothing in this folder.

Some routine files say that a routine's random draws are "not traced here" or "not followed": they are in that routine's own file. `pseudocode/README.md` is also the guide for the people who wrote the pseudocode; to read it you need only "Names and wording" and "Conventions of the pseudocode". Addresses without a name in `routines.tsv` are the language's runtime library, a Windows or game library, or code the remake does not need (the Status cell says which). Of the runtime library, 0x45f34c fills memory, 0x45f2dc copies it, 0x45f480 compares it.

Some texts name the folders of the project they were made in: `rewrite\docs` is `systems/` here, and `rewrite\data`, `rewrite\pseudocode`, `rewrite\tests`, `rewrite\tools` and `rewrite\review` are `data/`, `pseudocode/`, `tests/`, `tools/` and `review/`. The folders `Deadlock Media` and `Deadlock Audio` named in the Assets chapters are `media/` here.

## When two sources disagree

1. The test vectors and whole-turn saves: they come from the running original.
2. The pseudocode and `data/`: read from the code line by line and checked by script.
3. `systems/` and `rules/`: the same facts in prose.
4. Screens and recordings: what one computer showed (Windows 11, 1024 x 768). They settle looks and timing, not rules.
5. The manuals in `media/manuals/`: they disagree with the code in places. Use them for background only.

Report a disagreement between 1, 2 and 3; none is known.

## Reading order for a whole rebuild

1. `rules/remake_decisions_rev305.md`: what has been decided about the remake, and where it departs from the original on purpose. `rules/original_errors.md` has the exact steps of each correction: look up a routine's address there before you port it.
2. `systems/index.md`, then the systems in this order: 1 setup, 2 turn flow, 3 territories, 4 economy, 5 colonists, 6 buildings, 7 research, 8 units and movement, 9 battles, 10 missions and events, 11 victory, 12 computer players, 16 files. Then 13 interface, 14 graphics, 15 sound and video, 0 program structure.
3. `pseudocode/README.md`: how a routine file is written. For each system, `pseudocode/<system>/README.md` (its entry routines) and `BUILD_ORDER.md` (write the routines in this order. The numbers run through all systems together: 424 of the 1,606 routines call one of a system that comes later in the list above, so write such a routine first or put a stub in its place; routines called through a pointer or a table do not count in the number). `pseudocode/layouts/README.md` for the records.
4. `data/README.md`, `tests/README.md`, `tests/turns/README.md`.

## Scripts

Run them with Python 3.8 or later from the folder named. Not one is needed to read the documentation.

| Use | Command | Needs |
| --- | --- | --- |
| Check a routine's test vectors without the original program | in `tools/`: `python -I -X utf8 emulator.py replay ../tests/<system>/0xADDR_Name.json` | packages `unicorn` 2.1.4 and `capstone` |
| Get a picture from a recording | in `recordings/`: `python frames.py FILE.frames at SECONDS OUT.png` | package `Pillow` |
| Decode an original video exactly | in `tools/`: `python -I smacker.py ../media/videos/CH/CANNOA.SMK --frames FOLDER --wav FILE.wav` | nothing |
| Check the media against the original game | in `tools/`: `python -I media.py --out ../media --check` | the original game |
| Check data, documents or pseudocode against the program | the other scripts in `tools/`; each explains itself in its first lines | DEADLOCK.exe, some also the research files that are not here |

A remake does not port these scripts. It ports the pseudocode and then checks itself with `tests/`.

## What is still open

Nothing that the remake has to wait for. Closed on 2026-12-23:

- **Errors of the original.** 285 are noted, each with what the original does and what the remake does instead (`rules/remake_decisions_rev305.md`, "Errors of the original that crash, hang or damage memory" and "Other errors of the original"); for the 262 of the second list the exact steps are in `rules/original_errors.md`. The remake corrects them all (decided 2026-12-23). Time Dilation, which pays every turn, is no longer among them: Steve decided on 2026-12-29 that it stays as in the original. 34 of them had more than one sensible correction or change the balance of play; Steve accepted those as proposed on 2026-12-23, on the same day the nine and the five found after them, and on 2026-12-24 the seven, the two, the two, the one, the two, the two and the three found after them; nothing is left to decide. The rules, the pseudocode and the tests go on describing the original with its errors. Everything a saved game of the original leaves out (the list is `.958866`) is saved.
- **What only a run could show.** Two questions were answered with copies of the dialogs in test programs (O023: Enter, Esc and Space close the Opponent Surrenders box; O061: the font of the Downloading Save Game bar). The others are closed because the remake does not depend on the answer: O057 and O038 (two lists that could overflow have no limit in the remake; in 51 games played for the check they never held more than a third of what they can), O085 (pictures of network boxes the remake makes anew).
- **What the program cannot tell.** O012, O028, O106 and O108 lie inside the original's network library, which the remake replaces with its own server; O063 (who changed the program file), O080 (a dialog that no run can open) and O117 (the search for the CD drive) do not concern the remake. `review/open_items.tsv` gives the reason for each. What the network and voice libraries do inside is not described and not needed.
- **Battle speed.** The code gives 132 ms for a battle step, the recordings show about 156 ms. Cause found: Windows 11 delivers the game's 66 ms timer every 78 ms. The recordings are the reference (156 ms).
- **Labels that disappear.** In the setup dialogs an option button can lose its label after a click on Windows 11 (see `screens/exact/9700_planet_type_custom.png`). Cause found: the program's answer to Windows' question about the background of a button (Original UI Spec, block mghqw6rscwp.132637). The remake keeps all labels (Remake decisions, row Labels and group boxes).
