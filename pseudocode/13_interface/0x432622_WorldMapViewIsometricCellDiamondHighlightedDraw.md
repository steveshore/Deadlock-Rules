# 0x432622 WorldMapViewIsometricCellDiamondHighlightedDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x432622 |
| Name | WorldMapViewIsometricCellDiamondHighlightedDraw |
| Range | 0x432622-0x4327ad 395 sha256:a2146a9503c67d09266b0fb2fdd3786878cdd544f205def14d5d20224830e314 |
| System | 13 |
| File | 13_interface/0x432622_WorldMapViewIsometricCellDiamondHighlightedDraw.md |
| Status | written |
| Build order | 1 |
| Tracker | 1077 |
| Rules | UI U4.3 |
| Arguments | stdcall ret 0x14; x:i32@[ebp+8] (screen column of the diamond's left corner; moved one right per picture row); y:i32@[ebp+0xc] (screen row of the diamond's left corner; moved one up after each odd picture row); color_row:ptr@[ebp+0x10] (color bytes of the cell's bottom pixel row in the world picture, buffer 0x4dd87c; moved one picture row up per row); height_row:ptr@[ebp+0x14] (height bytes of the same row, buffer 0x4dd880; moved one picture row up per row); shades_added:i32@[ebp+0x18] (shades added to each picture pixel, at most shade 7; the caller passes 2) |
| Returns | none |
| Reads | 0x4dd888:i32 world picture row length in bytes; color bytes at color_row and height bytes at height_row, one picture row up per diamond row |
| Writes | none directly (0x454d8d writes the drawing surface pixels and the column top table 0x575468) |
| Random | none |
| Calls | 0x454d8d ScreenHeightColumnDrawAboveColumnTop |
| Called by | 0x432dfc WorldMapViewIsometricDraw |
| Data | none |
| Tests | T3-0x432622-01 |

## What it does

Draws one 32 x 32 world picture cell as a 64 x 32 height-column diamond with its left corner at (x, y) for a selected or marked territory: each picture pixel keeps its color ramp (byte & 0xf8) and gets the shade (byte & 7) + shades_added, held to 7 by a signed test, and rises by its signed height byte through 0x454d8d. The cell is walked from its bottom pixel row up, 32 rows of 32 pixels: an even row is one single pixel, 15 pairs and one single pixel, its pixel j drawn at row y + (j + 1) / 2 rounded down; an odd row is 16 pairs, pixel j at row y + j / 2 rounded down; each pixel is one screen column further right, each next row starts one column further right and, after an odd row, one screen row higher.

## How it is used

Called by the isometric pass 0x432dfc (at 0x433026, with 2) for a cell without road links (+6 is 0) whose territory is selected or marked in a picker (+0x1c bits 0 or 1); the road twin is 0x4327ad and the plain one 0x432064.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x30; push ebx; push esi; push edi ; 0x432622-0x43262a
i32 row = 0     # pixel row of the cell, from its bottom row up   ; 0x43262b-0x43262d
while row < 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43279a-0x43279e
    ptr height = argument 4     # height bytes of this picture row (0x4dd880 buffer) ; 0x432630
    ptr color = argument 3     # color bytes of this picture row (0x4dd87c buffer) ; 0x432633
    i32 column_x = argument 1                                    ; 0x432636
    i32 column_y = argument 2     # kept in [ebp-0xc]            ; 0x432639-0x43263c
    if (u8 row & 1) == 0     # even row: one single pixel first  ; 0x43263f-0x432643
        i32 pixel = zx8(u8[color]) & 0xf8     # the color ramp; the bits above the byte are cleared by the mask ; 0x432645-0x432647
        i32 shade = (zx8(u8[color]) & 7) + argument 5     # argument 5: shades to add (2 from the caller); the 7 is kept in [ebp-0x14], the sum in [ebp-0x18] ; 0x43264c-0x43265b
        if shade >= 7 (signed), shade = 7     # picked through the address of the smaller local ; 0x43265e-0x43266b
        pixel = pixel | shade                                    ; 0x43266e
        color = color + 1                                        ; 0x432670
        ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, column_y, sx8(i8[height]), pixel)     # the three steps on the next line are made while the arguments are pushed ; 0x432671-0x432684
        height = height + 1; column_y = column_y + 1; column_x = column_x + 1 ; 0x432671-0x432684
        i32 pair_count = 0x1e                                    ; 0x432689-0x432690
    else
        pair_count = 0x20                                        ; 0x432692
    end
    pair_count = pair_count >> 1     # signed; 15 pairs on an even row, 16 on an odd row ; 0x432699
    i32 pair = 0     # kept in [ebp-4]                           ; 0x43269c-0x43269e
    while pair < pair_count (signed)                             ; 0x4326a1-0x4326a7
        # first pixel of the pair: same screen row as the one before
        pixel = zx8(u8[color]) & 0xf8                            ; 0x4326ad-0x4326af
        shade = (zx8(u8[color]) & 7) + argument 5     # the 7 in [ebp-0x1c], the sum in [ebp-0x20] ; 0x4326b4-0x4326c3
        if shade >= 7 (signed), shade = 7                        ; 0x4326c6-0x4326d3
        pixel = pixel | shade                                    ; 0x4326d6
        color = color + 1                                        ; 0x4326d8
        ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, column_y, sx8(i8[height]), pixel)     # the two steps on the next line are made while the arguments are pushed ; 0x4326d9-0x4326e8
        height = height + 1; column_x = column_x + 1     # column_y stays ; 0x4326d9-0x4326e8
        # second pixel of the pair: then one screen row down
        pixel = zx8(u8[color]) & 0xf8                            ; 0x4326ed-0x4326ef
        shade = (zx8(u8[color]) & 7) + argument 5     # the 7 in [ebp-0x24], the sum in [ebp-0x28] ; 0x4326f4-0x432703
        if shade >= 7 (signed), shade = 7                        ; 0x432706-0x432713
        pixel = pixel | shade                                    ; 0x432716
        color = color + 1                                        ; 0x432718
        ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, column_y, sx8(i8[height]), pixel)     # the three steps on the next line are made while the arguments are pushed ; 0x432719-0x43272c
        height = height + 1; column_y = column_y + 1; column_x = column_x + 1 ; 0x432719-0x43272c
        pair = pair + 1     # tested again at the top            ; 0x432731-0x43273a
    end
    if (u8 row & 1) == 0     # even row: one single pixel last   ; 0x432740-0x432744
        pixel = zx8(u8[color]) & 0xf8                            ; 0x432746-0x432748
        shade = (zx8(u8[color]) & 7) + argument 5     # the 7 in [ebp-0x2c], the sum in [ebp-0x30] ; 0x43274d-0x43275c
        if shade >= 7 (signed), shade = 7                        ; 0x43275f-0x43276c
        pixel = pixel | shade                                    ; 0x43276f
        ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, column_y, sx8(i8[height]), pixel)     # no counter moves after the last pixel ; 0x432771-0x43277f
    else
        argument 2 = argument 2 - 1     # odd row: the next row starts one screen row higher ; 0x432781
    end
    argument 1 = argument 1 + 1     # each next row starts one screen column further right ; 0x432784
    argument 4 = argument 4 - u32[0x4dd888]     # height row one picture row up (world picture row length) ; 0x432787-0x43278c
    argument 3 = argument 3 - u32[0x4dd888]     # color row one picture row up ; 0x43278f-0x432794
    row = row + 1                                                ; 0x432797
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14 ; 0x4327a4-0x4327aa
```
