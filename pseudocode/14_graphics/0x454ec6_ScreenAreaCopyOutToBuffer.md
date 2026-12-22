# 0x454ec6 ScreenAreaCopyOutToBuffer
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454ec6 |
| Name | ScreenAreaCopyOutToBuffer |
| Range | 0x454ec6-0x454f22 92 sha256:09e29d58bac354410619363bab54b5cdbbd53dd1fb6848b3f517f20e4037ae09 |
| System | 14 |
| File | 14_graphics/0x454ec6_ScreenAreaCopyOutToBuffer.md |
| Status | written |
| Build order | 0 |
| Tracker | 1887 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0x18; buffer:ptr@[ebp+8] (where the pixels go, one byte per pixel); x:i32@[ebp+0xc] (left column on the current surface); y:i32@[ebp+0x10] (top row on the current surface, 0 to 1,023, an index into the row table); width:u32@[ebp+0x14] (bytes per row, 0 or more); height:u32@[ebp+0x18] (rows, 1 or more: 0 would run 4,294,967,296 rows; the clipping callers never pass 0); buffer_row_length:i32@[ebp+0x1c] (bytes from one buffer row to the next; the routine overwrites this slot with buffer_row_length - width) |
| Returns | none (eax is left changed) |
| Reads | 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row table (1,024 signed 32-bit byte offsets of the rows from the pixels, made by 0x439d1e); 0x4d2d7c:i32 current surface row step (bytes from one row to the next: the width for top-down rows, minus the width for bottom-up rows); the current surface pixels in the rectangle (x, y, width, height) |
| Writes | the buffer: width bytes in each of height rows, buffer_row_length apart |
| Random | none |
| Calls | none |
| Called by | 0x43a6fe ScreenAreaCopyOutClipped |
| Data | none |
| Tests |  |

## What it does

Copies the width x height area of the current surface whose top-left corner is (x, y) into a buffer, row by row (width >> 2 four-byte moves, then width & 3 single bytes), the buffer rows buffer_row_length apart. The first surface row is found through the row table, each later row by adding the row step; no clipping is done here.

## How it is used

Called by the clipped copy-out 0x43a6fe, which clips the area to 0x4dce9c-0x4dcea8, moves the buffer start by the cut-off rows and columns and passes the unclipped width as the buffer row length.

## Pseudocode

```
frame enter 8, 0; push esi; push edi; push ebx; push ecx; push edx  ; 0x454ec6-0x454ece
ptr row_table = ptr[0x4d2d70]     # current surface row table: signed byte offsets of the rows ; 0x454ecf
i32 y = argument 3                                               ; 0x454ed5
i32 first_row_offset = i32[row_table + y * 4]                    ; 0x454ed8
ptr source = first_row_offset + argument 2 (x) + ptr[0x4d2d6c]     # current surface pixels ; 0x454edb-0x454ee4
i32 source_row_skip = i32[0x4d2d7c]     # current surface row step, kept in local [ebp-8] ; 0x454ee6-0x454eeb
ptr destination = argument 1 (buffer)                            ; 0x454eee
u32 width = argument 4                                           ; 0x454ef1
u32 rows_left = argument 5 (height)                              ; 0x454ef4
u32 bytes_after_groups = width & 3                               ; 0x454ef7-0x454ef9
source_row_skip = source_row_skip - width                        ; 0x454efc
i32 destination_row_skip = argument 6 (buffer row length) - width     # stored back into the argument slot ; 0x454eff
u32 groups = width >> 2 (unsigned, rounds down)                  ; 0x454f02
no operation (padding: xchg ebx, ebx, nop)                       ; 0x454f05-0x454f07
while (rows_left = rows_left - 1) != 0     # tested at the end of each pass; the first pass always runs ; 0x454f16-0x454f17
    copy groups 32-bit numbers from source to destination; both move on by groups x 4     # rep movsd ; 0x454f08-0x454f0a
    copy bytes_after_groups bytes from source to destination; both move on by as many     # rep movsb ; 0x454f0c-0x454f0e
    source = source + source_row_skip                            ; 0x454f10
    destination = destination + destination_row_skip             ; 0x454f13
end
frame pop edx; pop ecx; pop ebx; pop edi; pop esi; leave; ret 0x18 ; 0x454f19-0x454f1f
```
