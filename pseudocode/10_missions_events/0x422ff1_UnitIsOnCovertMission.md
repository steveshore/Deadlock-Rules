# 0x422ff1 UnitIsOnCovertMission
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x422ff1 |
| Name | UnitIsOnCovertMission |
| Range | 0x422ff1-0x423038 71 sha256:ab0573dd43aa5e58141737e728e27f695d02add5afdac43eaffcaca1f11f0051 |
| System | 10 |
| File | 10_missions_events/0x422ff1_UnitIsOnCovertMission.md |
| Status | written |
| Build order | 0 |
| Tracker | 778 |
| Rules | F23.6; F20.1 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (unit record) |
| Returns | i32@eax 1 when the unit's mission is 1 to 6 (Spy, Subvert, Poison Land, Steal Technology, Steal Resources, Mechanical Sabotage), else 0 |
| Reads | unit + 0x25 (i8 mission) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x41da1e ComputerTaskForceColonizeContinentAndTransportUnitsAction; 0x41e988; 0x41ff97 TerritoryWherePlayerSeesUnit; 0x423038 InvadersHoldOpenUnitOfOtherColony; 0x4230a7 ColonyHasGroundOrSeaUnitInTerritory; 0x4232da TerritoryCleanUpAfterBattle; 0x42351d TerritoryUnitPlacementCheck; 0x42bb67 BattleUnitRetreatTerritoryChoose; 0x42bcbc BattleUnitAddFromMapUnit; 0x42f24a InvadingColoniesKnockoutBattlesInRandomOrder; 0x42f3cd TerritoryMainBattleSetUpAndRun; 0x42f5ee TerritoryBorderBattlesThenMainBattle; 0x450634 ComputerTaskForceAttackCommittedBattleOrdersSet; 0x4510df UncloakEnemyCovertUnitsInTerritory |
| Data | none |
| Tests | T3-0x422ff1-01 |

## What it does

Tells whether a unit is on a covert mission: 1 when its mission byte (unit + 0x25, signed) is 1, 2, 3, 5, 6 or 4 (tested in that order), else 0.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x422ff1-0x422ff2
ptr unit = argument 1                                            ; 0x422ff4
# the mission byte unit + 0x25 is read again (sign-extended) for each test, in the order 1, 2, 3, 5, 6, 4
if sx8(i8[unit + 0x25]) is 1, 2, 3, 5, 6 or 4     # Spy, Subvert, Poison Land, Steal Resources, Mechanical Sabotage, Steal Technology ; 0x422ff7-0x423029
    i32 covert = 1                                               ; 0x42302b-0x423030
else
    covert = 0                                                   ; 0x423032
end
return covert                                                    ; 0x423035
frame pop ebp; ret 4     # returns covert in eax                 ; 0x423034-0x423035
```
