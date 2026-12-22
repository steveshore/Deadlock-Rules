# 0x4406b8 FirstGeneratorSetSeed
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4406b8 |
| Name | FirstGeneratorSetSeed |
| Range | 0x4406b8-0x4406c7 15 sha256:64cc3078fc2932d61c25a81c20c3a75ab9190401c818f823e42aa790d606346e |
| System | 2 |
| File | 02_turn_flow/0x4406b8_FirstGeneratorSetSeed.md |
| Status | written |
| Build order | 0 |
| Tracker | 1374;158 |
| Rules | Formulas 30 |
| Arguments | stdcall ret 4; seed:u32@[ebp+8] (the first generator's new seed) |
| Returns | none |
| Reads | none |
| Writes | 0x4dd924:u32 first generator seed |
| Random | none |
| Calls | none |
| Called by | 0x442dd1 MainRoutineAndTurnLoop; 0x45287b SoundEffectJuggernautLoopStart |
| Data | none |
| Tests |  |

## What it does

Sets the seed of the first random-number generator (0x4dd924) to the number given (spec F30 .428165). The routine removes its argument itself (`ret 4`).

## How it is used

It is called three times:
- **Startup** (0x442f1c in 0x442dd1): the seed is the Windows clock, timeGetTime, in milliseconds since Windows started.
- **The Juggernaut engine sound** (0x45287b), which plays only in battle playback (0x478f44). It starts a looping engine sound for a Juggernaut heading for a building, and it does so only when one of the two loop slots is free:
  1. It draws a number from the first generator (0x452902; 0 to 32,767) and keeps it.
  2. It sets the seed to the address of the Juggernaut's battle unit record (0x45290a). The battle unit records are fixed slots, so the address is 0x4bfdd4 + 0x38 × slot.
  3. It draws the pitch: 85 + draw remainder 30, giving 85 to 114 (0x45290f).
  4. It draws the clip: 46 + draw remainder 3, giving jugg_a to jugg_c (0x452931).
  5. It sets the seed back to the number it kept in step 1 (0x45294b).

  So the pitch and the clip depend only on the unit's slot. The first generator then continues from a seed of 0 to 32,767, not from where it was before.

## Pseudocode

```
frame push ebp; mov ebp, esp                                    ; 0x4406b8-0x4406b9
u32 seed = u32[ebp + 8]                                         ; 0x4406bb
u32[0x4dd924] first_generator_seed = seed                       ; 0x4406be
frame pop ebp; ret 4 (removes the argument)                     ; 0x4406c3-0x4406c4
```
