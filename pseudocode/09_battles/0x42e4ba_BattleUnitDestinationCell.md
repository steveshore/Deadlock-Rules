# 0x42e4ba BattleUnitDestinationCell
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42e4ba |
| Name | BattleUnitDestinationCell |
| Range | 0x42e4ba-0x42e55a 160 sha256:98bafa10f3436946a5a3d8ada38b9acecd05451171e85c468af4e5565098a28d |
| System | 9 |
| File | 09_battles/0x42e4ba_BattleUnitDestinationCell.md |
| Status | written |
| Build order | 1 |
| Tracker | 995 |
| Rules | F20.2 |
| Arguments | stdcall ret 0xc; unit:ptr@[ebp+8] (battle unit record); column_out:ptr@[ebp+0xc] (out, i32 column); row_out:ptr@[ebp+0x10] (out, i32 row) |
| Returns | i32@eax 1 when a destination cell was written, 0 when the unit has none (it stays put) |
| Reads | unit + 0x18 (u8 side: player number), + 0x19 (i8 column), + 0x1a (i8 row), + 0x28 (ptr unit target), + 0x2c (ptr building target); unit target + 0x19 (i8 column), + 0x1a (i8 row); 0x4bfdc4:i32 end tick (-1 while both sides still stand); 0x4d186c:u32 movement type of the unit acting (1 ground, 2 sea, 3 air); 0x4d10c4:ptr current battle record, + 0x6 (i16 defending player) |
| Writes | [column_out] (i32); [row_out] (i32) |
| Random | none |
| Calls | 0x42cefa BuildingFootprintNearestCell |
| Called by | 0x42e5ab BattleUnitMoveStep |
| Data | none |
| Tests | T3-0x42e4ba-01 |

## What it does

Gives the cell a battle unit heads for (spec F20.2 .263094): its unit target's cell; with none, the cell of its building target nearest the unit (0x42cefa); with neither, column 9 row 9 while the end tick 0x4bfdc4 is -1; after that, for an aircraft (0x4d186c = 3) row 9 at column 0 when its side is the battle record's defending player (+0x6), else column 27, and for any other unit no destination (returns 0).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi              ; 0x42e4ba-0x42e4be
ptr row_out = argument 3     # out, i32                       ; 0x42e4bf
ptr column_out = argument 2     # out, i32                    ; 0x42e4c2
ptr unit = argument 1     # battle unit record                ; 0x42e4c5
if u32[unit + 0x28] != 0     # has a unit target              ; 0x42e4c8-0x42e4cc
    i32[column_out] = sx8(i8[u32[unit + 0x28] + 0x19])     # the target's column ; 0x42e4ce-0x42e4d5
    i32[row_out] = sx8(i8[u32[unit + 0x28] + 0x1a])     # the target's row ; 0x42e4d7-0x42e4de
    go to found                                               ; 0x42e4e0
end
if u32[unit + 0x2c] != 0     # has a building target          ; 0x42e4e2-0x42e4e6
    BuildingFootprintNearestCell 0x42cefa(u32[unit + 0x2c], sx8(i8[unit + 0x19]), sx8(i8[unit + 0x1a]), column_out, row_out)     # the building's cell nearest the unit's column and row ; 0x42e4e8-0x42e4f7
    go to found                                               ; 0x42e4fc
end
if i32[0x4bfdc4] == -1     # end tick not set: both sides still stand ; 0x42e4fe-0x42e505
    i32[column_out] = 9     # the field center                ; 0x42e507
    i32[row_out] = 9                                          ; 0x42e50d
    go to found                                               ; 0x42e513
end
if u32[0x4d186c] != 3     # the moving unit is not an aircraft ; 0x42e515-0x42e51c
    return 0     # no destination: the unit stays put; jumps to the frame exit ; 0x42e54b-0x42e54d
end
u32 column = 0                                                ; 0x42e51e
u32 is_defender = (zx8(u8[unit + 0x18]) == sx16(i16[u32[0x4d10c4] + 0x6]))     # its side is the battle record's defending player ; 0x42e520-0x42e533
if is_defender == 0, column = column + 27     # attackers head for column 27 ; 0x42e536-0x42e53a
i32[column_out] = zx8(trunc8(column))                         ; 0x42e53d-0x42e541
i32[row_out] = 9                                              ; 0x42e543
go to found                                                   ; 0x42e549
found: return 1                                               ; 0x42e54f
frame pop esi; pop ebx; pop ebp; ret 0xc                      ; 0x42e554-0x42e557
```
