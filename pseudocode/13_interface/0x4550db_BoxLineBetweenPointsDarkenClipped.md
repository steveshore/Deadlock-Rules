# 0x4550db BoxLineBetweenPointsDarkenClipped
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4550db |
| Name | BoxLineBetweenPointsDarkenClipped |
| Range | 0x4550db-0x4551ee 275 sha256:874e499e7aae6147c1d8475ba160415d7a98cfec7d60c22df92ca96f2fb99432 |
| System | 13 |
| File | 13_interface/0x4550db_BoxLineBetweenPointsDarkenClipped.md |
| Status | written |
| Build order | 0 |
| Tracker | 1889 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x24; x1:i32@[ebp+8] (start column; it then holds the current column, stepped in place); y1:i32@[ebp+0xc] (start row; then the current row); x2:i32@[ebp+0x10] (end column); y2:i32@[ebp+0x14] (end row); color:u32@[ebp+0x18] (not read); clip_left:i32@[ebp+0x1c] (first column inside); clip_top:i32@[ebp+0x20] (first row inside); clip_right:i32@[ebp+0x24] (first column outside); clip_bottom:i32@[ebp+0x28] (first row outside) |
| Returns | none (eax is left holding the last value the code gave it) |
| Reads | 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row table (signed 32-bit byte offsets of the rows from the pixels; only the entry of the start row y1 is read, index not checked); 0x4d2d7c:i32 current surface row step (bytes from one row to the next, may be negative) |
| Writes | current surface pixels (one byte for each visited point inside the clip rectangle) |
| Random | none |
| Calls | none |
| Called by | 0x43a458 BoxLineBetweenPointsDarkenInClipBox |
| Data | none |
| Tests |  |

## What it does

Walks the same straight line as 0x454fd6 from (x1, y1) to (x2, y2), both ends included, and darkens each pixel inside the clip rectangle by four shades in its 8-shade ramp, a shade below 4 becoming 0. The color argument is not used.

## Pseudocode

```
frame enter 0x14, 0; push esi; push edi; push ebx; push ecx; push edx     # every register but eax is kept ; 0x4550db-0x4550e3
# argument 1 x and argument 2 y are the current point: they start as x1, y1 and are stepped in place; argument 5, the color, is never read
i32 x_step = 1     # [ebp-4] ; 0x4550e4
if argument 3 x2 <= argument 1 x (signed) ; 0x4550eb-0x4550f1
    x_step = -1 ; 0x4550f3
    if x2 == x, x_step = 0     # the jne tests the flags of the compare at 0x4550ee (the mov between changes no flag) ; 0x4550fa-0x4550fc
end
i32 row_step = i32[0x4d2d7c]     # current surface row step, [ebp-0xc] ; 0x455103-0x455109
i32 y_step = 1     # [ebp-0x14] ; 0x45510c
if argument 4 y2 <= argument 2 y (signed) ; 0x455113-0x455119
    row_step = 0 - row_step ; 0x45511b
    y_step = -1 ; 0x45511e
    if row_step == 0     # the jne tests the flags of the neg at 0x45511b, not the compare at 0x455116: for any row step but 0, y2 = y1 keeps row_step = -row step and y_step = -1; no pixel changes by it, because the first y step then comes only after the last pixel ; 0x455125
        row_step = 0 ; 0x455127
        y_step = 0 ; 0x45512e
    end
end
i32 rows = y2 - y ; 0x455135
if rows < 0 (signed), rows = 0 - rows ; 0x455138-0x45513a
rows = rows + 1     # |y2 - y1| + 1, [ebp-8] ; 0x45513c-0x45513d
i32 columns = x2 - x ; 0x455140-0x455143
if columns < 0 (signed), columns = 0 - columns ; 0x455146-0x455148
columns = columns + 1     # |x2 - x1| + 1, [ebp-0x10] ; 0x45514a-0x45514b
if columns >= rows (signed) ; 0x45514e-0x455151
    u32 count = columns     # points to visit, the larger of columns and rows ; 0x455153
    i32 minor = rows     # the smaller of the two ; 0x455155-0x455158
else
    count = rows ; 0x45515a
    minor = columns ; 0x45515d
end
ptr pixel = i32[u32[0x4d2d70] + y * 4] + x + u32[0x4d2d6c]     # row table entry of the start row (its byte offset), + x, + current surface pixels; the start point is not clipped here ; 0x45515f-0x455174
i32 x_counter = 0 ; 0x455176
i32 y_counter = 0 ; 0x455178
while (count = count - 1) != 0     # the loop instruction: tested at the end of each pass; the first pass always runs ; 0x4551e3
    if x >= argument 6 clip_left and x < argument 8 clip_right and y >= argument 7 clip_top and y < argument 9 clip_bottom (all signed)     # four nops after each test ; 0x45517a-0x4551a3
        u8 shade = u8[pixel] & 7     # the shade inside the color's 8-shade ramp ; 0x4551a4-0x4551a6
        if shade >= 4 (unsigned), shade = shade - 4, else shade = 0     # four nops after the jump ; 0x4551a8-0x4551b0
        u8[pixel] = u8[pixel] & 0xf8     # keeps the ramp (bits 3 to 7) ; 0x4551b2
        u8[pixel] = u8[pixel] | shade ; 0x4551b5
    end
    x_counter = x_counter + minor ; 0x4551b7
    if x_counter >= rows (signed) ; 0x4551b9-0x4551bc
        pixel = pixel + x_step ; 0x4551be
        x_counter = x_counter - rows ; 0x4551c1
        x = x_step + x ; 0x4551c4-0x4551ca
    end
    y_counter = y_counter + minor ; 0x4551cd
    if y_counter >= columns (signed) ; 0x4551cf-0x4551d2
        pixel = pixel + row_step ; 0x4551d4
        y_counter = y_counter - columns ; 0x4551d7
        y = y_step + y ; 0x4551da-0x4551e0
    end
end
frame pop edx; pop ecx; pop ebx; pop edi; pop esi; leave; ret 0x24     # eax keeps the last value it was given ; 0x4551e5-0x4551eb
```
