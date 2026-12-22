# 0x454fd6 BoxLineBetweenPointsDrawClipped
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454fd6 |
| Name | BoxLineBetweenPointsDrawClipped |
| Range | 0x454fd6-0x4550db 261 sha256:8fb23dd5b847bfaa6520d07e54deb819c92006613a8751c3e012091d6e213283 |
| System | 13 |
| File | 13_interface/0x454fd6_BoxLineBetweenPointsDrawClipped.md |
| Status | written |
| Build order | 0 |
| Tracker | 1888 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x24; x1:i32@[ebp+8] (start column; it then holds the current column, stepped in place); y1:i32@[ebp+0xc] (start row; then the current row); x2:i32@[ebp+0x10] (end column); y2:i32@[ebp+0x14] (end row); color:u32@[ebp+0x18] (palette index; its low byte is written); clip_left:i32@[ebp+0x1c] (first column inside); clip_top:i32@[ebp+0x20] (first row inside); clip_right:i32@[ebp+0x24] (first column outside); clip_bottom:i32@[ebp+0x28] (first row outside); the only caller 0x43a425 passes the drawing clip box 0x4dce9c-0x4dcea8 |
| Returns | none (eax is left holding the last value the loop gave it) |
| Reads | 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row table (32-bit byte offsets of the rows from the pixels; only the entry of the start row y1 is read, index not checked); 0x4d2d7c:i32 current surface row step (bytes from one row to the next, may be negative) |
| Writes | current surface pixels (one byte in the color for each plotted point inside the clip rectangle) |
| Random | none |
| Calls | none |
| Called by | 0x43a425 BoxLineBetweenPointsDrawInClipBox |
| Data | none |
| Tests |  |

## What it does

Draws a straight line from (x1, y1) to (x2, y2), both ends included, in one palette index on the current surface, writing only the points with clip_left <= x < clip_right and clip_top <= y < clip_bottom (signed). With X = |x2 - x1| + 1, Y = |y2 - y1| + 1 and S the smaller of the two, it plots the larger of X and Y points from (x1, y1); after each point a first counter gains S and x steps one toward x2 when it reaches Y (losing Y), then a second counter gains S and y steps one toward y2 when it reaches X (losing X), so the minor axis steps late: (0, 0) to (3, 2) gives (0, 0), (1, 0), (2, 1), (3, 2).

## Pseudocode

```
frame enter 0x14, 0; push esi; push edi; push ebx; push ecx; push edx     # every register but eax is kept ; 0x454fd6-0x454fde
# argument 1 x and argument 2 y are the current point: they start as x1, y1 and are stepped in place
i32 x_step = 1     # [ebp-4]                                     ; 0x454fdf
if argument 3 x2 <= argument 1 x (signed)                        ; 0x454fe6-0x454fec
    x_step = -1                                                  ; 0x454fee
    if x2 == x, x_step = 0     # the jne tests the flags of the compare at 0x454fe9 (the mov between changes no flag) ; 0x454ff5-0x454ff7
end
i32 row_step = i32[0x4d2d7c]     # current surface row step, [ebp-0xc] ; 0x454ffe-0x455004
i32 y_step = 1     # [ebp-0x14]                                  ; 0x455007
if argument 4 y2 <= argument 2 y (signed)                        ; 0x45500e-0x455014
    row_step = 0 - row_step                                      ; 0x455016
    y_step = -1                                                  ; 0x455019
    if row_step == 0     # the jne tests the flags of the neg at 0x455016, not the compare at 0x455011: for any row step but 0, y2 = y1 keeps row_step = -row step and y_step = -1 (no pixel changes: see below) ; 0x455020
        row_step = 0                                             ; 0x455022
        y_step = 0                                               ; 0x455029
    end
end
i32 rows = y2 - y                                                ; 0x455030
if rows < 0 (signed), rows = 0 - rows                            ; 0x455033-0x455035
rows = rows + 1     # Y = |y2 - y1| + 1, [ebp-8]                 ; 0x455037-0x455038
i32 columns = x2 - x                                             ; 0x45503b-0x45503e
if columns < 0 (signed), columns = 0 - columns                   ; 0x455041-0x455043
columns = columns + 1     # X = |x2 - x1| + 1, [ebp-0x10]        ; 0x455045-0x455046
if columns >= rows (signed)                                      ; 0x455049-0x45504c
    u32 count = columns     # pixels to plot, the larger of X and Y ; 0x45504e
    i32 minor = rows     # the smaller of X and Y                ; 0x455050-0x455053
else
    count = rows                                                 ; 0x455055
    minor = columns                                              ; 0x455058
end
ptr pixel = i32[u32[0x4d2d70] + y * 4] + x + u32[0x4d2d6c]     # row table entry of the start row (its byte offset), + x, + current surface pixels; the start point is not clipped here ; 0x45505a-0x45506f
i32 x_counter = 0                                                ; 0x455071
i32 y_counter = 0                                                ; 0x455073
while (count = count - 1) != 0     # the loop instruction: tested at the end of each pass; the first pass always runs ; 0x4550d0
    if x >= argument 6 clip_left and x < argument 8 clip_right and y >= argument 7 clip_top and y < argument 9 clip_bottom (all signed)     # four nops after each test ; 0x455075-0x45509e
        u8[pixel] = trunc8(argument 5 color)                     ; 0x45509f-0x4550a2
    end
    x_counter = x_counter + minor                                ; 0x4550a4
    if x_counter >= rows (signed)                                ; 0x4550a6-0x4550a9
        pixel = pixel + x_step                                   ; 0x4550ab
        x_counter = x_counter - rows                             ; 0x4550ae
        x = x_step + x                                           ; 0x4550b1-0x4550b7
    end
    y_counter = y_counter + minor                                ; 0x4550ba
    if y_counter >= columns (signed)                             ; 0x4550bc-0x4550bf
        pixel = pixel + row_step                                 ; 0x4550c1
        y_counter = y_counter - columns                          ; 0x4550c4
        y = y_step + y                                           ; 0x4550c7-0x4550cd
    end
end
frame pop edx; pop ecx; pop ebx; pop edi; pop esi; leave; ret 0x24     # eax keeps the last value it was given ; 0x4550d2-0x4550d8
```
