# 0x449e13 SettlementViewSquareRoadDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x449e13 |
| Name | SettlementViewSquareRoadDraw |
| Range | 0x449e13-0x449e73 96 sha256:4a35a67c23671d70a88f51645d924174bcb9fc6d70dfbfab81fb1d18f23724f1 |
| System | 13 |
| File | 13_interface/0x449e13_SettlementViewSquareRoadDraw.md |
| Status | written |
| Build order | 3 |
| Tracker | 1633 |
| Rules | W4; Assets: World map group 012 (.99814) |
| Arguments | stdcall ret 0xc; x:i32@[ebp+8] (window column of the square, from 0x449b13 SettlementViewSquareToWindowPoint); y:i32@[ebp+0xc] (window row of the square); links:i32@[ebp+0x10] (road links of the square, 0 to 15: square +0x10 or its seen copy +0x1c, or the replayed battle record's 16-bit value +0x10 + 2 x square; not checked) |
| Returns | none |
| Reads | 0x480b14:i32 road piece frame of each links value (16 entries: 0, 2, 4, 6, 8, 10, 12, 14, 1, 3, 5, 7, 9, 11, 13, 15); 0x49231c:frame records of sprite group 012 (road pieces), 16 bytes each: frame+0:i16 left offset, frame+2:i16 top offset, frame+4:i16 width, frame+6:i16 height, frame+8:ptr picture |
| Writes | none directly (0x43a60f writes the drawing surface pixels) |
| Random | none |
| Calls | 0x43a60f ScreenPictureCopyInClipped |
| Called by | 0x44a66f SettlementViewDraw |
| Data | sprite_groups.json#groups |
| Tests |  |

## What it does

Draws the road piece of one settlement square (spec W4): group 012 frame table 0x480b14[links] (frame 0 when that frame has no picture), copied at (x + frame left offset + 50, y + frame top offset + 50) in its own width and height with pixel 0 transparent; nothing is drawn when frame 0 has no picture either.

## How it is used

Called by the settlement view draw 0x44a66f in its ground pass for each square: links from the replayed battle record while a battle is replayed (0x478f44, 0x44a782), else from square +0x10 at seen level 4 (0x44a7c1) or the seen copy +0x1c (0x44a7a9); a square with no links is skipped by the caller.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi              ; 0x449e13-0x449e17
i32 y = argument 2     # window row of the square               ; 0x449e18
i32 x = argument 1     # window column of the square            ; 0x449e1b
i32 links = argument 3     # road links of the square, 0 to 15  ; 0x449e1e
i32 frame_number = i32[0x480b14 + links * 4]     # road piece frame by links ; 0x449e21
ptr frame = 0x49231c + (frame_number << 4)     # sprite group 012 frame records, 16 bytes each ; 0x449e28-0x449e2b
if u32[frame + 8] == 0, frame = 0x49231c     # no picture: frame 0 instead ; 0x449e31-0x449e37
ptr picture = u32[frame + 8]                                     ; 0x449e3c
if picture != 0                                                  ; 0x449e3f-0x449e41
    x = x + sx16(i16[frame + 0]) + 50     # frame left offset, then 50 ; 0x449e43-0x449e48
    y = y + sx16(i16[frame + 2]) + 50     # frame top offset, then 50 ; 0x449e4b-0x449e51
    i32 row_length = sx16(i16[frame + 4])     # frame width     ; 0x449e56
    i32 height = sx16(i16[frame + 6])     # frame height        ; 0x449e5b
    i32 width = sx16(i16[frame + 4])                             ; 0x449e60
    ScreenPictureCopyInClipped 0x43a60f(picture, x, y, width, height, row_length, 0)     # mode 0: pixel 0 transparent; result not used ; 0x449e54, 0x449e5a, 0x449e5f, 0x449e64-0x449e68
end
frame pop esi; pop ebx; pop ebp; ret 0xc                         ; 0x449e6d-0x449e70
```
