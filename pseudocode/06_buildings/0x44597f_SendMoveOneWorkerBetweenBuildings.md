# 0x44597f SendMoveOneWorkerBetweenBuildings
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44597f |
| Name | SendMoveOneWorkerBetweenBuildings |
| Range | 0x44597f-0x4459c0 65 sha256:0006964cde8071537f06335c77ed77d02d61f8913f9e6960a4433d1e0a2e16e6 |
| System | 6 |
| File | 06_buildings/0x44597f_SendMoveOneWorkerBetweenBuildings.md |
| Status | written |
| Build order | 23 |
| Tracker | 1508 |
| Rules | B12; F33.7 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record of both buildings); from_building:ptr@[ebp+0xc] (building record that gives the worker); to_building:ptr@[ebp+0x10] (building record that takes it) |
| Returns | i32@eax 1 when the worker moved (and command 29 was sent), 0 when not |
| Reads | territory + 0x1a (i16 territory number), + 0x20 (i8 owner); from_building + 0 (u16 building identifier); to_building + 0 (u16 building identifier) |
| Writes | none (0x4284af writes) |
| Random | none |
| Calls | 0x4284af MoveOneWorkerBetweenBuildingsApply; 0x446945 SendCommand |
| Called by | 0x428741 ComputerPlayerBuildingIdleWorkerFromHousingAdd; 0x433b44 ColonistDropOnSettlementSquare |
| Data | none |
| Tests | T3-0x44597f-01 |

## What it does

Moves one worker between two buildings of a territory (spec B12, command 29): it makes the move on this machine first (0x4284af) and, only when that moved a worker, sends command 29 with the owner, the territory number and the two buildings' identifiers (0x446945, which sends only in a network game). It returns what 0x4284af returned.

## How it is used

Called by the computer players' one-worker step 0x428741 (from the first housing with a worker) and by the player's colonist drag 0x433b44, which repeats it with Alt held. The receiver is 0x4458c0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x44597f-0x445984
ptr from_building = argument 2     # building record that gives the worker ; 0x445985
ptr territory = argument 1     # territory record of both buildings ; 0x445988
i32 moved = MoveOneWorkerBetweenBuildingsApply 0x4284af(territory, from_building, argument 3)     # applied on this machine first: 1 moved, 0 not ; 0x44598b-0x445995
if moved != 0                                                    ; 0x445997-0x445999
    ptr to_building = argument 3     # building record that takes the worker ; 0x44599b
    SendCommand 0x446945(sx8(i8[territory + 0x20]), 0x1d, sx16(i16[territory + 0x1a]), zx16(u16[from_building]), zx16(u16[to_building]))     # sends command 29: owner, territory number, the two buildings' identifiers ; 0x44599e-0x4459b2
end
return moved                                                     ; 0x4459b7
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x4459b9-0x4459bd
```
