# 0x432b3a WorldMapViewIsometricSettlementMarkerDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x432b3a |
| Name | WorldMapViewIsometricSettlementMarkerDraw |
| Range | 0x432b3a-0x432dbf 645 sha256:701b9693a3149ad9b1b35ab29f7888142e292ea5db6fa56dfb34eef254fd5a22 |
| System | 13 |
| File | 13_interface/0x432b3a_WorldMapViewIsometricSettlementMarkerDraw.md |
| Status | written |
| Build order | 4 |
| Tracker | 1080 |
| Rules | F23.6; Assets; UI U4.3 + F15.2 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | none |
| Reads | 0x477ed4: stats-bar part records, passed as an address; part 0 is the world map view: + 8 (i32 view left, 0x477edc), + 0xc (i32 view top, 0x477ee0), + 0x10 (i32 view width, 0x477ee4), + 0x14 (i32 view height, 0x477ee8); 0x4dd920:u32 local player number; 0x4ed50e:i8 player records + 2 race (606-byte records, indexed by the owner); 0x479950:ptr frame list of sprite group 104 + race (12-byte group entries, indexed by 12 x race); 0x479878:ptr frame list of sprite group 86 + race, colonist figures (12-byte group entries, indexed by 12 x race); 0x479554:ptr frame list of sprite group 19, status icons; territory + 0x1c (u8 flags, bit 0x20 plague, F15.2), + 0x20 (i8 owner, -1 none), + 0x30 (i16 population), + 0x38 (i16 population saved at the last end-of-turn step 7), + 0x66 + player (i8 seen level 0 to 4), + 0x74 (i8 index of the marker cell in the cell list), + 0x80 (ptr cell list, 4 bytes per entry); cell + 0 (i8 column), + 1 (i8 row); frame record + 0 (i16 hot spot x), + 2 (i16 hot spot y), + 4 (i16 width, also the row length), + 6 (i16 height), + 8 (ptr picture) |
| Writes | none directly (0x43a60f and 0x44fbc1 write the drawing surface pixels; the 16-byte text buffer is local) |
| Random | none |
| Calls | 0x4323ef WorldMapViewIsometricCellToPoint; 0x428d9a FinishedBuildingOfFamilyFind; 0x43a60f ScreenPictureCopyInClipped; 0x461e8c; 0x44fbc1 TextDrawRightAligned |
| Called by | 0x432dfc WorldMapViewIsometricDraw |
| Data | sprite_groups.json#groups; sprite_groups.json#table_readers |
| Tests |  |

## What it does

Draws the settlement marker of an owned territory on the isometric world map view (spec F23.6, Assets groups 104-110, UI U4.3), at the point of its marker cell (cell list entry + 0x74, 0x4323ef) and only when that point lies inside the view: with a finished Housing, the size frame 0, 4, 8 or 12 of group 104 + the owner's race (population 300 or fewer, more than 300, more than 1,000, more than 2,000; the real population when the local player sees the territory at level 4, else the saved + 0x38) at the point when seen at level 2 or more, and, inside the same Housing test (0x432c71), frame 16 at the point for a finished City Center at any seen level, so a City Center without a finished Housing shows no sign; then, at level 2 or more, the flag (frame 20) at (x - 28, y - 4), and when the population is not 0 the colonist figure (group 86 + race frame 0) at (x + 32, y + 6), the population in hundreds (signed division rounding toward zero, '%d') right-aligned in a 56-pixel field from x at y - 6 in palette entry 255, and the plague sign (group 19 frame 4, the icon the stockpile overlay shows for crop plague) over the figure when territory flag 0x20 is set: a plague under way (F15.2; set 0x447fd3, cleared at the cure 0x447fa2), not the crop-plague flag 0x40. Each picture is copied at its point plus its hot spot with pixel 0 transparent.

## How it is used

The isometric pass 0x432dfc calls it at 0x43313a for each territory in use from territory 1 on (+ 0x7e not 0, + 0x1d bit 0 clear), after the name 0x431c08 and the units 0x43122f or stockpiles 0x431a70 and before the building icons 0x4318af (the top-down pass draws the building icons first), with the font the pass selected (0x44fa8b(0)).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx; push esi; push edi ; 0x432b3a-0x432b42
ptr territory = argument 1                                   ; 0x432b43
ptr view_record = 0x477ed4     # stats-bar part records; part 0 is the world map view, rectangle at + 8 ; 0x432b46
i32 seen_level = sx8(i8[territory + u32[0x4dd920] local_player + 0x66])     # the local player's seen level 0 to 4 ; 0x432b4b-0x432b50
ptr marker_cell = u32[territory + sx8(i8[territory + 0x74]) * 4 + 0x80]     # cell list entry + 0x74 (the marker cell) ; 0x432b55-0x432b59, 0x432b63-0x432b67
i32 cell_column = sx8(i8[marker_cell])                       ; 0x432b60
i32 cell_row = sx8(i8[marker_cell + 1])                      ; 0x432b6e
WorldMapViewIsometricCellToPoint 0x4323ef(cell_column, cell_row, address of point_x, address of point_y)     # i32 point_x = local_0x4, i32 point_y = local_0x8: the cell diamond's point in the window ; 0x432b72-0x432b7c
if point_x < i32[view_record + 8] view_left (signed), return     # left <= x < left + width, else nothing is drawn ; 0x432b81-0x432b87
if i32[view_record + 8] + i32[view_record + 0x10] view_width <= point_x (signed), return ; 0x432b8d-0x432b96
if point_y < i32[view_record + 0xc] view_top (signed), return     # top <= y < top + height ; 0x432b9c-0x432ba2
if i32[view_record + 0xc] + i32[view_record + 0x14] view_height <= point_y (signed), return ; 0x432ba8-0x432bb1
if sx8(i8[territory + 0x20]) + 1 == 0, return     # owner -1: nobody owns the territory ; 0x432bb7-0x432bbc
i32 race = sx8(i8[sx8(i8[territory + 0x20]) * 0x12f * 2 + 0x4ed50e])     # the owner's race, player record + 2 (606-byte records; product signed, lower 32 bits kept) ; 0x432bc2-0x432bcc
local_0xc = race                                             ; 0x432bd4
if sx8(i8[territory + u32[0x4dd920] local_player + 0x66]) == 4     # the seen level read again ; 0x432bd7-0x432be4
    i32 population = sx16(i16[territory + 0x30])     # the real population ; 0x432be6-0x432bea
else
    population = sx16(i16[territory + 0x38])     # the population saved at the last end-of-turn step 7 ; 0x432bec
end
if FinishedBuildingOfFamilyFind 0x428d9a(territory, 0xd, 0) + 1 != 0     # family 13: a finished Housing ; 0x432bf0-0x432bfb
    if population > 0x7d0 (signed)     # more than 2,000 ; 0x432c01-0x432c07
        i32 size_frame = 0xc                                 ; 0x432c09-0x432c0e
    else if population > 0x3e8 (signed)     # more than 1,000 ; 0x432c10-0x432c16
        size_frame = 8                                       ; 0x432c18-0x432c1d
    else if population > 0x12c (signed)     # more than 300 ; 0x432c1f-0x432c25
        size_frame = 4                                       ; 0x432c27-0x432c2c
    else
        size_frame = 0                                       ; 0x432c2e
    end
    if seen_level >= 2 (signed)                              ; 0x432c30-0x432c33
        ptr size_record = u32[0x479950 + race * 12] + (size_frame << 4)     # frame list of sprite group 104 + race, 16-byte frame records ; 0x432c35-0x432c47
        ScreenPictureCopyInClipped 0x43a60f(u32[size_record + 8], point_x + sx16(i16[size_record]), point_y + sx16(i16[size_record + 2]), sx16(i16[size_record + 4]), sx16(i16[size_record + 6]), sx16(i16[size_record + 4]), 0)     # picture, x + hot spot x, y + hot spot y, width, height, row length = width, mode 0 (pixel 0 transparent) ; 0x432c49-0x432c6c
    end
    if FinishedBuildingOfFamilyFind 0x428d9a(territory, 9, 0) + 1 != 0     # family 9: a finished City Center ; 0x432c71-0x432c7c
        ptr center_record = u32[0x479950 + local_0xc * 12] + 0x100     # sprite group 104 + race, frame 16 ; 0x432c7e-0x432c8b
        ScreenPictureCopyInClipped 0x43a60f(u32[center_record + 8], point_x + sx16(i16[center_record]), point_y + sx16(i16[center_record + 2]), sx16(i16[center_record + 4]), sx16(i16[center_record + 6]), sx16(i16[center_record + 4]), 0)     # at the point plus the hot spot ; 0x432c90-0x432cb3
    end
end
if seen_level < 2 (signed), return                           ; 0x432cb8-0x432cbb
ptr flag_record = u32[0x479950 + local_0xc * 12] + 0x140     # sprite group 104 + race, frame 20: the colony flag ; 0x432cc1-0x432cce
ScreenPictureCopyInClipped 0x43a60f(u32[flag_record + 8], point_x + sx16(i16[flag_record]) - 0x1c, point_y + sx16(i16[flag_record + 2]) - 4, sx16(i16[flag_record + 4]), sx16(i16[flag_record + 6]), sx16(i16[flag_record + 4]), 0)     # at (x - 28, y - 4) plus the hot spot ; 0x432cd3-0x432cfc
if population == 0, return                                   ; 0x432d01-0x432d03
ptr figure_record = u32[0x479878 + local_0xc * 12]     # sprite group 86 + race (colonist figures), frame 0 ; 0x432d09-0x432d0f
ScreenPictureCopyInClipped 0x43a60f(u32[figure_record + 8], point_x + sx16(i16[figure_record]) + 0x20, point_y + sx16(i16[figure_record + 2]) + 6, sx16(i16[figure_record + 4]), sx16(i16[figure_record + 6]), sx16(i16[figure_record + 4]), 0)     # at (x + 32, y + 6) plus the hot spot ; 0x432d16-0x432d3f
i32 hundreds = population / 0x64     # signed, rounds toward zero; quotient kept ; 0x432d44-0x432d4c
call 0x461e8c(address of local_0x1c text, 0x47a714 '%d', hundreds)     # C runtime sprintf: the population in hundreds as text (16-byte buffer local_0x1c) ; 0x432d4e-0x432d5d
TextDrawRightAligned 0x44fbc1(point_x, point_y - 6, 0x38, address of local_0x1c text, 0xff)     # ends at the right of a 56-pixel field from x, palette entry 255, in the selected font ; 0x432d60-0x432d75
if (u8[territory + 0x1c] & 0x20) == 0, return     # territory flag 0x20: plague (F15.2), not crop plague (0x40) ; 0x432d7a-0x432d7e
ptr plague_record = u32[0x479554] + 0x40     # sprite group 19 (status icons), frame 4 ; 0x432d80-0x432d85
ScreenPictureCopyInClipped 0x43a60f(u32[plague_record + 8], point_x + sx16(i16[plague_record]) + 0x20, point_y + sx16(i16[plague_record + 2]) + 6, sx16(i16[plague_record + 4]), sx16(i16[plague_record + 6]), sx16(i16[plague_record + 4]), 0)     # at (x + 32, y + 6), over the colonist figure ; 0x432d88-0x432db1
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4     # every return comes here ; 0x432db6-0x432dbc
```
