# 0x44b01c SettlementViewPictureSizeAndGridOriginSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44b01c |
| Name | SettlementViewPictureSizeAndGridOriginSet |
| Range | 0x44b01c-0x44b09d 129 sha256:0153537e3146b3e2436b6d2da86e5f9f0f486917c578cc2db3c3cfb0b47cfb8d |
| System | 13 |
| File | 13_interface/0x44b01c_SettlementViewPictureSizeAndGridOriginSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 1652 |
| Rules | UI U9.2 |
| Arguments | stdcall ret 0x10; world_column:i32@[ebp+8] (world cell column of the view); world_row:i32@[ebp+0xc] (world cell row); wanted_width:i32@[ebp+0x10] (pixels); wanted_height:i32@[ebp+0x14] (pixels) |
| Returns | none |
| Reads | 0x577f80:i32 largest settlement picture width; 0x577f84:i32 largest settlement picture height; 0x577f74:i32 settlement picture width; 0x577f78:i32 settlement picture height |
| Writes | 0x577f74:i32 settlement picture width; 0x577f78:i32 settlement picture height; 0x576868:i32 settlement picture row start table, one entry a row (indexed); 0x577f6c:i32 grid origin X0; 0x577f70:i32 grid origin Y0; 0x480a68:i32 world cell column of the view; 0x480a6c:i32 world cell row of the view |
| Random | none |
| Calls | none |
| Called by | 0x44b0d5 SettlementViewSetUpAtWorldCell; 0x44b346 BattleViewSetUpForReplayedBattle |
| Data | none |
| Tests |  |

## What it does

Sets up the settlement or battle ground picture: its size is the wanted size, held to the buffer's largest size; it fills the row start table, puts the grid origin at half the width and half the height less 150, and keeps the world cell.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x44b01c-0x44b01f
ptr picture_width_cell = 0x577f74                            ; 0x44b020
ptr picture_height_cell = 0x577f78                           ; 0x44b025
i32[0x577f74] picture_width = the smaller of argument 3 and i32[0x577f80] largest_picture_width (signed) ; 0x44b02a-0x44b041
i32[0x577f78] picture_height = the smaller of argument 4 and i32[0x577f84] largest_picture_height (signed) ; 0x44b043-0x44b05a
i32 row = 0                                                  ; 0x44b05c
while row < i32[0x577f78] picture_height (signed)     # tested before each pass; the jump at 0x44b05e enters the loop at this test ; 0x44b05e, 0x44b06d-0x44b06f
    i32[0x576868 + row * 4] = row * i32[0x577f74] picture_width     # row start table; signed, lower 32 bits kept ; 0x44b060-0x44b065
    row = row + 1                                            ; 0x44b06c
end
i32[0x577f6c] grid_origin_x = i32[0x577f74] picture_width >> 1     # signed, rounds toward minus infinity ; 0x44b071-0x44b075
i32[0x577f70] grid_origin_y = (i32[0x577f78] picture_height >> 1) - 150     # signed, rounds toward minus infinity ; 0x44b07a-0x44b083
i32[0x480a68] view_world_column = argument 1                 ; 0x44b088-0x44b08b
i32[0x480a6c] view_world_row = argument 2                    ; 0x44b090-0x44b093
frame pop ebx; pop ebp; ret 0x10                             ; 0x44b098-0x44b09a
```
