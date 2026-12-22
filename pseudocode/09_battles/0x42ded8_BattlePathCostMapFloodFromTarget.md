# 0x42ded8 BattlePathCostMapFloodFromTarget
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42ded8 |
| Name | BattlePathCostMapFloodFromTarget |
| Range | 0x42ded8-0x42e049 369 sha256:487ba3b38455f7c66109845d36c6e6e600a49d29b40250f90fff25d592efffad |
| System | 9 |
| File | 09_battles/0x42ded8_BattlePathCostMapFloodFromTarget.md |
| Status | written |
| Build order | 1 |
| Tracker | 990 |
| Rules | F20.2 |
| Arguments | stdcall ret 0x10; target_column:u32@[ebp+8] (field column of the target; also receives each cell taken from the queue); target_row:u32@[ebp+0xc] (field row of the target; also receives each cell taken from the queue); mover_column:i32@[ebp+0x10] (column of the moving unit); mover_row:i32@[ebp+0x14] (row of the moving unit) |
| Returns | none |
| Reads | 0x478f4c:u8 approach strip table (18 rows of 9 bytes, which cells of columns 18 to 26 exist, read at 0x478f4c + 9 x row + column - 18; the address is also used as a number); 0x478ff0:i32 path flood steps dx (4 entries: 0, 1, 0, -1); 0x479000:i32 path flood steps dy (4 entries: -1, 0, 1, 0); 0x4d1498-0x4d1864 battle path cost map (18 rows of 27 16-bit values, + 54 x row + 2 x column; the address is also used as a number) |
| Writes | 0x4d1498-0x4d1864 battle path cost map: all 0x8000, the target cell 0 when it is on the field, then each cell's lowest cost found; 0x4d1c70:i32 battle path queue head = 0; 0x4d1c74:i32 battle path queue tail = 0 |
| Random | none |
| Calls | 0x42de4b BattlePathQueueAddCell; 0x42dd0c BattleCellMoveCost; 0x42de83 BattlePathQueueTakeCell |
| Called by | 0x42e5ab BattleUnitMoveStep |
| Data | battle_tables.json#tables.field_shape; battle_tables.json#tables.path_flood_steps |
| Tests | T3-0x42ded8-01 |

## What it does

Builds the path cost map toward a target cell for the unit acting (spec F20.2 .238600): every cell is set to 0x8000, the target cell to 0 when it is on the field (it is queued anyway, so a target off the field, such as an aircraft in row 18 or more, makes the first cost read come from past the map, 0x4d1864 onward), and a flood from the target relaxes the 4 neighbors (north, east, south, west) of each cell taken from the queue, giving a neighbor on the field the cost BattleCellMoveCost 0x42dd0c plus the cell's own cost when that is lower than its map value, and queueing it again. The moving unit's own cell is never written: a cost into it only lowers a bound, and any cost at or above that bound is dropped, so map values at or above the bound stay too high or 0x8000.

## How it is used

Called by the move 0x42e5ab at 0x42e82a for ground units and ships, with the target cell and the unit's own cell, after 0x4d186c holds the unit's movement type and 0x478f48 is set to 1 for an attacker; the step 0x42e239 then reads the map around the unit.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x42ded8-0x42dee0
i32 best_to_mover = 0x8000     # lowest cost found so far into the moving unit's own cell ; 0x42dee1
# fill the path cost map 0x4d1498 (18 rows of 27 16-bit values, + 54 x row + 2 x column) with 0x8000
i32 fill_row = 0x11                                              ; 0x42dee8
while fill_row >= 0 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42df09-0x42df0b
    ptr word = 0x4d1498 + fill_row * 0x36                        ; 0x42deed-0x42def0
    i32 fill_column = 0x1a                                       ; 0x42def6
    while fill_column >= 0 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42df04-0x42df06
        u16[word] = 0x8000                                       ; 0x42defb
        word = word + 2                                          ; 0x42df00
        fill_column = fill_column - 1                            ; 0x42df03
    end
    fill_row = fill_row - 1                                      ; 0x42df08
end
i32[0x4d1c74] = 0     # battle path queue tail                   ; 0x42df0d-0x42df0f
i32[0x4d1c70] = 0     # battle path queue head                   ; 0x42df14
# is the target cell (argument 1 column, argument 2 row) on the field
if argument 2 >= 0x12 (unsigned)     # row 18 or more             ; 0x42df19-0x42df1d
    u8 on_field = 0                                              ; 0x42df1f-0x42df21
else if argument 1 < 0x12 (unsigned)     # columns 0 to 17 always exist ; 0x42df23-0x42df27
    on_field = 1                                                 ; 0x42df29-0x42df2b
else if argument 1 >= 0x1b (unsigned)     # column 27 or more    ; 0x42df2d-0x42df31
    on_field = 0                                                 ; 0x42df33-0x42df35
else
    on_field = u8[0x478f4c + argument 2 * 9 + argument 1 - 0x12]     # approach strip table ; 0x42df37-0x42df45
end
if on_field != 0, u16[0x4d1498 + argument 2 * 54 + argument 1 * 2] = 0     # the target cell costs 0 ; 0x42df49-0x42df60
BattlePathQueueAddCell 0x42de4b(argument 1, argument 2)     # queued even when off the field ; 0x42df66-0x42df6c
go to take_next                                                  ; 0x42df71
next_cell: i32 own_cost = zx16(u16[0x4d1498 + argument 2 * 54 + argument 1 * 2])     # argument 1, 2 now hold the cell taken ; 0x42df76-0x42df8d
i32 direction = 0                                                ; 0x42df90
while direction < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42e022-0x42e025
    u32 column = i32[0x478ff0 + direction * 4] + argument 1     # path flood steps dx: 0, 1, 0, -1 ; 0x42df92-0x42df99
    u32 row = i32[0x479000 + direction * 4] + argument 2     # path flood steps dy: -1, 0, 1, 0 ; 0x42df9c-0x42dfa3
    if row >= 0x12 (unsigned)                                    ; 0x42dfa6-0x42dfa9
        u8 neighbor_on_field = 0                                ; 0x42dfab-0x42dfad
    else if column < 0x12 (unsigned)                             ; 0x42dfaf-0x42dfb2
        neighbor_on_field = 1                                   ; 0x42dfb4-0x42dfb6
    else if column >= 0x1b (unsigned)                            ; 0x42dfb8-0x42dfbb
        neighbor_on_field = 0                                   ; 0x42dfbd-0x42dfbf
    else
        neighbor_on_field = u8[0x478f4c + row * 9 + column - 0x12]     # approach strip table ; 0x42dfc1-0x42dfc9
    end
    if neighbor_on_field != 0                                   ; 0x42dfcd-0x42dfcf
        i32 cost = BattleCellMoveCost 0x42dd0c(column, row) + own_cost ; 0x42dfd1-0x42dfd8
        if cost < best_to_mover (signed)     # costs at or above the best way into the mover's cell are dropped ; 0x42dfdb-0x42dfde
            if column == argument 3 and row == argument 4     # the moving unit's own cell ; 0x42dfe0-0x42dfe8
                if cost < best_to_mover (signed), best_to_mover = cost     # always true here; the map is not written ; 0x42dfea-0x42dff2
            else if cost < zx16(u16[0x4d1498 + row * 54 + column * 2]) (signed) ; 0x42dff4-0x42e007
                u16[0x4d1498 + row * 54 + column * 2] = trunc16(cost)     ; 0x42e009-0x42e016
                BattlePathQueueAddCell 0x42de4b(column, row)     ; 0x42e01a-0x42e01c
            end
        end
    end
    direction = direction + 1                                    ; 0x42e021
end
take_next: if BattlePathQueueTakeCell 0x42de83(address of argument 1, address of argument 2) != 0, go to next_cell     # writes the cell taken into argument 1 and 2 ; 0x42e02b-0x42e03a
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0x10 ; 0x42e040-0x42e046
```
