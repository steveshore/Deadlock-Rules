# 0x44f783 FontGlyphDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f783 |
| Name | FontGlyphDraw |
| Range | 0x44f783-0x44f898 277 sha256:47f1a4612be97227c73b46e1036e3bc7eda0a7ac8ec48a0347c0f774549f47bc |
| System | 14 |
| File | 14_graphics/0x44f783_FontGlyphDraw.md |
| Status | written |
| Build order | 0 |
| Tracker | 1761 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0x10; x:i32@[ebp+8] (left edge on the current surface); y:i32@[ebp+0xc] (top edge); glyph:i32@[ebp+0x10] (character code - 32, cell 0 to 95 of the selected font); color:u8@[ebp+0x14] (palette entry for the glyph's 0xff pixels) |
| Returns | none |
| Reads | 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row offset table (32-bit offset per row); 0x4d2d74:i32 current surface width; 0x4d2d78:i32 current surface height; 0x4d2d7c:i32 current surface row step in bytes; 0x4dce9c:i32 drawing clip box left; 0x4dcea0:i32 drawing clip box top; 0x4dcea4:i32 drawing clip box right; 0x4dcea8:i32 drawing clip box bottom; 0x4a1034:i32 selected font cell width; 0x4a1038:i32 selected font cell height; 0x57e168:ptr selected font widths (96 32-bit widths); 0x57e170:ptr selected font picture (6 rows of 16 cells); font picture bytes |
| Writes | current surface pixels (the glyph's pixels that are not 0) |
| Random | none |
| Calls | none |
| Called by | 0x44faf7 TextDraw |
| Data | fonts.json#bitmap_fonts.fonts |
| Tests |  |

## What it does

Draws one glyph of the selected font at (x, y) on the current surface: the first width columns of the glyph's cell, every row of the cell; pixel 0 is skipped, 0xff is drawn in the given color and any other value as stored. It draws nothing when the surface has no pixels or a width or height of 0; a row is drawn only when y is not above the drawing clip box top and the row is above the drawing clip box bottom, and a pixel only when x itself (not x plus the column) is not left of the drawing clip box left and is left of the drawing clip box right minus 1.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi; push edi ; 0x44f783-0x44f78b
i32 glyph = argument 3     # character code - 32: the cell number in the font picture, 0 to 95 ; 0x44f78c
i32 x = argument 1     # left edge on the current surface; argument 2 is the top edge y ; 0x44f78f
if u32[0x4d2d6c] surface_pixels == 0, return     # jumps to the frame exit ; 0x44f792-0x44f799
if u32[0x4d2d74] surface_width == 0, return                      ; 0x44f79f-0x44f7a6
if u32[0x4d2d78] surface_height == 0, return                     ; 0x44f7ac-0x44f7b3
i32 cell_column = glyph % 16     # signed remainder, takes the sign of glyph ; 0x44f7b9-0x44f7c7
i32 cell_row = glyph >> 4     # signed, rounds toward minus infinity ; 0x44f7c8-0x44f7ca
i32 picture_row_step = u32[0x4a1034] font_cell_width << 4     # 16 cells side by side in the picture; wraps ; 0x44f7cd-0x44f7d6
ptr source_row = cell_column * u32[0x4a1034] + u32[0x57e170] font_picture + cell_row * u32[0x4a1038] font_cell_height * picture_row_step     # products signed, lower 32 bits kept ; 0x44f7d9-0x44f7f3
ptr destination_row = u32[u32[0x4d2d70] surface_row_offsets + argument 2 * 4] + u32[0x4d2d6c] + x     # the surface row of y ; 0x44f7f6-0x44f80a
i32 glyph_width = u32[u32[0x57e168] font_widths + glyph * 4]     # the glyph's width in pixels ; 0x44f80d-0x44f816
i32 row = 0                                                      ; 0x44f819-0x44f81b
while row < u32[0x4a1038] (signed)     # tested before each pass: the jump at 0x44f81e goes to the test first ; 0x44f81e, 0x44f884-0x44f88d
    ptr source = source_row                                      ; 0x44f820
    ptr destination = destination_row                            ; 0x44f823
    if argument 2 >= u32[0x4dcea0] clip_top (signed) and argument 2 + row < u32[0x4dcea8] clip_bottom (signed)     # the glyph's own y against the top, the row's y against the bottom ; 0x44f826-0x44f83d
        i32 column = 0                                           ; 0x44f83f
        while column < glyph_width (signed)     # tested before the first pass and at the end of each pass ; 0x44f841-0x44f844, 0x44f86e-0x44f871
            if x >= u32[0x4dce9c] clip_left (signed) and x < u32[0x4dcea4] clip_right - 1 (signed)     # x itself, not x + column ; 0x44f846-0x44f856
                u8 pixel = u8[source]                            ; 0x44f858
                if pixel != 0     # 0 is transparent             ; 0x44f85a-0x44f85c
                    if pixel == 0xff                             ; 0x44f85e-0x44f860
                        u8[destination] = u8 argument 4     # the text color ; 0x44f862-0x44f867
                    else
                        u8[destination] = pixel     # any other value is drawn as stored ; 0x44f869
                    end
                end
            end
            source = source + 1                                  ; 0x44f86b
            destination = destination + 1                        ; 0x44f86c
            column = column + 1                                  ; 0x44f86d
        end
    end
    source_row = source_row + picture_row_step                   ; 0x44f873-0x44f876
    destination_row = destination_row + u32[0x4d2d7c] surface_row_step ; 0x44f879-0x44f87e
    row = row + 1                                                ; 0x44f881
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x44f88f-0x44f895
```
