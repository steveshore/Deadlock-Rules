# 0x455cc5 SpyMissionAllowedForUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x455cc5 |
| Name | SpyMissionAllowedForUnit |
| Range | 0x455cc5-0x455cde 25 sha256:585cbab8bb2db5f00fcf3832bc307bd37ea66c0024ec6cb650bc852b9d2e0b32 |
| System | 10 |
| File | 10_missions_events/0x455cc5_SpyMissionAllowedForUnit.md |
| Status | written |
| Build order | 1 |
| Tracker | 1907 |
| Rules | Formulas 24 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (world unit record) |
| Returns | i32@eax 1 when the unit may take the Spy mission, else 0 |
| Reads | unit+0x6:i8 unit type; unit+0x8:i8 owner (player number) |
| Writes | none |
| Random | none |
| Calls | 0x455c5c SpyMissionAllowedForPlayerAndUnitType |
| Called by | 0x41c1f7 ComputerTaskForceFillCandidateUnitFind; 0x41d65e ComputerTaskForceBoardingUnitJoinOrDisband; 0x41ffd9 ComputerPlayerSeenUnitStrengthsCount; 0x455cde MissionAllowedForUnit |
| Data | none |
| Tests | T3-0x455cc5-01 |

## What it does

Asks SpyMissionAllowedForPlayerAndUnitType 0x455c5c with the unit's owner and type.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x455cc5-0x455cc6
ptr unit = argument 1                                            ; 0x455cc8
i32 unit_type = sx8(i8[unit + 6])                                ; 0x455ccb
i32 owner = sx8(i8[unit + 8])                                    ; 0x455cd0
return SpyMissionAllowedForPlayerAndUnitType 0x455c5c(owner, unit_type) ; 0x455ccf, 0x455cd4-0x455cd5
frame pop ebp; ret 4                                             ; 0x455cda-0x455cdb
```
