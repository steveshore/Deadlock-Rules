# 0x449bd3 SettlementPictureGroundMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x449bd3 |
| Name | SettlementPictureGroundMake |
| Range | 0x449bd3-0x449e13 576 sha256:15c2bbbd00258fbfdc905bc0b78f94c2193a9f89329dd5b0fcf5eb3a5ce1fc06 |
| System | 14 |
| File | 14_graphics/0x449bd3_SettlementPictureGroundMake.md |
| Status | written |
| Build order | 5 |
| Tracker | 1632 |
| Rules | UI U9.2 + F37.10 |
| Arguments | cdecl, no arguments |
| Returns | none (eax is left changed) |
| Reads | 0x480a70:ptr settlement picture buffer (one byte per pixel, rows of 0x577f74 bytes; 0 none); 0x47fad8:i32 Settlement Detail (0 No Detail, 1 Really Low, 2 Low, 3 Medium, 4 High; default 4, F37.10 .409912); 0x577f74:i32 settlement picture width (row length in bytes); 0x577f78:i32 settlement picture height; 0x577f6c:i32 grid origin X0; 0x577f70:i32 grid origin Y0; 0x577f7c:ptr territory of the settlement view (+ 0x21 i8 terrain; read at No Detail only, not tested for 0); 0x480c50:u32 No Detail ground color by terrain (32-bit entries, only the low byte of entry \| 3 is used); 0x480a68:i32 world cell column of the view; 0x480a6c:i32 world cell row of the view; 0x4dd884:i32 world picture height in pixels; 0x4dd888:i32 world picture row width in bytes |
| Writes | the settlement picture at 0x480a70 (filled by 0x45f34c, then drawn by 0x448f8b, 0x4496e9 and 0x4497d7 on the current surface, which the caller 0x44aed7 has made this picture through 0x449a6a); local arrays: window heights [ebp-0x320] (49 x 32-bit), window colors [ebp-0x25c] (49 bytes), patch colors [ebp-0x228] (100 bytes), patch heights [ebp-0x1c4] (100 x 32-bit); through callees: column top table 0x575468 (0x448f48, 0x448f8b), noise table 0x577c68 and noise index 0x577f68 (0x448f63, 0x449506, 0x4496e9) |
| Random | none |
| Calls | 0x45f34c; 0x448f48 ScreenColumnTopTableFill; 0x448f63 SettlementPictureGroundNoiseTableFill; 0x449b51 SettlementViewPicturePointToSquare; 0x449ad8 SettlementViewSquareToPicturePoint; 0x44e7fa SoundTick; 0x4490a7 SettlementPictureGroundWindowPixelsRead; 0x44916e SettlementPictureGroundPatchHeightsMake; 0x449506 SettlementPictureGroundPatchColorsMake; 0x448f8b SettlementPictureGroundPatchDraw; 0x4496e9 SettlementPictureGroundShadesSmooth; 0x4497d7 SettlementPictureGroundRampEdgesClean |
| Called by | 0x44aed7 SettlementPictureMake |
| Data | none |
| Tests | T3-0x449bd3-01 |

## What it does

Makes the ground picture of the settlement or battle view from the world picture at the Settlement Detail level (spec F37.10 .409912, UI U9.2 .122425): at No Detail it fills the whole picture with the low byte of the terrain's color 0x480c50 | 3 and stops; otherwise it clears the picture to 0, sets the column top table to the picture height (0x448f48), fills the noise table (0x448f63), then walks the rows of squares from the one under the picture's bottom-left corner (0x449b51, 0x449ad8) upwards, 25 pixels a row, and along each row to the right, 100 pixels a square, drawing for each square whose 7 x 7 window lies in the limits the 5 x 5 world pixels as 10 x 10 patches (0x4490a7, 0x44916e, 0x449506, 0x448f8b), pixel row 4 to 0 and in each pixel column 4 to 0; last it smooths the shades at Medium and High (0x4496e9) and cleans the ramp edges at High (0x4497d7).

## How it is used

Called only by 0x44aed7 (from the settlement view opening 0x44b0d5 and the battle field 0x44b346) after 0x449a6a has selected the settlement picture as the drawing surface and set the column clip box 0x4d1e58-0x4d1e64, which the column draws 0x454d8d of the patches use, to the whole picture (0, 0, width, height; 0x449ab4-0x449ad1; UI .83271). Draw order (first generator 0x440696 only, all through callees; the routine has no draw site of its own): at No Detail none; otherwise first the 192 draws of 0x448f63, then in each row pass of the walk whose pass number (from 1) is a multiple of 4, before that row's squares, SoundTick 0x44e7fa may draw once through 0x44f5a3 (0x4490a7, 0x44916e, 0x449506, 0x448f8b, 0x449b51, 0x449ad8, 0x448f48 and 0x45f34c draw nothing); then at Medium and High the draws of 0x4496e9 (one per row, rows 1 to height - 2, with its own SoundTick calls before rows 256, 512, ...); then at High only the SoundTick draws 0x4497d7 may make (rows 1, 257, 513, ...).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x320; push ebx; push esi; push edi     # locals: window heights [ebp-0x320] (49 x 32-bit), window colors [ebp-0x25c] (49 bytes), patch colors [ebp-0x228] (100 bytes), patch heights [ebp-0x1c4] (100 x 32-bit) ; 0x449bd3-0x449bde
if u32[0x480a70] settlement_picture == 0, return     # no settlement picture buffer: nothing is made ; 0x449bdf-0x449be6
i32 detail = i32[0x47fad8]     # Settlement Detail, 0 No Detail to 4 High ; 0x449bec
if detail == 0                                                   ; 0x449bf2-0x449bf4
{
    # No Detail: one flat color for the whole picture
    i32 byte_count = lower32(i32[0x577f74] picture_width * i32[0x577f78] picture_height)     # signed product, lower 32 bits kept ; 0x449bf6-0x449c01
    ptr territory = u32[0x577f7c]     # territory of the settlement view (not tested for 0 here) ; 0x449c02
    i32 terrain = sx8(i8[territory + 0x21])                      ; 0x449c07
    u32 fill = u32[0x480c50 + terrain * 4] | 3     # No Detail color of the terrain, shade bits 0 and 1 set; only its low byte is used ; 0x449c0b-0x449c15
    call 0x45f34c(u32[0x480a70], fill, byte_count)     # fill byte_count bytes of the picture with the low byte of fill; cdecl, 3 arguments removed by the caller ; 0x449c16-0x449c21
    return                                                       ; 0x449c24
}
i32 byte_count = lower32(i32[0x577f74] * i32[0x577f78])     # signed product, lower 32 bits kept ; 0x449c29-0x449c34
call 0x45f34c(u32[0x480a70], 0, byte_count)     # clear the picture to palette index 0; cdecl, 3 arguments removed by the caller ; 0x449c35-0x449c42
ScreenColumnTopTableFill 0x448f48(i32[0x577f78])     # every screen column starts empty, its top at the picture height ; 0x449c45-0x449c4b
SettlementPictureGroundNoiseTableFill 0x448f63()     # 192 draws of the first generator ; 0x449c50
# the square under the picture's bottom-left corner, as seen from the grid origin (X0, Y0)
i32 square_i, square_j                                           ; 0x449c55-0x449c5c
SettlementViewPicturePointToSquare 0x449b51(0 - i32[0x577f6c] grid_origin_x, i32[0x577f78] - i32[0x577f70] grid_origin_y, address of square_i, address of square_j)     # grid cell of a point: i = (x / 2 + y + 1000) / 50 - 20, j = (y - x / 2 + 1000) / 50 - 20 ; 0x449c5d-0x449c71
i32 row_x, row_y                                                 ; 0x449c76-0x449c7d
SettlementViewSquareToPicturePoint 0x449ad8(square_i, square_j, address of row_x, address of row_y)     # point of the square: x = (i - j) x 50 + X0 - 50, y = (i + j) x 25 + Y0 ; 0x449c7e-0x449c84
row_x = row_x + 50     # the square's middle column ; 0x449c89
i32 world_column_base = i32[0x480a68] world_cell_x << 5     # 32 world picture pixels per world cell, wraps ; 0x449c8d-0x449c95
i32 world_row_base = i32[0x480a6c] world_cell_y << 5     # wraps ; 0x449c98-0x449ca0
i32 pass = 0                                                     ; 0x449ca3-0x449ca5
while row_y > -50 (signed)     # one pass per row of squares, from the picture's bottom up; tested before the first pass and at the end of each ; 0x449ca8-0x449cac, 0x449dee-0x449df2
{
    pass = pass + 1                                              ; 0x449cb2
    if (trunc8(pass) & 3) == 0, SoundTick 0x44e7fa(0)     # passes 4, 8, 12, ...; feeds the sound stream ; 0x449cb5-0x449cbe
    i32 world_column = square_i * 5 + world_column_base - 1     # left column of the square's 7 x 7 window ; 0x449cc3-0x449ccd
    i32 world_row = square_j * 5 + world_row_base - 1     # top row of the window ; 0x449cd0-0x449cda
    i32 square_x = row_x                                         ; 0x449cdd-0x449ce0
    i32 square_y = row_y                                         ; 0x449ce3-0x449ce6
    # along the row: square (i + 1, j - 1) each time, 100 pixels to the right
    while square_x <= i32[0x577f74] + 50 (signed) and world_column < i32[0x4dd888] world_row_width - 3 (signed) and world_row >= 0 (signed)     # tested before each square ; 0x449ce9, 0x449db0-0x449dce
    {
        if world_column >= -1 (signed) and world_row < i32[0x4dd884] world_height - 3 (signed)     ; 0x449cee-0x449d03
        {
            SettlementPictureGroundWindowPixelsRead 0x4490a7(world_column, world_row, window_colors, window_heights)     # 7 x 7 pixels: the square's 5 x 5 block and a one-pixel border ; 0x449d09-0x449d1d
            i32 pixel_row = 4                                    ; 0x449d22
            while pixel_row >= 0 (signed)     # tested at the end of each pass; the first pass always runs ; 0x449da0-0x449da2
            {
                i32 pixel_column = 4                             ; 0x449d27
                while pixel_column >= 0 (signed)     # tested at the end of each pass; the first pass always runs ; 0x449d9b-0x449d9d
                {
                    i32 patch_x = (pixel_column - pixel_row) * 10 + square_x     ; 0x449d2c-0x449d38
                    i32 patch_y = (pixel_row + pixel_column) * 5 + square_y      ; 0x449d3b-0x449d44
                    SettlementPictureGroundPatchHeightsMake 0x44916e(pixel_column + 1, pixel_row + 1, window_heights, patch_heights, detail)     ; 0x449d47-0x449d5e
                    SettlementPictureGroundPatchColorsMake 0x449506(pixel_column + 1, pixel_row + 1, window_colors, patch_colors, detail)     ; 0x449d63-0x449d7a
                    SettlementPictureGroundPatchDraw 0x448f8b(patch_x, patch_y, patch_colors, patch_heights, 10)     ; 0x449d7f-0x449d95
                    pixel_column = pixel_column - 1              ; 0x449d9a
                }
                pixel_row = pixel_row - 1                        ; 0x449d9f
            }
        }
        square_x = square_x + 100                                ; 0x449da4
        world_column = world_column + 5                          ; 0x449da8
        world_row = world_row - 5                                ; 0x449dac
    }
    # next row up: square (i, j - 1) when the row's middle column is left of -50, else (i - 1, j)
    if row_x < -50 (signed)                                      ; 0x449dd4-0x449dd8
    {
        square_j = square_j - 1                                  ; 0x449dda
        row_x = row_x + 50                                       ; 0x449ddd-0x449de1
    }
    else
    {
        square_i = square_i - 1                                  ; 0x449de3
        row_x = row_x - 50                                       ; 0x449de6
    }
    row_y = row_y - 25                                           ; 0x449dea
}
if detail >= 3 (signed), SettlementPictureGroundShadesSmooth 0x4496e9()     # Medium and High ; 0x449df8-0x449dfd
if detail == 4, SettlementPictureGroundRampEdgesClean 0x4497d7()     # High ; 0x449e02-0x449e07
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret      ; 0x449e0c-0x449e12
```
