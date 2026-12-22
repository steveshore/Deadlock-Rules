# 0x4490a7 SettlementPictureGroundWindowPixelsRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4490a7 |
| Name | SettlementPictureGroundWindowPixelsRead |
| Range | 0x4490a7-0x44916e 199 sha256:538c79d47314470037c88ca14ea878bec34dbd3136704cefbc5c54892361da49 |
| System | 14 |
| File | 14_graphics/0x4490a7_SettlementPictureGroundWindowPixelsRead.md |
| Status | written |
| Build order | 0 |
| Tracker | 1622 |
| Rules | UI U9.2 |
| Arguments | stdcall ret 0x10; left_column:i32@[ebp+8] (world picture column of the window's left edge, -1 or more from the caller); top_row:i32@[ebp+0xc] (world picture row of the window's top edge, 0 or more from the caller); colors:ptr@[ebp+0x10] (49 bytes out, 7 rows of 7); heights:ptr@[ebp+0x14] (49 32-bit numbers out, 7 rows of 7) |
| Returns | none |
| Reads | 0x4dd87c:u32 color map buffer (world picture colors, one byte per pixel); 0x4dd880:u32 height buffer (world picture height bytes 0 to 31); 0x4dd884:i32 world picture height in rows; 0x4dd888:i32 world picture row width in bytes |
| Writes | colors[0..48]:u8 through argument 3; heights[0..48]:u32 through argument 4 |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x449bd3 SettlementPictureGroundMake |
| Data | none |
| Tests | T3-0x4490a7-01 |

## What it does

Copies the 7 x 7 world picture pixels from (left_column, top_row) into two arrays: each pixel's color byte, and its height byte times 8 as a 32-bit number (0 to 248). Both arrays are cleared first, so a pixel off the world stays color 0 and height 0.

## How it is used

The ground builder 0x449bd3 calls it once per settlement square with the square's 5 x 5 block of world pixels plus a one-pixel border on each side (origin square column x 5 + cell column x 32 - 1, square row x 5 + cell row x 32 - 1); the border gives the neighbors that 0x44916e and 0x449506 compare with.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x4490a7-0x4490ad
i32 left_column = argument 1                                 ; 0x4490ae
ptr color_source = argument 2 * i32[0x4dd888] world_picture_row_width (signed, lower 32 bits kept) + left_column + u32[0x4dd87c] color_map_buffer ; 0x4490b1-0x4490bd
ptr height_source = argument 2 * i32[0x4dd888] world_picture_row_width (signed, lower 32 bits kept) + left_column + u32[0x4dd880] height_buffer ; 0x4490c3-0x4490cf
call 0x45f34c(argument 3, 0, 0x31)     # memset: clear the 49 color bytes ; 0x4490d5-0x4490e1
call 0x45f34c(argument 4, 0, 0xc4)     # memset: clear the 49 32-bit heights (196 bytes) ; 0x4490e4-0x4490f3
i32 window_row = 0                                           ; 0x4490f6-0x4490f8
while window_row < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x449160-0x449164
    if argument 2 + window_row >= 0 (signed) and argument 2 + window_row < i32[0x4dd884] world_picture_height (signed) ; 0x4490fb-0x449111
        i32 window_column = 0                                ; 0x449113
        while window_column < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x449144-0x449147
            if left_column + window_column >= 0 (signed) and left_column + window_column < i32[0x4dd888] world_picture_row_width (signed) ; 0x449115-0x449125
                u8[argument 3] = u8[color_source]           ; 0x449127-0x44912c
                u32[argument 4] = zx8(u8[height_source]) << 3     # height x 8 ; 0x44912e-0x449138
            end
            argument 3 = argument 3 + 1     # next color byte, also after a pixel off the world ; 0x44913a
            argument 4 = argument 4 + 4     # next 32-bit height ; 0x44913d
            color_source = color_source + 1                ; 0x449141
            height_source = height_source + 1                ; 0x449142
            window_column = window_column + 1                ; 0x449143
        end
    end
    # a row off the world advances neither argument 3 nor argument 4, and its sources only by width - 7
    color_source = color_source + i32[0x4dd888] - 7        ; 0x449149-0x449151
    height_source = height_source + i32[0x4dd888] - 7        ; 0x449153-0x44915b
    window_row = window_row + 1                              ; 0x44915d
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 0x10 ; 0x449166-0x44916b
```
