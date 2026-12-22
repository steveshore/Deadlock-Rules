# 0x454e5a BoxLineVerticalInvert
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454e5a |
| Name | BoxLineVerticalInvert |
| Range | 0x454e5a-0x454e8d 51 sha256:0a6812389d70df552a94a5d68a0e53a64c8e9e8e3347fb5991d3f3e240e36415 |
| System | 13 |
| File | 13_interface/0x454e5a_BoxLineVerticalInvert.md |
| Status | written |
| Build order | 0 |
| Tracker | 1885 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0xc; x:i32@[ebp+8] (start column); y:i32@[ebp+0xc] (start row); length:u32@[ebp+0x10] (pixels, at least 1) |
| Returns | none (eax is left holding the last value the code gave it) |
| Reads | 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row table (signed 32-bit byte offsets of the rows from the pixels; only the entry of row y is read, index not checked); 0x4d2d7c:i32 current surface row step (bytes from one row to the next, may be negative) |
| Writes | current surface pixels (one byte for each pixel of the line) |
| Random | none |
| Calls | none |
| Called by | 0x43a1b8 BoxOutlineDrawInClipBox |
| Data | none |
| Tests |  |

## What it does

Inverts (exclusive or with 0xff) a run of length pixels of the current surface going down from (x, y), one row step apart. Nothing is clipped and the length is not checked (a length of 0 would run 2^32 times).

## How it is used

The left and right edges of the rectangle outline 0x43a1b8 in mode 1.

## Pseudocode

```
frame enter 0, 0; push edi; push ebx; push ecx ; 0x454e5a-0x454e60
ptr pixel = i32[u32[0x4d2d70] + argument 2 y * 4] + argument 1 x + u32[0x4d2d6c]     # current surface row table (byte offset of row y), + x, + current surface pixels; no clipping and no index check ; 0x454e61-0x454e76
u32 count = argument 3 length ; 0x454e78
while (count = count - 1) != 0     # the loop instruction: tested at the end of each pass; the first pass always runs, so a length of 0 would run 2^32 passes ; 0x454e84
    u8[pixel] = u8[pixel] ^ 0xff     # inverted: a second draw puts the pixel back ; 0x454e7b
    pixel = pixel + i32[0x4d2d7c]     # current surface row step: one row down ; 0x454e7e
end
frame pop ecx; pop ebx; pop edi; leave; ret 0xc ; 0x454e86-0x454e8a
```
