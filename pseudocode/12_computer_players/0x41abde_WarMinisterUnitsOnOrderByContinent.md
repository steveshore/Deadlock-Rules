# 0x41abde WarMinisterUnitsOnOrderByContinent
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41abde |
| Name | WarMinisterUnitsOnOrderByContinent |
| Range | 0x41abde-0x41ac65 135 sha256:cf8251e4dc3072613e2a89e6cb87aa0bba1a3aa4714fea94fc7b170d90b492b0 |
| System | 12 |
| File | 12_computer_players/0x41abde_WarMinisterUnitsOnOrderByContinent.md |
| Status | written |
| Build order | 0 |
| Tracker | 619 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] |
| Returns | none |
| Reads | 0x521f52-0x56545e building records 1 to 999 (0x114 bytes each): building + 8 (i16 territory number), + 0x23 to + 0x26 (i8 queued unit type, 4 places); 0x4f241e territory records (0x6ce bytes each): territory + 0x20 (i8 owner), + 0x22 (i8 continent); 0x49854b:i8 unit table byte 11 class (rows of 24 bytes from 0x498540); 0x4b5cc2:u16 and 0x4b5f82:u16 (read by the increments); 0x56545e:end of the building records (the address is used as a number, the loop end) |
| Writes | 0x4b5cc2-0x4b5f98:u16 War minister's units on order, 33 rows of 11 classes (row = continent 0 to 31, row 32 = the whole colony), cleared then counted; 0x4b5f82:u16 row 32 (the whole colony) by class |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x41b97b WarMinisterScore |
| Data | units.csv |
| Tests |  |

## What it does

Clears the War minister's units-on-order array 0x4b5cc2 (33 rows x 11 classes of 16-bit counts) and then, for every building record 1 to 999 standing in a territory the player owns, adds 1 for each of its 4 queue places whose unit type has a class other than 0, both in row 32 (the whole colony) and in the row of the territory's continent (+0x22), at 11 x continent + class.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi, edi                 ; 0x41abde-0x41abe3
i32 player = argument 1                                          ; 0x41abe4
call 0x45f34c(0x4b5cc2, 0, 0x2d6)     # C runtime memset: clear the units on order, 33 rows x 11 classes of 16-bit counts; cdecl ; 0x41abe7-0x41abf8
ptr building = 0x521f52     # building record 1 (records of 0x114 bytes; record 0 is skipped) ; 0x41abfb
while building < 0x56545e (unsigned)     # 0x56545e: end of the building records; the jump goes to the test at the foot first ; 0x41ac00, 0x41ac56-0x41ac5c
    ptr territory = sx16(i16[building + 8]) * 0x6ce + 0x4f241e     # the building's territory record; the product keeps its lower 32 bits ; 0x41ac02-0x41ac0c
    if sx8(i8[territory + 0x20]) == player     # owner of the territory ; 0x41ac12-0x41ac18
        i32 place = 0                                            ; 0x41ac1a
        while place < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41ac4b-0x41ac4e
            i32 unit_type = sx8(i8[building + 0x23 + place])     # unit queue place ; 0x41ac1c
            i32 unit_class = sx8(i8[0x49854b + unit_type * 24])     # unit table byte 11 class (0 for no unit) ; 0x41ac21-0x41ac24
            if unit_class != 0                                   ; 0x41ac2c-0x41ac2e
                u16[0x4b5f82 + unit_class * 2] = trunc16(u16[0x4b5f82 + unit_class * 2] + 1)     # row 32: the whole colony ; 0x41ac30
                ptr continent_row = sx8(i8[territory + 0x22]) * 11 * 2 + 0x4b5cc2     # the row of the territory's continent; the product keeps its lower 32 bits ; 0x41ac38-0x41ac3f
                u16[continent_row + unit_class * 2] = trunc16(u16[continent_row + unit_class * 2] + 1) ; 0x41ac46
            end
            place = place + 1                                    ; 0x41ac4a
        end
    end
    building = building + 0x114                                  ; 0x41ac50
end
frame pop edi, esi, ebx; pop ebp; ret 4                          ; 0x41ac5e-0x41ac62
```
