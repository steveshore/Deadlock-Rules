# 0x454c4d BoxLineHorizontalDarkenTwoShades
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454c4d |
| Name | BoxLineHorizontalDarkenTwoShades |
| Range | 0x454c4d-0x454c89 60 sha256:c7e5966049f36335fac891063361735be3ae6ce54cdcbe951c88b25914524b24 |
| System | 13 |
| File | 13_interface/0x454c4d_BoxLineHorizontalDarkenTwoShades.md |
| Status | written |
| Build order | 0 |
| Tracker | 1881 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0xc; x:i32@[ebp+8] (start column); y:i32@[ebp+0xc] (start row); length:u32@[ebp+0x10] (pixels, at least 1) |
| Returns | none (eax is left holding the last value the code gave it) |
| Reads | 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row table (signed 32-bit byte offsets of the rows from the pixels; only the entry of row y is read, index not checked) |
| Writes | current surface pixels (one byte for each pixel of the line whose shade is 2 or more) |
| Random | none |
| Calls | none |
| Called by | 0x43a48b BoxLineHorizontalDrawOrDarkenInClipBox |
| Data | none |
| Tests |  |

## What it does

Darkens each pixel of a horizontal line of the given length from (x, y) on the current surface by two shades inside its 8-shade ramp, leaving a pixel at shade 0 or 1 as it is. Nothing is clipped and the length is not checked.

## How it is used

The color -1 case of the clipped line 0x43a48b, used by the overview borders and by the cell borders of the top-down world map.

## Pseudocode

```
frame enter 0, 0; push edi; push ebx; push ecx ; 0x454c4d-0x454c53
ptr pixel = i32[u32[0x4d2d70] + argument 2 y * 4] + argument 1 x + u32[0x4d2d6c]     # current surface row table (byte offset of row y), + x, + current surface pixels; no clipping and no index check ; 0x454c54-0x454c69
u32 count = argument 3 length ; 0x454c6b
while (count = count - 1) != 0     # the loop instruction: tested at the end of each pass; the first pass always runs, so a length of 0 would run 2^32 passes ; 0x454c80
    u8 shade = u8[pixel] & 7     # the shade inside the color's 8-shade ramp ; 0x454c6e-0x454c70
    if shade >= 2 (unsigned)     # a pixel at shade 0 or 1 is left as it is; four nops follow the jump ; 0x454c72-0x454c79
        shade = shade - 2     # done by the same subtraction that makes the test ; 0x454c72
        u8[pixel] = u8[pixel] & 0xf8     # keeps the ramp (bits 3 to 7) ; 0x454c7a
        u8[pixel] = u8[pixel] | shade ; 0x454c7d
    end
    pixel = pixel + 1     # one column right ; 0x454c7f
end
frame pop ecx; pop ebx; pop edi; leave; ret 0xc ; 0x454c82-0x454c86
```
