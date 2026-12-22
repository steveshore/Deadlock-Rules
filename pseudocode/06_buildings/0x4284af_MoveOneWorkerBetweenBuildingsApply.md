# 0x4284af MoveOneWorkerBetweenBuildingsApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4284af |
| Name | MoveOneWorkerBetweenBuildingsApply |
| Range | 0x4284af-0x4284eb 60 sha256:344bb2eb386fb394e99215be961ca597e75f9aa9158bf8bd9d46f0e31eec829a |
| System | 6 |
| File | 06_buildings/0x4284af_MoveOneWorkerBetweenBuildingsApply.md |
| Status | written |
| Build order | 2 |
| Tracker | 902 |
| Rules | B12 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record); from_building:ptr@[ebp+0xc] (building record that gives the worker); to_building:ptr@[ebp+0x10] (building record that takes it) |
| Returns | i32@eax 1 when the worker moved, 0 when not (the automatic assignment has then run) |
| Reads | from_building + 0x18 (u8 workers); to_building + 0x18 (i8 workers) |
| Writes | from_building + 0x18 (u8 workers, one less); to_building + 0x18 (u8 workers, one more) |
| Random | none |
| Calls | 0x4280c8 WorkerLimitOfBuilding; 0x4281d3 TerritoryWorkersAssignAutomatically |
| Called by | 0x4458c0 ReceiveMoveOneWorkerBetweenBuildings; 0x44597f SendMoveOneWorkerBetweenBuildings |
| Data | none |
| Tests | T3-0x4284af-01 |

## What it does

Command 29, moving a worker (spec B12): when the source building has a worker and the target is below its worker limit (0x4280c8, signed compare), one worker moves and 1 is returned; otherwise the territory's automatic assignment runs (0x4281d3) and 0 is returned. The same building as source and target passes the test and leaves the count as it was.

## How it is used

Run by the command 29 receiver 0x4458c0, and locally first by the sender 0x44597f, which sends command 29 only when it returned 1.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                ; 0x4284af-0x4284b3
ptr to_building = argument 3                                     ; 0x4284b4
ptr from_building = argument 2                                   ; 0x4284b7
if u8[from_building + 0x18] != 0     # the source has a worker   ; 0x4284ba-0x4284be
    if WorkerLimitOfBuilding 0x4280c8(to_building) > sx8(i8[to_building + 0x18]) (signed)     # the target is below its limit ; 0x4284c0-0x4284cc
        u8[from_building + 0x18] = trunc8(u8[from_building + 0x18] - 1) ; 0x4284ce
        u8[to_building + 0x18] = trunc8(u8[to_building + 0x18] + 1) ; 0x4284d1
        return 1                                                 ; 0x4284d4-0x4284d9
    end
end
TerritoryWorkersAssignAutomatically 0x4281d3(argument 1)     # the territory ; 0x4284db-0x4284de
return 0                                                         ; 0x4284e3
frame pop esi; pop ebx; pop ebp; ret 0xc                         ; 0x4284e5-0x4284e8
```
