# 0x445b6b SendQueueUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445b6b |
| Name | SendQueueUnit |
| Range | 0x445b6b-0x445bb1 70 sha256:7df8b31341bf18e3fc6efd0bf987f3154c2f99b88393c89f31af56a58943a547 |
| System | 6 |
| File | 06_buildings/0x445b6b_SendQueueUnit.md |
| Status | written |
| Build order | 23 |
| Tracker | 1514 |
| Rules | B8 |
| Arguments | stdcall ret 0x10; territory:ptr@[ebp+8] (territory record of the building); player:ptr@[ebp+0xc] (player record of the colony); building:ptr@[ebp+0x10] (building record); unit_type:i32@[ebp+0x14] (unit type to queue) |
| Returns | i32@eax the result of 0x429696: -1 when the unit could not be queued, else the payment result, where any of bits 0xf001 means the payment failed |
| Reads | player + 0 (i8 player number); building + 0 (u16 building identifier); territory + 0x1a (i16 territory number) |
| Writes | none (0x429696 writes) |
| Random | none |
| Calls | 0x429696 UnitQueueAddUnit; 0x446945 SendCommand |
| Called by | 0x411849 WilliamTheCoolColonizersQueue; 0x41609e ComputerPlayerBuildUpUnitQueue; 0x417800 ComputerPlayerOpeningScriptRun; 0x41a430 WarMinisterUnitsQueueInBuildings; 0x457318 BuildingProductionDialogCommand |
| Data | none |
| Tests |  |

## What it does

Queues a unit in a building (spec B8, command 23): it queues it on this machine first (0x429696) and, only when the result has none of bits 0xf001, sends command 23 with the player number, the building's identifier, the unit type and the territory number (0x446945, which sends only in a network game). It returns the result of 0x429696.

## How it is used

Called by Add Unit on the Building Production screen (0x457318) and by the computer players' unit steps (0x411849, 0x41609e, 0x417800, 0x41a430). The receiver is 0x445af8.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x445b6b-0x445b70
ptr player = argument 2     # player record of the colony        ; 0x445b71
ptr territory = argument 1     # territory record of the building ; 0x445b74
i32 result = call 0x429696(territory, player, argument 3, argument 4)     # queues unit type argument 4 in building argument 3 on this machine first ; 0x445b77-0x445b84
if (result & 0xf001) == 0     # queued                           ; 0x445b86-0x445b8c
    ptr building = argument 3                                    ; 0x445b96
    SendCommand 0x446945(sx8(i8[player + 0]), 0x17, zx16(u16[building]), argument 4, sx16(i16[territory + 0x1a]))     # sends command 23: player number, building identifier, unit type, territory number ; 0x445b8e-0x445b93, 0x445b99-0x445ba3
end
return result                                                    ; 0x445ba8
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x10               ; 0x445baa-0x445bae
```
