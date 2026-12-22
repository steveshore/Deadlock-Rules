# 0x43c29e WorldPictureSeaPixelsInSquareCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43c29e |
| Name | WorldPictureSeaPixelsInSquareCount |
| Range | 0x43c29e-0x43c2f7 89 sha256:016c4583be4342929a373ece2a360000a871cf4ca349a719faa85b66bf2aa60f |
| System | 1 |
| File | 01_setup_world/0x43c29e_WorldPictureSeaPixelsInSquareCount.md |
| Status | written |
| Build order | 0 |
| Tracker | 1290 |
| Rules | Formulas 3 (.50000) |
| Arguments | stdcall ret 0x10; origin_x:i32@[ebp+8] (pixel column of the marker block's top-left corner, block column x 32); origin_y:i32@[ebp+0xc] (pixel row of that corner, block row x 32); column:i32@[ebp+0x10] (square column 0 to 5); row:i32@[ebp+0x14] (square row 0 to 5) |
| Returns | i32@eax the count of sea pixels in the square's 5 x 5 pixels, 0 to 25 |
| Reads | 0x4dd87c:ptr color map buffer (world picture pixels, one byte each); 0x4dd888:i32 world picture row width in bytes |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x43c563 TerritorySquareKindsAndBonusesRoll |
| Data | none |
| Tests | T3-0x43c29e-01 |

## What it does

Counts the sea pixels (byte value 0x40 to 0x47, that is byte & 0xf8 = 0x40) in the 5 x 5 pixels of one settlement square on the world picture: the square at column, row of the 6 x 6 grid starts at pixel (origin_x + 5 x column, origin_y + 5 x row).

## How it is used

Called by the grid roll 0x43c563 once per square 0 to 35; a count above 10 makes the square water (kind 0xfff, Formulas 3 .50000).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x43c29e-0x43c2a2
# arguments: i32 origin_x = argument 1, i32 origin_y = argument 2 (the top-left pixel of the marker block), i32 column = argument 3, i32 row = argument 4 (the square, 0 to 5 each)
i32 sea_count = 0                                                ; 0x43c2a3
ptr pixel = u32[0x4dd87c] + (row * 5 + origin_y) * i32[0x4dd888] + origin_x + column * 5     # world picture buffer; row width in bytes; the product signed, lower 32 bits kept ; 0x43c2a5-0x43c2c3
i32 pixel_row = 0                                                ; 0x43c2c5
while pixel_row < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43c2ea-0x43c2ed
{
    i32 pixel_column = 0                                         ; 0x43c2c7
    while pixel_column < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43c2d9-0x43c2dc
    {
        if (u8[pixel] & 0xf8) == 0x40, sea_count = sea_count + 1     # a sea pixel: value 0x40 to 0x47 ; 0x43c2c9-0x43c2d6
        pixel = pixel + 1                                        ; 0x43c2d7
        pixel_column = pixel_column + 1                          ; 0x43c2d8
    }
    pixel = pixel + i32[0x4dd888] - 5     # to the start of the next row of the 5 x 5 block ; 0x43c2de-0x43c2e7
    pixel_row = pixel_row + 1                                    ; 0x43c2e9
}
return sea_count     # 0 to 25                                   ; 0x43c2ef
frame pop esi; pop ebx; pop ebp; ret 0x10                        ; 0x43c2f1-0x43c2f4
```
