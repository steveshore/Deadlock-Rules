# 0x4224ef TransportCargoMoveWithTransport
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4224ef |
| Name | TransportCargoMoveWithTransport |
| Range | 0x4224ef-0x422521 50 sha256:126902dc5f920c713e475ceb71550f10fa1a0698814d6f1703c309c4266f0836 |
| System | 8 |
| File | 08_units_movement/0x4224ef_TransportCargoMoveWithTransport.md |
| Status | written |
| Build order | 6 |
| Tracker | 766 |
| Rules | F12.2 |
| Arguments | stdcall ret 0x10; transport:ptr@[ebp+8] (unit record of the Sea Transport that has just moved); territory:ptr@[ebp+0xc] (territory record the cargo joins); from_list:ptr@[ebp+0x10] (address of the list head that holds the cargo, territory + 0x76 defenders or + 0x7a invaders); to_list:ptr@[ebp+0x14] (address of the list head the cargo joins) |
| Returns | none (eax is left as the last 0x422318 call left it) |
| Reads | transport + 0x48, + 0x4c, + 0x50 (ptr cargo slots 0 to 2) |
| Writes | each carried unit's list links and + 0x3c (ptr territory), through 0x422318 |
| Random | none |
| Calls | 0x422318 UnitListMoveUnit |
| Called by | 0x422886 UnitMoveToTerritory |
| Data | none |
| Tests | T3-0x4224ef-01 |

## What it does

Moves every unit in the transport's 3 cargo slots (+0x48, +0x4c, +0x50; empty slots skipped) from from_list to the front of to_list and sets its territory, with UnitListMoveUnit 0x422318 (spec F12.2); the results are not checked.

## How it is used

The move order 0x422886 calls it after moving a Sea Transport (unit type 12), with the same territory and lists, so the units on board stay with their ship.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x4224ef-0x4224f4
ptr territory = argument 2     # territory record the cargo joins ; 0x4224f5
ptr transport = argument 1     # unit record of the Sea Transport ; 0x4224f8
i32 slot = 0                                                     ; 0x4224fb
while slot < 3 (signed)     # tested at the end of each pass; the first pass always runs ; 0x422515-0x422518
    if u32[transport + 0x48 + slot * 4] != 0     # cargo slot 0 to 2 holds a unit ; 0x4224fd-0x422502
        UnitListMoveUnit 0x422318(u32[transport + 0x48 + slot * 4], territory, argument 3, argument 4)     # from_list, to_list; the result is not used ; 0x422504-0x42250f
    end
    slot = slot + 1                                              ; 0x422514
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x10               ; 0x42251a-0x42251e
```
