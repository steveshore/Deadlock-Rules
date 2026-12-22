# 0x42dd0c BattleCellMoveCost
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42dd0c |
| Name | BattleCellMoveCost |
| Range | 0x42dd0c-0x42de4b 319 sha256:a7fd78f7a2031e3b259345be62806ddeca7e82dc6757f4d1732e4344d7b1c43c |
| System | 9 |
| File | 09_battles/0x42dd0c_BattleCellMoveCost.md |
| Status | written |
| Build order | 0 |
| Tracker | 987 |
| Rules | F20.1; Formulas 11 + F20.2 |
| Arguments | stdcall ret 8; column:u32@[ebp+8] (field column, 0 to 26 on the field); row:u32@[ebp+0xc] (field row, 0 to 17 on the field) |
| Returns | i32@eax the cost of entering the cell for the unit acting: 0x8000 (32,768) off the field or a building cell for ground units; 50 for an occupied cell (not aircraft); else by movement type: ground road 1, otherwise 2 to 20 by cell type plus the fortification cover layer for an attacker; ships 1 on water, 50 elsewhere; aircraft 1; any other type 50 |
| Reads | 0x4d186c:u32 movement type of the unit acting (unit table byte 17: 1 ground, 2 sea, 3 air); 0x478f4c:u8 approach strip table (18 rows of 9 bytes, which cells of columns 18 to 26 exist, read at 0x478f4c + 9 x row + column - 18); 0x4d10cc:u8 battle field cells (27 x 18 bytes, + 27 x row + column; bit 0x1 occupied, 0x2 building, 0x4 road, high 4 bits cell type); 0x478f0c:i32 ground cell cost by cell type (7 entries: 2, 4, 5, 8, 10, 10, 20); 0x478f48:u32 attacker-moving flag (set at 0x42e816 and 0x42ba74); 0x4d12b2:u8 fortification cover layer (27 x 18 bytes, + 27 x row + column) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x42b985 BattleUnitStartCellChoose; 0x42ded8 BattlePathCostMapFloodFromTarget |
| Data | battle_tables.json#tables.cell_cost; battle_tables.json#tables.field_shape |
| Tests | T3-0x42dd0c-01 |

## What it does

Gives the path cost of one battle field cell for the movement type in 0x4d186c (spec Formulas 11 .56846, F20.2 .238600). Off the field (row 18 or more, column 27 or more, or an approach strip cell that does not exist) and, for ground units, a building cell cost 0x8000; an occupied cell costs 50 for all but aircraft; then ground units pay 1 on a road, otherwise the cell type's cost from 0x478f0c, plus the cover layer byte 0x4d12b2 when 0x478f48 (an attacker is moving) is set; ships pay 1 on water (cell type 6) and 50 elsewhere; aircraft 1; any other movement type 50.

## How it is used

Called by the path-cost flood 0x42ded8 for each neighbor it relaxes, and by the start-cell choice 0x42b985 (which treats a cost of 19 or more as taken).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x42dd0c-0x42dd0d
u32 row = argument 2                                             ; 0x42dd0f
u32 column = argument 1                                          ; 0x42dd12
# is the cell on the field: rows 0 to 17, columns 0 to 17 always, columns 18 to 26 by the approach strip table
if row >= 18 (unsigned)                                          ; 0x42dd15-0x42dd18
    u32 on_field = 0                                             ; 0x42dd1a-0x42dd1c
else if column < 18 (unsigned)                                   ; 0x42dd1e-0x42dd21
    on_field = 1                                                 ; 0x42dd23-0x42dd28
else if column >= 27 (unsigned)                                  ; 0x42dd2a-0x42dd2d
    on_field = 0                                                 ; 0x42dd2f-0x42dd31
else
    on_field = zx8(u8[0x478f4c + row * 9 + column - 18])     # approach strip table, 18 rows of 9 bytes ; 0x42dd33-0x42dd3c
end
# field byte 0x4d10cc + 27 x row + column: bit 0x1 occupied, bit 0x2 building, bit 0x4 road, high 4 bits the cell type
if on_field == 0                                                 ; 0x42dd41-0x42dd43
    return 0x8000     # off the field                            ; 0x42dd68-0x42dd6d
end
if u32[0x4d186c] == 1 and (u8[0x4d10cc + row * 27 + column] & 2) != 0     # ground unit on a building cell ; 0x42dd45-0x42dd66
    return 0x8000     # the same lines as off the field          ; 0x42dd68-0x42dd6d
end
if u32[0x4d186c] != 3 and (u8[0x4d10cc + row * 27 + column] & 1) != 0     # not an aircraft, cell occupied ; 0x42dd72-0x42dd93
    return 50                                                    ; 0x42dd95-0x42dd9a
end
u32 movement_type = u32[0x4d186c]     # movement type of the unit acting: 1 ground, 2 sea, 3 air ; 0x42dd9f
if movement_type == 1                                            ; 0x42dda5-0x42dda6
    if (u8[0x4d10cc + row * 27 + column] & 4) != 0     # road cell ; 0x42dde8-0x42de00
        i32 cost = 1                                             ; 0x42de02-0x42de07
    else
        u32 cell_type = zx8(u8[0x4d10cc + row * 27 + column]) >> 4     # 0 to 15 (sar of a zero-extended byte) ; 0x42de09-0x42de19
        cost = i32[0x478f0c + cell_type * 4]     # ground cell cost by cell type: 2, 4, 5, 8, 10, 10, 20 ; 0x42de1c
    end
    if u32[0x478f48] != 0     # an attacker is moving        ; 0x42de23-0x42de2a
        cost = cost + zx8(u8[0x4d12b2 + row * 27 + column])     # fortification cover layer ; 0x42de2c-0x42de3c
    end
    return cost                                                  ; 0x42de3e-0x42de40
else if movement_type == 2                                       ; 0x42dda8-0x42dda9
    i32 sea_cost = 1                                             ; 0x42ddbc
    u32 sea_cell_type = zx8(u8[0x4d10cc + row * 27 + column]) >> 4 ; 0x42ddc1-0x42ddd1
    if sea_cell_type != 6     # not water                        ; 0x42ddd4-0x42dddf
        sea_cost = sea_cost + 0x31     # 50                      ; 0x42dde1
    end
    return sea_cost                                              ; 0x42dde4-0x42dde6
else if movement_type == 3                                       ; 0x42ddab-0x42ddac
    return 1                                                     ; 0x42ddb2-0x42ddb7
else
    return 50     # any other movement type                      ; 0x42de42
end
frame pop ebp; ret 8                                             ; 0x42de47-0x42de48
```
