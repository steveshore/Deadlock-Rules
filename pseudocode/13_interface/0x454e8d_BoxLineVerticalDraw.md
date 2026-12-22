# 0x454e8d BoxLineVerticalDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454e8d |
| Name | BoxLineVerticalDraw |
| Range | 0x454e8d-0x454ec6 57 sha256:8491e5c5642704ff67c0a280347b83fed1dd4c22e1ae38d114762c21f1fa121a |
| System | 13 |
| File | 13_interface/0x454e8d_BoxLineVerticalDraw.md |
| Status | written |
| Build order | 0 |
| Tracker | 1886 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x10; x:i32@[ebp+8] (start column); y:i32@[ebp+0xc] (start row); length:u32@[ebp+0x10] (pixels, at least 1); color:u32@[ebp+0x14] (palette index, the low byte is written) |
| Returns | none (eax is left holding the color) |
| Reads | 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row table (signed 32-bit byte offsets of the rows from the pixels; only the entry of row y is read, index not checked); 0x4d2d7c:i32 current surface row step (bytes from one row to the next, may be negative) |
| Writes | current surface pixels (one byte in the color for each pixel of the line) |
| Random | none |
| Calls | none |
| Called by | 0x43a1b8 BoxOutlineDrawInClipBox; 0x43a3ca BoxLineVerticalDrawInClipBox; 0x43a4f8 BoxLineVerticalDrawOrDarkenInClipBox; 0x44bcce BoxSunkenEdgeWithCutCornersDraw; 0x44bde4 BoxOutlineWithCutCornersDraw |
| Data | none |
| Tests |  |

## What it does

Sets a run of length pixels of the current surface going down from (x, y) to one palette color, with no clipping and no check of the length.

## How it is used

The edges of the rectangle outline 0x43a1b8 (modes 0 and 2) and the clipped vertical lines 0x43a3ca and 0x43a4f8 call it after clipping; the toolbar readout box 0x44bcce and button outline 0x44bde4 call it directly, unclipped.

## Pseudocode

```
frame enter 0, 0; push edi; push ebx; push ecx ; 0x454e8d-0x454e93
ptr pixel = i32[u32[0x4d2d70] + argument 2 y * 4] + argument 1 x + u32[0x4d2d6c]     # current surface row table (byte offset of row y), + x, + current surface pixels; no clipping and no index check ; 0x454e94-0x454ea9
u32 color = argument 4     # palette index, only its low byte is used ; 0x454eab
i32 row_step = i32[0x4d2d7c]     # current surface row step ; 0x454eae
u32 count = argument 3 length     # a nop follows ; 0x454eb4-0x454eb7
while (count = count - 1) != 0     # tested at the end of each pass; the first pass always runs, so a length of 0 would run 2^32 passes ; 0x454ebc-0x454ebd
    u8[pixel] = trunc8(color) ; 0x454eb8
    pixel = pixel + row_step     # one row down ; 0x454eba
end
frame pop ecx; pop ebx; pop edi; leave; ret 0x10 ; 0x454ebf-0x454ec3
```
