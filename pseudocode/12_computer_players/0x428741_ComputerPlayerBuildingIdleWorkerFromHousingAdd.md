# 0x428741 ComputerPlayerBuildingIdleWorkerFromHousingAdd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x428741 |
| Name | ComputerPlayerBuildingIdleWorkerFromHousingAdd |
| Range | 0x428741-0x42879b 90 sha256:7168c7c369a5adc2066da4d0158c161d8d6a639266302b3dc95d65fcdce5ff50 |
| System | 12 |
| File | 12_computer_players/0x428741_ComputerPlayerBuildingIdleWorkerFromHousingAdd.md |
| Status | written |
| Build order | 24 |
| Tracker | 910 |
| Rules | F33.7 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record of the building and of the housing searched); building:ptr@[ebp+0xc] (building record that takes the worker, may be 0) |
| Returns | i32@eax 1 when a worker moved (SendMoveOneWorkerBetweenBuildings 0x44597f returned 1), 0 when not: no building, the building at its worker limit, no housing with a worker at home in the territory, or the move refused |
| Reads | building+0x18:i8 workers; territory+0x154 + 32 x square:ptr building on each of the 36 squares (0 none); housing+0x5:i8 family (13 housing); housing+0x18:u8 workers (colonists at home) |
| Writes | none (0x44597f moves the worker through 0x4284af) |
| Random | none |
| Calls | 0x4280c8 WorkerLimitOfBuilding; 0x44597f SendMoveOneWorkerBetweenBuildings |
| Called by | 0x413a98 ComputerPlayerConstructionSiteWorkersAdd; 0x41468f ComputerPlayerFarmsStaffUntilFoodNeedCovered; 0x41609e ComputerPlayerBuildUpUnitQueue; 0x416249 ComputerPlayerBuildUpQueuedUnitBuildingsStaff; 0x416c7c ComputerPlayerPowerPlantsStaff; 0x4170ea ComputerPlayerMinisterWorkersPlace; 0x417361; 0x417800 ComputerPlayerOpeningScriptRun; 0x418f43 LaborMinisterBuildingsStaff |
| Data | none |
| Tests | T3-0x428741-01 |

## What it does

Adds one idle worker to a computer player's building: when the building is below its worker limit (WorkerLimitOfBuilding 0x4280c8, signed compare), the first housing building (family 13) in the territory's square order that is not the building itself and has a worker at home gives one worker to it through SendMoveOneWorkerBetweenBuildings 0x44597f, whose result is returned; otherwise 0.

## How it is used

The ministers' staffing steps (spec F33.7, F33.15, F33.16) call it with a territory and one of its buildings, most of them repeatedly until it returns 0 or the wanted number is placed; several retry once after moving 100 colonists into the territory (command 30, 0x445dd5) when it returned 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x428741-0x428745
ptr building = argument 2     # the building that takes the worker ; 0x428746
ptr territory = argument 1     # the territory of the building and of the housing ; 0x428749
if building == 0, return 0                                       ; 0x42874c-0x42874e
i32 limit = WorkerLimitOfBuilding 0x4280c8(building)             ; 0x428750-0x428751
if limit <= sx8(i8[building + 0x18]) (signed), return 0     # workers: already at its limit ; 0x428756-0x42875c
i32 square = 0                                                   ; 0x42875e
while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42878e-0x428791
    ptr housing = u32[territory + 0x154 + square * 32]     # building on the square, 0 none (the multiply is a shift left by 5) ; 0x428760-0x428765
    if housing != 0 and housing != building and sx8(i8[housing + 0x5]) == 13 and u8[housing + 0x18] != 0     # a housing building (family 13) with a worker at home ; 0x42876c-0x428781
        return SendMoveOneWorkerBetweenBuildings 0x44597f(territory, housing, building)     # 1 when the worker moved, else 0 ; 0x428783-0x42878b
    end
    square = square + 1                                          ; 0x42878d
end
return 0                                                         ; 0x428793
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x428795-0x428798
```
