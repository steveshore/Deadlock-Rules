# 0x454a4a BoxFillTintByShade
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454a4a |
| Name | BoxFillTintByShade |
| Range | 0x454a4a-0x454a95 75 sha256:bb9dad601dcea57f3848e19ec7b41a0fb9cde8eb7ae876ab583d900622ba8b8c |
| System | 13 |
| File | 13_interface/0x454a4a_BoxFillTintByShade.md |
| Status | written |
| Build order | 0 |
| Tracker | 1877 |
| Rules | UI U4.2; UI U10.1 |
| Arguments | stdcall ret 0x10; x:i32@[ebp+8] (box left); y:i32@[ebp+0xc] (box top); width:i32@[ebp+0x10]; height:i32@[ebp+0x14] |
| Returns | none |
| Reads | 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row table (signed 32-bit byte offsets of the rows from the pixels); 0x4d2d7c:i32 current surface row step (bytes from one row to the next); pixels of the current surface inside the box; 0x4adc18:u8 tint table by shade (8 entries: 206, 204, 202, 200, 198, 196, 194, 192) |
| Writes | pixels of the current surface inside the box |
| Random | none |
| Calls | none |
| Called by | 0x43a565 BoxFillByModeInClipBox |
| Data | palette.csv |
| Tests |  |

## What it does

Sets every pixel of a box of the current surface to its shade (bits 0 to 2) ORed with the entry of table 0x4adc18 for that shade, giving 206, 205, 202, 203, 198, 197, 198, 199 for shades 0 to 7.

## How it is used

Mode 2 of the box fill 0x43a565, which no caller passes, so it never runs.

## Pseudocode

```
frame enter 0, 0; push edi; push ebx; push ecx; push edx         ; 0x454a4a-0x454a51
// argument 1 x, argument 2 y, argument 3 width, argument 4 height; width and height are above 0 (the caller 0x43a565 has cut the box)
ptr pixel = i32[ptr[0x4d2d70] row_table + argument 2 (y) * 4] + argument 1 (x) + ptr[0x4d2d6c]     # current surface: byte offset of the row, column, pixels ; 0x454a52-0x454a67
i32 row_skip = i32[0x4d2d7c] row_step - argument 3 (width)       ; 0x454a69-0x454a6f
i32 rows_left = argument 4 (height)                              ; 0x454a72
while (rows_left = rows_left - 1) != 0     # tested at the end of each pass; the first pass always runs ; 0x454a8a-0x454a8b
    u32 pixels_left = argument 3 (width)                         ; 0x454a75
    while (pixels_left = pixels_left - 1) != 0     # tested at the end of each pass (the loop instruction); the first pass always runs ; 0x454a86
        u32 shade = u8[pixel] & 7     # index bits 0 to 2        ; 0x454a78-0x454a7a
        u8[pixel] = trunc8(shade) | u8[0x4adc18 + shade]     # table 206, 204, 202, 200, 198, 196, 194, 192; the results are 206, 205, 202, 203, 198, 197, 198, 199 ; 0x454a7d-0x454a83
        pixel = pixel + 1                                        ; 0x454a85
    end
    pixel = pixel + row_skip                                     ; 0x454a88
end
frame pop edx; pop ecx; pop ebx; pop edi; leave; ret 0x10        ; 0x454a8d-0x454a92
```
