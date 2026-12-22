# 0x43b0c1 BoxFillWithTiledPicture
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43b0c1 |
| Name | BoxFillWithTiledPicture |
| Range | 0x43b0c1-0x43b177 182 sha256:5a15c70e6f90eed70ccffd8e8051564607330a33491c66733187e4e87c497cf8 |
| System | 13 |
| File | 13_interface/0x43b0c1_BoxFillWithTiledPicture.md |
| Status | written |
| Build order | 3 |
| Tracker | 1264 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x10; pixels:ptr@[ebp+8] (tile picture, one palette index a byte); rectangle:ptr@[ebp+0xc] (+0 left, +4 top, +8 right, +0xc bottom, i32 each; right and bottom are outside); tile_width:i32@[ebp+0x10] (also the picture's row length); tile_height:i32@[ebp+0x14] |
| Returns | none |
| Reads | rectangle + 0 left, + 4 top, + 8 right, + 0xc bottom (i32 each); the picture's pixels (through 0x43a60f) |
| Writes | none (the current surface's pixels, through 0x43a60f) |
| Random | none |
| Calls | 0x43a60f ScreenPictureCopyInClipped |
| Called by | 0x4242c8 StatsBarResearchDraw; 0x4245b5 StatsBarMoraleDraw; 0x424d2f MapAreaLayoutForCurrentView; 0x44bf9e ToolbarLayoutAndDraw |
| Data | none |
| Tests |  |

## What it does

Fills a rectangle of the current surface, cut to the drawing clip box, with a picture repeated on a grid fixed to the surface's coordinates, copied opaque.

## How it is used

Every caller passes the 128 x 64 background picture 0x4df1a8: the toolbar background (0x44bf9e, rectangle 0x577f90), the whole main-window background (0x424d2f) and the Morale and Research parts of the stats bar (0x4245b5, 0x4242c8).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx; push esi; push edi     # seven locals ; 0x43b0c1-0x43b0c9
i32 tile_width = argument 3                                  ; 0x43b0ca
ptr rectangle = argument 2     # + 0 left, + 4 top, + 8 right, + 0xc bottom (right and bottom are outside) ; 0x43b0cd
# argument 1 tile pixels (one palette index a byte, rows of tile_width bytes), argument 4 tile height
i32 y = i32[rectangle + 4]                                   ; 0x43b0d0-0x43b0d6
while i32[rectangle + 0xc] > y (signed)     # tested before each pass; one row of tiles a pass ; 0x43b162-0x43b168
    i32 source_y = y mod argument 4     # signed division's remainder, which takes the sign of y ; 0x43b0db-0x43b0e2
    i32 rows_to_tile_end = argument 4 - source_y             ; 0x43b0e5-0x43b0eb
    i32 copy_height = the smaller of rows_to_tile_end and i32[rectangle + 0xc] - y (signed) ; 0x43b0ee-0x43b109
    i32 x = i32[rectangle + 0]                               ; 0x43b10c-0x43b10e
    while x < i32[rectangle + 8] (signed)     # tested before each pass ; 0x43b157-0x43b15a
        i32 source_x = x mod tile_width     # signed division's remainder, which takes the sign of x ; 0x43b110-0x43b115
        i32 columns_to_tile_end = tile_width - source_x      ; 0x43b117-0x43b11b
        i32 copy_width = the smaller of columns_to_tile_end and i32[rectangle + 8] - x (signed) ; 0x43b11e-0x43b136
        ScreenPictureCopyInClipped 0x43a60f(argument 1 + source_y * tile_width + source_x, x, y, copy_width, copy_height, tile_width, 1)     # onto the current surface, cut to the drawing clip box; row length tile_width; mode 1 opaque; signed product, lower 32 bits kept ; 0x43b138-0x43b14f
        x = x + columns_to_tile_end                          ; 0x43b154
    end
    y = y + rows_to_tile_end                                 ; 0x43b15c-0x43b15f
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x43b16e-0x43b174
```
