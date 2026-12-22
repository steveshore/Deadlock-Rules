# 0x430cff WorldMapViewUnitIconAtStackPlaceDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430cff |
| Name | WorldMapViewUnitIconAtStackPlaceDraw |
| Range | 0x430cff-0x430dea 235 sha256:063dc14561f4ac98bbd47dcbcba44a470cdf8dd84de31213d48aa0c7e0b511a2 |
| System | 13 |
| File | 13_interface/0x430cff_WorldMapViewUnitIconAtStackPlaceDraw.md |
| Status | written |
| Build order | 5 |
| Tracker | 1050 |
| Rules | UI U4.4 |
| Arguments | stdcall ret 0x18; unit:ptr@[ebp+8] (unit record); cell_column:i32@[ebp+0xc] (column of the territory's label cell); cell_row:i32@[ebp+0x10] (row of the label cell for invaders, the row below for defenders); category:i32@[ebp+0x14] (stack category 0 to 4); place_from_front:i32@[ebp+0x18] (k: how many units of the stack are drawn after this one, 0 for the front one); counts:ptr@[ebp+0x1c] (i32 counts by stack category of the same side, from 0x430f04) |
| Returns | none |
| Reads | 0x47faf4:u32 isometric world view switch (0 top-down view 0x431c82, else isometric view 0x432dfc); 0x4d1e70:ptr selected unit; counts[category] (i32) |
| Writes | none |
| Random | none |
| Calls | 0x43144f WorldMapViewTopDownCellToPoint; 0x4323ef WorldMapViewIsometricCellToPoint; 0x430bd4 UnitIconWithRankBadgeDraw; 0x430c82 UnitIconSelectedFrameDraw; 0x430cc3 UnitIconSelectedMovePointsDraw |
| Called by | 0x430fb5 WorldMapViewSelectedUnitIconRedraw; 0x431074 WorldMapViewSeaUnitIconsDraw; 0x431159 WorldMapViewLandUnitIconsDraw |
| Data | none |
| Tests |  |

## What it does

Draws one unit's icon in its stack on the world map: the cell is (cell_column + the smaller of category and 3, signed, cell_row), its point from 0x43144f plus (16, 32) in the top-down view or from 0x4323ef in the isometric view; with n = counts[category] the icon goes to the point + (2n - 2 - 4k, 2n - 2 - 4k) (0x430bd4, with rank badge). For the selected unit it then draws the selection frame (0x430c82) and the move points left (0x430cc3), both given the point less (16, 32).

## How it is used

The sea and land routines 0x431074 and 0x431159 pass k = n - 1 - (units of the category already drawn), so the first unit in unit order sits at the back top left and the last in front at the bottom right; 0x430fb5 passes the selected unit's place from 0x430f04 instead (k = its index), so it redraws it at the mirrored place.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x430cff-0x430d07
ptr counts = argument 6     # i32 counts by category of the same side (invaders or defenders) ; 0x430d08
i32 place_from_front = argument 5     # k: how many units of the stack are drawn after this one ; 0x430d0b
i32 cell_row = argument 3                                    ; 0x430d0e
i32 cell_column = argument 2                                 ; 0x430d11
ptr unit = argument 1                                        ; 0x430d14
if u32[0x47faf4] isometric_view == 0     # top-down view    ; 0x430d17-0x430d1e
    i32 column_limit = 3     # local_0xc                     ; 0x430d29
    if argument 4 < column_limit (signed)     # argument 4 is the category ; 0x430d30-0x430d36
        i32 category_column = argument 4     # read through its address (lea edx, [ebp + 0x14]) ; 0x430d38-0x430d3b
    else
        category_column = column_limit     # read through the address of local_0xc ; 0x430d3d
    end
    WorldMapViewTopDownCellToPoint 0x43144f(cell_column + category_column, cell_row, address of point_x, address of point_y)     # i32 point_x = local_0x4, i32 point_y = local_0x8; the two addresses and the row are pushed before 0x430d29 ; 0x430d20-0x430d28, 0x430d40-0x430d43
    point_x = point_x + 0x10                                 ; 0x430d48
    point_y = point_y + 0x20     # top-down point + (16, 32) ; 0x430d4c-0x430d50
else
    i32 column_limit_isometric = 3     # local_0x10          ; 0x430d5b
    if argument 4 < column_limit_isometric (signed)          ; 0x430d62-0x430d68
        category_column = argument 4     # read through its address ; 0x430d6a-0x430d6d
    else
        category_column = column_limit_isometric     # read through the address of local_0x10 ; 0x430d6f
    end
    WorldMapViewIsometricCellToPoint 0x4323ef(cell_column + category_column, cell_row, address of point_x, address of point_y)     # the isometric cell point, no offset added; the two addresses and the row are pushed before 0x430d5b ; 0x430d52-0x430d5a, 0x430d72-0x430d75
end
i32 icon_x = point_x - (place_from_front << 2) + i32[counts + argument 4 * 4] * 2 - 2     # n = the count of the (unclamped) category: x + 2n - 2 - 4k; wraps ; 0x430d7a-0x430d90
i32 icon_y = point_y - (place_from_front << 2) + i32[counts + argument 4 * 4] * 2 - 2     # the same offset down; the count read again ; 0x430d93-0x430da5
UnitIconWithRankBadgeDraw 0x430bd4(icon_x, icon_y, unit)     # the icon and its rank badge; the returned width is not used ; 0x430da8-0x430dab
if unit == u32[0x4d1e70] selected_unit                       ; 0x430db0-0x430db6
    UnitIconSelectedFrameDraw 0x430c82(point_x - 0x10, point_y - 0x20, 0)     # frame 0 of table 0x479548; the callee adds (16, 32) back ; 0x430db8-0x430dc8
    UnitIconSelectedMovePointsDraw 0x430cc3(point_x - 0x10, point_y - 0x20, unit)     # the move points left, unit + 0xa ; 0x430dcd-0x430ddc
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x18 ; 0x430de1-0x430de7
```
