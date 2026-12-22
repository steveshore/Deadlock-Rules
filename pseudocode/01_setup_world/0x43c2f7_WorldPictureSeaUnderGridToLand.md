# 0x43c2f7 WorldPictureSeaUnderGridToLand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43c2f7 |
| Name | WorldPictureSeaUnderGridToLand |
| Range | 0x43c2f7-0x43c39e 167 sha256:e82a72217c1faec0157d7c6d2bd426b6fb28e38682f951390e4df83dc58fe622 |
| System | 1 |
| File | 01_setup_world/0x43c2f7_WorldPictureSeaUnderGridToLand.md |
| Status | written |
| Build order | 0 |
| Tracker | 1291 |
| Rules | Formulas 3 (.50561) |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | none |
| Reads | territory+0x74:i8 marker cell number (index in the cell list); territory+0x80:ptr world cells of the territory (4 bytes each); world cell+0:i8 column x, +1:i8 row y; 0x4dd87c:ptr color map buffer (world picture pixels, one byte each); 0x4dd888:i32 world picture row width in bytes |
| Writes | 0x4dd87c buffer pixels under the territory's 6 x 6 grid: each sea pixel (byte & 0xf8 = 0x40) becomes (byte & 7) \| 0x30 |
| Random | none |
| Calls | none |
| Called by | 0x43c64d SquareValuesOfAllTerritoriesSetUp |
| Data | none |
| Tests |  |

## What it does

Turns every sea pixel under a territory's settlement grid to land: for squares 0 to 35 (column = number % 6, row = number / 6), each of the 5 x 5 pixels at (marker cell column x 32 + 5 x column, marker cell row x 32 + 5 x row) whose byte is 0x40 to 0x47 gets 0x30 to 0x37, the low 3 bits kept.

## How it is used

Called by 0x43c64d for a land territory whose first grid roll (0x43c563) gave fewer than 8 squares with at most 10 sea pixels, before the second roll, which then finds no water square (Formulas 3 .50561, section 19 .63529).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi    ; 0x43c2f7-0x43c2fe
ptr territory = argument 1                                       ; 0x43c2ff
i32 origin_x = sx8(i8[u32[territory + 0x80 + sx8(i8[territory + 0x74]) * 4] + 0]) << 5     # the marker cell's column x 32 pixels; local_0x4 ; 0x43c302-0x43c313
i32 origin_y = sx8(i8[u32[territory + 0x80 + sx8(i8[territory + 0x74]) * 4] + 1]) << 5     # the marker cell's row x 32 pixels; local_0x8 ; 0x43c316-0x43c328
i32 square_number = 0                                            ; 0x43c32b
while square_number < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43c391-0x43c394
{
    i32 column = sx16(trunc16(square_number % 6))     # signed remainder ; 0x43c32d-0x43c337
    i32 row = sx16(trunc16(square_number / 6))     # signed quotient, rounds toward zero ; 0x43c33a-0x43c344
    ptr pixel = u32[0x4dd87c] + (row * 5 + origin_y) * i32[0x4dd888] + origin_x + column * 5     # world picture buffer; the product signed, lower 32 bits kept ; 0x43c347-0x43c35f
    i32 pixel_row = 0                                            ; 0x43c361
    while pixel_row < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43c38b-0x43c38e
    {
        i32 pixel_column = 0                                     ; 0x43c363
        while pixel_column < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43c37a-0x43c37d
        {
            if (u8[pixel] & 0xf8) == 0x40     # a sea pixel: value 0x40 to 0x47 ; 0x43c365-0x43c370
            {
                u8[pixel] = (u8[pixel] & 7) | 0x30     # becomes land: value 0x30 to 0x37, the low 3 bits kept ; 0x43c372-0x43c375
            }
            pixel = pixel + 1                                    ; 0x43c378
            pixel_column = pixel_column + 1                      ; 0x43c379
        }
        pixel = pixel + i32[0x4dd888] - 5     # to the start of the next row of the 5 x 5 block ; 0x43c37f-0x43c388
        pixel_row = pixel_row + 1                                ; 0x43c38a
    }
    square_number = square_number + 1                            ; 0x43c390
}
frame pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4         ; 0x43c396-0x43c39b
```
