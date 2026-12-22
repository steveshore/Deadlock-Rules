# 0x43317b WorldMapViewIsometricSizeCompute
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43317b |
| Name | WorldMapViewIsometricSizeCompute |
| Range | 0x43317b-0x43339e 547 sha256:9134464a8f7ebcc320ccc55d3b1ccd297b3784506cab5f761968c7be19ae3a27 |
| System | 13 |
| File | 13_interface/0x43317b_WorldMapViewIsometricSizeCompute.md |
| Status | written |
| Build order | 0 |
| Tracker | 1084 |
| Rules | UI U4.1 |
| Arguments | stdcall ret 4; stats_bar_setting:u32@[ebp+8] (0x47faf0 from 0x424d2f: 1 = stats bar hidden; any other value takes the stats column off the width) |
| Returns | none (eax holds the end step down) |
| Reads | 0x4d2d74:i32 current surface width; 0x4d2d78:i32 current surface height; 0x4bf678:i32 stats column width; 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x478020:i32 view size in quarters of the map area (2 to 4); 0x478024:i32 vertical scroll bar width (0 = no bar); 0x478028:i32 horizontal scroll bar height (0 = no bar); 0x477ee4:i32 view width (as just set); 0x477ee8:i32 view height (as just set); 0x4d1e68:i32 isometric view shown width in pixels (as just set); 0x4d1e6c:i32 isometric view shown height in pixels (as just set); 0x4d1e4c:i32 isometric view origin x upper limit (as just set); 0x4d1e54:i32 isometric view origin y upper limit (as just set) |
| Writes | 0x478024:i32 vertical scroll bar width, only when a vertical bar is needed; 0x478028:i32 horizontal scroll bar height, only when a horizontal bar is needed; 0x4d1e68:i32 isometric view shown width in pixels; 0x4d1e6c:i32 isometric view shown height in pixels; 0x477edc:i32 view left edge in the window; 0x477ee0:i32 view top edge in the window; 0x477ee4:i32 view width with the vertical bar; 0x477ee8:i32 view height with the horizontal bar; 0x4d1e48:i32 isometric view origin x lower limit (minus the world's row count); 0x4d1e4c:i32 isometric view origin x upper limit; 0x4d1e50:i32 isometric view origin y lower limit (0); 0x4d1e54:i32 isometric view origin y upper limit; 0x4bf690:i32 page step across; 0x4bf694:i32 page step down; 0x4bf69c:i32 end step across; 0x4bf698:i32 end step down |
| Random | none |
| Calls | 0x46595f |
| Called by | 0x424d2f MapAreaLayoutForCurrentView |
| Data | none |
| Tests |  |

## What it does

Lays out the isometric world view in the map area: sets the scroll bar sizes when the picture, (columns + rows) x 32 pixels wide and half as high, does not fit, and cuts the usable area to whole 32-pixel cells. It stores the shown size, the view rectangle centered in the map area, the limits of the view's origin, and the page and end scroll steps.

## How it is used

The isometric counterpart of the top-down size routine 0x431e61: the relayout 0x424d2f calls the one that fits the isometric switch 0x47faf4. The bar sizes 0x478024 and 0x478028 are set to 0 earlier in the relayout (0x424ac7, called by 0x4253ce), so a bar that is not needed keeps size 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x18; push ebx; push esi; push edi ; 0x43317b-0x433183
i32 horizontal_bar_height = GetSystemMetrics 0x46595f(3)     # 3 = SM_CYHSCROLL, the height of a horizontal scroll bar ; 0x433184-0x43318b
i32 vertical_bar_width = GetSystemMetrics 0x46595f(2)     # 2 = SM_CXVSCROLL, the width of a vertical scroll bar ; 0x43318d-0x433194
if argument 1 stats_bar_setting == 1     # the stats bar is hidden ; 0x433196-0x43319a
    i32 area_width = i32[0x4d2d74] current_surface_width - 24     # 12 pixels of margin on each side ; 0x43319c-0x4331a4
else
    area_width = i32[0x4d2d74] - i32[0x4bf678] stats_column_width - 36     # the stats column and 12 more pixels are taken off too ; 0x4331a6-0x4331b1
end
i32 area_height = i32[0x4d2d78] current_surface_height - 24  ; 0x4331b4-0x4331ba
i32 picture_width = (sx8(i8[0x47fb6a] world_columns) + sx8(i8[0x47fb6b] world_rows)) << 5     # (columns + rows) x 32 pixels; local [ebp-0x4] ; 0x4331bd-0x4331d0
i32 picture_height = picture_width / 2 (signed, rounds toward zero)     # local [ebp-0x8] ; 0x4331d3-0x4331dd
i32 usable_width = (area_width * i32[0x478020] view_size_in_quarters) / 4 (signed, lower 32 bits of the product kept, rounds toward zero)     # local [ebp-0xc] ; 0x4331e0-0x4331f3
i32 usable_height = (area_height * i32[0x478020]) / 4 (signed, lower 32 bits of the product kept, rounds toward zero)     # local [ebp-0x10] ; 0x4331f6-0x433209
# both bar sizes 0x478028 and 0x478024 were set to 0 by the relayout 0x4253ce (through 0x424ac7) before this routine runs; a size that is not set here stays 0
if picture_width > usable_width (signed)                     ; 0x43320c-0x433212
    i32[0x478028] horizontal_scroll_bar_height = horizontal_bar_height ; 0x433214
end
if picture_height + i32[0x478028] > usable_height (signed)   ; 0x43321a-0x433226
    i32[0x478024] vertical_scroll_bar_width = vertical_bar_width ; 0x433228
    if i32[0x478028] == 0     # no horizontal bar yet        ; 0x43322e-0x433235
        if picture_width + i32[0x478024] > usable_width (signed)     # the vertical bar leaves too little width ; 0x433237-0x433243
            i32[0x478028] = horizontal_bar_height            ; 0x433245
        end
    end
end
i32 whole_cells_across = (usable_width - i32[0x478024]) / 32 (signed, rounds toward zero) ; 0x43324b-0x43325b
i32 whole_cells_down = (usable_height - i32[0x478028]) / 32 (signed, rounds toward zero) ; 0x43325e-0x43326e
usable_width = the smaller of usable_width and whole_cells_across << 5 (signed)     # local [ebp-0x14] holds the cells x 32 ; 0x433271-0x43328b
usable_height = the smaller of usable_height and whole_cells_down << 5 (signed)     # local [ebp-0x18] holds the cells x 32 ; 0x43328e-0x4332a8
i32[0x4d1e68] shown_width = the smaller of picture_width and usable_width (signed)     # pixels ; 0x4332ab-0x4332bd
i32[0x4d1e6c] shown_height = the smaller of picture_height and usable_height (signed)     # pixels ; 0x4332c3-0x4332d5
i32[0x477ee4] view_width = i32[0x4d1e68] + i32[0x478024]     # with the vertical bar ; 0x4332db-0x4332e7
i32[0x477ee8] view_height = i32[0x4d1e6c] + i32[0x478028]     # with the horizontal bar ; 0x4332ed-0x4332f9
i32[0x477edc] view_left = (area_width - i32[0x477ee4]) / 2 (signed, rounds toward zero) + 12     # centered in the map area ; 0x4332ff-0x43330f
i32[0x477ee0] view_top = (area_height - i32[0x477ee8]) / 2 (signed, rounds toward zero) + 12 ; 0x433314-0x433324
i32[0x4d1e48] origin_x_lower_limit = 0 - sx8(i8[0x47fb6b] world_rows)     # in cells of 32 pixels ; 0x43332a-0x433333
i32[0x4d1e4c] origin_x_upper_limit = sx8(i8[0x47fb6a] world_columns) - i32[0x4d1e68] / 32 (signed, rounds toward zero) ; 0x433338-0x433351
i32[0x4d1e50] origin_y_lower_limit = 0                       ; 0x433356-0x433358
i32[0x4d1e54] origin_y_upper_limit = (picture_height - i32[0x4d1e6c]) / 32 (signed, rounds toward zero) ; 0x43335d-0x433370
i32[0x4bf690] page_step_across = whole_cells_across          ; 0x433375
i32[0x4bf694] page_step_down = whole_cells_down              ; 0x43337b
i32[0x4bf69c] end_step_across = i32[0x4d1e4c]                ; 0x433381-0x433386
i32[0x4bf698] end_step_down = i32[0x4d1e54]                  ; 0x43338b-0x433390
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x433395-0x43339b
```
