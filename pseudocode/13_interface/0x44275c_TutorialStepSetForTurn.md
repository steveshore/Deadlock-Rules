# 0x44275c TutorialStepSetForTurn
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44275c |
| Name | TutorialStepSetForTurn |
| Range | 0x44275c-0x44279a 62 sha256:508bbc2440fdc85a89a66288edf7a0b89785c9f074cf8aa59686069d4acb3364 |
| System | 13 |
| File | 13_interface/0x44275c_TutorialStepSetForTurn.md |
| Status | written |
| Build order | 0 |
| Tracker | 1418;200 |
| Rules | F37.12 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4ed500:i32 turn number |
| Writes | 0x499c34:u32 current tutorial step (8 on turn 1, 25 on turn 2, 40 on turn 3, 47 on turn 4; unchanged on any other turn) |
| Random | none |
| Calls | none |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

Sets the tutorial step for the new turn: turn 1 step 8, turn 2 step 25, turn 3 step 40, turn 4 step 47; any other turn leaves the step as it is.

## How it is used

Main routine call 50 (0x44329d), each turn just before the orders step, in every game: it does not test the tutorial flag 0x499c20, but every reader of the step does, so outside the tutorial the value is not used.

## Pseudocode

```
i32 turn = i32[0x4ed500]     # turn number                       ; 0x44275c
if turn == 1                                                     ; 0x442761-0x442762
    u32[0x499c34] = 8     # current tutorial step                ; 0x44276e
    frame ret                                                    ; 0x442778
end
if turn == 2                                                     ; 0x442764-0x442765
    u32[0x499c34] = 25                                           ; 0x442779
    frame ret                                                    ; 0x442783
end
if turn == 3                                                     ; 0x442767-0x442768
    u32[0x499c34] = 40                                           ; 0x442784
    frame ret                                                    ; 0x44278e
end
if turn == 4                                                     ; 0x44276a-0x44276b
    u32[0x499c34] = 47                                           ; 0x44278f
    frame ret                                                    ; 0x442799
end
frame ret     # any other turn leaves the step as it is          ; 0x44276d
```
