# 0x441497 SetupRaceValuesAdjust
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x441497 |
| Name | SetupRaceValuesAdjust |
| Range | 0x441497-0x4414c8 49 sha256:29d8f3069b7c770a4fd1793a617be095acde0e26c86975785d8126df180a7e65 |
| System | 1 |
| File | 01_setup_world/0x441497_SetupRaceValuesAdjust.md |
| Status | written |
| Build order | 0 |
| Tracker | 1393 |
| Rules | Formulas 29 |
| Arguments | stdcall ret 8; column:i32@[ebp+8] (race column 0 to 6 of the working race table; the only caller passes the player number); amount:i32@[ebp+0xc] (+20 or -20; its low 16 bits are added) |
| Returns | none |
| Reads | 0x4b8600-0x4b86fc:i16 working race table rows 0 to 17 (14 bytes a row, one 16-bit value per race column); 0x4b8718:i16 race table row 20 tax income % (value per race column) |
| Writes | 0x4b8600-0x4b86fc:i16 working race table rows 0 to 17, the given column; 0x4b8718:i16 race table row 20 tax income %, the given column |
| Random | none |
| Calls | none |
| Called by | 0x4414c8 HomeSettlementSetup |
| Data | races.csv |
| Tests |  |

## What it does

Adds a signed amount (+20 advantage, -20 handicap) to one column of the working race table: rows 0 to 17 (the production, research, trade, art, unit-building and construction percentages) and row 20 (tax income %), each a 16-bit add that wraps.

## How it is used

Called by the home settlement setup 0x4414c8 for a computer player (player type 3 or more): with -20 when computer advantage bit 0x8 of 0x47fb5c is set, then with +20 when bit 0x1 of 0x47fb5d is set (both can apply and cancel out), passing the player number as the column.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                 ; 0x441497-0x44149a
i32 amount = argument 2     # +20 or -20 ; 0x44149b
i32 column = argument 1     # the race column; the only caller passes the player number ; 0x44149e
i32 row = 0                                                  ; 0x4414a1
while row <= 17 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4414b6-0x4414b9
{
    ptr row_start = 0x4b8600 + (row * 8 - row) * 2     # working race table row: 7 values of 2 bytes ; 0x4414a3-0x4414aa
    u16[row_start + column * 2] = trunc16(u16[row_start + column * 2] + trunc16(amount))  ; 0x4414b1
    row = row + 1                                            ; 0x4414b5
}
u16[0x4b8718 + column * 2] = trunc16(u16[0x4b8718 + column * 2] + trunc16(amount))     # row 20 tax income % ; 0x4414bb
frame pop ebx; pop ebp; ret 8                                ; 0x4414c3-0x4414c5
```
