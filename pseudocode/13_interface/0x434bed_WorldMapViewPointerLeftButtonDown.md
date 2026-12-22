# 0x434bed WorldMapViewPointerLeftButtonDown
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x434bed |
| Name | WorldMapViewPointerLeftButtonDown |
| Range | 0x434bed-0x434f00 787 sha256:c187330242c9b821ccd3550a477e9702630ab5bdb78a9132b50d69806f26a7fe |
| System | 13 |
| File | 13_interface/0x434bed_WorldMapViewPointerLeftButtonDown.md |
| Status | written |
| Build order | 10 |
| Tracker | 1114 |
| Rules | F37.13 |
| Arguments | stdcall ret 0x14; x:i32@[ebp+8] (window x of the press in the map-area window, the lower 16 bits of lParam; the pointer picture's x); y:i32@[ebp+0xc] (window y, the upper 16 bits); inside_x:i32@[ebp+0x10] (x less the map part's left edge, from 0x424ff8); inside_y:i32@[ebp+0x14] (y less the map part's top edge); keys:u8@[ebp+0x18] (the press's wParam, low byte: value 4 MK_SHIFT) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x47faf4:u32 isometric world view switch; 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4ee5a0:i16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, 400 a row); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); 0x47fb68:i16 territory count; 0x4f243e:i8 territory + 0x20 owner (indexed by 0x6ce x number); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x479878:ptr frame list of sprite group 86 + race, colonist figures (12-byte group entries, indexed by 12 x race; its first frame record is used); 0x4dd8cc:u32 map-area window handle (class XenoBackground); 0x47fa98:u32 stockpile display switch; 0x4dd920:u32 local player; 0x477f7c:u32 stockpile slot table 0x477f74 + 8 resource (16 bytes a slot); 0x477f80:u32 stockpile slot table 0x477f74 + 0xc icon frame number in sprite group 8; 0x48276c:frame records of sprite group 8, resource icons, 16 bytes each (the address is used as a number); 0x498550:i8 unit table byte 16 move points (24-byte records from 0x498540); 0x498551:i8 unit table byte 17 move type (1 ground, 2 sea, 3 air); 0x499c20:u32 tutorial runs; 0x499c34:u32 current tutorial step; 0x4d1e70:ptr selected unit; 0x478014:i32 selected territory number; 0x4f243a:u32 territory + 0x1c flags (indexed by 0x6ce x number); territory + 0x66 + local player (i8 seen level 0 to 4), + 0x1a (i16 number), + 0x1c (u32 flags); unit + 0x6 (i8 type), + 0x8 (i8 owner), + 0x38 (ptr territory); frame record + 4 (i16 width), + 6 (i16 height), + 8 (ptr pixels) |
| Writes | 0x4d1e7c:i32 number of the territory whose colonists are on the pointer; 0x4d1e80:u32 resource number of the stockpile on the pointer; 0x4d1e84:i32 territory number the stockpile was picked up from; 0x4d1e70:ptr selected unit (set, or 0 on empty ground); 0x47a720:u32 unit position counter of the world map hit test (0 when a Shift press selects a new unit); 0x478014:i32 selected territory number (the cell's territory); 0x4f243a:u32 territory + 0x1c flags, bit 0 cleared on the old selected territory; cell territory + 0x1c (bit 0 set); the pointer picture record 0x4d1e20-0x4d1e48 through 0x430a66; territory flags bit 1 (value 2) through 0x4350d6, 0x4350f5 and 0x422f48 |
| Random | none |
| Calls | 0x431418 WorldMapViewTopDownPointToCell; 0x43238b WorldMapViewIsometricPointToCell; 0x4350d6 PickerMarkOfAllTerritoriesClear; 0x43417e WorldMapViewTerritoryInformationBlockHitTest; 0x430a66 PointerPictureAttach; 0x4454cd UnitFindByNumber; 0x434b45 SelectedUnitNextOfSameCategory; 0x4350f5 FlagBitsOfAllTerritoriesClear; 0x422f48 ReachableTerritoriesSearch; 0x430b24 UnitIconFrameRecord; 0x425168 MapAreaRedraw; 0x42521a WorldMapViewSatellitePanelRefresh |
| Called by | 0x425a5b MapAreaPointerLeftButtonDown |
| Data | sprite_groups.json#groups; units.csv |
| Tests |  |

## What it does

The world view's left press on the map part (F37.13): it finds the map cell under the point (top-down 0x431418 or isometric 0x43238b; off the map nothing happens), clears the reach marks (0x4350d6) and asks the hit test 0x43417e what lies there among the local player's things: on empty ground it clears the selected unit and its marks; on a territory marker it puts a colonist figure of the owner's race on the pointer with the drop routine 0x434649; with the stockpile display on and seen level 4 it puts that resource's icon on the pointer (resource in 0x4d1e80, territory in 0x4d1e84, drop 0x434904); on a unit, with Shift and not in the tutorial, it selects the unit (or the next of its category, 0x434b45, when it is already selected) and marks its reach (0x422f48, move type 1 counted as 5), otherwise (outside the tutorial, or at tutorial step 28 only) it marks the unit's reach, puts its icon on the pointer with the drop routine 0x434387 and selects it. Unless the tutorial refused the press, the cell's territory then becomes the selected territory (bit 0 of + 0x1c moved, 0x478014) and the map and satellite map are redrawn.

## How it is used

Called only by the map-area left press 0x425a5b (WM_LBUTTONDOWN through the window procedure 0x425ebc, and again on each pointer move with the left button held and Shift up, 0x425b38) when nothing is on the pointer, the point is in the map part (0x424ff8 part 0) and the view is the world view (0x47fa9c = 0); the release 0x425e9b or the next press drops what it put on the pointer. Draw order: it draws no random number itself; every press on a map cell that the tutorial does not refuse (0x434e37-0x434e4a) ends with the map redraw MapAreaRedraw 0x425168 (0x434eed), and since this routine runs only in the world view, in the isometric drawing (0x47faf4 not 0) that runs WorldMapViewIsometricDraw 0x432dfc, whose sound tick 0x44e7fa can make first-generator draws in its music tick 0x44f5a3 (at most one per tick, only when a track ends during the drawing, as 0x432dfc says); in the top-down view (0x47faf4 = 0) nothing draws, and no other callee draws.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x434bed-0x434bf5
# i32 column (local_0x4) and row (local_0x8) are written by the point-to-cell routines; ptr icon_frame is local_0xc
i32 inside_y = argument 4     # the point less the map part's top edge ; 0x434bf6
i32 inside_x = argument 3     # the point less the map part's left edge ; 0x434bf9
if u32[0x47faf4] isometric_world_view == 0                         ; 0x434bfc-0x434c03
    WorldMapViewTopDownPointToCell 0x431418(inside_x, inside_y, address of column, address of row) ; 0x434c05-0x434c14
else
    WorldMapViewIsometricPointToCell 0x43238b(inside_x, inside_y, address of column, address of row) ; 0x434c16-0x434c20
end
if column < 0 (signed), go to done     # off the map: nothing happens ; 0x434c25-0x434c29
if sx8(i8[0x47fb6a] world_width_in_cells) <= column (signed), go to done ; 0x434c2f-0x434c39
if row < 0 (signed), go to done                                    ; 0x434c3f-0x434c43
if sx8(i8[0x47fb6b] world_height_in_cells) <= row (signed), go to done ; 0x434c49-0x434c53
ptr cell_territory = 0x4f241e territory_records + sx16(i16[0x4ee5a0 + row * 400 + column * 10]) * 0x6ce     # world cell + 2: territory number; products signed, lower 32 bits kept ; 0x434c59-0x434c74
PickerMarkOfAllTerritoriesClear 0x4350d6()     # clears flag + 0x1c bit 1 (value 2) on every territory: the selected unit's reach marks ; 0x434c7a
i32 hit = WorldMapViewTerritoryInformationBlockHitTest 0x43417e(column, row, 0)     # 0: only the local player's units and territories; -1 nothing, a territory number (colonists), a stockpile slot | 0xF000, or a unit number ; 0x434c7f-0x434c8c
if hit == -1     # empty ground                                    ; 0x434c8e-0x434c91
    if u32[0x4d1e70] selected_unit != 0                            ; 0x434eb7-0x434ebe
        FlagBitsOfAllTerritoriesClear 0x4350f5(2)     # the reach marks ; 0x434ec0-0x434ec2
        u32[0x4d1e70] selected_unit = 0                            ; 0x434ec7-0x434ec9
    end
else if hit <= sx16(i16[0x47fb68] territory_count) (signed)     # a territory marker: its colonists go on the pointer ; 0x434c97-0x434ca0
    i32 race = sx8(i8[0x4ed50e + sx8(i8[0x4f243e + hit * 0x6ce]) * 0x25e])     # territory + 0x20 owner, then player records + 2 race (index x 0x367 x 2, x 0x12f x 2) ; 0x434ca2-0x434cb6
    ptr frame = u32[0x479878 + race * 12]     # frame list of sprite group 86 + race (colonist figures): its first frame record ; 0x434cbe-0x434cc1
    u32[0x4d1e7c] territory_whose_colonists_are_on_the_pointer = hit ; 0x434cc8
    PointerPictureAttach 0x430a66(u32[0x4dd8cc] map_area_window, u32[frame + 0x8], argument 1, argument 2, sx16(i16[frame + 0x4]), sx16(i16[frame + 0x6]), 0, 0x434649)     # pixels, window point (x, y), width, height, anchor 0 centered, drop routine ColonistsDropOnWorldMapTerritory 0x434649; the result is not read ; 0x434cce-0x434cf3
else if u32[0x47fa98] stockpile_display != 0 and sx8(i8[cell_territory + 0x66 + u32[0x4dd920] local_player]) == 4     # the local player's seen level 4: a stockpile goes on the pointer ; 0x434cf8-0x434d0e
    u32 slot = hit & 0xff     # stockpile slot 0 to 9 ; 0x434d10
    ptr icon_frame_record = 0x48276c + u32[0x477f80 + slot * 16] * 16     # slot + 0xc: icon frame of sprite group 8 (16-byte frame records); shifts wrap ; 0x434d16-0x434d24
    u32[0x4d1e80] resource_on_the_pointer = u32[0x477f7c + slot * 16]     # slot + 8: resource number ; 0x434d2a-0x434d33
    u32[0x4d1e84] territory_the_stockpile_was_picked_up_from = sx16(i16[0x4ee5a0 + row * 400 + column * 10])     # the cell's territory number ; 0x434d39-0x434d4e
    PointerPictureAttach 0x430a66(u32[0x4dd8cc] map_area_window, u32[icon_frame_record + 0x8], argument 1, argument 2, sx16(i16[icon_frame_record + 0x4]), sx16(i16[icon_frame_record + 0x6]), 0, 0x434904)     # drop routine 0x434904 (resource transfer or sale, R6, R7); the result is not read ; 0x434d54-0x434d79
else
    # any other hit is taken as a unit number
    ptr unit = UnitFindByNumber 0x4454cd(hit)     # unit record, or 0 ; 0x434d7e-0x434d84
    if unit != 0                                                   ; 0x434d86-0x434d88
        i32 move_type = sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24])     # unit + 6 type; unit table byte 17 move type ; 0x434d8e-0x434d95
        if move_type == 1, move_type = 5     # ground counts as ground that may also enter its own oceans ; 0x434d9d-0x434da2
        if u32[0x499c20] tutorial_runs == 0 and (u8 argument 5 & 4) != 0     # argument 5: the press's wParam; value 4 MK_SHIFT ; 0x434da7-0x434db8
            if u32[0x4d1e70] selected_unit != 0 and unit == u32[0x4d1e70] ; 0x434dba-0x434dc9
                SelectedUnitNextOfSameCategory 0x434b45()     # Shift on the selected unit: the next one of its category ; 0x434dcb-0x434dd0
            else
                u32[0x47a720] hit_test_position_counter = 0        ; 0x434dd2-0x434dd4
                u32[0x4d1e70] selected_unit = unit                 ; 0x434dd9
            end
            FlagBitsOfAllTerritoriesClear 0x4350f5(2)     # the old reach marks ; 0x434ddf-0x434de1
            if u32[0x4d1e70] selected_unit != 0                    ; 0x434de6-0x434ded
                ptr selected = u32[0x4d1e70]                       ; 0x434df3
                i32 selected_move_type = sx8(i8[0x498551 + sx8(i8[selected + 0x6]) * 24]) ; 0x434df9-0x434e00
                if selected_move_type == 1, selected_move_type = 5 ; 0x434e08-0x434e0d
                ReachableTerritoriesSearch 0x422f48(u32[selected + 0x38], sx8(i8[0x498550 + sx8(i8[selected + 0x6]) * 24]), selected_move_type, sx8(i8[selected + 0x8]), 2)     # unit + 0x38 its territory, unit table byte 16 move points, unit + 8 owner; marks with value 2 ; 0x434e12-0x434e32
            end
        else
            if u32[0x499c20] tutorial_runs != 0 and u32[0x499c34] current_tutorial_step != 28, go to done     # in the tutorial a press on a unit acts at step 28 only ; 0x434e37-0x434e4a
            ptr icon_frame = UnitIconFrameRecord 0x430b24(sx8(i8[unit + 0x8]), sx8(i8[unit + 0x6]))     # owner, type ; 0x434e4f-0x434e5e
            ReachableTerritoriesSearch 0x422f48(u32[unit + 0x38], sx8(i8[0x498550 + sx8(i8[unit + 0x6]) * 24]), move_type, sx8(i8[unit + 0x8]), 2) ; 0x434e61-0x434e7c
            PointerPictureAttach 0x430a66(u32[0x4dd8cc] map_area_window, u32[icon_frame + 0x8], argument 1, argument 2, sx16(i16[icon_frame + 0x4]), sx16(i16[icon_frame + 0x6]), 0, 0x434387)     # drop routine UnitDropOnWorldMapTerritory 0x434387; the result is not read ; 0x434e81-0x434eaa
            u32[0x4d1e70] selected_unit = unit                     ; 0x434eaf-0x434eb5
        end
    end
end
# every path that did not go to done: the cell's territory becomes the selected territory (as 0x435117 does, without its test and its picker-mark clear)
u32[0x4f243a + u32[0x478014] selected_territory * 0x6ce] = u32[0x4f243a + u32[0x478014] * 0x6ce] & 0xfffffffe     # territory + 0x1c bit 0 cleared on the old one; index x 0x367 x 2 ; 0x434ece-0x434ed8
u32[cell_territory + 0x1c] = u32[cell_territory + 0x1c] | 1        ; 0x434ee0
u32[0x478014] selected_territory = sx16(i16[cell_territory + 0x1a])     # territory + 0x1a: its number ; 0x434ee4-0x434ee8
MapAreaRedraw 0x425168()                                           ; 0x434eed
WorldMapViewSatellitePanelRefresh 0x42521a()                       ; 0x434ef2
done: frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14 ; 0x434ef7-0x434efd
```
