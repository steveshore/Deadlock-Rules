# 0x428c4a BuildingOnSquareRemove
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x428c4a |
| Name | BuildingOnSquareRemove |
| Range | 0x428c4a-0x428caa 96 sha256:cc72cda0f8666a2bdb00a78e46de6a137ec33bfc55ae9649d7956061bfd1ecbe |
| System | 3 |
| File | 03_territories/0x428c4a_BuildingOnSquareRemove.md |
| Status | written |
| Build order | 3 |
| Tracker | 917 |
| Rules | G9 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); square:i32@[ebp+0xc] (anchor square 0 to 35) |
| Returns | i32@eax 1 when a building was removed, 0 when no building is anchored on the square |
| Reads | 0x4979ad:i8 building table byte 9 size (0x4979a4 + 40 x type); territory + 0x154 + 32 x square (ptr building anchored: square record + 0x14); building + 4 (i8 type) |
| Writes | none (0x428bea clears the footprint and the anchor pointer; 0x428b39 clears and frees the record) |
| Random | none |
| Calls | 0x428bea BuildingFootprintClear; 0x428b39 BuildingRecordFree |
| Called by | 0x428caa BuildingDemolishWithRefund; 0x42cf85 BattleUnitDamageAddAndDestroy; 0x42d137 BattleBuildingHitDamageAdd |
| Data | buildings.csv |
| Tests | T3-0x428c4a-01 |

## What it does

Removes the building anchored on a square of a territory's 6 x 6 settlement grid: clears its footprint (column = square % 6, row = square / 6, size from the building table, 0x428bea) and puts its record back on the free list (0x428b39). Gives 1, or 0 when no building is anchored there; it refunds nothing.

## How it is used

Called by the demolition 0x428caa (after the refund) and by the battle code 0x42cf85 and 0x42d137 when a fort is destroyed.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x428c4a-0x428c4f
i32 square = argument 2     # anchor square 0 to 35            ; 0x428c50
ptr territory = argument 1     # territory record              ; 0x428c53
ptr building = u32[territory + 0x154 + square * 32]     # square record (territory + 0x140 + 32 x square) + 0x14: building anchored there; the shift wraps ; 0x428c56-0x428c5b
if building != 0                                                 ; 0x428c62-0x428c64
    i32 column = square % 6     # signed remainder, takes the sign of square ; 0x428c66-0x428c70
    i32 row = square / 6     # signed, rounds toward zero        ; 0x428c72-0x428c7a
    i32 size = sx8(i8[0x4979ad + sx8(i8[building + 4]) * 40])     # building table byte 9 size of the building's type, 1 or 2 ; 0x428c7c-0x428c83
    BuildingFootprintClear 0x428bea(territory, column, row, size)     # clears the occupied marks and the anchor's building pointer ; 0x428c8b-0x428c8f
    BuildingRecordFree 0x428b39(building)     # the whole record is set to 0 and put on the free list ; 0x428c94-0x428c95
    i32 removed = 1                                              ; 0x428c9a-0x428c9f
else
    removed = 0     # no building anchored on the square         ; 0x428ca1
end
return removed                                                   ; 0x428ca7
frame pop edi; pop esi; pop ebx; pop ebp; ret 8     # returns removed ; 0x428ca3-0x428ca7
```
