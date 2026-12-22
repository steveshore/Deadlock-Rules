# 0x41e13a ComputerTaskForceTerritoryOtherPlayersStrengthSum
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41e13a |
| Name | ComputerTaskForceTerritoryOtherPlayersStrengthSum |
| Range | 0x41e13a-0x41e15a 32 sha256:e1ca5b7cc9b2aebb8f9ecfadb3fc08d89587f0679e4859402329e073eddc07b3 |
| System | 12 |
| File | 12_computer_players/0x41e13a_ComputerTaskForceTerritoryOtherPlayersStrengthSum.md |
| Status | written |
| Build order | 0 |
| Tracker | 681 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record, may be 0) |
| Returns | i32@eax the other players' strength in the territory, + 0x640 plus + 0x644 (0 when territory is 0) |
| Reads | territory+0x640:i32 other players' defense and colonist strength; territory+0x644:i32 other players' ground and sea unit strength |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x41eaf4 ComputerTaskForceOwnSeasAction; 0x4506ff ComputerTaskForceAttackTargetChoose |
| Data | none |
| Tests | T3-0x41e13a-01 |

## What it does

Returns the strength of the other players in a territory as the computer player sees it this turn: the defense and colonist strength (+ 0x640) plus the ground and sea unit strength (+ 0x644), 32-bit and wrapping; 0 when no territory is given.

## How it is used

The value of a target territory in the Attack and Ghosts target choice 0x4506ff (spec .323992) and in OwnSeas 0x41eaf4 (.336404).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x41e13a-0x41e13b
ptr territory = argument 1     # territory record, may be 0      ; 0x41e13d
if territory == 0                                                ; 0x41e140-0x41e142
    return 0                                                     ; 0x41e154
end
i32 strength = i32[territory + 0x640]     # other players' defense and colonist strength ; 0x41e144
strength = strength + i32[territory + 0x644]     # other players' ground and sea unit strength ; 0x41e14a
return strength     # jumps to the frame exit                    ; 0x41e150-0x41e152
frame pop ebp; ret 4                                             ; 0x41e156-0x41e157
```
