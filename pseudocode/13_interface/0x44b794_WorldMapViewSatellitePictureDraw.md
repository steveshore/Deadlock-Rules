# 0x44b794 WorldMapViewSatellitePictureDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44b794 |
| Name | WorldMapViewSatellitePictureDraw |
| Range | 0x44b794-0x44bb65 977 sha256:ebd72588af86fa5af778faf50f97121fb7fe56ae00b1e869962c1636f4574246 |
| System | 13 |
| File | 13_interface/0x44b794_WorldMapViewSatellitePictureDraw.md |
| Status | written |
| Build order | 5 |
| Tracker | 1662 |
| Rules | UI U4.5 |
| Arguments | stdcall ret 0x14; x:i32@[ebp+8] (left edge on the current surface); y:i32@[ebp+0xc] (top edge); scale:i32@[ebp+0x10] (pixels per cell); mode:i32@[ebp+0x14] (0 Satellite Map, 1 view frame only, 2 Combat Report picker, 3 the other pickers, 4 debug highlight); backdrop:u32@[ebp+0x18] (not 0: draw the world picture first) |
| Returns | none |
| Reads | 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row table; 0x4d2d7c:i32 current surface row step; 0x47fb68:i16 territory count; 0x4f2aec:address territory record 1; 0x4dd920:i32 local player; 0x478014:i32 current territory number; 0x47fa9c:u32 view (0 world); 0x47faf4:u32 isometric world view switch; 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4bf67c:i32 visible columns of the top-down view; 0x4bf680:i32 visible rows of the top-down view; 0x478018:i32 top-down view scroll position, columns; 0x47801c:i32 top-down view scroll position, rows; 0x477ee4:i32 view width; 0x477ee8:i32 view height; 0x4ed500:u32 turn number; 0x480c75 text '%d'; territory + 0x1a:i16 number; territory + 0x1c:u8 flags (2 picked, 4 cannot be picked); territory + 0x20:i8 owner; territory + 0x24:u16 debug value; territory + 0x66:i8 seen level by player (indexed); territory + 0x74:i8 marker cell; territory + 0x7e:u8 cell count; territory + 0x80:ptr cell list (indexed); world cell + 0:i8 column; world cell + 1:i8 row |
| Writes | the corner cells and points at [ebp-0x40] to [ebp-4] (through 0x43238b and 0x44b765); the 16-byte text at [ebp-0x58] |
| Random | none |
| Calls | 0x43ef69 OverviewMapBackdropSampleScaled; 0x44b58f WorldMapViewSatelliteTerritoryCellsFillByMode; 0x44b434 WorldMapViewSatelliteTerritoryBordersDraw; 0x43a1b8 BoxOutlineDrawInClipBox; 0x43238b WorldMapViewIsometricPointToCell; 0x44b765 WorldMapViewSatelliteCellToPoint; 0x43a425 BoxLineBetweenPointsDrawInClipBox; 0x461e8c; 0x44faf7 TextDraw; 0x42f6c7 BattleRecordOfTerritoryWatchableByPlayer; 0x44b63f WorldMapViewSatelliteTerritoryMarkersDraw |
| Called by | 0x420755; 0x44bb65 WorldMapViewSatellitePanelDraw; 0x45ed10 TerritoryPickerMapDraw |
| Data | strings.json#tables.code_literals |
| Tests |  |

## What it does

Draws an overview map: the world backdrop when asked, then every territory by mode, then the race markers (modes 0, 2 and 3). Mode 0 darkens territories seen below level 2, draws borders and frames the visible part of the world view; modes 2 and 3 lighten the picked territory and darken those that cannot be picked; mode 4 fills each territory with its debug value (+ 0x24) and prints it.

## How it is used

Mode 0 is the Satellite Map panel (0x44bb65), modes 2 (Combat Report) and 3 the territory pickers' map (0x45ed10), mode 4 the debug highlight 0x420755; no caller passes mode 1.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x58; push ebx; push esi; push edi     # 0x58 bytes of locals: the corners below, and a 16-byte text at local_0x58 ; 0x44b794-0x44b79c
i32 mode = argument 4                                        ; 0x44b79d
if ptr[0x4d2d6c] surface_pixels == 0                         ; 0x44b7a0-0x44b7a7
    return     # no current surface: nothing is drawn; jumps to the frame exit ; 0x44b7a7
end
# argument 1 = x, argument 2 = y, argument 3 = scale (pixels per cell)
if argument 5 != 0     # draw the backdrop                   ; 0x44b7ad-0x44b7b1
    ptr target = ptr[0x4d2d6c] surface_pixels + u32[ptr[0x4d2d70] surface_row_table + argument 2 * 4] + argument 1     # the pixel (x, y) ; 0x44b7bc-0x44b7cd
    OverviewMapBackdropSampleScaled 0x43ef69(target, argument 3, i32[0x4d2d7c] surface_row_step) ; 0x44b7b3-0x44b7d1
end
i32 territory_number = 1                                     ; 0x44b7d6
ptr territory = 0x4f2aec     # territory record 1            ; 0x44b7db
while territory_number <= sx16(i16[0x47fb68]) territory_count (signed)     # tested before each pass; the jump at 0x44b7e0 enters the loop at this test ; 0x44b7e0, 0x44bad6-0x44badf
    if mode == 0     # the Satellite Map panel               ; 0x44b7e5-0x44b7ea
        if sx8(i8[territory + i32[0x4dd920] local_player + 0x66]) < 2 (signed)     # seen level of the local player ; 0x44b803-0x44b810
            WorldMapViewSatelliteTerritoryCellsFillByMode 0x44b58f(territory, argument 1, argument 2, argument 3, -2, 0)     # fill mode 0: two shades darker ; 0x44b812-0x44b820
        end
        if territory_number == i32[0x478014] current_territory ; 0x44b825-0x44b82b
            WorldMapViewSatelliteTerritoryBordersDraw 0x44b434(territory, argument 1, argument 2, argument 3, 0xff)     # palette color 255 ; 0x44b82d-0x44b841
        else
            WorldMapViewSatelliteTerritoryBordersDraw 0x44b434(territory, argument 1, argument 2, argument 3, -1)     # -1: the color of the Change Borders setting ; 0x44b843-0x44b84f
        end
    end
    if mode == 0 or mode == 1     # mode 0 runs on into this block; no caller passes mode 1 ; 0x44b7ec
        # the frame round the visible part of the world map; drawn again for every territory
        if u32[0x47fa9c] view == 0     # 0 = the world view  ; 0x44b854-0x44b85b
            if u32[0x47faf4] isometric_view == 0     # the top-down view ; 0x44b861-0x44b868
                if sx8(i8[0x47fb6a]) world_width > i32[0x4bf67c] visible_columns (signed) or sx8(i8[0x47fb6b]) world_height > i32[0x4bf680] visible_rows (signed) ; 0x44b86a-0x44b886
                    i32 frame_height = argument 3 * i32[0x4bf680] visible_rows ; 0x44b890-0x44b899
                    i32 frame_width = argument 3 * i32[0x4bf67c] visible_columns ; 0x44b89a-0x44b8a3
                    i32 frame_top = i32[0x47801c] scroll_row * argument 3 + argument 2 ; 0x44b8a4-0x44b8af
                    i32 frame_left = i32[0x478018] scroll_column * argument 3 + argument 1 ; 0x44b8b0-0x44b8bb
                    BoxOutlineDrawInClipBox 0x43a1b8(frame_left, frame_top, frame_width, frame_height, 12, 0)     # palette color 12; mode 0: a plain outline ; 0x44b88c-0x44b8c1
                end
            else
                i32 view_width = i32[0x477ee4]     # local_0x44 ; 0x44b8c6-0x44b8cb
                i32 view_height = i32[0x477ee8]     # local_0x48 ; 0x44b8ce-0x44b8d3
                # the world cells under the four corners of the view; each call stores a column and a row
                WorldMapViewIsometricPointToCell 0x43238b(0, 0, address of top_left_column, address of top_left_row)     # local_0x4, local_0x14 ; 0x44b8d6-0x44b8e2
                WorldMapViewIsometricPointToCell 0x43238b(0, view_height, address of bottom_left_column, address of bottom_left_row)     # local_0x8, local_0x18 ; 0x44b8e7-0x44b8f4
                WorldMapViewIsometricPointToCell 0x43238b(view_width, 0, address of top_right_column, address of top_right_row)     # local_0xc, local_0x1c ; 0x44b8f9-0x44b906
                WorldMapViewIsometricPointToCell 0x43238b(view_width, view_height, address of bottom_right_column, address of bottom_right_row)     # local_0x10, local_0x20 ; 0x44b90b-0x44b919
                # the same corners as points of the Satellite Map panel (its own corner and cell size, not arguments 1 to 3)
                WorldMapViewSatelliteCellToPoint 0x44b765(top_left_column, top_left_row, address of top_left_x, address of top_left_y)     # local_0x24, local_0x34 ; 0x44b91e-0x44b92c
                WorldMapViewSatelliteCellToPoint 0x44b765(bottom_left_column, bottom_left_row, address of bottom_left_x, address of bottom_left_y)     # local_0x28, local_0x38 ; 0x44b931-0x44b93f
                WorldMapViewSatelliteCellToPoint 0x44b765(top_right_column, top_right_row, address of top_right_x, address of top_right_y)     # local_0x2c, local_0x3c ; 0x44b944-0x44b952
                WorldMapViewSatelliteCellToPoint 0x44b765(bottom_right_column, bottom_right_row, address of bottom_right_x, address of bottom_right_y)     # local_0x30, local_0x40 ; 0x44b957-0x44b965
                # four lines in palette color 0xda
                BoxLineBetweenPointsDrawInClipBox 0x43a425(bottom_left_x, bottom_left_y, top_left_x, top_left_y, 0xda) ; 0x44b96a-0x44b97b
                BoxLineBetweenPointsDrawInClipBox 0x43a425(bottom_left_x, bottom_left_y, bottom_right_x, bottom_right_y, 0xda) ; 0x44b980-0x44b991
                BoxLineBetweenPointsDrawInClipBox 0x43a425(top_left_x, top_left_y, top_right_x, top_right_y, 0xda) ; 0x44b996-0x44b9a7
                BoxLineBetweenPointsDrawInClipBox 0x43a425(bottom_right_x, bottom_right_y, top_right_x, top_right_y, 0xda) ; 0x44b9ac-0x44b9c2
            end
        end
    else if mode == 2 or mode == 3     # the territory pickers: 2 Combat Report, 3 every other one ; 0x44b7ee-0x44b7f2
        if (u8[territory + 0x1c] & 2) != 0     # the picked territory ; 0x44b9c7-0x44b9cb
            WorldMapViewSatelliteTerritoryCellsFillByMode 0x44b58f(territory, argument 1, argument 2, argument 3, 3, 0)     # fill mode 0: three shades lighter ; 0x44b9cd-0x44b9db
            WorldMapViewSatelliteTerritoryBordersDraw 0x44b434(territory, argument 1, argument 2, argument 3, 0xff)     # palette color 255 ; 0x44b9e0-0x44b9f4
        else if (u8[territory + 0x1c] & 4) != 0     # a territory that cannot be picked ; 0x44b9f9-0x44b9fd
            WorldMapViewSatelliteTerritoryCellsFillByMode 0x44b58f(territory, argument 1, argument 2, argument 3, -3, 0)     # fill mode 0: three shades darker ; 0x44b9ff-0x44ba0d
            WorldMapViewSatelliteTerritoryBordersDraw 0x44b434(territory, argument 1, argument 2, argument 3, 0)     # palette color 0 ; 0x44ba12-0x44ba23
        else
            WorldMapViewSatelliteTerritoryBordersDraw 0x44b434(territory, argument 1, argument 2, argument 3, -1)     # -1: the color of the Change Borders setting ; 0x44ba28-0x44ba39
        end
    else if mode == 4     # the debug highlight 0x420755     ; 0x44b7f8
        if u16[territory + 0x24] debug_value != 0            ; 0x44ba3e-0x44ba43
            WorldMapViewSatelliteTerritoryCellsFillByMode 0x44b58f(territory, argument 1, argument 2, argument 3, u16[territory + 0x24] & 0xff, 1)     # fill mode 1: the value's low byte as the palette color ; 0x44ba45-0x44ba5b
            if u8[territory + 0x7e] cell_count != 0 and sx8(i8[territory + 0x74]) marker_cell != -1 ; 0x44ba60-0x44ba6b
                call 0x461e8c(address of local_0x58, 0x480c75 "%d", sx16(i16[territory + 0x24]))     # C runtime sprintf: the value as a signed number; cdecl, the caller removes 12 bytes ; 0x44ba6d-0x44ba80
                i32 text_x = sx8(i8[ptr[territory + sx8(i8[territory + 0x74]) * 4 + 0x80]]) * argument 3 + argument 1     # the marker cell's column ; 0x44ba83-0x44ba94
                i32 text_y = (sx8(i8[ptr[territory + sx8(i8[territory + 0x74]) * 4 + 0x80] + 1]) - 1) * argument 3 + argument 2     # one cell above the marker cell's row ; 0x44ba97-0x44baab
                TextDraw 0x44faf7(text_x, text_y, address of local_0x58, 0xff)     # palette color 255 ; 0x44baae-0x44bab9
            end
        end
        WorldMapViewSatelliteTerritoryBordersDraw 0x44b434(territory, argument 1, argument 2, argument 3, 0)     # palette color 0 ; 0x44babe-0x44baca
    end
    # any other mode draws nothing for the territory         ; 0x44b7fe
    territory_number = territory_number + 1                  ; 0x44bacf
    territory = territory + 0x6ce                            ; 0x44bad0
end
if mode != 3 and mode != 0 and mode != 2                     ; 0x44bae5-0x44baf1
    return     # no race markers; jumps to the frame exit    ; 0x44baf1
end
territory_number = 1                                         ; 0x44baf3
territory = 0x4f2aec     # territory record 1                ; 0x44baf8
while territory_number <= sx16(i16[0x47fb68]) territory_count (signed)     # tested before each pass; the jump at 0x44bafd enters the loop at this test ; 0x44bafd, 0x44bb51-0x44bb5a
    u32 draw_marker = 0                                      ; 0x44baff
    if mode != 2     # modes 0 and 3                         ; 0x44baff-0x44bb02
        # an owned territory, on turn 0 or seen by the local player at level 1 or more
        if sx8(i8[territory + 0x20]) owner != -1 and (u32[0x4ed500] turn_number == 0 or sx8(i8[territory + i32[0x4dd920] local_player + 0x66]) >= 1 (signed)) ; 0x44bb04-0x44bb1f
            draw_marker = 1     # jumps to the drawing       ; 0x44bb12, 0x44bb1f
        end
    else     # mode 2 (tested again)                         ; 0x44bb21-0x44bb24
        # a battle in the territory that the local player may watch
        draw_marker = BattleRecordOfTerritoryWatchableByPlayer 0x42f6c7(sx16(i16[territory + 0x1a]), i32[0x4dd920] local_player) ; 0x44bb26-0x44bb31
    end
    if draw_marker != 0                                      ; 0x44bb36-0x44bb38
        WorldMapViewSatelliteTerritoryMarkersDraw 0x44b63f(territory, argument 1, argument 2, argument 3, mode) ; 0x44bb3a-0x44bb45
    end
    territory_number = territory_number + 1                  ; 0x44bb4a
    territory = territory + 0x6ce                            ; 0x44bb4b
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14 ; 0x44bb5c-0x44bb62
```
