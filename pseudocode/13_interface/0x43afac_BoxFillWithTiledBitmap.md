# 0x43afac BoxFillWithTiledBitmap
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43afac |
| Name | BoxFillWithTiledBitmap |
| Range | 0x43afac-0x43b0c1 277 sha256:f38821574ad722a230ebf359a1047b8be0c9fda3c51143cb7ec4d6b9c5cf8542 |
| System | 13 |
| File | 13_interface/0x43afac_BoxFillWithTiledBitmap.md |
| Status | written |
| Build order | 0 |
| Tracker | 1263 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x14; device_context:ptr@[ebp+8] (a Windows device context); bitmap:ptr@[ebp+0xc] (Windows bitmap handle of the tile); rectangle:ptr@[ebp+0x10] (+0 left, +4 top, +8 right, +0xc bottom, i32 each; right and bottom are outside); tile_width:i32@[ebp+0x14]; tile_height:i32@[ebp+0x18] |
| Returns | none (eax holds what the last SelectObject returned) |
| Reads | 0x47d51c:u32 tiled dialog backgrounds (0 plain light gray); 0x4dd8dc:ptr memory device context; rectangle + 0 left, + 4 top, + 8 right, + 0xc bottom (i32 each) |
| Writes | the device context's pixels in the rectangle |
| Random | none |
| Calls | 0x465b0f; 0x465af1; 0x465b3f; 0x465b27 |
| Called by | 0x42ff18 PanelXenoCustomWindowPaint; 0x43acea PaintingDrawInOwnerDrawnControl; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43b1e0 DialogBackgroundErase |
| Data | none |
| Tests |  |

## What it does

Fills a rectangle of a device context with a bitmap laid as tiles on a grid fixed to the device context's coordinates when tiled dialog backgrounds (0x47d51c) are on; otherwise fills it light gray.

## How it is used

Used for dialog backgrounds, static controls, the area round owner-drawn pictures and the XenoCustom panels; every caller passes tiles of 128 x 64.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx; push esi; push edi     # seven locals ; 0x43afac-0x43afb4
ptr rectangle = argument 3     # + 0 left, + 4 top, + 8 right, + 0xc bottom (right and bottom are outside) ; 0x43afb5
# argument 1 device context, argument 2 bitmap, argument 4 tile width, argument 5 tile height
if u32[0x47d51c] != 0     # 0x47d51c tiled dialog backgrounds ; 0x43afb8-0x43afbf
    ptr previous_bitmap = SelectObject 0x465b0f(u32[0x4dd8dc], argument 2)     # 0x4dd8dc memory device context ; 0x43afc5-0x43afd3
    i32 y = i32[rectangle + 4]                               ; 0x43afd6-0x43afd9
    while y < i32[rectangle + 0xc] (signed)     # tested before each pass; one row of tiles a pass ; 0x43b063-0x43b066
        i32 source_y = y mod argument 5     # signed division's remainder, which takes the sign of y ; 0x43afde-0x43afe4
        i32 rows_to_tile_end = argument 5 - source_y         ; 0x43afe7-0x43afed
        i32 copy_height = the smaller of rows_to_tile_end and i32[rectangle + 0xc] - y (signed) ; 0x43aff0-0x43b00a
        i32 x = i32[rectangle + 0]                           ; 0x43b00d-0x43b00f
        while x < i32[rectangle + 8] (signed)     # tested before each pass ; 0x43b05b-0x43b05e
            i32 source_x = x mod argument 4     # signed division's remainder, which takes the sign of x ; 0x43b011-0x43b017
            i32 columns_to_tile_end = argument 4 - source_x  ; 0x43b019-0x43b01e
            i32 copy_width = the smaller of columns_to_tile_end and i32[rectangle + 8] - x (signed) ; 0x43b021-0x43b039
            BitBlt 0x465af1(argument 1, x, y, copy_width, copy_height, u32[0x4dd8dc], source_x, source_y, 0xcc0020)     # SRCCOPY ; 0x43b03b-0x43b053
            x = x + columns_to_tile_end                      ; 0x43b058
        end
        y = y + rows_to_tile_end                             ; 0x43b060
    end
    SelectObject 0x465b0f(u32[0x4dd8dc], previous_bitmap)     # then past the else branch ; 0x43b06c-0x43b07a
else
    ptr previous_brush = SelectObject 0x465b0f(argument 1, GetStockObject 0x465b3f(1))     # 1 LTGRAY_BRUSH ; 0x43b07c-0x43b08c
    PatBlt 0x465b27(argument 1, i32[rectangle + 0], i32[rectangle + 4], i32[rectangle + 8] - i32[rectangle + 0] + 1, i32[rectangle + 0xc] - i32[rectangle + 4] + 1, 0xf00021)     # x, y, width, height: one column and one row more than the tiles cover; PATCOPY ; 0x43b08e-0x43b0aa
    SelectObject 0x465b0f(argument 1, previous_brush)        ; 0x43b0af-0x43b0b3
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14 ; 0x43b0b8-0x43b0be
```
