# 0x4329c5 WorldMapViewIsometricCellBordersDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4329c5 |
| Name | WorldMapViewIsometricCellBordersDraw |
| Range | 0x4329c5-0x432b3a 373 sha256:3aeb3c978bd6e3407ef8d13fb943f448a571851a9029aa95f95a6cb7655e2640 |
| System | 13 |
| File | 13_interface/0x4329c5_WorldMapViewIsometricCellBordersDraw.md |
| Status | written |
| Build order | 2 |
| Tracker | 1079 |
| Rules | UI U4.3 |
| Arguments | stdcall ret 0x14; x:i32@[ebp+8] (screen column of the diamond's left corner); y:i32@[ebp+0xc] (screen row of the diamond's left corner); territory:ptr@[ebp+0x10] (the cell's territory record; not read); edges:i32@[ebp+0x14] (the cell's edge mask, world cell byte +4 sign-extended; only bits 4 and 8 of its low byte are tested); picture_offset:i32@[ebp+0x18] (offset of the cell's bottom pixel row, column 0, in the world picture) |
| Returns | none |
| Reads | 0x47faf8:u32 Change Borders setting (2 black lines, else darken); 0x4dd880:ptr world picture height bytes; 0x4dd888:i32 world picture row length in bytes; height bytes of the cell's bottom pixel row (columns 0 to 31) and of its right pixel column (column 31, rows 31 up to 0) |
| Writes | none directly (0x43a425 and 0x43a458 write the drawing surface pixels) |
| Random | none |
| Calls | 0x43a425 BoxLineBetweenPointsDrawInClipBox; 0x43a458 BoxLineBetweenPointsDarkenInClipBox |
| Called by | 0x432dfc WorldMapViewIsometricDraw |
| Data | none |
| Tests |  |

## What it does

Draws a cell's bottom and right border edges along the heights, 31 one-pixel-wide segments each, as black lines (0x43a425, palette 0) when Change Borders is 2 and else by darkening the pixels under each line (0x43a458, its color 0xff not used). With h the signed height byte and j = 0 to 30: edge bit 4 joins (x + j, y + j / 2 - h(bottom row, column j)) to (x + j + 1, y + j / 2 - h(bottom row, column j + 1)); edge bit 8 joins (x + 32 + j, y + 16 - j / 2 - h(j rows up, column 31)) to (x + 33 + j, y + 16 - j / 2 - h(j + 1 rows up, column 31)); each j / 2 is a signed division rounding toward zero.

## How it is used

Called by the isometric pass 0x432dfc (at 0x43308b) after the cell's diamond, only when Change Borders is not 0 and the cell's edge byte +4 is not 0, so the darken branch runs only for setting 1; the top and left edges and the corner bits are never drawn in this view (UI .206389).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x4329c5-0x4329cd
i32 y = argument 2     # screen row of the diamond's left corner ; 0x4329ce
i32 x = argument 1     # screen column of the diamond's left corner ; 0x4329d1
# argument 3 (the territory) is not read
if (u8 argument 4 & 4) != 0     # edge bit 4: the bottom edge, along the cell's bottom pixel row ; 0x4329d4-0x4329d8
    i32 step = 0                                                 ; 0x4329de
    while step < 0x1f (signed)     # tested at the end of each pass; the first pass always runs; 31 segments, step 0 to 30 ; 0x432a6a-0x432a6d
        ptr height_here = argument 5 + step + u32[0x4dd880]     # world picture height bytes + picture offset (the cell's bottom row) + step ; 0x4329e0-0x4329e5
        ptr height_next = height_here + 1     # kept in [ebp-4]  ; 0x4329eb-0x4329ee
        if u32[0x47faf8] == 2     # Change Borders setting 2: black lines ; 0x4329f1-0x4329f8
            # each step / 2 below is a signed division by 2 that rounds toward zero (sar, then adc 0 only when the result is negative)
            BoxLineBetweenPointsDrawInClipBox 0x43a425(x + step, step / 2 + y - sx8(i8[height_here]), x + step + 1, step / 2 + y - sx8(i8[height_next]), 0)     # palette 0 ; 0x4329fa-0x432a2f
        else
            BoxLineBetweenPointsDarkenInClipBox 0x43a458(x + step, step / 2 + y - sx8(i8[height_here]), x + step + 1, step / 2 + y - sx8(i8[height_next]), 0xff)     # any other setting (the caller passes only 1): darkens under the line; the 0xff is not used ; 0x432a31-0x432a64
        end
        step = step + 1                                          ; 0x432a69
    end
end
if (u8 argument 4 & 8) != 0     # edge bit 8: the right edge, along the cell's right pixel column ; 0x432a73-0x432a77
    step = 0                                                     ; 0x432a7d
    while step < 0x1f (signed)     # tested at the end of each pass; the first pass always runs; 31 segments, step 0 to 30 ; 0x432b28-0x432b2b
        height_here = argument 5 + 0x1f - step * i32[0x4dd888] + u32[0x4dd880]     # column 31 of the pixel row step rows above the bottom row (row length 0x4dd888; the product signed, lower 32 bits kept) ; 0x432a7f-0x432a90
        height_next = height_here - i32[0x4dd888]     # one picture row higher; kept in [ebp-8] ; 0x432a96-0x432a9e
        if u32[0x47faf8] == 2     # Change Borders setting 2: black lines ; 0x432aa1-0x432aa8
            # each step / 2 below is a signed division by 2 that rounds toward zero (sar, then adc 0 only when the result is negative)
            BoxLineBetweenPointsDrawInClipBox 0x43a425(x + step + 0x20, y + 0x10 - step / 2 - sx8(i8[height_here]), x + step + 0x21, y + 0x10 - step / 2 - sx8(i8[height_next]), 0)     # palette 0 ; 0x432aaa-0x432ae6
        else
            BoxLineBetweenPointsDarkenInClipBox 0x43a458(x + step + 0x20, y + 0x10 - step / 2 - sx8(i8[height_here]), x + step + 0x21, y + 0x10 - step / 2 - sx8(i8[height_next]), 0xff)     # darkens under the line; the 0xff is not used ; 0x432ae8-0x432b22
        end
        step = step + 1                                          ; 0x432b27
    end
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0x14 ; 0x432b31-0x432b37
```
