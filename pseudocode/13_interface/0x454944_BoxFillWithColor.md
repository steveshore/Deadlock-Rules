# 0x454944 BoxFillWithColor
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454944 |
| Name | BoxFillWithColor |
| Range | 0x454944-0x4549ee 170 sha256:efe9419c11ddaf23458a37f50d3fc6c9171caad628767c69a7353888e40fc31f |
| System | 13 |
| File | 13_interface/0x454944_BoxFillWithColor.md |
| Status | written |
| Build order | 0 |
| Tracker | 1875 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x14; x:i32@[ebp+8] (box left); y:i32@[ebp+0xc] (box top); width:i32@[ebp+0x10]; height:i32@[ebp+0x14]; color:u8@[ebp+0x18] (palette index) |
| Returns | none |
| Reads | 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row table (signed 32-bit byte offsets of the rows from the pixels); 0x4d2d7c:i32 current surface row step (bytes from one row to the next) |
| Writes | pixels of the current surface inside the box; its argument slots [ebp+0x10] (width) and [ebp+0x18] (the color in all four bytes) |
| Random | none |
| Calls | none |
| Called by | 0x43a565 BoxFillByModeInClipBox |
| Data | none |
| Tests |  |

## What it does

Fills a box of the current surface with one palette index: each row a byte at a time up to the next 4-byte boundary, then 4 bytes at a time, then the last 0 to 3 bytes.

## How it is used

Mode 1 of the box fill 0x43a565, which first cuts the box to the drawing clip box; this routine does no cutting and needs a width and height above 0.

## Pseudocode

```
frame enter 8, 0; push edi; push ebx; push ecx; push edx         ; 0x454944-0x45494b
// argument 1 x, argument 2 y, argument 3 width, argument 4 height, argument 5 color; width and height are above 0 (the caller 0x43a565 has cut the box)
ptr destination = i32[ptr[0x4d2d70] row_table + argument 2 (y) * 4] + argument 1 (x) + ptr[0x4d2d6c]     # current surface: byte offset of the row, column, pixels ; 0x45494c-0x454961
i32 row_skip = i32[0x4d2d7c] row_step - argument 3 (width)       ; 0x454963-0x454969
i32 rows_left = argument 4 (height)                              ; 0x45496c
i32 width_left = argument 3 (width)     # the argument slot [ebp+0x10] itself, changed below ; 0x454963
i32 bytes_before = 0     # local [ebp-4]                         ; 0x45496f
i32 misalignment = destination & 3     # of the first row's address; its result serves every row ; 0x454976
if misalignment != 0                                             ; 0x454979
    no operation (padding: nop x4)                               ; 0x45497b-0x45497e
    bytes_before = 4 - misalignment     # bytes up to the next 4-byte boundary ; 0x45497f-0x454981, 0x454990
    if bytes_before > width_left (signed), bytes_before = width_left     # with 4 nop bytes of padding ; 0x454984-0x45498d
    width_left = width_left - bytes_before                       ; 0x454993
end
i32 bytes_after = width_left & 3     # local [ebp-8]             ; 0x454996-0x45499c
u32 groups = width_left >> 2 (unsigned, rounds down)     # kept in [ebp+0x10] ; 0x45499f
u32 color_four_times = the low byte of argument 5 in all four bytes ; 0x4549a3-0x4549af
if (bytes_before | bytes_after) != 0                             ; 0x4549b2-0x4549b8
    no operation (padding: nop x4; xchg ebx, ebx)                ; 0x4549ba-0x4549be
    while (rows_left = rows_left - 1) != 0     # tested at the end of each pass; the first pass always runs; then jumps to the frame exit ; 0x4549d1-0x4549d4
        write bytes_before bytes of the color at destination; destination moves on by as many     # rep stosb ; 0x4549c0-0x4549c3
        write groups 32-bit numbers color_four_times at destination; destination moves on by groups x 4     # rep stosd ; 0x4549c5-0x4549c8
        write bytes_after bytes of the color at destination; destination moves on by as many     # rep stosb ; 0x4549ca-0x4549cd
        destination = destination + row_skip                     ; 0x4549cf
    end
else
    while (rows_left = rows_left - 1) != 0     # tested at the end of each pass; the first pass always runs ; 0x4549e3-0x4549e4
        write groups 32-bit numbers color_four_times at destination; destination moves on by groups x 4     # rep stosd ; 0x4549dc-0x4549df
        destination = destination + row_skip                     ; 0x4549e1
    end
end
frame pop edx; pop ecx; pop ebx; pop edi; leave; ret 0x14        ; 0x4549e6-0x4549eb
```
