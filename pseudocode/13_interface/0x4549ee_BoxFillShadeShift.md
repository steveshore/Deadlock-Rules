# 0x4549ee BoxFillShadeShift
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4549ee |
| Name | BoxFillShadeShift |
| Range | 0x4549ee-0x454a4a 92 sha256:45e7d8fb70103e46f0af8d011e972cae6d2e2418f0bd4bbdee027a7deefc78a7 |
| System | 13 |
| File | 13_interface/0x4549ee_BoxFillShadeShift.md |
| Status | written |
| Build order | 0 |
| Tracker | 1876 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x14; x:i32@[ebp+8] (box left); y:i32@[ebp+0xc] (box top); width:i32@[ebp+0x10]; height:i32@[ebp+0x14]; shade_change:i8@[ebp+0x18] (signed; -3, -2, 2 and 3 in use) |
| Returns | none |
| Reads | 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row table (signed 32-bit byte offsets of the rows from the pixels); 0x4d2d7c:i32 current surface row step (bytes from one row to the next); pixels of the current surface inside the box |
| Writes | pixels of the current surface inside the box |
| Random | none |
| Calls | none |
| Called by | 0x43a565 BoxFillByModeInClipBox |
| Data | palette.csv |
| Tests |  |

## What it does

Shifts the shade (palette index bits 0 to 2) of every pixel of a box of the current surface by a signed value, held to 0 to 7, keeping the pixel's 8-color ramp (bits 3 to 7).

## How it is used

Mode 0 of the box fill 0x43a565, which first cuts the box to the drawing clip box; this routine does no cutting and needs a width and height above 0.

## Pseudocode

```
frame enter 0, 0; push edi; push ebx; push ecx; push edx         ; 0x4549ee-0x4549f5
// argument 1 x, argument 2 y, argument 3 width, argument 4 height, argument 5 shade change; width and height are above 0 (the caller 0x43a565 has cut the box)
ptr pixel = i32[ptr[0x4d2d70] row_table + argument 2 (y) * 4] + argument 1 (x) + ptr[0x4d2d6c]     # current surface: byte offset of the row, column, pixels ; 0x4549f6-0x454a0b
i32 row_skip = i32[0x4d2d7c] row_step - argument 3 (width)       ; 0x454a0d-0x454a13
i32 rows_left = argument 4 (height)                              ; 0x454a16
while (rows_left = rows_left - 1) != 0     # tested at the end of each pass; the first pass always runs ; 0x454a3f-0x454a40
    u32 pixels_left = argument 3 (width)                         ; 0x454a19
    while (pixels_left = pixels_left - 1) != 0     # tested at the end of each pass (the loop instruction); the first pass always runs ; 0x454a3b
        u8 shade = u8[pixel] & 7     # index bits 0 to 2         ; 0x454a1c-0x454a1e
        shade = trunc8(shade + u8 argument 5)     # the low byte of the shade change ; 0x454a20
        if sx8(shade) < 0 (signed), shade = 0     # with 4 nop bytes of padding ; 0x454a23-0x454a29
        if (shade & 8) != 0, shade = 7     # tests bit 3 only, enough for changes of -8 to 8; with 4 nop bytes of padding ; 0x454a2b-0x454a33
        u8[pixel] = u8[pixel] & 0xf8     # keeps the ramp        ; 0x454a35
        u8[pixel] = u8[pixel] | shade                            ; 0x454a38
        pixel = pixel + 1                                        ; 0x454a3a
    end
    pixel = pixel + row_skip                                     ; 0x454a3d
end
frame pop edx; pop ecx; pop ebx; pop edi; leave; ret 0x14        ; 0x454a42-0x454a47
```
