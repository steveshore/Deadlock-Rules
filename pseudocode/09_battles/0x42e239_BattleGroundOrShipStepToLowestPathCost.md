# 0x42e239 BattleGroundOrShipStepToLowestPathCost
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42e239 |
| Name | BattleGroundOrShipStepToLowestPathCost |
| Range | 0x42e239-0x42e3da 417 sha256:b8ec1ba75d30fb64d06cb01ce2f29a2a2bbb5c425a64e258f578e292d7ea496e |
| System | 9 |
| File | 09_battles/0x42e239_BattleGroundOrShipStepToLowestPathCost.md |
| Status | written |
| Build order | 1 |
| Tracker | 993 |
| Rules | F20.2 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record of the unit moving) |
| Returns | none |
| Reads | 0x4d186c:u32 movement type of the unit acting (1 ground, 2 sea, 3 air); 0x4790c6:i8 ship step table dx (13 headings x 3 choices x (dx, dy) bytes, read at 0x4790c6 + 6 x heading + 2 x choice; choices 45 degrees left, straight on, 45 degrees right); 0x4790c7:i8 ship step table dy (the second byte of each pair, 0x4790c7 + 6 x heading + 2 x choice); 0x478f4c:u8 approach strip table (18 rows of 9 bytes, which cells of columns 18 to 26 exist, read at 0x478f4c + 9 x row + column - 18); 0x4d1498:u16 battle path cost grid (18 rows x 27 16-bit costs, + 54 x row + 2 x column; filled by the path flood 0x42ded8, 0x8000 where there is no path); unit + 0x19 (i8 column), + 0x1a (i8 row), + 0x1d (u8 heading: 1 north, 2 east, 4 south, 8 west, or two of them) |
| Writes | unit + 0x1d (u8 heading, only when a cell is taken), + 0x19 (u8 column), + 0x1a (u8 row) |
| Random | none |
| Calls | 0x42e049 AircraftFlightStepTowardCell |
| Called by | 0x42e5ab BattleUnitMoveStep |
| Data | battle_tables.json#tables.ship_step; battle_tables.json#tables.field_shape |
| Tests | T3-0x42e239-01 |

## What it does

Moves a ground unit or ship one cell down the path cost grid 0x4d1498 (spec F20.2 .263551, .263904): a ship (movement type 2) looks only at the 3 cells ahead of its heading (ship step table 0x4790c6), any other unit at its 8 neighboring cells (row above, own row, row below, each left to right); of the cells on the field it takes the first with the lowest cost below 0x8000 (strict <, so the first wins a tie), sets its heading from the signs of the move (north or south, then west or east) and moves there. When no cell qualifies, a ship steers like an aircraft toward (9, 9) through 0x42e049, and a ground unit stays where it is with its heading unchanged.

## How it is used

Called by the battle move 0x42e5ab for ground units and ships, right after the path flood 0x42ded8 has filled the cost grid for the unit's target; the caller then compares the unit's cell with the one it had to see whether it moved, and moves the occupied bits.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x42e239-0x42e241
ptr unit = argument 1     # battle unit record                   ; 0x42e242
i32 best_cost = 0x8000     # a cell is taken only when its path cost is below this ; 0x42e245
# best_column is local [ebp-4], best_row local [ebp-8]; they are set before they are read, since best_cost below 0x8000 means one was taken
if u32[0x4d186c] == 2     # movement type of the unit acting: sea ; 0x42e24a-0x42e251
    # ship: only the 3 cells ahead, 45 degrees left, straight on, 45 degrees right (ship step table 0x4790c6)
    i32 choice = 0                                               ; 0x42e257
    while choice < 3 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42e2e2-0x42e2e5
        i32 candidate_column = sx8(i8[0x4790c6 + zx8(u8[unit + 0x1d]) * 6 + choice * 2]) + sx8(i8[unit + 0x19])     # ship step dx by heading; unit column ; 0x42e259-0x42e270
        i32 candidate_row = sx8(i8[0x4790c7 + zx8(u8[unit + 0x1d]) * 6 + choice * 2]) + sx8(i8[unit + 0x1a])     # ship step dy by heading; unit row; local [ebp-0xc] ; 0x42e272-0x42e28b
        # is the cell on the field: rows 0 to 17, columns 0 to 17 always, columns 18 to 26 by the approach strip table
        if candidate_row >= 18 (unsigned)                        ; 0x42e28e-0x42e292
            u8 on_field = 0                                      ; 0x42e294-0x42e296
        else if candidate_column < 18 (unsigned)                 ; 0x42e298-0x42e29b
            on_field = 1                                         ; 0x42e29d-0x42e29f
        else if candidate_column >= 27 (unsigned)                ; 0x42e2a1-0x42e2a4
            on_field = 0                                         ; 0x42e2a6-0x42e2a8
        else
            on_field = u8[0x478f4c + candidate_row * 9 + candidate_column - 18]     # approach strip table, 18 rows of 9 bytes ; 0x42e2aa-0x42e2b6
        end
        if on_field != 0                                         ; 0x42e2ba-0x42e2bc
            i32 cost = zx16(u16[0x4d1498 + candidate_row * 54 + candidate_column * 2])     # battle path cost grid, 27 16-bit values a row ; 0x42e2be-0x42e2ce
            if cost < best_cost (signed)     # strict: the first of equal costs is kept ; 0x42e2d2-0x42e2d4
                best_cost = cost                                 ; 0x42e2d6
                i32 best_column = candidate_column               ; 0x42e2d8
                i32 best_row = candidate_row                     ; 0x42e2db-0x42e2de
            end
        end
        choice = choice + 1                                      ; 0x42e2e1
    end
    if best_cost >= 0x8000 (signed)     # none of the 3 cells is on the field with a path ; 0x42e2eb-0x42e2f1
        AircraftFlightStepTowardCell 0x42e049(unit, 9, 9)     # steer like an aircraft toward the field center ; 0x42e2f7-0x42e2fc
        return                                                   ; 0x42e301
    end
else
    # ground (any movement type but sea): the 8 neighboring cells, row above, own row, row below, each left to right
    i32 scan_row = sx8(i8[unit + 0x1a]) - 1                      ; 0x42e306-0x42e30b
    while scan_row <= sx8(i8[unit + 0x1a]) + 1 (signed)     # tested before the first pass ; 0x42e378-0x42e37f
        i32 scan_column = sx8(i8[unit + 0x19]) - 1               ; 0x42e30d-0x42e312
        while scan_column <= sx8(i8[unit + 0x19]) + 1 (signed)     # tested before the first pass ; 0x42e36e-0x42e375
            if scan_row >= 18 (unsigned)                         ; 0x42e314-0x42e317
                u8 neighbor_on_field = 0                        ; 0x42e319-0x42e31b
            else if scan_column < 18 (unsigned)                  ; 0x42e31d-0x42e320
                neighbor_on_field = 1                           ; 0x42e322-0x42e324
            else if scan_column >= 27 (unsigned)                 ; 0x42e326-0x42e329
                neighbor_on_field = 0                           ; 0x42e32b-0x42e32d
            else
                neighbor_on_field = u8[0x478f4c + scan_row * 9 + scan_column - 18]     # approach strip table ; 0x42e32f-0x42e338
            end
            if neighbor_on_field != 0                           ; 0x42e33c-0x42e33e
                if scan_column != sx8(i8[unit + 0x19]) or scan_row != sx8(i8[unit + 0x1a])     # not the unit's own cell ; 0x42e340-0x42e34e
                    i32 neighbor_cost = zx16(u16[0x4d1498 + scan_row * 54 + scan_column * 2])     # battle path cost grid ; 0x42e350-0x42e35d
                    if neighbor_cost < best_cost (signed)     # strict: the first of equal costs is kept ; 0x42e361-0x42e363
                        best_cost = neighbor_cost               ; 0x42e365
                        best_column = scan_column                ; 0x42e367
                        best_row = scan_row                      ; 0x42e36a
                    end
                end
            end
            scan_column = scan_column + 1                        ; 0x42e36d
        end
        scan_row = scan_row + 1                                  ; 0x42e377
    end
end
if best_cost < 0x8000 (signed)     # a cell was taken: face the way it moves, then move ; 0x42e381-0x42e387
    u8[unit + 0x1d] = 0     # heading                            ; 0x42e389
    if sx8(i8[unit + 0x1a]) > best_row (signed)                  ; 0x42e38d-0x42e394
        u8[unit + 0x1d] = u8[unit + 0x1d] | 1     # north        ; 0x42e396-0x42e39a
    else if sx8(i8[unit + 0x1a]) < best_row (signed)             ; 0x42e39c-0x42e3a3
        u8[unit + 0x1d] = u8[unit + 0x1d] | 4     # south        ; 0x42e3a5
    end
    if sx8(i8[unit + 0x19]) > best_column (signed)               ; 0x42e3a9-0x42e3b0
        u8[unit + 0x1d] = u8[unit + 0x1d] | 8     # west         ; 0x42e3b2-0x42e3b6
    else if sx8(i8[unit + 0x19]) < best_column (signed)          ; 0x42e3b8-0x42e3bf
        u8[unit + 0x1d] = u8[unit + 0x1d] | 2     # east         ; 0x42e3c1
    end
    u8[unit + 0x19] = trunc8(best_column)     # column           ; 0x42e3c5-0x42e3c8
    u8[unit + 0x1a] = trunc8(best_row)     # row                 ; 0x42e3cb-0x42e3ce
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4   ; 0x42e3d1-0x42e3d7
```
