# 0x454a95 ScreenPictureCopyInSkippingZero
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454a95 |
| Name | ScreenPictureCopyInSkippingZero |
| Range | 0x454a95-0x454b7f 234 sha256:7406425d83cd1e59b6116f4bd4d3ba741345adec3071a82be369a50f2ab5a38e |
| System | 14 |
| File | 14_graphics/0x454a95_ScreenPictureCopyInSkippingZero.md |
| Status | written |
| Build order | 0 |
| Tracker | 1878 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0x18; source:ptr@[ebp+8] (picture pixels, one palette index per byte); x:i32@[ebp+0xc] (left column on the current surface); y:i32@[ebp+0x10] (top row on the current surface, 0 to 1,023, an index into the row table); width:u32@[ebp+0x14] (bytes per row, 0 or more); height:u32@[ebp+0x18] (rows, 1 or more: 0 would run 4,294,967,296 rows; the clipping callers never pass 0); source_row_length:i32@[ebp+0x1c] (bytes from one picture row to the next; the routine overwrites this slot with source_row_length - width) |
| Returns | none (eax is left changed) |
| Reads | 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row table (1,024 signed 32-bit byte offsets of the rows from the pixels, made by 0x439d1e); 0x4d2d7c:i32 current surface row step (bytes from one row to the next: the width for top-down rows, minus the width for bottom-up rows); the source picture bytes |
| Writes | the current surface pixels in the rectangle (x, y, width, height), only where the source byte is not 0 |
| Random | none |
| Calls | none |
| Called by | 0x43a60f ScreenPictureCopyInClipped |
| Data | none |
| Tests |  |

## What it does

Copies a width x height picture onto the current surface with its top-left corner at (x, y), row by row, leaving the surface byte unchanged wherever the picture byte is 0 (pixel 0 is transparent). The first row is found through the row table, each later row by adding the row step; no clipping is done here.

## How it is used

Mode 0 of the clipped picture copy 0x43a60f, which clips the rectangle to 0x4dce9c-0x4dcea8 first.

## Pseudocode

```
frame enter 4, 0; push esi; push edi; push ebx; push ecx; push edx  ; 0x454a95-0x454a9d
ptr row_table = ptr[0x4d2d70]     # current surface row table: signed byte offsets of the rows ; 0x454a9e
i32 y = argument 3                                               ; 0x454aa4
i32 first_row_offset = i32[row_table + y * 4]                    ; 0x454aa7
ptr destination = first_row_offset + argument 2 (x) + ptr[0x4d2d6c]     # current surface pixels ; 0x454aaa-0x454ab3
i32 destination_row_skip = i32[0x4d2d7c]     # current surface row step, kept in local [ebp-4] ; 0x454ab5-0x454aba
ptr source = argument 1                                          ; 0x454abd
u32 rows_left = argument 5 (height)                              ; 0x454ac0
u8 transparent = 0     # register ah                             ; 0x454ac3
u32 width = argument 4                                           ; 0x454ac5
i32 source_row_skip = argument 6 (source row length) - width     # stored back into the argument slot ; 0x454ac8
destination_row_skip = destination_row_skip - width              ; 0x454acb
# Each row: the width >> 2 groups of 4 bytes, then the width & 3 bytes after them; a source byte equal to 0 leaves the surface byte as it was.
# The groups run in two unrolled loops that jump between each other: one entered after a byte that was skipped, one after a byte that was stored. Both do the same per byte.
row: u32 groups_left = width >> 2 (unsigned, rounds down)        ; 0x454ace-0x454ad0
if groups_left == 0, go to tail                                  ; 0x454ad3
no operation (padding: nop x4, xchg ebx, ebx, nop)               ; 0x454ad5-0x454adb
after_skip_0: u8 pixel = u8[source]                              ; 0x454adc
if pixel != transparent, go to store_0                           ; 0x454ade-0x454ae0
no operation (padding: nop x4)                                   ; 0x454ae2-0x454ae5
after_skip_1: pixel = u8[source + 1]                             ; 0x454ae6
if pixel != transparent, go to store_1                           ; 0x454ae9-0x454aeb
no operation (padding: nop x4)                                   ; 0x454aed-0x454af0
after_skip_2: pixel = u8[source + 2]                             ; 0x454af1
if pixel != transparent, go to store_2                           ; 0x454af4-0x454af6
no operation (padding: nop x4)                                   ; 0x454af8-0x454afb
after_skip_3: pixel = u8[source + 3]                             ; 0x454afc
if pixel != transparent, go to store_3                           ; 0x454aff-0x454b01
no operation (padding: nop x4)                                   ; 0x454b03-0x454b06
group_done_after_skip: destination = destination + 4             ; 0x454b07
source = source + 4                                              ; 0x454b0a
groups_left = groups_left - 1; if groups_left != 0, go to after_skip_0 ; 0x454b0d-0x454b0e
go to tail                                                       ; 0x454b10
after_store_0: pixel = u8[source]                                ; 0x454b18
if pixel == transparent, go to after_skip_1                      ; 0x454b1a-0x454b1c
store_0: u8[destination] = pixel                                 ; 0x454b1e
pixel = u8[source + 1]                                           ; 0x454b20
if pixel == transparent, go to after_skip_2                      ; 0x454b23-0x454b25
store_1: u8[destination + 1] = pixel                             ; 0x454b27
pixel = u8[source + 2]                                           ; 0x454b2a
if pixel == transparent, go to after_skip_3                      ; 0x454b2d-0x454b2f
store_2: u8[destination + 2] = pixel                             ; 0x454b31
pixel = u8[source + 3]                                           ; 0x454b34
if pixel == transparent, go to group_done_after_skip             ; 0x454b37-0x454b39
store_3: u8[destination + 3] = pixel                             ; 0x454b3b
destination = destination + 4                                    ; 0x454b3e
source = source + 4                                              ; 0x454b41
groups_left = groups_left - 1; if groups_left != 0, go to after_store_0 ; 0x454b44-0x454b45
tail: u32 bytes_left = width & 3                                 ; 0x454b47-0x454b49
if bytes_left != 0, go to tail_bytes                             ; 0x454b4c
no operation (padding: nop x4)                                   ; 0x454b4e-0x454b51
next_row: source = source + source_row_skip                      ; 0x454b52
destination = destination + destination_row_skip                ; 0x454b55
rows_left = rows_left - 1; if rows_left != 0, go to row          ; 0x454b58-0x454b59
go to done     # je right after the jne that fell through, so always taken ; 0x454b5f
no operation (padding: nop x4)                                   ; 0x454b61-0x454b64
tail_bytes: bytes_left = bytes_left + 1                          ; 0x454b65
while true     # the jump back is at 0x454b74 ; 0x454b74
    bytes_left = bytes_left - 1; if bytes_left == 0, go to next_row ; 0x454b66-0x454b67
    pixel = u8[source]                                           ; 0x454b69
    source = source + 1                                          ; 0x454b6b
    destination = destination + 1                                ; 0x454b6c
    if pixel != transparent                                      ; 0x454b6d-0x454b6f
        u8[destination - 1] = pixel                              ; 0x454b71
    end
end     # jumps back to the top                                  ; 0x454b74
done: frame pop edx; pop ecx; pop ebx; pop edi; pop esi; leave; ret 0x18 ; 0x454b76-0x454b7c
```
