# 0x432064 WorldMapViewIsometricCellDiamondDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x432064 |
| Name | WorldMapViewIsometricCellDiamondDraw |
| Range | 0x432064-0x43235c 760 sha256:0bfdb31bc20aee77b83b69ac6f2799022440ccf8e65190a8c02e5b785db09522 |
| System | 13 |
| File | 13_interface/0x432064_WorldMapViewIsometricCellDiamondDraw.md |
| Status | written |
| Build order | 0 |
| Tracker | 1072 |
| Rules | UI U4.3 |
| Arguments | stdcall ret 0x10; x:i32@[ebp+0x8] (screen column of the diamond's left corner, the first pixel of the cell's bottom picture row; changed in place, +1 per picture row); y:i32@[ebp+0xc] (screen row of that pixel's foot; changed in place, -1 after each odd picture row); color_row:ptr@[ebp+0x10] (byte of the color map 0x4dd87c at the cell's bottom-left picture pixel; changed in place, minus the world picture row length per picture row); height_row:ptr@[ebp+0x14] (byte of the height bytes 0x4dd880 at the same offset; changed in place the same way) |
| Returns | none |
| Reads | 0x4d1e58:i32 column clip box left (a pixel column left of it is skipped); 0x4d1e5c:i32 column clip box top (a column is cut to start no higher than it); 0x4d1e60:i32 column clip box right (a pixel column at or right of it is skipped); 0x575468:i32 column top table (one entry per screen column, indexed by x: the highest row that column already holds); 0x4d2d70:ptr current surface row table (32-bit byte offsets of the rows from the pixels); 0x4d2d6c:ptr current surface pixels; 0x4d2d7c:i32 current surface row step (bytes from one row to the next); 0x4dd888:i32 world picture row length in bytes; color map bytes (u8, through color_row, 32 per picture row); height bytes (i8, read signed, through height_row, 32 per picture row) |
| Writes | 0x575468:i32 column top table entry of each pixel column drawn (set to the column's top row); current surface pixels (each row of each column drawn, through 0x4d2d70 and 0x4d2d6c) |
| Random | none |
| Calls | none |
| Called by | 0x432dfc WorldMapViewIsometricDraw |
| Data | none |
| Tests | T3-0x432064-01 |

## What it does

Draws one world cell's 32 x 32 picture as a 64 x 32 diamond of one-pixel height columns on the current surface, the cell's bottom picture row first: an even row (counted from the bottom) is a lone pixel, 15 pairs and a lone pixel, an odd row 16 pairs, each pixel one column right of the one before and the pixels stepping one row down after the lone first pixel and after each pair; each next row starts one column further right and, after each odd row, one row higher. Each pixel's column fills rows foot - height to foot (the height byte read signed, so 128 to 255 draws nothing), is cut to end on the row above the screen column's top (0x575468) and cut at the column clip box top, is skipped left of the column clip box left or at or right of the column clip box right, draws exactly the rows left (never the two extra rows of 0x454d8d) and sets the column top to its top row.

## How it is used

Called by the isometric pass 0x432dfc for a cell whose territory is neither selected nor marked and which has no road links, with x, y the diamond's left corner and both picture pointers at the same offset of the cell's bottom-left picture pixel.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x34; push ebx; push esi; push edi ; 0x432064-0x43206c
// x, y, color_row and height_row are the four argument slots (arguments 1 to 4), and the routine changes them in place
i32 row = 0     # picture row drawn, 0 = the cell's bottom row (picture row 31) ; 0x43206d-0x43206f
while row < 0x20 (signed)     # tested at the end of each pass; the first pass always runs ; 0x432349-0x43234d
    ptr height_pointer = height_row     # argument 4, height bytes 0x4dd880 ; 0x432072
    ptr color_pointer = color_row     # argument 3, color map 0x4dd87c ; 0x432075-0x432078
    i32 pixel_x = x     # argument 1 ; 0x43207b
    i32 pixel_y = y     # argument 2, the foot row of the row's first pixel ; 0x43207e
    if (u8 row & 1) == 0     # even row: a lone pixel first ; 0x432081-0x432085
        i32 pair_count = 0x1e     # 30 ; 0x43208b
        if pixel_x >= i32[0x4d1e58] column clip box left (signed) and pixel_x < i32[0x4d1e60] column clip box right (signed) ; 0x432092-0x4320a4
            i32 rows_left = sx8(i8[height_pointer])     # the height, read signed ; 0x4320aa
            i32 top_row = pixel_y - rows_left     # the column fills top_row to pixel_y ; 0x4320ad-0x4320b1
            if pixel_y >= i32[0x575468 + pixel_x * 4] column top (signed)     # foot at or below what the screen column holds ; 0x4320b4-0x4320bb
                rows_left = rows_left - (pixel_y - i32[0x575468 + pixel_x * 4] + 1)     # end on the row above the column top ; 0x4320bd-0x4320c7
            end
            if top_row < i32[0x4d1e5c] column clip box top (signed) ; 0x4320c9-0x4320d2
                rows_left = rows_left - (i32[0x4d1e5c] - top_row) ; 0x4320d4-0x4320dd
                top_row = i32[0x4d1e5c] ; 0x4320df-0x4320e5
            end
            if rows_left >= 0 (signed) ; 0x4320e8-0x4320ea
                i32[0x575468 + pixel_x * 4] = top_row ; 0x4320ec-0x4320ef
                ptr destination = i32[u32[0x4d2d70] current surface row table + top_row * 4] + u32[0x4d2d6c] current surface pixels + pixel_x ; 0x4320f6-0x43210a
                u8 color = u8[color_pointer] ; 0x43210d-0x432112
                while rows_left >= 0 (signed)     # tested before each pass: rows_left + 1 passes ; 0x432115, 0x43212a, 0x43212f-0x432131
                    rows_left = rows_left - 1     # lowered with every test, the last one too; not read after the loop ; 0x43212c
                    u8[destination] = color ; 0x432117-0x43211f
                    destination = destination + i32[0x4d2d7c] current surface row step ; 0x432121-0x432127
                end
            end
        end
        pixel_x = pixel_x + 1; pixel_y = pixel_y + 1; height_pointer = height_pointer + 1; color_pointer = color_pointer + 1     # then jumps past the else ; 0x432133-0x432139
    else
        pair_count = 0x20     # 32 ; 0x43213b
    end
    i32 pair = 0 ; 0x432142-0x432144
    pair_count = pair_count >> 1 (signed; 30 gives 15, 32 gives 16, no rounding) ; 0x432147
    while pair < pair_count (signed)     # tested before the first pass (0x43214a-0x432150) and after each pass (0x4322a6-0x4322ac) ; 0x43214a-0x432150, 0x4322a6-0x4322ac
        // first pixel of the pair: same foot row as the pixel before
        if pixel_x >= i32[0x4d1e58] (signed) and pixel_x < i32[0x4d1e60] (signed) ; 0x432156-0x432168
            rows_left = sx8(i8[height_pointer]) ; 0x43216e
            top_row = pixel_y - rows_left ; 0x432171-0x432175
            if pixel_y >= i32[0x575468 + pixel_x * 4] (signed) ; 0x432178-0x43217f
                rows_left = rows_left - (pixel_y - i32[0x575468 + pixel_x * 4] + 1) ; 0x432181-0x43218b
            end
            if top_row < i32[0x4d1e5c] (signed) ; 0x43218d-0x432196
                rows_left = rows_left - (i32[0x4d1e5c] - top_row) ; 0x432198-0x4321a1
                top_row = i32[0x4d1e5c] ; 0x4321a3-0x4321a9
            end
            if rows_left >= 0 (signed) ; 0x4321ac-0x4321ae
                i32[0x575468 + pixel_x * 4] = top_row ; 0x4321b0-0x4321b3
                destination = i32[u32[0x4d2d70] + top_row * 4] + u32[0x4d2d6c] + pixel_x ; 0x4321ba-0x4321ce
                color = u8[color_pointer] ; 0x4321d1-0x4321d6
                while rows_left >= 0 (signed)     # tested before each pass: rows_left + 1 passes ; 0x4321d9, 0x4321ee, 0x4321f3-0x4321f5
                    rows_left = rows_left - 1     # lowered with every test, the last one too; not read after the loop ; 0x4321f0
                    u8[destination] = color ; 0x4321db-0x4321e3
                    destination = destination + i32[0x4d2d7c] ; 0x4321e5-0x4321eb
                end
            end
        end
        pixel_x = pixel_x + 1; height_pointer = height_pointer + 1; color_pointer = color_pointer + 1     # pixel_y stays ; 0x4321f7-0x4321f9
        // second pixel of the pair: same foot row, then one row down
        if pixel_x >= i32[0x4d1e58] (signed) and pixel_x < i32[0x4d1e60] (signed) ; 0x4321fc-0x43220e
            rows_left = sx8(i8[height_pointer]) ; 0x432214
            top_row = pixel_y - rows_left ; 0x432217-0x43221b
            if pixel_y >= i32[0x575468 + pixel_x * 4] (signed) ; 0x43221e-0x432225
                rows_left = rows_left - (pixel_y - i32[0x575468 + pixel_x * 4] + 1) ; 0x432227-0x432231
            end
            if top_row < i32[0x4d1e5c] (signed) ; 0x432233-0x43223c
                rows_left = rows_left - (i32[0x4d1e5c] - top_row) ; 0x43223e-0x432247
                top_row = i32[0x4d1e5c] ; 0x432249-0x43224f
            end
            if rows_left >= 0 (signed) ; 0x432252-0x432254
                i32[0x575468 + pixel_x * 4] = top_row ; 0x432256-0x432259
                destination = i32[u32[0x4d2d70] + top_row * 4] + u32[0x4d2d6c] + pixel_x ; 0x432260-0x432274
                color = u8[color_pointer] ; 0x432277-0x43227c
                while rows_left >= 0 (signed)     # tested before each pass: rows_left + 1 passes ; 0x43227f, 0x432294, 0x432299-0x43229b
                    rows_left = rows_left - 1     # lowered with every test, the last one too; not read after the loop ; 0x432296
                    u8[destination] = color ; 0x432281-0x432289
                    destination = destination + i32[0x4d2d7c] ; 0x43228b-0x432291
                end
            end
        end
        pixel_x = pixel_x + 1; pixel_y = pixel_y + 1; height_pointer = height_pointer + 1; color_pointer = color_pointer + 1 ; 0x43229d-0x4322a0
        pair = pair + 1 ; 0x4322a3
    end
    if (u8 row & 1) == 0     # even row: a lone last pixel, one row below the last pair ; 0x4322b2-0x4322b6
        if pixel_x >= i32[0x4d1e58] (signed) and pixel_x < i32[0x4d1e60] (signed) ; 0x4322b8-0x4322c6
            rows_left = sx8(i8[height_pointer]) ; 0x4322c8
            top_row = pixel_y - rows_left ; 0x4322cb-0x4322cd
            if pixel_y >= i32[0x575468 + pixel_x * 4] (signed) ; 0x4322cf-0x4322d6
                rows_left = rows_left - (pixel_y - i32[0x575468 + pixel_x * 4] + 1)     # pixel_y is not needed after this ; 0x4322d8-0x4322e0
            end
            if top_row < i32[0x4d1e5c] (signed) ; 0x4322e2-0x4322e8
                rows_left = rows_left - (i32[0x4d1e5c] - top_row) ; 0x4322ea-0x4322f2
                top_row = i32[0x4d1e5c] ; 0x4322f4
            end
            if rows_left >= 0 (signed) ; 0x4322fa-0x4322fc
                i32[0x575468 + pixel_x * 4] = top_row ; 0x4322fe
                destination = i32[u32[0x4d2d70] + top_row * 4] + u32[0x4d2d6c] + pixel_x ; 0x432305-0x432314
                color = u8[color_pointer] ; 0x432316-0x432319
                while rows_left >= 0 (signed)     # tested before each pass: rows_left + 1 passes; on exit 0x43232e jumps past the else ; 0x43231b, 0x432325, 0x43232a-0x43232e
                    rows_left = rows_left - 1     # lowered with every test, the last one too; not read after the loop ; 0x432327
                    u8[destination] = color ; 0x43231d
                    destination = destination + i32[0x4d2d7c] ; 0x43231f
                end
            end
        end
    else
        y = y - 1     # after an odd row the next row starts one row higher ; 0x432330
    end
    x = x + 1     # each next row starts one column further right ; 0x432333
    height_row = height_row - i32[0x4dd888] world picture row length in bytes     # one picture row up ; 0x432336-0x43233b
    color_row = color_row - i32[0x4dd888] ; 0x43233e-0x432343
    row = row + 1 ; 0x432346
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x432353-0x432359
```
