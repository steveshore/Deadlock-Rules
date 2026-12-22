# 0x4239d9 UnitRankFromExperience
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4239d9 |
| Name | UnitRankFromExperience |
| Range | 0x4239d9-0x4239ff 38 sha256:fa01910cfa9c2139006e2abe71f17b68e181f72bb992c073b13685adda10d014 |
| System | 12 |
| File | 12_computer_players/0x4239d9_UnitRankFromExperience.md |
| Status | written |
| Build order | 0 |
| Tracker | 786 |
| Rules | F33.15 + F23.4 |
| Arguments | stdcall ret 4; experience:i32@[ebp+8] (unit + 0x28, a 16-bit value sign-extended by every caller) |
| Returns | i32@eax the rank: 0 below 100, 1 from 100 to 400, 2 above 400 |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x41684e ComputerTaskForceSpyAction; 0x42351d TerritoryUnitPlacementCheck; 0x423fdc BaseHitChanceOfBattleUnit; 0x430bd4 UnitIconWithRankBadgeDraw; 0x451067 UnitExperienceGain |
| Data | none |
| Tests | T3-0x4239d9-01 |

## What it does

Gives a unit's rank from its experience: 0 when the experience is below 100, 1 from 100 up to and including 400, 2 above 400 (signed comparisons).

## How it is used

Read by the disband choice of the placement checks 0x42351d (lowest rank goes first, F23.4), the battle hit chance 0x423fdc (15 x rank), the spy task force 0x41684e (mission choice), the unit picture's rank frame 0x430bd4 and the experience gain 0x451067 (unit + 0x2a).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4239d9-0x4239da
i32 experience = argument 1     # unit + 0x28, sign-extended by the callers ; 0x4239dc
if experience < 100 (signed)                                     ; 0x4239df-0x4239e2
    return 0                                                     ; 0x4239e4-0x4239e6
end
if experience <= 400 (signed)                                    ; 0x4239e8-0x4239ed
    return 1                                                     ; 0x4239ef-0x4239f4
end
return 2                                                         ; 0x4239f6
frame pop ebp; ret 4     # returns the rank in eax               ; 0x4239fb-0x4239fc
```
