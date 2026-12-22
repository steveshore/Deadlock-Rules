# 0x43a6fe ScreenAreaCopyOutClipped
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43a6fe |
| Name | ScreenAreaCopyOutClipped |
| Range | 0x43a6fe-0x43a79a 156 sha256:eab5d0735b4660ce4a7c3adaa4016fe54892c9c003b0ee676a81e9ff29265f0d |
| System | 14 |
| File | 14_graphics/0x43a6fe_ScreenAreaCopyOutClipped.md |
| Status | written |
| Build order | 1 |
| Tracker | 1254 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0x14; buffer:ptr@[ebp+8] (where the pixels go: width bytes per row; the routine moves this slot past the cut-off rows and columns); x:i32@[ebp+0xc] (left column on the current surface); y:i32@[ebp+0x10] (top row on the current surface); width:i32@[ebp+0x14] (columns, also the buffer row length); height:i32@[ebp+0x18] (rows) |
| Returns | i32@eax 1 when the area cut to the drawing clip box is not empty, 0 when it is empty |
| Reads | 0x4dce9c:i32 drawing clip box left (the address is used as a pointer: + 4 top 0x4dcea0, + 8 right 0x4dcea4 (first column outside), + 0xc bottom 0x4dcea8 (first row outside)); the current surface pixels in the clipped area (through 0x454ec6) |
| Writes | the buffer: the clipped area's pixels, at their place in a width x height buffer (through 0x454ec6) |
| Random | none |
| Calls | 0x454ec6 ScreenAreaCopyOutToBuffer |
| Called by | 0x430824 PointerPictureBackgroundSave |
| Data | none |
| Tests |  |

## What it does

Copies the width x height area of the current surface at (x, y) into a buffer width bytes wide, cut to the drawing clip box 0x4dce9c-0x4dcea8: the buffer start moves past the rows cut at the top (width bytes each) and the columns cut at the left, so each saved pixel keeps its place in the full buffer, and the width and height are cut at the right and bottom edges (0x454ec6).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi     # one local: buffer_row_length ; 0x43a6fe-0x43a704
i32 height = argument 5                                          ; 0x43a705
i32 width = argument 4                                           ; 0x43a708
i32 y = argument 3                                               ; 0x43a70b
i32 x = argument 2                                               ; 0x43a70e
ptr clip = 0x4dce9c     # the drawing clip box: + 0 left, + 4 top, + 8 right, + 0xc bottom ; 0x43a711
i32 buffer_row_length = width     # the unclipped width: the buffer is width bytes wide ; 0x43a716
if y < i32[clip + 4] clip_top (signed)                           ; 0x43a719-0x43a71c
    argument 1 = argument 1 + (i32[clip + 4] - y) * width     # buffer: skip the cut-off rows; signed, lower 32 bits kept ; 0x43a71e-0x43a726
    height = height - (i32[clip + 4] - y)                        ; 0x43a729-0x43a72e
    y = i32[clip + 4]                                            ; 0x43a730
end
if x < i32[clip] clip_left (signed)                              ; 0x43a733-0x43a735
    argument 1 = argument 1 + (i32[clip] - x)     # buffer: skip the cut-off columns ; 0x43a737-0x43a73b
    width = width - (i32[clip] - x)                              ; 0x43a73e-0x43a742
    x = i32[clip]                                                ; 0x43a744
end
if x >= i32[clip + 8] clip_right (signed), return 0     # starts right of the box ; 0x43a746-0x43a749
if y >= i32[clip + 0xc] clip_bottom (signed), return 0     # starts below the box ; 0x43a74b-0x43a74e
if width <= 0 (signed), return 0                                 ; 0x43a750-0x43a752
if height <= 0 (signed), return 0                                ; 0x43a754-0x43a756
if width + x > i32[clip + 8] (signed), width = i32[clip + 8] - x     # cut at the right edge (exclusive) ; 0x43a758-0x43a763
if height + y > i32[clip + 0xc] (signed), height = i32[clip + 0xc] - y     # cut at the bottom edge (exclusive) ; 0x43a765-0x43a770
if width < 0 (signed), return 0     # cannot happen after the tests above ; 0x43a772-0x43a774
if height < 0 (signed), return 0     # cannot happen after the tests above ; 0x43a776-0x43a778
ScreenAreaCopyOutToBuffer 0x454ec6(argument 1, x, y, width, height, buffer_row_length) ; 0x43a77a-0x43a784
return 1     # jumps to the frame exit                           ; 0x43a789-0x43a78e
i32 result = 0     # the shared 'return 0' of the clip tests 0x43a746-0x43a778 lands here ; 0x43a790
return result                                                    ; 0x43a797
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 0x14     # 20 bytes of arguments ; 0x43a792-0x43a797
```
