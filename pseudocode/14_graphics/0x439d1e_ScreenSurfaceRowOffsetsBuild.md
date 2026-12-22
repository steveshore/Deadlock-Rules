# 0x439d1e ScreenSurfaceRowOffsetsBuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x439d1e |
| Name | ScreenSurfaceRowOffsetsBuild |
| Range | 0x439d1e-0x439d6d 79 sha256:5d672922ae2a79f345d72b31704c83ef6dd3eb9d825df500aeca6693f6235957 |
| System | 14 |
| File | 14_graphics/0x439d1e_ScreenSurfaceRowOffsetsBuild.md |
| Status | written |
| Build order | 0 |
| Tracker | 1238 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0x10; row_table:ptr@[ebp+8] (1,024 32-bit entries, 0x4d2d84 + surface x 0x1000); width:i32@[ebp+0xc] (bytes a row, already a multiple of 4); height:i32@[ebp+0x10] (rows); orientation:u16@[ebp+0x14] (0xffff top-down, anything else bottom-up; from 0x4dceb0) |
| Returns | i32@eax the row step: + width when top-down, - width when bottom-up (stored by the caller in the surface record + 8) |
| Reads | none |
| Writes | row_table+0-row_table+0x1000:u32 the 1,024 row entries |
| Random | none |
| Calls | none |
| Called by | 0x439df7 ScreenSurfaceMake |
| Data | none |
| Tests |  |

## What it does

Fills the 1,024 entries of a surface's row table with each row's byte offset from the start of the pixels: from 0 upward by the width when the bitmap is top-down (orientation 0xffff), else from (height - 1) x width downward by the width; rows 0 to height get an offset and rows above height get 0. Returns the step.

## How it is used

Called once by the surface maker 0x439df7 (0x439e5e) with the table 0x4d2d84 + surface x 0x1000, the rounded width, the height and the row order 0x4dceb0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi      ; 0x439d1e-0x439d23
i32 height = argument 3                                         ; 0x439d24
i32 width = argument 2     # bytes a row                        ; 0x439d27
ptr row_table = argument 1     # 1,024 32-bit entries           ; 0x439d2a
if u16 argument 4 == 0xffff     # top-down bitmap: row 0 first in memory ; 0x439d2d-0x439d32
{
    i32 offset = 0                                              ; 0x439d34
    i32 step = width                                            ; 0x439d36-0x439d38
}
else
{
    i32 offset = (height - 1) * width     # bottom-up bitmap: row 0 last in memory; signed, lower 32 bits kept ; 0x439d3a-0x439d3d
    i32 step = 0 - width                                            ; 0x439d40-0x439d42
}
i16 row = 0                                                     ; 0x439d44
while row < 0x400 (signed, 16-bit)     # tested at the end of each pass; the first pass always runs ; 0x439d5e-0x439d62
{
    if height >= sx16(row) (signed)     # rows 0 to height, one more than the bitmap has ; 0x439d46-0x439d4b
    {
        u32[row_table] = offset     # byte offset of the row from the start of the pixels ; 0x439d56
        row_table = row_table + 4                               ; 0x439d58
    }
    else
    {
        u32[row_table] = 0                                      ; 0x439d4d-0x439d4f
        row_table = row_table + 4                               ; 0x439d51-0x439d54
    }
    offset = offset + step                                      ; 0x439d5b
    row = trunc16(row + 1)     # the instruction adds 1 to all 32 bits; only the low 16 are tested and read ; 0x439d5d
}
return step                                                     ; 0x439d64
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x10              ; 0x439d66-0x439d6a
```
