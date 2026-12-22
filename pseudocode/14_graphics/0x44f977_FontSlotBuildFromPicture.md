# 0x44f977 FontSlotBuildFromPicture
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f977 |
| Name | FontSlotBuildFromPicture |
| Range | 0x44f977-0x44fa8b 276 sha256:0922033c84892ab6213fe77724a6d045d4f130bdce0ea53a570fb9e5b68044e0 |
| System | 14 |
| File | 14_graphics/0x44f977_FontSlotBuildFromPicture.md |
| Status | written |
| Build order | 0 |
| Tracker | 1767 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0x10; picture:ptr@[ebp+8] (font picture, 6 rows of 16 cells, 16 x cell width pixels across); cell_width:i32@[ebp+0xc]; cell_height:i32@[ebp+0x10]; slot:u32@[ebp+0x14] (font slot; only bit 0 is used, 0 or 1) |
| Returns | none |
| Reads | 0x57e170:ptr selected font picture; picture bytes |
| Writes | 0x57e174+0x190*slot:i32 slot cell width; 0x57e178+0x190*slot:i32 slot cell height; 0x57e17c+0x190*slot:i32 slot widths (96 32-bit widths, one per character 32 to 127); 0x57e2fc+0x190*slot:i32 slot line height; 0x57e300+0x190*slot:ptr slot picture; 0x4a1030:i32 selected font slot (set to -1) |
| Random | none |
| Calls | none |
| Called by | 0x43be88 SpriteSetGlobalAndFontsLoad |
| Data | fonts.json#bitmap_fonts.fonts |
| Tests |  |

## What it does

Fills a font slot from a font picture: cell size, picture, and for each of the 96 cells its width, the rightmost column holding a pixel (counted from 1) plus 1; then the space's width is overwritten with 2 x cell width / 3 and the line height is 4 x (the lowest pixel row holding a pixel in any cell) / 5, both signed divisions rounding toward zero. It does nothing when the picture is the selected font's picture (0x57e170); else it sets the selected slot to -1 so the next selection loads it.

## How it is used

Called twice at start-up by 0x43be88: slot 0 from group 6 frame 0 in 11 x 11 cells, slot 1 from group 7 frame 0 in 13 x 13 cells (UI U10.1 .104819).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi ; 0x44f977-0x44f97e
i32 cell_width = argument 2                                      ; 0x44f97f
i32 lowest_filled_row = 0     # the lowest pixel row that holds a pixel in any cell ; 0x44f982-0x44f984
u32 slot = argument 4 & 1     # written back into argument 4    ; 0x44f987
if argument 1 == u32[0x57e170] font_picture, return     # the selected font's picture: nothing is done; jumps to the frame exit ; 0x44f98b-0x44f994
u32[0x57e174 + slot * 0x190] slot_cell_width = cell_width     # slot * 0x32 * 8 ; 0x44f99a-0x44f99e
u32[0x57e178 + slot * 0x190] slot_cell_height = argument 3       ; 0x44f9a5-0x44f9ac
u32[0x57e300 + slot * 0x190] slot_picture = argument 1           ; 0x44f9b3-0x44f9ba
u32[0x4a1030] selected_font_slot = 0xffffffff     # -1: the next FontSelect loads its slot again ; 0x44f9c1
i32 cell_row = 0                                                 ; 0x44f9cb-0x44f9cd
i32 glyph = 0                                                    ; 0x44f9d0-0x44f9d2
while cell_row < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44fa4d-0x44fa51
    i32 cell_column = 0                                          ; 0x44f9d5-0x44f9d7
    while cell_column < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44fa44-0x44fa48
        ptr pixel = argument 1 + ((cell_row * cell_width) << 4) * argument 3 + cell_column * cell_width     # the cell's top-left pixel; products signed, lower 32 bits kept ; 0x44f9da-0x44f9f0
        i32 rightmost_filled_column = 0     # counted from 1     ; 0x44f9f2
        i32 pixel_row = 0                                        ; 0x44f9f4
        while pixel_row < argument 3 (signed)     # tested before the first pass and at the end of each pass ; 0x44f9f6-0x44f9f9, 0x44fa27-0x44fa2a
            i32 column = 1                                       ; 0x44f9fb
            while column <= cell_width (signed)     # tested before the first pass and at the end of each pass ; 0x44fa00-0x44fa02, 0x44fa19-0x44fa1b
                if u8[pixel] != 0                                ; 0x44fa04-0x44fa07
                    if rightmost_filled_column < column (signed), rightmost_filled_column = column ; 0x44fa09-0x44fa0d
                    if pixel_row > lowest_filled_row (signed), lowest_filled_row = pixel_row ; 0x44fa0f-0x44fa14
                end
                column = column + 1                              ; 0x44fa17
                pixel = pixel + 1                                ; 0x44fa18
            end
            pixel = pixel + ((cell_width << 4) - cell_width)     # on to the same cell in the next pixel row of the picture ; 0x44fa1d-0x44fa24
            pixel_row = pixel_row + 1                            ; 0x44fa26
        end
        u32[0x57e17c + slot * 0x190 + glyph * 4] slot_widths = rightmost_filled_column + 1 ; 0x44fa2c-0x44fa3b
        glyph = glyph + 1                                        ; 0x44fa3e
        cell_column = cell_column + 1                            ; 0x44fa41
    end
    cell_row = cell_row + 1                                      ; 0x44fa4a
end
u32[0x57e17c + slot * 0x190] = (cell_width + cell_width) / 3     # width 0, the space: 2/3 of the cell width; signed, rounds toward zero, quotient kept ; 0x44fa53-0x44fa63
u32[0x57e2fc + slot * 0x190] slot_line_height = (lowest_filled_row << 2) / 5     # 4/5 of the lowest filled row; signed, rounds toward zero, quotient kept ; 0x44fa6a-0x44fa7c
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10          ; 0x44fa83-0x44fa88
```
