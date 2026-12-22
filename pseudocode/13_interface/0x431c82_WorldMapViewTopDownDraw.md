# 0x431c82 WorldMapViewTopDownDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x431c82 |
| Name | WorldMapViewTopDownDraw |
| Range | 0x431c82-0x431e5a 472 sha256:6b9278c14b75bd7e6133767546ff7eabc74aaca85bc69a6b43d9cf7bb7da4b86 |
| System | 13 |
| File | 13_interface/0x431c82_WorldMapViewTopDownDraw.md |
| Status | written |
| Build order | 8 |
| Tracker | 1069 |
| Rules | UI U4.2 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x477edc:i32 view left edge in the window (screen-part record 0x477ed4 + 8); 0x477ee0:i32 view top edge in the window (+ 0xc); 0x477ee4:i32 view width with its scroll bar (+ 0x10); 0x477ee8:i32 view height with its scroll bar (+ 0x14); 0x478024:i32 vertical scroll bar width; 0x478028:i32 horizontal scroll bar height; 0x478018:i32 top-down view scroll position, columns; 0x47801c:i32 top-down view scroll position, rows; 0x4dd87c:ptr world picture color map; 0x4dd888:i32 world picture row length in bytes; 0x4bf67c:i32 visible columns of the top-down view; 0x4bf680:i32 visible rows of the top-down view; 0x4ee59e:address of the world cell records, 10 bytes each, 0x190 a row; 0x4f241e:address of the territory records, 0x6ce bytes each; 0x4f2aec:address of territory record 1; 0x47fb68:i16 territory count; 0x47fa98:u32 stockpile display switch; 0x4dd920:u32 local player; 0x4dd8fc:u32 screen font slot; cell + 2 (i16 territory number), + 4 (i8 edge byte), + 6 (i8 road links); territory + 0x1c (u8 flags: 1 selected, 2 marked in a picker), + 0x1d (u8 flags: 1 unused record), + 0x20 (i8 owner), + 0x66 + player (i8 seen level 0 to 4), + 0x7e (u8 number of cells) |
| Writes | none |
| Random | none |
| Calls | 0x432dbf RoadStyleOfLocalPlayer; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x44fa8b FontSelect; 0x439eda ClipBoxSetInsideSurface; 0x43a60f ScreenPictureCopyInClipped; 0x43a565 BoxFillByModeInClipBox; 0x431484 WorldMapViewTopDownCellBordersDraw; 0x43159b WorldMapViewTopDownCellRoadsDraw; 0x4318af WorldMapViewBuildingIconsDraw; 0x431c08 WorldMapViewTerritoryNameDraw; 0x431a70 WorldMapViewStockpilesDraw; 0x43122f WorldMapViewTerritoryUnitIconsDraw; 0x43161d WorldMapViewTopDownSettlementMarkerDraw |
| Called by | 0x425168 MapAreaRedraw; 0x4253ce MapAreaLayOutAgainAndRedraw |
| Data | none |
| Tests |  |

## What it does

Draws the whole top-down world map view on surface 1: the world picture as background, then for each visible 32 x 32 cell the highlight of a selected or marked territory, the borders and, in the local player's own territories, the roads. Last come the overlays of every territory in use: building icons, name, stockpiles or unit icons, settlement marker.

## How it is used

Called in place of the isometric 0x432dfc when the world view is shown top-down (0x47faf4 = 0).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x18; push ebx; push esi; push edi ; 0x431c82-0x431c8a
i32 view_left = i32[0x477edc]                                    ; 0x431c8b
i32 view_top = i32[0x477ee0]                                     ; 0x431c91
i32 shown_width = i32[0x477ee4] - i32[0x478024]     # view width less the vertical scroll bar ; 0x431c97-0x431c9d
i32 shown_height = i32[0x477ee8] - i32[0x478028]     # view height less the horizontal scroll bar; local [ebp-4] ; 0x431ca3-0x431cae
i32 road_style = RoadStyleOfLocalPlayer 0x432dbf()     # 0 road, 1 Hoverway, 2 Transporters; local [ebp-8] ; 0x431cb1-0x431cb6
ScreenSurfaceSelectAsCurrent 0x439f66(1)     # surface 1         ; 0x431cb9-0x431cbb
FontSelect 0x44fa8b(0)                                           ; 0x431cc0-0x431cc2
ClipBoxSetInsideSurface 0x439eda(view_left, view_top, shown_width, shown_height) ; 0x431cc7-0x431ccd
ScreenPictureCopyInClipped 0x43a60f(u32[0x4dd87c] world_picture + (i32[0x47801c] scroll_row << 5) * i32[0x4dd888] row_length + (i32[0x478018] scroll_column << 5), view_left, view_top, shown_width, shown_height, i32[0x4dd888] row_length, 1)     # the background: the world picture from the origin cell, 32 pixels a cell (product signed, lower 32 bits kept); mode 1 (opaque) ; 0x431cd2-0x431d00
i32 x = i32[0x477edc]     # the first column's x; local [ebp-0xc] ; 0x431d05-0x431d0a
i32 y = i32[0x477ee0]     # local [ebp-0x10]                     ; 0x431d0d-0x431d12
i32 row = i32[0x47801c]     # local [ebp-0x14]                   ; 0x431d15-0x431d1d
while i32[0x47801c] scroll_row + i32[0x4bf680] visible_rows > row (signed)     # tested before each pass; the jump at 0x431d1d enters the loop at this test ; 0x431dcc-0x431dda
    ptr cell = 0x4ee59e + row * 0x190 + i32[0x478018] scroll_column * 10     # world cell records of 10 bytes, 40 a row: + 2 territory number, + 4 edge byte, + 6 road links ; 0x431d22-0x431d35
    i32 cell_x = x                                               ; 0x431d3b
    i32 column = i32[0x478018]     # local [ebp-0x18]            ; 0x431d3e-0x431d46
    while i32[0x478018] scroll_column + i32[0x4bf67c] visible_columns > column (signed)     # tested before each pass; the jump at 0x431d46 enters the loop at this test ; 0x431db5-0x431dc3
        ptr cell_territory = 0x4f241e + sx16(i16[cell + 2]) * 0x6ce     # territory records of 0x6ce bytes ; 0x431d48-0x431d52
        if (u8[cell_territory + 0x1c] & 3) != 0     # value 1 the selected territory, value 2 marked in a picker ; 0x431d58-0x431d5c
            BoxFillByModeInClipBox 0x43a565(cell_x + 1, y + 1, 30, 30, 2, 0)     # mode 0: the cell's inner 30 x 30 pixels two shades lighter ; 0x431d5e-0x431d6f
        end
        if u8[cell + 4] != 0     # the edge byte                 ; 0x431d74-0x431d78
            WorldMapViewTopDownCellBordersDraw 0x431484(cell_x, y, cell_territory, sx8(i8[cell + 4])) ; 0x431d7a-0x431d84
        end
        if sx8(i8[cell_territory + 0x20]) == u32[0x4dd920] local_player and u8[cell + 6] != 0     # road links, shown only in the local player's own territories ; 0x431d89-0x431d99
            WorldMapViewTopDownCellRoadsDraw 0x43159b(cell_x, y, sx8(i8[cell + 6]), road_style) ; 0x431d9b-0x431da7
        end
        cell = cell + 10                                         ; 0x431dac
        cell_x = cell_x + 32                                     ; 0x431daf
        column = column + 1                                      ; 0x431db2
    end
    y = y + 32                                                   ; 0x431dc5
    row = row + 1                                                ; 0x431dc9
end
ptr territory = 0x4f2aec     # territory record 1                ; 0x431de0-0x431de5
while territory <= 0x4f241e + sx16(i16[0x47fb68] territory_count) * 0x6ce (unsigned)     # tested before each pass: territories 1 to the count; the jump at 0x431de5 enters the loop at this test ; 0x431e31-0x431e46
    if u8[territory + 0x7e] != 0 and (u8[territory + 0x1d] & 1) == 0     # + 0x7e number of cells; + 0x1d value 1: unused record ; 0x431de7-0x431df1
        WorldMapViewBuildingIconsDraw 0x4318af(territory)        ; 0x431df3-0x431df4
        WorldMapViewTerritoryNameDraw 0x431c08(territory)        ; 0x431df9-0x431dfa
        if u32[0x47fa98] stockpile_display != 0     # stockpiles mode ; 0x431dff-0x431e06
            if sx8(i8[territory + u32[0x4dd920] local_player + 0x66]) >= 2 (signed)     # the local player's seen level 0 to 4 ; 0x431e08-0x431e15
                WorldMapViewStockpilesDraw 0x431a70(territory)   ; 0x431e17-0x431e1d
            end
        else
            WorldMapViewTerritoryUnitIconsDraw 0x43122f(territory)     # units mode ; 0x431e1f-0x431e20
        end
        WorldMapViewTopDownSettlementMarkerDraw 0x43161d(territory) ; 0x431e25-0x431e26
    end
    territory = territory + 0x6ce                                ; 0x431e2b
end
FontSelect 0x44fa8b(u32[0x4dd8fc] screen_font_slot)              ; 0x431e48-0x431e4e
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret      ; 0x431e53-0x431e59
```
