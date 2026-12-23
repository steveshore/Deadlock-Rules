# Worked examples

Three sets of Python programs that an AI wrote on 2026-12-18 from this folder alone, without the original program, to test whether the folder is enough. They show how to get from the pseudocode to results equal to the original's. They are examples, not a source of rules: where they differ from `pseudocode/`, the pseudocode is right. The style is terse, and nothing here is meant as the design of the remake.

## turn: working out a whole turn

279 routines in the original's order and with its addresses, on a copy of the program's memory. Standard library only.

- `python -B -X utf8 turn.py new_game_human 3` works out turn 3 from its autosave and compares every field with the next saved game. Sets and turns: `../tests/turns/README.md`.
- `python -B -X utf8 vectors.py` runs the test vectors of the routines it holds (167 files, 5,214 vectors: 5,192 equal, 22 not run because the elimination of a colony in a network game is not ported; in 25 vectors only the list of drawing calls differs).

Result: in all ten turns the second generator's value, every unit's damage and experience and the human colonies' fields match, apart from marks and later moves that `../tests/turns/README.md` explains. Not included: drawing and network play; the computer players' orders are the next set. The turns of the sets sea_and_elimination, demolition_partly_delivered, message_log_text_limit and message_log_entry_limit match as well (boarding a sea transport, moves over several turns, the elimination of a colony, the refund for a demolished building, a full message log).

## computer: the computer players' orders

The orders of the computer players (0x4362ca and what it reaches), added to the programs of `turn`, which it uses. Here most routines are not written by hand: `trans.py` translates the pseudocode to Python when a routine is first called, and `overrides.py` holds the few lines it cannot read, each with its reason. `rt.py` is the run-time, with the program's stack.

Start the programs in an empty folder outside this one; they write their work files where they are started.

- `new.py 4`: turns 1 to 4 of the new game, each with the computer players' orders of the next turn.
- `late.py 77` with the environment variable CHAIN=1: turns 73 to 77, the memory carried on from turn to turn.
- `between.py`, then `attack.py` with WORK0=between.pkl: the load of START78, its orders, turn 78 and the orders of 79. They need the files late.py has written.
- `start1.py`: the orders of turn 1, from a state rebuilt out of START1.SAV.
- `vec.py 12` runs the 113 vector files of system 12: 2,940 vectors, all equal (in 23 files only the list of calls differs).
- `dump_turns.py new.py 4` (or `late.py 77`) saves the memory before and after every computer player turn in a folder `dumps`; `emu_turns.py` then runs each with the original program's own code and compares. It needs the original DEADLOCK.exe (environment variable DEADLOCK_EXE), the package unicorn, and the emulator of `../../tools`.

Result: in all turns every field of the computer colonies equals the saved game, the first generator's draws follow the recorded log to its last value, and the original code leaves the same bytes in 38 of 38 computer player turns.

The sets computer_landing_free and computer_landing_held match too (30 turns, every field), with the sea landings of the computer players. Their first load needs two things these programs do not do: the links between continents (0x41fbd8, which `trans.py` cannot translate) and the territory count of each continent (+0x6).

Tested by neither a vector nor a turn: 0x41d65e (a computer player's normal moves cannot reach it, because of the rule in F12.2 of the rules spec), and 0x410510, 0x4121f9, 0x415a7a, 0x41dec7, 0x42aff0, 0x430f04, 0x44628f. Not written: the dialog 0x459008.

## screen: drawing what the original draws

Needs the package Pillow. The pictures go to a folder `out` where the program is started.

- `battle.py`: the first ten ticks of the recording battle_replay, units placed from its memory log; all 22 pictures equal the recording in every pixel. Three values that nobody recorded were found from the recording itself: the generator's seed, one extra draw, and the explosion's picture row.
- `settle.py` with `world.py` and `ground.py`: the settlement view of a saved game (used by battle.py). With the seed given in `../screens/exact/README.md`, 97.1 to 99.8 percent of the pixels are equal; the rest is mostly the moment of each animation.
- `dialog.py`: dialog 9800, about 99 percent equal; Windows' own button faces are only rough stand-ins. It uses Windows' font file sserife.fon.
- `seedfind.py`: finds the generator seed of a picture from the grain of its ground.
