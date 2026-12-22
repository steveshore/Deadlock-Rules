# 0x42e1b5 BattleWarheadFlightStep
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42e1b5 |
| Name | BattleWarheadFlightStep |
| Range | 0x42e1b5-0x42e239 132 sha256:333250e9b08c461a2c95ea6ee687689233a8963a48b23cf8c9b93c043fb84679 |
| System | 9 |
| File | 09_battles/0x42e1b5_BattleWarheadFlightStep.md |
| Status | written |
| Build order | 0 |
| Tracker | 992 |
| Rules | F20.2 |
| Arguments | stdcall ret 0xc; warhead:ptr@[ebp+8] (battle unit record of the warhead moving); heading_column:i32@[ebp+0xc] (column it heads for, not read); heading_row:i32@[ebp+0x10] (row it heads for, not read) |
| Returns | none |
| Reads | 0x4d10c4:ptr battle record (+ 0x58 first battle unit record); battle unit + 4 (u32 unit type), + 0x17 (u8 alive), + 0x19 (u8 column), + 0x1a (i8 row), + 0x30 (ptr next battle unit record); 0x49854b:i8 unit table byte 11 class (24-byte rows from 0x498540, by unit type; 9 = warhead); 0x4bfdd4 battle unit pool start (840 records of 0x38 bytes; only its address is used, to number the warhead's slot) |
| Writes | warhead + 0x19 (u8 column, 1 less); warhead + 0x1a (i8 row, 1 up or down on a shared cell) |
| Random | none |
| Calls | none |
| Called by | 0x42e5ab BattleUnitMoveStep |
| Data | units.csv |
| Tests | T3-0x42e1b5-01 |

## What it does

Moves a warhead one column west, then looks through the battle's unit list up to the warhead's own record for a living warhead (class 9) in the same column and row; on the first one found it sidesteps one row, up (row - 1, only while the row is above 0) when its slot number (record - 0x4bfdd4) / 0x38 is odd, down (row + 1, only while the row is below 18, so as far as row 18) when even, and stops.

## How it is used

Called by the battle move 0x42e5ab for a unit of class 9 with movement type 3 (in place of the aircraft flight 0x42e049, with the same arguments).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x42e1b5-0x42e1b8
ptr warhead = argument 1     # battle unit record of the warhead moving; arguments 2 and 3 (the cell it heads for) are not read ; 0x42e1b9
u8[warhead + 0x19] = trunc8(u8[warhead + 0x19] - 1)     # one column west ; 0x42e1bc
ptr battle = u32[0x4d10c4]     # battle record                   ; 0x42e1bf
ptr other = u32[battle + 0x58]     # first battle unit record    ; 0x42e1c4
while other != 0     # tested before the first pass and at the end of each pass ; 0x42e1c7-0x42e1c9, 0x42e230-0x42e232
    if warhead == other     # reached its own record: the units after it are not looked at ; 0x42e1cb-0x42e1cd
        return                                                   ; 0x42e1cd
    end
    if u8[other + 0x17] != 0     # alive                         ; 0x42e1cf-0x42e1d3
        i32 type_row = u32[other + 4] * 3                        ; 0x42e1d5-0x42e1d8
        i32 class = sx8(i8[0x49854b + type_row * 8])     # unit table byte 11 class ; 0x42e1db
        if class == 9 and u8[other + 0x19] == u8[warhead + 0x19] and u8[other + 0x1a] == u8[warhead + 0x1a]     # a warhead in the same cell ; 0x42e1e3-0x42e1fe
            i32 slot = (warhead - 0x4bfdd4) / 0x38     # battle unit slot number; signed, rounds toward zero, quotient kept ; 0x42e200-0x42e20e
            if (slot & 1) != 0     # odd slot: one row up, not past row 0 ; 0x42e210-0x42e212
                if sx8(i8[warhead + 0x1a]) > 0     # signed      ; 0x42e214-0x42e218
                    u8[warhead + 0x1a] = trunc8(u8[warhead + 0x1a] - 1) ; 0x42e21a
                end
                return                                           ; 0x42e21d
            else
                if sx8(i8[warhead + 0x1a]) < 18     # signed: even slot, one row down, as far as row 18 ; 0x42e21f-0x42e226
                    u8[warhead + 0x1a] = trunc8(u8[warhead + 0x1a] + 1) ; 0x42e228
                end
                return                                           ; 0x42e22b
            end
        end
    end
    other = u32[other + 0x30]     # next battle unit record      ; 0x42e22d
end
frame pop ebx; pop ebp; ret 0xc                                  ; 0x42e234-0x42e236
```
