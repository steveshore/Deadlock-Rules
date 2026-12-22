# 0x429057 BuildingFootprintMark
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x429057 |
| Name | BuildingFootprintMark |
| Range | 0x429057-0x4290eb 148 sha256:0d2c86becafd0b3cae7c6e92945a61316eedc0991a48ce7390d3abc749ad54b0 |
| System | 12 |
| File | 12_computer_players/0x429057_BuildingFootprintMark.md |
| Status | written |
| Build order | 0 |
| Tracker | 925 |
| Rules | G2; Appendix Save file layout |
| Arguments | stdcall ret 0x10; territory:ptr@[ebp+8] (territory record); building:ptr@[ebp+0xc] (building record); square:i32@[ebp+0x10] (anchor square 0 to 35, 6 x row + column; the bottom-left square of a 2 x 2 building); size:i32@[ebp+0x14] (side of the footprint: 2, or 1 from building table byte 9; 0x42a312 passes 1) |
| Returns | none |
| Reads | territory + 0x140 + 32 x square square records: + 0x2 (u16 kind and marks) of the anchor and of the squares at the anchor plus 1, minus 6 and minus 5; + 0x10 (u8 road links) of the - 5 square and the anchor |
| Writes | territory + 0x154 + 32 x square (ptr building held: anchor square record + 0x14); size 2: square record + 0x2 (u16 kind and marks) of the anchor \| 0x1000, of square + 1 \| 0x2000, of square - 6 \| 0x4000, of square - 5 \| 0x8000; square record + 0x10 (u8 road links) of square + 1 = 0, of square - 5 & ~4, of the anchor & ~2; any other size: square record + 0x2 of the anchor \| 0x4000 |
| Random | none |
| Calls | none |
| Called by | 0x429329 BuildingStart; 0x4294c2 AutomaticBuildingPlace; 0x42a312 TerritoryProductionBarsApply |
| Data | none |
| Tests | T3-0x429057-01 |

## What it does

Puts a building on its squares of a territory's 6 x 6 settlement grid: the anchor square's record holds the building pointer (+ 0x14). A 2 x 2 building also marks its four squares in the top bits of the kind 16-bit value (anchor 0x1000, right 0x2000, above 0x4000, above right 0x8000) and clears the road links inside its footprint (all links of the right square, link 4 of the above-right square, link 2 of the anchor); any other size marks only the anchor with 0x4000.

## How it is used

Called by BuildingStart 0x429329 and AutomaticBuildingPlace 0x4294c2 with the building table size, both of which then rebuild the roads (0x448edc), and by the production routine 0x42a312 with size 1 when it replaces a 2 x 2 building by its upgrade after clearing the old footprint (0x428bea) and picking the square (0x42a21d). BuildingFootprintClear 0x428bea undoes it.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x429057-0x42905a
i32 square = argument 3     # anchor square 0 to 35 (6 x row + column; the bottom-left square of a 2 x 2 building) ; 0x42905b
ptr territory = argument 1     # territory record                ; 0x42905e
ptr building = argument 2     # building record                  ; 0x429066
u32[territory + 0x154 + square * 32] = building     # anchor square record (territory + 0x140 + 32 x square) + 0x14: building held; the shift wraps ; 0x429061-0x429063, 0x429069
if argument 4 == 2     # size: side of the footprint in squares   ; 0x429070-0x429074
{
    u16[territory + 0x142 + square * 32] = u16[territory + 0x142 + square * 32] | 0x1000     # anchor square + 2: anchor of a 2 x 2 building ; 0x429076-0x42907b
    u16[territory + 0x162 + square * 32] = u16[territory + 0x162 + square * 32] | 0x2000     # square + 1 (to the right) + 2: its right square ; 0x429085-0x42908a
    u16[territory + 0x82 + square * 32] = u16[territory + 0x82 + square * 32] | 0x4000     # square - 6 (above) + 2: the square above ; 0x429094-0x429099
    u16[territory + 0xa2 + square * 32] = u16[territory + 0xa2 + square * 32] | 0x8000     # square - 5 (above right) + 2: above right ; 0x4290a3-0x4290a8
    u8[territory + 0x170 + square * 32] = 0     # square + 1 + 0x10: all its road links cleared ; 0x4290b2-0x4290b7
    u8[territory + 0xb0 + square * 32] = u8[territory + 0xb0 + square * 32] & 0xfb     # square - 5 + 0x10: road link 4 (down) cleared ; 0x4290bf-0x4290c4
    u8[territory + 0x150 + square * 32] = u8[territory + 0x150 + square * 32] & 0xfd     # anchor square + 0x10: road link 2 (right) cleared, then past the else ; 0x4290cc-0x4290d7
}
else
{
    u16[territory + 0x142 + square * 32] = u16[territory + 0x142 + square * 32] | 0x4000     # any other size: the one square + 2 gets mark 0x4000 ; 0x4290d9-0x4290dc
}
frame pop ebx; pop ebp; ret 0x10                                 ; 0x4290e6-0x4290e8
```
