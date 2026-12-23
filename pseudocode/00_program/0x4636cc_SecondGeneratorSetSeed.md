# 0x4636cc SecondGeneratorSetSeed
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4636cc |
| Name | SecondGeneratorSetSeed |
| Range | 0x4636cc-0x4636e0 20 sha256:258fec93fc93dd512f9b8674ca94c1ec861dadc5da8a348a0938a708e8ed0008 |
| System | 0 |
| File | 00_program/0x4636cc_SecondGeneratorSetSeed.md |
| Status | written |
| Build order | 0 |
| Tracker | 2225 |
| Rules | Formulas 30 |
| Arguments | cdecl; seed:u32@[ebp+8] (the new lower 32 bits of the second generator's seed) |
| Returns | none |
| Reads | none |
| Writes | 0x4b3e44:u32 second generator seed, lower 32 bits; 0x4b3e48:u32 second generator seed, upper 32 bits (set to 0) |
| Random | none |
| Calls | none |
| Called by | 0x438579 SavedGameFileRead; 0x439737 WorldBuild; 0x441680 NewGamePlayersAndWorldSetup; 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests | T3-0x4636cc-01 |

## What it does

Sets the seed of the second random-number generator (spec F30 .428165). That seed is a 64-bit number kept in two 32-bit halves: the lower half at 0x4b3e44 and the upper half at 0x4b3e48. The number given becomes the lower half, and the upper half is set to 0. This is the runtime library's `srand`. The caller removes the argument from the stack (plain `ret`).

## How it is used

Six calls set the second generator's seed:
- startup (0x443059 in 0x442dd1), from the clock;
- a new game (0x441680): with 0 in the tutorial (0x4416b6), so this generator's sequence is always the same in the tutorial, and otherwise with the game seed 0x4ed504 (0x4416c4);
- world creation (0x439737): with a world seed just drawn by SecondGeneratorNextShort (0x439772), and later with the second world seed (0x4398b5);
- loading a game (0x438579) that rebuilds the world picture, with the world seed 0x47fb64 (0x438759).

Clearing the upper half matters. Without it, the next SecondGeneratorNext draw would depend on whatever was there before.

## Pseudocode

```
frame push ebp; mov ebp, esp                                    ; 0x4636cc-0x4636cd
u32 seed = u32[ebp + 8]                                         ; 0x4636cf
u32[0x4b3e44] second_generator_seed_lower = seed                ; 0x4636d2
u32[0x4b3e48] second_generator_seed_upper = 0                   ; 0x4636d7-0x4636d9
frame pop ebp; ret (the caller removes the argument)            ; 0x4636de-0x4636df
```
