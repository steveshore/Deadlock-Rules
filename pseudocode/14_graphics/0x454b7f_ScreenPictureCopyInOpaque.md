# 0x454b7f ScreenPictureCopyInOpaque
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454b7f |
| Name | ScreenPictureCopyInOpaque |
| Range | 0x454b7f-0x454bda 91 sha256:6ea626e0710c48b821ac95f01c89f152a23245ba398da2127216a8e983fcad0a |
| System | 14 |
| File | 14_graphics/0x454b7f_ScreenPictureCopyInOpaque.md |
| Status | written |
| Build order | 0 |
| Tracker | 1879 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0x18; source:ptr@[ebp+8] (picture pixels, one palette index per byte); x:i32@[ebp+0xc] (left column on the current surface); y:i32@[ebp+0x10] (top row on the current surface, 0 to 1,023, an index into the row table); width:u32@[ebp+0x14] (bytes per row, 0 or more); height:u32@[ebp+0x18] (rows, 1 or more: 0 would run 4,294,967,296 rows; the clipping callers never pass 0); source_row_length:i32@[ebp+0x1c] (bytes from one picture row to the next; the routine overwrites this slot with source_row_length - width) |
| Returns | none (eax is left changed) |
| Reads | 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row table (1,024 signed 32-bit byte offsets of the rows from the pixels, made by 0x439d1e); 0x4d2d7c:i32 current surface row step (bytes from one row to the next: the width for top-down rows, minus the width for bottom-up rows); the source picture bytes |
| Writes | the current surface pixels in the rectangle (x, y, width, height), every byte |
| Random | none |
| Calls | none |
| Called by | 0x43a60f ScreenPictureCopyInClipped |
| Data | none |
| Tests |  |

## What it does

Copies a width x height picture onto the current surface with its top-left corner at (x, y), every byte as stored (no transparency): per row width >> 2 four-byte moves, then width & 3 single bytes. The first row is found through the row table, each later row by adding the row step; no clipping is done here.

## How it is used

Mode 1 of the clipped picture copy 0x43a60f, which clips the rectangle to 0x4dce9c-0x4dcea8 first.

## Pseudocode

```
frame enter 8, 0; push esi; push edi; push ebx; push ecx; push edx  ; 0x454b7f-0x454b87
ptr row_table = ptr[0x4d2d70]     # current surface row table: signed byte offsets of the rows ; 0x454b88
i32 y = argument 3                                               ; 0x454b8e
i32 first_row_offset = i32[row_table + y * 4]                    ; 0x454b91
ptr destination = first_row_offset + argument 2 (x) + ptr[0x4d2d6c]     # current surface pixels ; 0x454b94-0x454b9d
i32 destination_row_skip = i32[0x4d2d7c]     # current surface row step, kept in local [ebp-8] ; 0x454b9f-0x454ba4
ptr source = argument 1                                          ; 0x454ba7
u32 width = argument 4                                           ; 0x454baa
u32 rows_left = argument 5 (height)                              ; 0x454bad
u32 bytes_after_groups = width & 3                               ; 0x454bb0-0x454bb2
i32 source_row_skip = argument 6 (source row length) - width     # stored back into the argument slot ; 0x454bb5
destination_row_skip = destination_row_skip - width              ; 0x454bb8
u32 groups = width >> 2 (unsigned, rounds down)                  ; 0x454bbb
no operation (padding: xchg ebx, ebx)                            ; 0x454bbe
while (rows_left = rows_left - 1) != 0     # tested at the end of each pass; the first pass always runs ; 0x454bce-0x454bcf
    copy groups 32-bit numbers from source to destination; both move on by groups x 4     # rep movsd ; 0x454bc0-0x454bc2
    copy bytes_after_groups bytes from source to destination; both move on by as many     # rep movsb ; 0x454bc4-0x454bc6
    source = source + source_row_skip                            ; 0x454bc8
    destination = destination + destination_row_skip             ; 0x454bcb
end
frame pop edx; pop ecx; pop ebx; pop edi; pop esi; leave; ret 0x18 ; 0x454bd1-0x454bd7
```
