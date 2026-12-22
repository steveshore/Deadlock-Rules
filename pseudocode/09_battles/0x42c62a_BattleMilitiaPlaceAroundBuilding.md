# 0x42c62a BattleMilitiaPlaceAroundBuilding
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42c62a |
| Name | BattleMilitiaPlaceAroundBuilding |
| Range | 0x42c62a-0x42c88a 608 sha256:90d372a7bb8f1af00d9eff79c068dacb286ab0eb6345defa5a34d0e021a3a06e |
| System | 9 |
| File | 09_battles/0x42c62a_BattleMilitiaPlaceAroundBuilding.md |
| Status | written |
| Build order | 4 |
| Tracker | 974 |
| Rules | F20.3 |
| Arguments | stdcall ret 4; entry:ptr@[ebp+8] (battle building entry from the current battle record's building list, + 0x60, next + 0x10; may be 0) |
| Returns | none |
| Reads | entry + 0x0 (ptr building record), + 0x6 (u8 top-left column), + 0x7 (u8 top-left row); building record + 0x18 (i8 people in the building: workers, or Housing colonist icons); 0x4d10c4:ptr current battle record, + 0x6 (low byte of the i16 defending player); 0x4d10cc:u8 battle field cells (27 a row, + 27 x row + column; bit 0x1 occupied; the address is also used as a number) |
| Writes | 0x4d10cc:u8 battle field cells, bit 0x1 of each cell a Militia is put on; battle unit (result of BattleUnitAddFromMapUnit) + 0xc (u8 start column), + 0xd (u8 start row), + 0x19 (u8 column), + 0x1a (u8 row), + 0x1b (u8 previous column), + 0x1c (u8 previous row); local template (0x5c bytes, map unit layout) + 0x6 (u8 type 22), + 0x8 (u8 owner), + 0x24 (u8 order 3), + 0x26 (u8 retreat setting 100), + 0x28 (u16 experience 0), + 0x2c (u16 damage 0), the rest 0; BattleUnitAddFromMapUnit 0x42bcbc writes its own cells for each unit it adds |
| Random | none |
| Calls | 0x45f34c; 0x42bcbc BattleUnitAddFromMapUnit |
| Called by | 0x42f3cd TerritoryMainBattleSetUpAndRun |
| Data | none |
| Tests | T3-0x42c62a-01 |

## What it does

Adds one Militia (unit type 22, owner the battle's defending player, order 3, retreat 100) for each person in a battle building (building record + 0x18), spec F20.3 .239456: the first on the building's top-left cell when it is free, the rest along a square spiral out from there (runs of k = 1 to 35 cells, rows first then columns, odd runs up and left, even runs down and right), skipping cells that are occupied or outside rows and columns 0 to 17; each placed Militia gets that cell as its start, current and previous cell and the cell is marked occupied. Every free cell tried counts one person even when BattleUnitAddFromMapUnit 0x42bcbc gives 0 (pool full), and it stops when the count reaches 0.

## How it is used

Called by the battle set-up 0x42f3cd (0x42f593) for each entry of the current battle record's building list (+ 0x60, next + 0x10) in a land battle. Draw order: no draw here, and BattleUnitAddFromMapUnit 0x42bcbc records none.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x78; push ebx; push esi; push edi     # 0x78 bytes of locals: the Militia template at ebp - 0x78 and the counters ; 0x42c62a-0x42c632
ptr entry = argument 1     # battle building entry (may be 0): + 0 ptr building record, + 0x6 u8 column, + 0x7 u8 row ; 0x42c633
# template: a 0x5c-byte local record in the map unit layout, passed to BattleUnitAddFromMapUnit for every Militia
call 0x45f34c(address of template, 0, 0x5c)     # memset: the template to 0; cdecl ; 0x42c636-0x42c643
u8[template + 0x8] = u8[u32[0x4d10c4] + 0x6]     # owner = the low byte of the current battle record's defending player (i16 + 0x6) ; 0x42c646-0x42c64e
u8[template + 0x6] = 22     # unit type 22 Militia                   ; 0x42c651
u8[template + 0x24] = 3     # order 3                                 ; 0x42c655
u8[template + 0x26] = 100     # retreat setting 100 %                 ; 0x42c659
u16[template + 0x28] = 0     # experience                             ; 0x42c65d
u16[template + 0x2c] = 0     # damage                                 ; 0x42c663
i32 militia_left = 0                                                  ; 0x42c669-0x42c66b
if entry != 0                                                         ; 0x42c66e-0x42c670
    i32 column = zx8(u8[entry + 0x6])     # the building's top-left column ; 0x42c672
    i32 row = zx8(u8[entry + 0x7])     # the building's top-left row  ; 0x42c676-0x42c678
    militia_left = sx8(i8[u32[entry] + 0x18])     # building record + 0x18: people in the building (workers, or Housing colonist icons) ; 0x42c67b-0x42c681
end
if militia_left == 0, return     # jumps to the frame exit            ; 0x42c684-0x42c688
# field byte u8[0x4d10cc + 27 x row + column] (battle field cells): bit 0x1 occupied
# the first Militia goes on the building's own cell when it is free (no range test: the building's cell is on the field)
if (u8[0x4d10cc + row * 27 + column] & 1) == 0     # the cell is free ; 0x42c68e-0x42c69d
    ptr militia = BattleUnitAddFromMapUnit 0x42bcbc(address of template)     # 0 when the battle unit pool is full ; 0x42c69f-0x42c6a3
    if militia != 0                                                   ; 0x42c6a8-0x42c6aa
        u8[militia + 0x1b] = trunc8(column)     # previous column     ; 0x42c6ac-0x42c6ae
        u8[militia + 0xc] = trunc8(column)     # start column         ; 0x42c6b1
        u8[militia + 0x19] = trunc8(column)     # column              ; 0x42c6b4
        u8[militia + 0x1c] = trunc8(row)     # previous row           ; 0x42c6b7
        u8[militia + 0xd] = trunc8(row)     # start row               ; 0x42c6ba
        u8[militia + 0x1a] = trunc8(row)     # row                    ; 0x42c6bd
        u8[0x4d10cc + row * 27 + column] = u8[0x4d10cc + row * 27 + column] | 1     # mark the cell occupied ; 0x42c6c0-0x42c6cf
    end
    militia_left = militia_left - 1     # counted even when no unit was added ; 0x42c6d3
    if militia_left == 0, return     # jumps to the frame exit        ; 0x42c6d6
end
# square spiral: run k = 1 to 35 goes k cells along the rows, then k cells along the columns; odd runs go up and left, even runs down and right
i32 run_limit = 36                                                    ; 0x42c6dc
i32 run_length = 1                                                    ; 0x42c6e3
while run_length < run_limit (signed)                                 ; 0x42c6ea-0x42c6f0, 0x42c80d-0x42c813
    i32 step = -1                                                     ; 0x42c6f6
    if (trunc8(run_length) & 1) == 0, step = step + 2     # even run: step +1 ; 0x42c6f9-0x42c6ff
    # run along the rows (column fixed)
    if column < 0 (signed) or column >= 18 (signed)     # the whole run is off the field: jump over it ; 0x42c702-0x42c709
        row = row + run_length * step     # imul, lower 32 bits kept    ; 0x42c77f-0x42c784
    else
        i32 row_steps_left = run_length                               ; 0x42c70b-0x42c70e
        while row_steps_left > 0 (signed)     # at the end the code jumps past the jump-over step ; 0x42c711-0x42c715, 0x42c777-0x42c77d
            row = row + step                                          ; 0x42c717
            if row >= 0 and row < 18 (signed) and (u8[0x4d10cc + row * 27 + column] & 1) == 0     # on the field and free ; 0x42c719-0x42c731
                ptr militia = BattleUnitAddFromMapUnit 0x42bcbc(address of template)     ; 0x42c733-0x42c737
                if militia != 0                                       ; 0x42c73c-0x42c73e
                    u8[militia + 0x1b] = trunc8(column)     # previous column ; 0x42c740-0x42c742
                    u8[militia + 0xc] = trunc8(column)     # start column ; 0x42c745
                    u8[militia + 0x19] = trunc8(column)     # column  ; 0x42c748
                    u8[militia + 0x1c] = trunc8(row)     # previous row ; 0x42c74b
                    u8[militia + 0xd] = trunc8(row)     # start row   ; 0x42c74e
                    u8[militia + 0x1a] = trunc8(row)     # row        ; 0x42c751
                    u8[0x4d10cc + row * 27 + column] = u8[0x4d10cc + row * 27 + column] | 1     # mark the cell occupied (column copied through local 0x14) ; 0x42c754-0x42c767
                end
                militia_left = militia_left - 1                       ; 0x42c76b
                if militia_left == 0, return     # jumps to the frame exit ; 0x42c76e
            end
            row_steps_left = row_steps_left - 1                       ; 0x42c774
        end
    end
    # run along the columns (row fixed)
    if row < 0 (signed) or row >= 18 (signed)     # the whole run is off the field: jump over it ; 0x42c786-0x42c78d
        column = column + run_length * step     # imul, lower 32 bits kept ; 0x42c803-0x42c808
    else
        i32 column_steps_left = run_length                            ; 0x42c78f-0x42c792
        while column_steps_left > 0 (signed)     # at the end the code jumps past the jump-over step ; 0x42c795-0x42c799, 0x42c7fb-0x42c801
            column = column + step                                    ; 0x42c79b
            if column >= 0 and column < 18 (signed) and (u8[0x4d10cc + row * 27 + column] & 1) == 0     # on the field and free ; 0x42c79d-0x42c7b5
                ptr militia = BattleUnitAddFromMapUnit 0x42bcbc(address of template)     ; 0x42c7b7-0x42c7bb
                if militia != 0                                       ; 0x42c7c0-0x42c7c2
                    u8[militia + 0x1b] = trunc8(column)     # previous column ; 0x42c7c4-0x42c7c6
                    u8[militia + 0xc] = trunc8(column)     # start column ; 0x42c7c9
                    u8[militia + 0x19] = trunc8(column)     # column  ; 0x42c7cc
                    u8[militia + 0x1c] = trunc8(row)     # previous row ; 0x42c7cf
                    u8[militia + 0xd] = trunc8(row)     # start row   ; 0x42c7d2
                    u8[militia + 0x1a] = trunc8(row)     # row        ; 0x42c7d5
                    u8[0x4d10cc + row * 27 + column] = u8[0x4d10cc + row * 27 + column] | 1     # mark the cell occupied (column copied through local 0x1c) ; 0x42c7d8-0x42c7eb
                end
                militia_left = militia_left - 1                       ; 0x42c7ef
                if militia_left == 0, return     # jumps to the frame exit ; 0x42c7f2
            end
            column_steps_left = column_steps_left - 1                 ; 0x42c7f8
        end
    end
    run_length = run_length + 1                                       ; 0x42c80a
end
# a last run of 36 cells up the rows; it starts at the start row - 18 (below 0), so it never places a Militia
if column >= 18 (signed), return     # no test of column < 0           ; 0x42c819-0x42c81c
if run_limit <= 0 (signed), return                                    ; 0x42c81e-0x42c822
while run_limit > 0 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42c824, 0x42c878-0x42c87f
    row = row - 1                                                     ; 0x42c824
    if row >= 0 and row < 18 (signed) and (u8[0x4d10cc + row * 27 + column] & 1) == 0     # on the field and free ; 0x42c825-0x42c83d
        ptr militia = BattleUnitAddFromMapUnit 0x42bcbc(address of template)     ; 0x42c83f-0x42c843
        if militia != 0                                               ; 0x42c848-0x42c84a
            u8[militia + 0x1b] = trunc8(column)     # previous column ; 0x42c84c-0x42c84e
            u8[militia + 0xc] = trunc8(column)     # start column     ; 0x42c851
            u8[militia + 0x19] = trunc8(column)     # column          ; 0x42c854
            u8[militia + 0x1c] = trunc8(row)     # previous row       ; 0x42c857
            u8[militia + 0xd] = trunc8(row)     # start row           ; 0x42c85a
            u8[militia + 0x1a] = trunc8(row)     # row                ; 0x42c85d
            u8[0x4d10cc + row * 27 + column] = u8[0x4d10cc + row * 27 + column] | 1     # mark the cell occupied ; 0x42c860-0x42c86f
        end
        militia_left = militia_left - 1                               ; 0x42c873
        if militia_left == 0, return     # jumps to the frame exit    ; 0x42c876
    end
    run_limit = run_limit - 1                                         ; 0x42c878
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4         ; 0x42c881-0x42c887
```
