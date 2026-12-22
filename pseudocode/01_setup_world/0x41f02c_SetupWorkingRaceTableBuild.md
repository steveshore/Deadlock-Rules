# 0x41f02c SetupWorkingRaceTableBuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41f02c |
| Name | SetupWorkingRaceTableBuild |
| Range | 0x41f02c-0x41f1a0 372 sha256:86811c159c05bc513c5ee5a62aac661ade88660e52d800d9e1e3deb411ab228a |
| System | 1 |
| File | 01_setup_world/0x41f02c_SetupWorkingRaceTableBuild.md |
| Status | written |
| Build order | 0 |
| Tracker | 695;178 |
| Rules | Formulas 8; 29 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fb88:u32 racial abilities option (0 Standard, 1 None, 2 All have best, 3 to 9 all use race option - 3); 0x499184:i16 race table, 54 rows x 8 values (16 bytes a row: the 7 races in race order, then neutral) |
| Writes | 0x4b8600:u16 working race table, 54 rows x 7 values (14 bytes a row, value per race; 0x2f4 bytes cleared first) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | races.csv; setup.json#tables.racial_abilities_names |
| Tests |  |

## What it does

Clears the working race table 0x4b8600 and fills it from the race table 0x499184 by the Racial abilities option (Formulas 29): 0 each race its own column; 1 every race the neutral column; 2 per row the highest of the seven races' values, at least 0, except rows 21, 22, 40, 42, 45 and 47, which take the lowest, at most 100; 3 to 9 every race the column of race option - 3. Any other option value leaves the whole table 0.

## How it is used

Called once by the main routine 0x442dd1 at 0x44310d before a game starts, for a new game and a loaded one alike (the loaded-game flag 0x47fa7c is tested only after it, to skip the technology reset 0x44dfdc, F24.1).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi     ; 0x41f02c-0x41f031
ptr race_table = 0x499184     # race table: 54 rows x 8 16-bit values (the 7 races, then neutral) ; 0x41f032
call 0x45f34c(0x4b8600, 0, 0x2f4)     # memset: clear the working race table, 54 rows x 7 16-bit values ; 0x41f037-0x41f048
u32 option = u32[0x47fb88]     # racial abilities option        ; 0x41f04b
if option == 0     # Standard: each race its own column; sub 1 borrows ; 0x41f050-0x41f053
    i32 row = 0                                                  ; 0x41f069
    while row < 54 (signed)     # tested at the end of each pass; the first pass always runs; then jumps to the frame exit ; 0x41f092-0x41f097
        i32 race = 0                                             ; 0x41f06b
        while race < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41f08c-0x41f08f
            u16 value = u16[race_table + row * 16 + race * 2]   ; 0x41f06d-0x41f075
            u16[0x4b8600 + row * 14 + race * 2] = value     # working race table ; 0x41f079-0x41f087
            race = race + 1                                      ; 0x41f08b
        end
        row = row + 1                                            ; 0x41f091
    end
else if option == 1     # None: every race the neutral column (16-bit value 7) ; 0x41f055
    i32 row = 0                                                  ; 0x41f09c
    while row < 54 (signed)     # tested at the end of each pass; the first pass always runs; then jumps to the frame exit ; 0x41f0c3-0x41f0c8
        i32 race = 0                                             ; 0x41f09e
        while race < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41f0bd-0x41f0c0
            u16 value = u16[race_table + row * 16 + 0xe]         ; 0x41f0a0-0x41f0a5
            u16[0x4b8600 + row * 14 + race * 2] = value          ; 0x41f0aa-0x41f0b8
            race = race + 1                                      ; 0x41f0bc
        end
        row = row + 1                                            ; 0x41f0c2
    end
else if option == 2     # All have best; (option - 1) - 1 == 0 ; 0x41f057-0x41f058
    i32 row = 0                                                  ; 0x41f0cd
    while row < 54 (signed)     # tested at the end of each pass; the first pass always runs; then jumps to the frame exit ; 0x41f159-0x41f162
        if row == 42 or row == 21 or row == 22 or row == 40 or row == 47 or row == 45     # lower is better ; 0x41f0cf-0x41f0eb
            i32 best = 100                                       ; 0x41f0ed
            i32 race = 0                                         ; 0x41f0f2
            while race < 7 (signed)     # tested at the end of each pass; the first pass always runs; then jumps past the else part ; 0x41f111-0x41f116
                i32 value = sx16(i16[race_table + row * 16 + race * 2]) ; 0x41f0f4-0x41f0fc
                if best > value (signed), best = sx16(i16[race_table + row * 16 + race * 2])     # the lowest, at most 100 ; 0x41f100-0x41f10c
                race = race + 1                                  ; 0x41f110
            end
        else
            best = 0                                             ; 0x41f118
            race = 0                                             ; 0x41f11a
            while race < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41f139-0x41f13c
                i32 value = sx16(i16[race_table + row * 16 + race * 2]) ; 0x41f11c-0x41f124
                if best < value (signed), best = sx16(i16[race_table + row * 16 + race * 2])     # the highest, at least 0 ; 0x41f128-0x41f134
                race = race + 1                                  ; 0x41f138
            end
        end
        race = 0                                                 ; 0x41f13e
        while race < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41f153-0x41f156
            u16[0x4b8600 + row * 14 + race * 2] = trunc16(best)  ; 0x41f140-0x41f14e
            race = race + 1                                      ; 0x41f152
        end
        row = row + 1                                            ; 0x41f158
    end
else if option - 3 < 7 (unsigned)     # One race for all: options 3 to 9; any other value jumps to the frame exit and leaves the table all 0 ; 0x41f05a-0x41f05e, 0x41f064
    i32 column = u32[0x47fb88] - 3     # race number 0 to 6       ; 0x41f164-0x41f16a
    i32 row = 0                                                  ; 0x41f16d
    while row < 54 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41f196-0x41f199
        i32 race = 0                                             ; 0x41f16f
        while race < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41f190-0x41f193
            u16 value = u16[race_table + row * 16 + column * 2]  ; 0x41f171-0x41f179
            u16[0x4b8600 + row * 14 + race * 2] = value          ; 0x41f17d-0x41f18b
            race = race + 1                                      ; 0x41f18f
        end
        row = row + 1                                            ; 0x41f195
    end
end
frame pop edi; pop esi; pop ebx; pop ebp; ret                    ; 0x41f19b-0x41f19f
```
