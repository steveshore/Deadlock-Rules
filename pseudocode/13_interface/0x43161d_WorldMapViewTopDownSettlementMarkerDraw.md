# 0x43161d WorldMapViewTopDownSettlementMarkerDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43161d |
| Name | WorldMapViewTopDownSettlementMarkerDraw |
| Range | 0x43161d-0x4318af 658 sha256:aaed9ed2438b6b9aade31897b1142bb8d958b7876b25118782a3680e6446365c |
| System | 13 |
| File | 13_interface/0x43161d_WorldMapViewTopDownSettlementMarkerDraw.md |
| Status | written |
| Build order | 4 |
| Tracker | 1065 |
| Rules | F23.6; Assets + F15.2 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | none |
| Reads | 0x477ed4: stats-bar part records, passed as an address; part 0 is the world map view: + 8 (i32 view left, 0x477edc), + 0xc (i32 view top, 0x477ee0), + 0x10 (i32 view width, 0x477ee4), + 0x14 (i32 view height, 0x477ee8); 0x4dd920:u32 local player number; 0x4ed50e:i8 player records + 2 race (606-byte records, indexed by the owner); 0x4799a4:ptr frame list of sprite group 111 + race (12-byte group entries, indexed by 12 x race); 0x479950:ptr frame list of sprite group 104 + race (12-byte group entries, indexed by 12 x race); 0x479878:ptr frame list of sprite group 86 + race, colonist figures (12-byte group entries, indexed by 12 x race); 0x479554:ptr frame list of sprite group 19, status icons; territory + 0x1c (u8 flags, bit 0x20 plague, F15.2), + 0x20 (i8 owner, -1 none), + 0x30 (i16 population), + 0x38 (i16 population saved at the last end-of-turn step 7), + 0x66 + player (i8 seen level 0 to 4), + 0x74 (i8 index of the marker cell in the cell list), + 0x80 (ptr cell list, 4 bytes per entry); cell + 0 (i8 column), + 1 (i8 row); frame record + 0 (i16 hot spot x), + 2 (i16 hot spot y), + 4 (i16 width, also the row length), + 6 (i16 height), + 8 (ptr picture) |
| Writes | none directly (0x43a60f and 0x44fbc1 write the drawing surface pixels; the 16-byte text buffer is local) |
| Random | none |
| Calls | 0x43144f WorldMapViewTopDownCellToPoint; 0x428d9a FinishedBuildingOfFamilyFind; 0x43a60f ScreenPictureCopyInClipped; 0x461e8c; 0x44fbc1 TextDrawRightAligned |
| Called by | 0x431c82 WorldMapViewTopDownDraw |
| Data | sprite_groups.json#groups; sprite_groups.json#table_readers |
| Tests |  |

## What it does

Draws the settlement marker of an owned territory on the top-down world map view (spec F23.6, Assets groups 104-117), at the top-left point of its marker cell (cell list entry + 0x74, 0x43144f) and only when that point lies inside the view: with a finished Housing, the size frame 0, 4, 8 or 12 of group 111 + the owner's race (population 300 or fewer, more than 300, more than 1,000, more than 2,000; the real population when the local player sees the territory at level 4, else the saved + 0x38) at (x, y + 32) when seen at level 2 or more, and, inside the same Housing test (0x431757), frame 16 of group 104 + race at (x + 16, y + 40) for a finished City Center at any seen level, so a City Center without a finished Housing shows no sign; then, at level 2 or more, the flag (group 104 frame 20) at (x - 14, y + 40), and when the population is not 0 the colonist figure (group 86 + race frame 0) at (x + 42, y + 24), the population in hundreds (signed division rounding toward zero, '%d') right-aligned in a 28-pixel field from x + 32 at y + 2 in palette entry 255, and the plague sign (group 19 frame 4, the icon the stockpile overlay shows for crop plague) over the figure when territory flag 0x20 is set: a plague under way (F15.2; set 0x447fd3, cleared at the cure 0x447fa2), not the crop-plague flag 0x40. Each picture is copied at its point plus its hot spot with pixel 0 transparent.

## How it is used

The top-down pass 0x431c82 calls it at 0x431e26 for each territory in use from territory 1 on (+ 0x7e not 0, + 0x1d bit 0 clear), last of the territory's overlays: after the building icons 0x4318af, the name 0x431c08 and the units 0x43122f or stockpiles 0x431a70, with the font the pass selected (0x44fa8b(0)).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx; push esi; push edi ; 0x43161d-0x431625
ptr territory = argument 1                                   ; 0x431626
ptr view_record = 0x477ed4     # stats-bar part records; part 0 is the world map view, rectangle at + 8 ; 0x431629
i32 seen_level = sx8(i8[territory + u32[0x4dd920] local_player + 0x66])     # the local player's seen level 0 to 4 ; 0x43162e-0x431633
ptr marker_cell = u32[territory + sx8(i8[territory + 0x74]) * 4 + 0x80]     # cell list entry + 0x74 (the marker cell) ; 0x431638-0x43163c, 0x431646-0x43164a
i32 cell_column = sx8(i8[marker_cell])                       ; 0x431643
i32 cell_row = sx8(i8[marker_cell + 1])                      ; 0x431651
WorldMapViewTopDownCellToPoint 0x43144f(cell_column, cell_row, address of point_x, address of point_y)     # i32 point_x = local_0x4, i32 point_y = local_0x8: the cell's top-left corner in the window ; 0x431655-0x43165f
if point_x < i32[view_record + 8] view_left (signed), return     # left <= x < left + width, else nothing is drawn ; 0x431664-0x43166a
if i32[view_record + 8] + i32[view_record + 0x10] view_width <= point_x (signed), return ; 0x431670-0x431679
if point_y < i32[view_record + 0xc] view_top (signed), return     # top <= y < top + height ; 0x43167f-0x431685
if i32[view_record + 0xc] + i32[view_record + 0x14] view_height <= point_y (signed), return ; 0x43168b-0x431694
if sx8(i8[territory + 0x20]) + 1 == 0, return     # owner -1: nobody owns the territory ; 0x43169a-0x43169f
i32 race = sx8(i8[sx8(i8[territory + 0x20]) * 0x12f * 2 + 0x4ed50e])     # the owner's race, player record + 2 (606-byte records; product signed, lower 32 bits kept) ; 0x4316a5-0x4316af
local_0xc = race                                             ; 0x4316b7
if sx8(i8[territory + u32[0x4dd920] local_player + 0x66]) == 4     # the seen level read again ; 0x4316ba-0x4316c7
    i32 population = sx16(i16[territory + 0x30])     # the real population ; 0x4316c9-0x4316cd
else
    population = sx16(i16[territory + 0x38])     # the population saved at the last end-of-turn step 7 ; 0x4316cf
end
if FinishedBuildingOfFamilyFind 0x428d9a(territory, 0xd, 0) + 1 != 0     # family 13: a finished Housing ; 0x4316d3-0x4316de
    if population > 0x7d0 (signed)     # more than 2,000 ; 0x4316e4-0x4316ea
        i32 size_frame = 0xc                                 ; 0x4316ec-0x4316f1
    else if population > 0x3e8 (signed)     # more than 1,000 ; 0x4316f3-0x4316f9
        size_frame = 8                                       ; 0x4316fb-0x431700
    else if population > 0x12c (signed)     # more than 300 ; 0x431702-0x431708
        size_frame = 4                                       ; 0x43170a-0x43170f
    else
        size_frame = 0                                       ; 0x431711
    end
    if seen_level >= 2 (signed)                              ; 0x431713-0x431716
        ptr size_record = u32[0x4799a4 + race * 12] + (size_frame << 4)     # frame list of sprite group 111 + race, 16-byte frame records ; 0x431718-0x43172a
        ScreenPictureCopyInClipped 0x43a60f(u32[size_record + 8], point_x + sx16(i16[size_record]), point_y + sx16(i16[size_record + 2]) + 0x20, sx16(i16[size_record + 4]), sx16(i16[size_record + 6]), sx16(i16[size_record + 4]), 0)     # picture, x + hot spot x, y + hot spot y + 32, width, height, row length = width, mode 0 (pixel 0 transparent) ; 0x43172c-0x431752
    end
    if FinishedBuildingOfFamilyFind 0x428d9a(territory, 9, 0) + 1 != 0     # family 9: a finished City Center ; 0x431757-0x431762
        ptr center_record = u32[0x479950 + local_0xc * 12] + 0x100     # sprite group 104 + race, frame 16 ; 0x431764-0x431771
        ScreenPictureCopyInClipped 0x43a60f(u32[center_record + 8], point_x + sx16(i16[center_record]) + 0x10, point_y + sx16(i16[center_record + 2]) + 0x28, sx16(i16[center_record + 4]), sx16(i16[center_record + 6]), sx16(i16[center_record + 4]), 0)     # at (x + 16, y + 40) plus the hot spot ; 0x431776-0x43179f
    end
end
if seen_level < 2 (signed), return                           ; 0x4317a4-0x4317a7
ptr flag_record = u32[0x479950 + local_0xc * 12] + 0x140     # sprite group 104 + race, frame 20: the colony flag ; 0x4317ad-0x4317ba
ScreenPictureCopyInClipped 0x43a60f(u32[flag_record + 8], point_x + sx16(i16[flag_record]) - 0xe, point_y + sx16(i16[flag_record + 2]) + 0x28, sx16(i16[flag_record + 4]), sx16(i16[flag_record + 6]), sx16(i16[flag_record + 4]), 0)     # at (x - 14, y + 40) plus the hot spot ; 0x4317bf-0x4317e8
if population == 0, return                                   ; 0x4317ed-0x4317ef
ptr figure_record = u32[0x479878 + local_0xc * 12]     # sprite group 86 + race (colonist figures), frame 0 ; 0x4317f5-0x4317fb
ScreenPictureCopyInClipped 0x43a60f(u32[figure_record + 8], point_x + sx16(i16[figure_record]) + 0x2a, point_y + sx16(i16[figure_record + 2]) + 0x18, sx16(i16[figure_record + 4]), sx16(i16[figure_record + 6]), sx16(i16[figure_record + 4]), 0)     # at (x + 42, y + 24) plus the hot spot ; 0x431802-0x43182b
i32 hundreds = population / 0x64     # signed, rounds toward zero; quotient kept ; 0x431830-0x431838
call 0x461e8c(address of local_0x1c text, 0x47a707 '%d', hundreds)     # C runtime sprintf: the population in hundreds as text (16-byte buffer local_0x1c) ; 0x43183a-0x431849
TextDrawRightAligned 0x44fbc1(point_x + 0x20, point_y + 2, 0x1c, address of local_0x1c text, 0xff)     # ends at the right of a 28-pixel field from x + 32, palette entry 255, in the selected font ; 0x43184c-0x431865
if (u8[territory + 0x1c] & 0x20) == 0, return     # territory flag 0x20: plague (F15.2), not crop plague (0x40) ; 0x43186a-0x43186e
ptr plague_record = u32[0x479554] + 0x40     # sprite group 19 (status icons), frame 4 ; 0x431870-0x431875
ScreenPictureCopyInClipped 0x43a60f(u32[plague_record + 8], point_x + sx16(i16[plague_record]) + 0x2a, point_y + sx16(i16[plague_record + 2]) + 0x18, sx16(i16[plague_record + 4]), sx16(i16[plague_record + 6]), sx16(i16[plague_record + 4]), 0)     # at (x + 42, y + 24), over the colonist figure ; 0x431878-0x4318a1
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4     # every return comes here ; 0x4318a6-0x4318ac
```
