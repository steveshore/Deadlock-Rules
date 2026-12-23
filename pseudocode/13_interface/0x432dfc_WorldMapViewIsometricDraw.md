# 0x432dfc WorldMapViewIsometricDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x432dfc |
| Name | WorldMapViewIsometricDraw |
| Range | 0x432dfc-0x433174 888 sha256:a33d9bdac1e0ed1079c439c6c14636335c89ef139b23b42283de91887ed211a2 |
| System | 13 |
| File | 13_interface/0x432dfc_WorldMapViewIsometricDraw.md |
| Status | written |
| Build order | 8 |
| Tracker | 1082 |
| Rules | UI U4.3 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x477ed4:address screen-part records, 0x20 bytes each (the address is used as a number; record 0 is the map view: +8 left edge 0x477edc, +0xc top edge 0x477ee0); 0x4d1e68:i32 isometric view shown width in pixels; 0x4d1e6c:i32 isometric view shown height in pixels; 0x4d2d74:i32 current surface width (also its address, used as a number); 0x4d2d78:i32 current surface height (also its address, used as a number); 0x4d1e58:i32 column clip box left (read back); 0x4d1e5c:i32 column clip box top (read back); 0x4d1e60:i32 column clip box right (read back); 0x4d1e64:i32 column clip box bottom (read back); 0x47a70c:i32 isometric view origin x; 0x47a710:i32 isometric view origin y; 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4dd888:i32 world picture row length in bytes; 0x4dd87c:ptr world picture color map; 0x4dd880:ptr world picture height bytes; 0x4ee59e:address world cell records, 0x190 bytes per row, 10 per cell (the address is used as a number); cell+0x2:i16 territory number; cell+0x4:i8 border edge mask; cell+0x6:i8 road links; 0x4f241e:address territory records, 0x6ce bytes each (the address is used as a number); 0x4f2aec:address territory record 1 (the address is used as a number); territory+0x1c:u8 flags (bit 0 selected, bit 1 marked in a picker); territory+0x1d:u8 bit 0 unused slot; territory+0x7e:u8 cell count; territory+0x66+player:i8 seen level of the local player; 0x47faf8:u32 Change Borders setting (0, 1 or 2); 0x47fa98:u32 stockpile display switch (0 units, else stockpiles); 0x4dd920:u32 local player; 0x47fb68:i16 territory count; 0x4dd8fc:u32 screen font |
| Writes | 0x4d1e58:i32 column clip box left (the larger of 0 and the view's left); 0x4d1e5c:i32 column clip box top (the larger of 0 and the view's top); 0x4d1e60:i32 column clip box right (the smaller of the surface width and view left + shown width - 1); 0x4d1e64:i32 column clip box bottom (the smaller of the surface height and view top + shown height - 1); the map picture, surface 1 (through the callees) |
| Random | none |
| Calls | 0x439f66 ScreenSurfaceSelectAsCurrent; 0x43a565 BoxFillByModeInClipBox; 0x439eda ClipBoxSetInsideSurface; 0x448f48 ScreenColumnTopTableFill; 0x432dbf RoadStyleOfLocalPlayer; 0x44e7fa SoundTick; 0x4327ad WorldMapViewIsometricCellDiamondHighlightedWithRoadsDraw; 0x432622 WorldMapViewIsometricCellDiamondHighlightedDraw; 0x432438 WorldMapViewIsometricCellDiamondWithRoadsDraw; 0x432064 WorldMapViewIsometricCellDiamondDraw; 0x4329c5 WorldMapViewIsometricCellBordersDraw; 0x44fa8b FontSelect; 0x431c08 WorldMapViewTerritoryNameDraw; 0x431a70 WorldMapViewStockpilesDraw; 0x43122f WorldMapViewTerritoryUnitIconsDraw; 0x432b3a WorldMapViewIsometricSettlementMarkerDraw; 0x4318af WorldMapViewBuildingIconsDraw |
| Called by | 0x425168 MapAreaRedraw; 0x4253ce MapAreaLayOutAgainAndRedraw |
| Data | none |
| Tests |  |

## What it does

Draws the whole isometric world map view on surface 1 (UI U4.3): fills the view with palette 0, sets the drawing clip box and the column clip box 0x4d1e58-0x4d1e64, then draws the cell diamonds screen row by screen row from the bottom up (highlighted when the territory is selected or marked in a picker, with road pieces when the cell has road links) with each cell's borders while Change Borders is not 0, and last the overlays of U4.4 for every territory in use: name, stockpiles or unit icons, settlement marker, building icons.

## How it is used

The map redraw 0x425168 (after selecting surface 1 clipped to the map view, 0x425133; then it redraws the picture on the pointer, 0x430962, and invalidates the view less its scroll bars) and the relayout 0x4253ce (after dropping the pointer picture, removing the scroll bars, laying the window out, 0x424d2f, and selecting surface 1; then the stats bar parts when shown, the scroll bars and an invalidation of the whole window) call it when the world view is shown (0x47fa9c = 0) and isometric (0x47faf4 not 0), else the top-down twin 0x431c82. It draws no random number itself; every fourth run of diamonds it calls the sound tick 0x44e7fa, whose music tick 0x44f5a3 makes at most one first-generator draw per call (the wait draw at 0x44f62f when a race track has ended, or one track draw at 0x44f662, 0x44f66f or 0x44f6a8 when a track starts), so those draws come in the order of the runs and only when a track ends during the drawing; no other callee draws.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x38; push ebx; push esi; push edi ; 0x432dfc-0x432e04
ptr view_part = 0x477ed4     # screen-part record 0, the map view: +8 left 0x477edc, +0xc top 0x477ee0 ; 0x432e05
ScreenSurfaceSelectAsCurrent 0x439f66(1)     # surface 1, the map picture; its drawing clip box becomes the whole surface ; 0x432e0a-0x432e0c
BoxFillByModeInClipBox 0x43a565(i32[view_part + 0x8], i32[view_part + 0xc], i32[0x4d1e68] isometric shown width, i32[0x4d1e6c] isometric shown height, 0, 1)     # mode 1: fill the view with palette 0 ; 0x432e11-0x432e27
// The column clip box 0x4d1e58-0x4d1e64, read by the diamond and column draws
i32 zero_left = 0                                                ; 0x432e2c-0x432e2e
if zero_left > i32[view_part + 0x8] (signed)                     ; 0x432e31-0x432e37
    ptr left_source = address of zero_left                       ; 0x432e39-0x432e3c
else
    left_source = view_part + 0x8                                ; 0x432e3e
end
u32[0x4d1e58] column clip box left = i32[left_source]     # the larger of 0 and the view's left ; 0x432e41-0x432e43
i32 zero_top = 0                                                 ; 0x432e48-0x432e4a
if zero_top > i32[view_part + 0xc] (signed)                      ; 0x432e4d-0x432e53
    ptr top_source = address of zero_top                         ; 0x432e55-0x432e58
else
    top_source = view_part + 0xc                                 ; 0x432e5a
end
u32[0x4d1e5c] column clip box top = i32[top_source]     # the larger of 0 and the view's top ; 0x432e5d-0x432e5f
i32 last_column = i32[view_part + 0x8] + i32[0x4d1e68] - 1       ; 0x432e64-0x432e6e
if i32[0x4d2d74] current surface width < last_column (signed)    ; 0x432e71-0x432e79
    ptr right_source = 0x4d2d74     # the surface width          ; 0x432e7b-0x432e80
else
    right_source = address of last_column                        ; 0x432e82
end
u32[0x4d1e60] column clip box right = i32[right_source]     # the smaller of the surface width and view left + width - 1 ; 0x432e85-0x432e87
i32 last_row = i32[view_part + 0xc] + i32[0x4d1e6c] - 1          ; 0x432e8c-0x432e96
if i32[0x4d2d78] current surface height < last_row (signed)      ; 0x432e99-0x432ea1
    ptr bottom_source = 0x4d2d78     # the surface height        ; 0x432ea3-0x432ea8
else
    bottom_source = address of last_row                          ; 0x432eaa
end
u32[0x4d1e64] column clip box bottom = i32[bottom_source]     # the smaller of the surface height and view top + height - 1 ; 0x432ead-0x432eaf
ClipBoxSetInsideSurface 0x439eda(i32[view_part + 0x8], i32[view_part + 0xc], i32[0x4d1e68], i32[0x4d1e6c]) ; 0x432eb4-0x432ec6
ScreenColumnTopTableFill 0x448f48(u32[0x4d1e64])     # every screen column starts empty at the column clip box bottom ; 0x432ecb-0x432ed1
// The first run: the bottom screen row of diamonds
i32 origin_x = i32[0x47a70c] isometric origin x                  ; 0x432ed6
i32 rows_down = i32[0x4d1e6c]                                    ; 0x432edc
if rows_down < 0 (signed), rows_down = rows_down + 0x1f          ; 0x432ee1-0x432ee5
rows_down = rows_down >> 5 (signed)     # with the line above: shown height / 32, rounded toward zero ; 0x432ee8
rows_down = rows_down + i32[0x47a710] isometric origin y         ; 0x432eeb
if origin_x < 0 (signed)                                         ; 0x432ef1-0x432ef3
    i32 halving_value = origin_x - 1                             ; 0x432ef5-0x432ef8
else
    halving_value = origin_x                                     ; 0x432efa
end
i32 half_origin_x = halving_value >> 1 (signed)                  ; 0x432efc-0x432efe
if half_origin_x < 0 (signed), half_origin_x = half_origin_x + (halving_value & 1)     # the bit shifted out; with the lines above: origin x / 2 rounded down (toward minus infinity) ; 0x432f00-0x432f02
i32 run_start_column = half_origin_x + rows_down                 ; 0x432f05-0x432f07
i32 half_again = halving_value >> 1 (signed)     # the same half, worked out again ; 0x432f0a
if half_again < 0 (signed), half_again = half_again + (halving_value & 1)     # the bit shifted out ; 0x432f0c-0x432f0e
i32 run_start_row = rows_down - half_again - 1                   ; 0x432f11-0x432f14
u32 road_style = RoadStyleOfLocalPlayer 0x432dbf()               ; 0x432f17-0x432f1c
i32 run_start_x = i32[0x4d1e58]                                  ; 0x432f1f-0x432f24
if (origin_x & 1) != 0     # origin x odd                        ; 0x432f27-0x432f2a
    u32 step_column_next = 0     # the next run moves its start one row up the map ; 0x432f2c-0x432f2e
    run_start_x = run_start_x - 0x20                             ; 0x432f31-0x432f35
else
    step_column_next = 1     # the next run moves its start one column back ; 0x432f37
end
u32 run_count = 0                                                ; 0x432f3e-0x432f40
i32 y = i32[0x4d1e64]     # the runs go from the column clip box bottom up  ; 0x432f43-0x432f48
while i32[0x4d1e5c] - 0x10 <= y (signed)     # tested before each run ; 0x432f4b, 0x4330e2-0x4330ed
    run_count = run_count + 1                                    ; 0x432f50
    if (trunc8(run_count) & 3) == 0, SoundTick 0x44e7fa(0)     # every fourth run ; 0x432f53-0x432f5c
    i32 row = run_start_row                                      ; 0x432f61-0x432f64
    i32 column = run_start_column                                ; 0x432f67-0x432f6a
    // picture_offset: the cell's bottom pixel row in the world picture: row x 32 x row length + 31 x row length + column x 32
    i32 picture_offset = row * i32[0x4dd888] world picture row length (signed, lower 32 bits kept) ; 0x432f6d-0x432f70
    picture_offset = picture_offset << 5 (wraps)                 ; 0x432f77
    i32 row_length = i32[0x4dd888]                               ; 0x432f7a-0x432f7f
    i32 thirty_one_rows = (row_length << 5) - row_length (wraps) ; 0x432f81-0x432f84
    picture_offset = picture_offset + thirty_one_rows            ; 0x432f86
    picture_offset = picture_offset + (run_start_column << 5) (wraps) ; 0x432f88-0x432f8e
    i32 x = run_start_x                                          ; 0x432f90
    while x < i32[0x4d1e60] (signed) and column < sx8(i8[0x47fb6a]) world width in cells (signed) and row >= 0 (signed)     # tested before each diamond ; 0x432f93, 0x4330a6-0x4330be
        if sx8(i8[0x47fb6b]) world height in cells > row (signed) and column >= 0 (signed) ; 0x432f98-0x432fac
            ptr cell = 0x4ee59e + row * 0x190 (signed, lower 32 bits kept) + column * 10     # cell records ; 0x432fb2-0x432fc3
            ptr territory = 0x4f241e + sx16(i16[cell + 0x2]) * 0x6ce (signed, lower 32 bits kept)     # territory records ; 0x432fc9-0x432fd9
            if (u8[territory + 0x1c] & 3) != 0     # selected or marked in a picker ; 0x432fdc-0x432fe3
                if u8[cell + 0x6] != 0     # road links       ; 0x432fe5-0x432fe9
                    WorldMapViewIsometricCellDiamondHighlightedWithRoadsDraw 0x4327ad(x, y, u32[0x4dd87c] color map + picture_offset, u32[0x4dd880] height bytes + picture_offset, 2, sx8(i8[cell + 0x6]), road_style) ; 0x432feb-0x43300e
                else
                    WorldMapViewIsometricCellDiamondHighlightedDraw 0x432622(x, y, u32[0x4dd87c] + picture_offset, u32[0x4dd880] + picture_offset, 2) ; 0x433010-0x43302b
                end
            else
                if u8[cell + 0x6] != 0                           ; 0x43302d-0x433031
                    WorldMapViewIsometricCellDiamondWithRoadsDraw 0x432438(x, y, u32[0x4dd87c] + picture_offset, u32[0x4dd880] + picture_offset, sx8(i8[cell + 0x6]), road_style) ; 0x433033-0x433054
                else
                    WorldMapViewIsometricCellDiamondDraw 0x432064(x, y, u32[0x4dd87c] + picture_offset, u32[0x4dd880] + picture_offset) ; 0x433056-0x43306a
                end
            end
            if u32[0x47faf8] borders setting != 0 and u8[cell + 0x4] != 0     # an edge mask ; 0x43306f-0x43307c
                WorldMapViewIsometricCellBordersDraw 0x4329c5(x, y, territory, sx8(i8[cell + 0x4]), picture_offset) ; 0x43307e-0x43308b
            end
        end
        picture_offset = picture_offset - ((i32[0x4dd888] << 5) - 0x20)     # one cell row up and one column right ; 0x433090-0x43309b
        x = x + 0x40                                             ; 0x43309d
        column = column + 1                                      ; 0x4330a0
        row = row - 1                                            ; 0x4330a3
    end
    if step_column_next != 0                                     ; 0x4330c4-0x4330c8
        run_start_column = run_start_column - 1                  ; 0x4330ca
        run_start_x = run_start_x - 0x20                         ; 0x4330cd-0x4330d1
    else
        run_start_row = run_start_row - 1                        ; 0x4330d3
        run_start_x = run_start_x + 0x20                         ; 0x4330d6
    end
    step_column_next = step_column_next ^ 1                      ; 0x4330da
    y = y - 0x10                                                 ; 0x4330de
end
// The overlays of U4.4, territory by territory
FontSelect 0x44fa8b(0)                                           ; 0x4330f3-0x4330f5
ptr overlay_territory = 0x4f2aec     # territory record 1        ; 0x4330fa
while overlay_territory <= 0x4f241e + sx16(i16[0x47fb68]) territory count * 0x6ce (unsigned)     # records 1 to the territory count ; 0x4330ff, 0x43314b-0x433160
    if u8[overlay_territory + 0x7e] != 0 and (u8[overlay_territory + 0x1d] & 1) == 0     # cells, not an unused slot ; 0x433101-0x43310b
        WorldMapViewTerritoryNameDraw 0x431c08(overlay_territory) ; 0x43310d-0x43310e
        if u32[0x47fa98] stockpile display switch != 0           ; 0x433113-0x43311a
            if sx8(i8[overlay_territory + u32[0x4dd920] local player + 0x66]) >= 2 (signed)     # seen level ; 0x43311c-0x433129
                WorldMapViewStockpilesDraw 0x431a70(overlay_territory) ; 0x43312b-0x433131
            end
        else
            WorldMapViewTerritoryUnitIconsDraw 0x43122f(overlay_territory) ; 0x433133-0x433134
        end
        WorldMapViewIsometricSettlementMarkerDraw 0x432b3a(overlay_territory) ; 0x433139-0x43313a
        WorldMapViewBuildingIconsDraw 0x4318af(overlay_territory) ; 0x43313f-0x433140
    end
    overlay_territory = overlay_territory + 0x6ce                ; 0x433145
end
FontSelect 0x44fa8b(u32[0x4dd8fc] screen font)                   ; 0x433162-0x433168
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret      ; 0x43316d-0x433173
```
