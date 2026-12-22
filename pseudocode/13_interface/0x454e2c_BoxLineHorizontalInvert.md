# 0x454e2c BoxLineHorizontalInvert
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454e2c |
| Name | BoxLineHorizontalInvert |
| Range | 0x454e2c-0x454e5a 46 sha256:e945b97606fd864cdbfd8bbb18c8431e9da6820be68d850bd8ee36860f92bbf1 |
| System | 13 |
| File | 13_interface/0x454e2c_BoxLineHorizontalInvert.md |
| Status | written |
| Build order | 0 |
| Tracker | 1884 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0xc; x:i32@[ebp+8] (start column); y:i32@[ebp+0xc] (start row); length:u32@[ebp+0x10] (pixels, at least 1) |
| Returns | none (eax is left holding the last value the code gave it) |
| Reads | 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row table (signed 32-bit byte offsets of the rows from the pixels; only the entry of row y is read, index not checked) |
| Writes | current surface pixels (one byte for each pixel of the line) |
| Random | none |
| Calls | none |
| Called by | 0x43a1b8 BoxOutlineDrawInClipBox |
| Data | none |
| Tests |  |

## What it does

Inverts (exclusive or with 0xff) a run of length pixels of the current surface going right from (x, y). Nothing is clipped and the length is not checked (a length of 0 would run 2^32 times).

## How it is used

The top and bottom edges of the rectangle outline 0x43a1b8 in mode 1.

## Pseudocode

```
frame enter 0, 0; push edi; push ebx; push ecx ; 0x454e2c-0x454e32
ptr pixel = i32[u32[0x4d2d70] + argument 2 y * 4] + argument 1 x + u32[0x4d2d6c]     # current surface row table (byte offset of row y), + x, + current surface pixels; no clipping and no index check ; 0x454e33-0x454e48
u32 count = argument 3 length ; 0x454e4a
while (count = count - 1) != 0     # the loop instruction: tested at the end of each pass; the first pass always runs, so a length of 0 would run 2^32 passes ; 0x454e51
    u8[pixel] = u8[pixel] ^ 0xff     # inverted: a second draw puts the pixel back ; 0x454e4d
    pixel = pixel + 1     # one column right ; 0x454e50
end
frame pop ecx; pop ebx; pop edi; leave; ret 0xc ; 0x454e53-0x454e57
```
