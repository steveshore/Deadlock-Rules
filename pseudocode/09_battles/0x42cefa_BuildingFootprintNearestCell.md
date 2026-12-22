# 0x42cefa BuildingFootprintNearestCell
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42cefa |
| Name | BuildingFootprintNearestCell |
| Range | 0x42cefa-0x42cf85 139 sha256:988321a65276b35a94396be6bfdeed984e17d7533f532fed14bef66ee9103433 |
| System | 9 |
| File | 09_battles/0x42cefa_BuildingFootprintNearestCell.md |
| Status | written |
| Build order | 0 |
| Tracker | 976 |
| Rules | F20.2 |
| Arguments | stdcall ret 0x14; building:ptr@[ebp+8] (battle building entry); column:i32@[ebp+0xc] (the unit's column); row:i32@[ebp+0x10] (the unit's row); nearest_column:ptr@[ebp+0x14] (out, i32); nearest_row:ptr@[ebp+0x18] (out, i32) |
| Returns | none (writes the nearest column and row through the two out pointers) |
| Reads | building + 0x4 (i16 building type), + 0x6 (u8 top-left column), + 0x7 (u8 top-left row); 0x4979ad:i8 building table byte 9 size (0x4979a4 + 40 x type) |
| Writes | [nearest_column] (i32); [nearest_row] (i32) |
| Random | none |
| Calls | none |
| Called by | 0x42d423 BattleUnitBuildingTargetChoose; 0x42d619 JuggernautBuildingTargetChooseAndHit; 0x42d7ae BattleWarheadTargetChoiceAndDetonation; 0x42e4ba BattleUnitDestinationCell; 0x42eaec BattleUnitFireStep |
| Data | buildings.csv |
| Tests | T3-0x42cefa-01 |

## What it does

Gives the cell of a building's battle footprint nearest to a column and row (spec F20.2 .236088): the footprint runs from its top-left cell over 3 x size - 2 more cells each way (2 x 2 cells for size 1, 5 x 5 for size 2), and each coordinate is clamped into it on its own (signed compares).

## How it is used

Used for distances to buildings in target choice (0x42d423, 0x42d619, 0x42d7ae), for where a unit heads (0x42e4ba) and for the hit chance at a building's cell when firing (0x42eaec); the callers pass the unit's column and row (battle unit + 0x19, + 0x1a).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x42cefa-0x42cefe
i32 row = argument 3     # the unit's row                        ; 0x42ceff
i32 column = argument 2     # the unit's column                  ; 0x42cf02
ptr building = argument 1     # battle building entry            ; 0x42cf05
i32 span = sx8(i8[0x4979ad + sx16(i16[building + 0x4]) * 40]) * 3 - 2     # building table byte 9 size: 1 for size 1 (2 x 2 cells), 4 for size 2 (5 x 5 cells) ; 0x42cf08-0x42cf1a
i32 left = zx8(u8[building + 0x6])     # top-left column of the footprint ; 0x42cf1d
if column > left (signed)                                        ; 0x42cf21-0x42cf23
    if column > zx8(u8[building + 0x6]) + span (signed)          ; 0x42cf25-0x42cf2d
        u32[argument 4] = zx8(u8[building + 0x6]) + span     # right edge ; 0x42cf2f-0x42cf3b
    else
        u32[argument 4] = column     # inside the footprint      ; 0x42cf3d-0x42cf42
    end
else
    u32[argument 4] = zx8(u8[building + 0x6])     # left edge    ; 0x42cf44-0x42cf4c
end
if row > zx8(u8[building + 0x7]) (signed)     # top row of the footprint ; 0x42cf4e-0x42cf55
    if row > zx8(u8[building + 0x7]) + span (signed)             ; 0x42cf57-0x42cf60
        u32[argument 5] = span + zx8(u8[building + 0x7])     # bottom edge ; 0x42cf62-0x42cf6d
    else
        u32[argument 5] = row     # inside the footprint         ; 0x42cf6f-0x42cf74
    end
else
    u32[argument 5] = zx8(u8[building + 0x7])     # top edge     ; 0x42cf76-0x42cf7d
end
frame pop esi; pop ebx; pop ebp; ret 0x14                        ; 0x42cf7f-0x42cf82
```
