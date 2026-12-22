# 0x43c563 TerritorySquareKindsAndBonusesRoll
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43c563 |
| Name | TerritorySquareKindsAndBonusesRoll |
| Range | 0x43c563-0x43c64d 234 sha256:2f9b9e7789b0d76c25edbf1d5c4840755a8e9a969dfffef0c7f027ecf5e3e06a |
| System | 1 |
| File | 01_setup_world/0x43c563_TerritorySquareKindsAndBonusesRoll.md |
| Status | written |
| Build order | 2 |
| Tracker | 1296 |
| Rules | Formulas 3 (.50092) |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | i32@eax the count of squares with at most 10 sea pixels under them, 0 to 36 (ocean territory included) |
| Reads | 0x47f338:u16 square kind roll table (10 values per terrain 0 to 4; ocean row all 0xfff; land kinds 0 Clear, 1 Rough, 2 Lightly wooded, 3 Densely wooded, 4 Rocky); 0x47f2d8:u8 bonus code by square kind (low byte of 32-bit entries: 1, 2, 6, 3, 4, 0, 0); 0x47f3b6 string 'SBld'; 0x47f3bb string 'SBld2' (labels passed to RandomBelowLimit, unused); territory+0x74:i8 marker cell number; territory+0x80:ptr world cells of the territory (4 bytes each; cell +0 column, +1 row); territory+0x21:i8 terrain (0 ocean, 1 to 4 land) |
| Writes | square+0x0:u8 column (square mod 6); square+0x1:u8 row (square / 6); square+0x2:u16 kind value (0xfff water or unusable); square+0x4:u8 bonus code (0 none) (squares 0 to 35 at territory + 0x140, 32 bytes each) |
| Random | second generator xN @0x43c5ed,0x43c61a loop |
| Calls | 0x43c29e WorldPictureSeaPixelsInSquareCount; 0x440678 RandomBelowLimit |
| Called by | 0x43c64d SquareValuesOfAllTerritoriesSetUp |
| Data | none |
| Tests | T3-0x43c563-01 |

## What it does

Rolls the 36 squares of a territory's 6 x 6 grid (Formulas 3 .50000, .50092, .50390): each square gets its column and row; a square with more than 10 of its 25 pixels sea (0x43c29e, at the marker cell's corner, cell x 32 pixels) becomes 0xfff; else its kind is slot RandomBelowLimit(10) of the terrain's row of 0x47f338 and it is counted. A square whose kind is not 0xfff then gets the kind's bonus code from 0x47f2d8 when RandomBelowLimit(16) is 0; every other square gets bonus 0. It returns the count.

## How it is used

Draw order (its own draws, all through RandomBelowLimit 0x440678, the second generator; 0x43c29e draws none): squares 0 to 35 in order; per square none when it is water, else 'SBld' below 10 for the kind and then, when the kind is not 0xfff (always, except in an ocean territory), 'SBld2' below 16 for the bonus. Called by 0x43c64d SquareValuesOfAllTerritoriesSetUp twice per land territory and once per ocean territory (Formulas 3 .50561).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x43c563-0x43c56b
ptr territory = argument 1                                   ; 0x43c56c
i32 origin_x = sx8(i8[u32[territory + 0x80 + sx8(i8[territory + 0x74]) * 4] + 0]) << 5     # marker cell's column x 32 pixels; local_0x4 ; 0x43c56f-0x43c580
i32 origin_y = sx8(i8[u32[territory + 0x80 + sx8(i8[territory + 0x74]) * 4] + 1]) << 5     # marker cell's row x 32 pixels; local_0x8 ; 0x43c583-0x43c595
i32 usable_count = 0     # local_0xc                          ; 0x43c598-0x43c59a
i32 square_number = 0                                        ; 0x43c59d
while square_number < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43c638-0x43c63b
{
    ptr square = territory + 0x140 + square_number * 32      ; 0x43c59f-0x43c5a6
    u8[square + 0x0] = trunc8(square_number mod 6)     # column; idiv by 6, remainder kept ; 0x43c5ac-0x43c5b6
    u8[square + 0x1] = trunc8(square_number / 6)     # row; idiv by 6, quotient kept ; 0x43c5b8-0x43c5c2
    i32 sea_pixels = WorldPictureSeaPixelsInSquareCount 0x43c29e(origin_x, origin_y, sx8(i8[square + 0x0]), sx8(i8[square + 0x1])) ; 0x43c5c5-0x43c5d4
    if sea_pixels > 10 (signed)                              ; 0x43c5d9-0x43c5dc
        u16[square + 0x2] = 0xfff     # water: no building site ; 0x43c5de-0x43c5e4
    else
        i32 slot = RandomBelowLimit 0x440678(10, 0x47f3b6 "SBld")     # 0 to 9 ; 0x43c5e6-0x43c5ed
        u16[square + 0x2] = u16[0x47f338 + sx8(i8[territory + 0x21]) * 20 + slot * 2]     # kind roll table: 10 16-bit values per terrain ; 0x43c5f2-0x43c604
        usable_count = usable_count + 1                      ; 0x43c608
    end
    if u16[square + 0x2] != 0xfff and RandomBelowLimit 0x440678(16, 0x47f3bb "SBld2") == 0     # the draw is made only when the kind is not 0xfff; 1 in 16 ; 0x43c60b-0x43c621
        u8[square + 0x4] = u8[0x47f2d8 + sx16(i16[square + 0x2]) * 4]     # bonus code by kind (low byte of a 32-bit entry) ; 0x43c623-0x43c631
    else
        u8[square + 0x4] = 0     # no bonus: water, or the 1-in-16 draw not 0 ; 0x43c633
    end
    square_number = square_number + 1                        ; 0x43c637
}
return usable_count     # squares with at most 10 sea pixels, 0 to 36 ; 0x43c641
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x43c644-0x43c64a
```
