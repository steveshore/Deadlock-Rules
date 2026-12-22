# 0x43159b WorldMapViewTopDownCellRoadsDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43159b |
| Name | WorldMapViewTopDownCellRoadsDraw |
| Range | 0x43159b-0x43161d 130 sha256:632ceeaf8c6a8eed9908192eeef982f05169d87b1ec52cd6c1cce10e5cc7e0e7 |
| System | 13 |
| File | 13_interface/0x43159b_WorldMapViewTopDownCellRoadsDraw.md |
| Status | written |
| Build order | 3 |
| Tracker | 1064 |
| Rules | W4 |
| Arguments | stdcall ret 0x10; x:i32@[ebp+8] (screen column of the cell's left edge); y:i32@[ebp+0xc] (screen row of the cell's top edge); links:i32@[ebp+0x10] (road links, world cell byte +6 sign-extended, not 0: piece column links & 3, piece row links >> 2 of the 4 x 4 sheet); style:i32@[ebp+0x14] (road style from 0x432dbf RoadStyleOfLocalPlayer: 0 road, 1 Hoverway, 2 Transporters) |
| Returns | none |
| Reads | 0x47950c:ptr sprite group 013 (road pieces) frame list, 16-byte frame records; frame+4:i16 frame width; frame+8:ptr frame picture |
| Writes | none directly (0x43a60f writes the drawing surface pixels) |
| Random | none |
| Calls | 0x43a60f ScreenPictureCopyInClipped; 0x430287 DebugLogMessageWrite |
| Called by | 0x431c82 WorldMapViewTopDownDraw |
| Data | sprite_groups.json#groups |
| Tests |  |

## What it does

Draws the road piece of one top-down world map cell (spec W4): the 32 x 32 piece at ((links & 3) x 32, (links >> 2) x 32) of group 013 frame 2 x style + ((x x y x links) & 1), copied to (x, y) with pixel 0 transparent; when that frame has no picture it writes 'Null Road Pointer.' to DEBUG.TXT instead.

## How it is used

Called by the top-down pass 0x431c82 (at 0x431da7) for each visible cell with road links (+6 not 0) in a territory of the local player, after the cell's highlight and borders, with x and y stepping by 32 from the drawing clip box's left and top edges.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi ; 0x43159b-0x4315a2
i32 links = argument 3     # road links, world cell byte +6      ; 0x4315a3
i32 y = argument 2                                               ; 0x4315a6
i32 x = argument 1                                               ; 0x4315a9
ptr frame_list = u32[0x47950c]     # sprite group 013 frame list  ; 0x4315ac
i32 piece_column_offset = (links & 3) << 5     # (links & 3) x 32 ; 0x4315b1-0x4315b6
local_0x4 = piece_column_offset                                  ; 0x4315b9
i32 piece_row = links >> 2     # signed, rounds toward minus infinity ; 0x4315bc-0x4315be
i32 piece_row_offset = piece_row << 5     # (links >> 2) x 32 rows ; 0x4315c1
local_0x8 = piece_row_offset                                     ; 0x4315c4
i32 product = x * y * links     # signed, lower 32 bits kept     ; 0x4315c7-0x4315cc
i32 variant = product & 1                                        ; 0x4315cf-0x4315d1
i32 style = argument 4     # 0 road, 1 Hoverway, 2 Transporters  ; 0x4315d4
i32 frame_index = variant + style * 2     # style + style        ; 0x4315d7-0x4315d9
ptr frame = frame_list + (frame_index << 4)     # 16-byte frame records ; 0x4315db-0x4315de
if u32[frame + 8] != 0     # frame picture present               ; 0x4315e0-0x4315e4
    ptr piece = u32[frame + 8] + local_0x4                       ; 0x4315e6-0x4315e9
    piece = piece + sx16(i16[frame + 4]) * local_0x8     # frame width x row offset, signed, lower 32 bits kept ; 0x4315ec-0x4315f4
    i32 source_row_length = sx16(i16[frame + 4])     # frame width ; 0x4315f8
    ScreenPictureCopyInClipped 0x43a60f(piece, x, y, 32, 32, source_row_length, 0)     # mode 0: pixel 0 transparent; result not used; then jumps to the frame exit ; 0x4315f6, 0x4315fc-0x431609
else
    DebugLogMessageWrite 0x430287(0x47a6f4 'Null Road Pointer.')     # DEBUG.TXT line ; 0x43160b-0x431610
end
frame pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0x10     ; 0x431615-0x43161a
```
