# 0x445c07 SendRemoveUnitFromQueue
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445c07 |
| Name | SendRemoveUnitFromQueue |
| Range | 0x445c07-0x445c3f 56 sha256:f4a41bd28da7b09da973409b638db68be14b709043bbc4520d9edfdec28fbad4 |
| System | 6 |
| File | 06_buildings/0x445c07_SendRemoveUnitFromQueue.md |
| Status | written |
| Build order | 23 |
| Tracker | 1516 |
| Rules | B8 |
| Arguments | stdcall ret 0x10; territory:ptr@[ebp+8] (territory record of the building); player:ptr@[ebp+0xc] (player record of the owner); building:ptr@[ebp+0x10] (building record); place:i32@[ebp+0x14] (queue place 0 to 3) |
| Returns | i32@eax left as 0x4297cc left it: 1 when the place held a unit and it was removed, 0 when it was empty (the caller does not use it) |
| Reads | player + 0 (i8 player number); building + 0 (u16 building identifier); territory + 0x1a (i16 territory number) |
| Writes | none (0x4297cc writes) |
| Random | none |
| Calls | 0x446945 SendCommand; 0x4297cc UnitQueueRemoveUnit |
| Called by | 0x457318 BuildingProductionDialogCommand |
| Data | none |
| Tests |  |

## What it does

Removes a unit from a building's queue (spec B8, command 24): it sends command 24 with the player number, the building's identifier, the queue place and the territory number (0x446945, which sends only in a network game), then removes the unit on this machine with 0x4297cc. Unlike the queue sender 0x445b6b it sends before it acts and sends even when the place is empty.

## How it is used

Its only caller is Remove on the Building Production screen (0x457318). The receiver is 0x445bb1.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x445c07-0x445c0c
ptr building = argument 3     # building record                  ; 0x445c0d
ptr player = argument 2     # player record of the owner         ; 0x445c10
ptr territory = argument 1     # territory record of the building ; 0x445c13
SendCommand 0x446945(sx8(i8[player + 0]), 0x18, zx16(u16[building]), argument 4, sx16(i16[territory + 0x1a]))     # sends command 24: player number, building identifier, queue place, territory number ; 0x445c16-0x445c28
u32 result = UnitQueueRemoveUnit 0x4297cc(territory, player, building, argument 4)     # then applies it on this machine: 1 or 0 ; 0x445c2d-0x445c33
return result     # in eax, as the callee left it; no caller of this routine reads it ; 0x445c33
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x10               ; 0x445c38-0x445c3c
```
