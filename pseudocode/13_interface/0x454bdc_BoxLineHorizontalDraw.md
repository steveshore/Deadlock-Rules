# 0x454bdc BoxLineHorizontalDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454bdc |
| Name | BoxLineHorizontalDraw |
| Range | 0x454bdc-0x454c4d 113 sha256:55327292cdc56078f1cd60d0015409ad2b5100ea65fc653aa4868cc3fa823a31 |
| System | 13 |
| File | 13_interface/0x454bdc_BoxLineHorizontalDraw.md |
| Status | written |
| Build order | 0 |
| Tracker | 1880 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x10; x:i32@[ebp+8]; y:i32@[ebp+0xc]; length:i32@[ebp+0x10]; color:u8@[ebp+0x14] (palette index) |
| Returns | none |
| Reads | 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row table (signed 32-bit byte offsets of the rows from the pixels) |
| Writes | pixels of the current surface from (x, y) to (x + length - 1, y); its argument slot [ebp+0x14] (the color in all four bytes) |
| Random | none |
| Calls | none |
| Called by | 0x43a1b8 BoxOutlineDrawInClipBox; 0x43a36f BoxLineHorizontalDrawInClipBox; 0x43a48b BoxLineHorizontalDrawOrDarkenInClipBox; 0x44bcce BoxSunkenEdgeWithCutCornersDraw; 0x44bde4 BoxOutlineWithCutCornersDraw |
| Data | none |
| Tests |  |

## What it does

Draws a horizontal line of the given length in one palette index to the right from (x, y) on the current surface, a byte at a time to the next 4-byte boundary, then 4 bytes at a time, then the last bytes. It is not cut to the drawing clip box or the surface.

## Pseudocode

```
frame enter 4, 0; push edi; push ebx; push ecx; push edx         ; 0x454bdc-0x454be3
// argument 1 x, argument 2 y, argument 3 length, argument 4 color
ptr destination = i32[ptr[0x4d2d70] row_table + argument 2 (y) * 4] + argument 1 (x) + ptr[0x4d2d6c]     # current surface: byte offset of the row, column, pixels; not cut to the drawing clip box or the surface ; 0x454be4-0x454bf9
i32 length_left = argument 3                                     ; 0x454bfb
i32 bytes_before = 0                                             ; 0x454bfe
i32 misalignment = destination & 3                               ; 0x454c00-0x454c02
if misalignment != 0                                             ; 0x454c05
    no operation (padding: nop x4)                               ; 0x454c07-0x454c0a
    bytes_before = 4 - misalignment     # bytes up to the next 4-byte boundary ; 0x454c0b-0x454c0d, 0x454c1a
    if bytes_before > length_left (signed), bytes_before = length_left     # with 4 nop bytes of padding ; 0x454c10-0x454c18
    length_left = length_left - bytes_before                     ; 0x454c1c
end
i32 bytes_after = length_left & 3     # local [ebp-4]            ; 0x454c1e-0x454c23
u32 groups = length_left >> 2 (unsigned, rounds down)            ; 0x454c26
u32 color_four_times = the low byte of argument 4 in all four bytes ; 0x454c29-0x454c35
write bytes_before bytes of the color at destination; destination moves on by as many     # rep stosb ; 0x454c38-0x454c3a
write groups 32-bit numbers color_four_times at destination; destination moves on by groups x 4     # rep stosd ; 0x454c3c-0x454c3e
write bytes_after bytes of the color at destination     # rep stosb ; 0x454c40-0x454c43
frame pop edx; pop ecx; pop ebx; pop edi; leave; ret 0x10        ; 0x454c45-0x454c4a
```
