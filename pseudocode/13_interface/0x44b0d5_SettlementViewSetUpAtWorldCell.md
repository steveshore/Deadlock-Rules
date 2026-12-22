# 0x44b0d5 SettlementViewSetUpAtWorldCell
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44b0d5 |
| Name | SettlementViewSetUpAtWorldCell |
| Range | 0x44b0d5-0x44b346 625 sha256:c55f33825cd22dfa01a0cc9f9adbea983f87a0bf588be56132ca92158bac1bc6 |
| System | 13 |
| File | 13_interface/0x44b0d5_SettlementViewSetUpAtWorldCell.md |
| Status | written |
| Build order | 8 |
| Tracker | 1654 |
| Rules | UI U5.1 |
| Arguments | stdcall ret 0xc; stats_bar_hidden:u32@[ebp+8] (View Stats Bar 0x47faf0: 1 leaves the stats column out of the map area, any other value keeps it); cell_column:i32@[ebp+0xc] (world cell column, 0 to 39); cell_row:i32@[ebp+0x10] (world cell row, 0 to 39) |
| Returns | none |
| Reads | 0x577f7c:ptr territory of the settlement view (the one shown before; + 0x1a i16 territory number); 0x4ee5a0:i16 world cells + 2 territory number (10-byte cells from 0x4ee59e, 400 bytes per row; -1 none); 0x4f241e:address territory records, 0x6ce bytes each (the address is used as a number); 0x499c20:u32 tutorial runs; 0x4d2d74:i32 current surface width; 0x4d2d78:i32 current surface height; 0x4bf678:i32 stats column width; 0x478020:i32 zoom in quarters (2 to 4, Page Up and Page Down); 0x478028:i32 horizontal scroll bar height (0 after the relayout's 0x424ac7, or as this routine set it); 0x478024:i32 vertical scroll bar width (as this routine set it); 0x477ee4:i32 view width; 0x477ee8:i32 view height; 0x577f74:i32 settlement picture width (set by 0x44b01c); 0x577f78:i32 settlement picture height (set by 0x44b01c); 0x480a70:ptr settlement picture buffer |
| Writes | 0x577f7c:ptr territory of the settlement view (the cell's territory record, or 0 when the cell has none); 0x478028:i32 horizontal scroll bar height (SM_CYHSCROLL when needed); 0x478024:i32 vertical scroll bar width (SM_CXVSCROLL when needed); 0x477ee4:i32 view width (A, bars inside); 0x477ee8:i32 view height (B); 0x477edc:i32 screen-part rectangles, 5 records of 0x20 bytes: left edge of the view (part 0); 0x477ee0:i32 top edge of the view; 0x480a78:i32 settlement view scroll offset across; 0x480a7c:i32 settlement view scroll offset down; 0x4bf690:i32 scroll page step across; 0x4bf694:i32 scroll page step down; 0x4bf69c:i32 scroll end step across; 0x4bf698:i32 scroll end step down; through callees: the picture size, row starts, grid origin and world cell 0x480a68, 0x480a6c (0x44b01c), the settlement picture (0x44aed7), the toolbar and sprite set (0x44b09d, 0x43be42), the moving sprites (0x44ac60), the ambience slots (0x44f431) |
| Random | none |
| Calls | 0x46595f; 0x44b09d ToolbarButtonsSetBySettlementViewSeenLevel; 0x465947; 0x465a67; 0x43be42 ToolbarListAndSpriteSetLoadForView; 0x44b01c SettlementViewPictureSizeAndGridOriginSet; 0x44aed7 SettlementPictureMake; 0x44ac60 SettlementViewSpritesCreate; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x44f431 AmbienceSettlementStart |
| Called by | 0x424d2f MapAreaLayoutForCurrentView; 0x425069 SettlementViewShowTerritoryAtWorldCell; 0x45d51a PersonalSettingsDialogCommand |
| Data | none |
| Tests |  |

## What it does

Sets up the settlement view (UI U5.1 .199579) on the territory of world cell (column, row): makes it the shown territory 0x577f7c (0 when the cell has none) and, outside the tutorial, sets the toolbar buttons by its seen level; under the wait cursor loads the settlement toolbar list and sprite set (0x43be42(2)), sizes the map area (surface less 24, less the stats column and 12 more unless argument 1 is 1) and the view A x B = area x zoom / 4 (rounded toward zero), asks 0x44b01c for a picture of at least 600 x 350 (the larger of 600 and A, of 350 and B; 0x44b01c holds it to the back buffer), adds the scroll bars measured against 600 x 350, centers the view (rounded toward zero), sets the scroll offset to the larger of 0 and half the spare picture size, makes the picture (0x44aed7), sets the page and end scroll steps, then under the arrow cursor makes the moving sprites (0x44ac60), selects surfaces 0 then 1, and starts the territory's ambience (0x44f431) when no territory or another territory number was shown before.

## How it is used

Called by the map-area layout 0x424d2f (at 0x424e1b) on every relayout 0x4253ce while the view 0x47fa9c is 1, with the View Stats Bar setting 0x47faf0 and the settlement cell (cell list +0x80, entry +0x74) of the current territory 0x478014; by 0x425069 (at 0x4250c3), which shows the territory of a world cell when the local player sees it at level 3 or more, from a press on the satellite map in the settlement view (0x425a5b, F37.13 .466646) and from Next and Previous Territory (0x435b3f, 0x435bea; .391296), and then makes that territory current (0x435117(territory, 1)); and by the Personal Settings dialog's command handler 0x45d51a (at 0x45d66d, F37.10 .409912), on OK when Settlement Detail changed in the settlement view and a territory is shown, at that territory's settlement cell, followed by the map redraw 0x425168. Draw order (first generator 0x440696, all through callees; this routine has no draw site): 0x43be42 and 0x44b09d draw nothing; then the picture 0x44aed7 (none at No Detail; at Settlement Detail 1 to 4 the 192 noise-table draws of 0x448f63, the music draws SoundTick 0x44e7fa may make through 0x44f5a3 every fourth row pass, at Medium and High one draw per row of 0x4496e9 with its SoundTick calls, at High the SoundTick draws of 0x4497d7); then 0x44ac60 (for each road traffic mover added, in drawing order, its speed 0x451ee5 then its first way 0x451dea; then one draw per random script entry of 0x421ac3(1), 0x421d17); last, only when the shown territory changed, the ambience draws of 0x44f431 (AmbienceSlotsRun 0x44f098, with the pitch draws of 0x44ede2).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x2c; push ebx; push esi; push edi ; 0x44b0d5-0x44b0dd
i32 horizontal_bar_height_metric = GetSystemMetrics 0x46595f(3)     # SM_CYHSCROLL ; 0x44b0de-0x44b0e5
i32 vertical_bar_width_metric = GetSystemMetrics 0x46595f(2)     # SM_CXVSCROLL ; 0x44b0e8-0x44b0ef
ptr territory_before = u32[0x577f7c] territory_of_the_settlement_view     # the territory shown before, 0 for none ; 0x44b0f2-0x44b0f7
i32 territory_number = sx16(i16[0x4ee5a0 + cell_row * 400 + cell_column * 10])     # the world cell's territory number, -1 for none; cell_column = argument 2, cell_row = argument 3 ; 0x44b0fa-0x44b10b
if territory_number != -1 ; 0x44b10f-0x44b112
    u32[0x577f7c] = 0x4f241e + territory_number * 0x6ce     # the territory record (product signed, lower 32 bits kept) ; 0x44b114-0x44b120
    if u32[0x499c20] tutorial_runs == 0 ; 0x44b125-0x44b12c
        ToolbarButtonsSetBySettlementViewSeenLevel 0x44b09d()     # then jumps past the else ; 0x44b12e-0x44b133
    end
else
    u32[0x577f7c] = 0     # no territory shown ; 0x44b135-0x44b137
end
SetCursor 0x465a67(LoadCursorA 0x465947(0, 0x7f02))     # IDC_WAIT, the hourglass ; 0x44b13c-0x44b149
ToolbarListAndSpriteSetLoadForView 0x43be42(2)     # the settlement toolbar list and the Settlement Phase sprite set ; 0x44b14e-0x44b150
if stats_bar_hidden == 1     # argument 1, View Stats Bar 0x47faf0 ; 0x44b155-0x44b159
    i32 area_width = i32[0x4d2d74] current_surface_width - 24     # then jumps past the else ; 0x44b15b-0x44b164
else
    area_width = i32[0x4d2d74] - i32[0x4bf678] stats_column_width - 36 ; 0x44b166-0x44b172
end
i32 area_height = i32[0x4d2d78] current_surface_height - 24 ; 0x44b175-0x44b17b
i32 widest = 600 ; 0x44b17e
i32 highest = 350 ; 0x44b185
i32 view_width = lower32(area_width * i32[0x478020] zoom_quarters) / 4     # signed 64-bit product, lower 32 bits kept; the division adds 3 to a negative value before the shift, so it rounds toward zero ; 0x44b18c-0x44b19e
i32 view_height = lower32(area_height * i32[0x478020]) / 4     # the same, rounds toward zero ; 0x44b1a1-0x44b1b3
i32 asked_width = the larger of widest and view_width     # widest when widest > view_width (signed) ; 0x44b1b6-0x44b1c6
i32 asked_height = the larger of highest and view_height     # highest when highest > view_height (signed) ; 0x44b1c8-0x44b1d8
SettlementViewPictureSizeAndGridOriginSet 0x44b01c(cell_column, cell_row, asked_width, asked_height) ; 0x44b1da-0x44b1e2
if widest > view_width (signed) ; 0x44b1e7-0x44b1ed
    u32[0x478028] horizontal_scroll_bar_height = horizontal_bar_height_metric ; 0x44b1ef-0x44b1f2
end
if highest + i32[0x478028] > view_height (signed) ; 0x44b1f7-0x44b203
    u32[0x478024] vertical_scroll_bar_width = vertical_bar_width_metric ; 0x44b205-0x44b208
    if u32[0x478028] == 0 ; 0x44b20d-0x44b214
        if widest + i32[0x478024] > view_width (signed) ; 0x44b216-0x44b222
            u32[0x478028] = horizontal_bar_height_metric ; 0x44b224-0x44b227
        end
    end
end
u32[0x477ee4] view_width = view_width     # the view with its bars inside ; 0x44b22c-0x44b22f
u32[0x477ee8] view_height = view_height ; 0x44b234-0x44b237
u32[0x477edc] view_left_edge = (area_width - i32[0x477ee4]) / 2 + 12     # sar by 1, then adc adds back the bit shifted out when the result is negative: signed, rounds toward zero ; 0x44b23c-0x44b24c
u32[0x477ee0] view_top_edge = (area_height - i32[0x477ee8]) / 2 + 12     # the same, rounds toward zero ; 0x44b252-0x44b262
i32 half_spare_width = (i32[0x577f74] settlement_picture_width - view_width) >> 1     # signed, rounds toward minus infinity ; 0x44b268-0x44b272
i32 zero_across = 0 ; 0x44b275-0x44b277
u32[0x480a78] scroll_offset_across = the larger of zero_across and half_spare_width     # zero_across when zero_across > half_spare_width (signed) ; 0x44b27a-0x44b28c
i32 half_spare_height = (i32[0x577f78] settlement_picture_height - view_height) >> 1     # signed, rounds toward minus infinity ; 0x44b291-0x44b29b
i32 zero_down = 0 ; 0x44b29e-0x44b2a0
u32[0x480a7c] scroll_offset_down = the larger of zero_down and half_spare_height     # zero_down when zero_down > half_spare_height (signed) ; 0x44b2a3-0x44b2b5
SettlementPictureMake 0x44aed7(u32[0x577f7c], u32[0x480a70] settlement_picture_buffer) ; 0x44b2ba-0x44b2c6
u32[0x4bf690] scroll_page_step_across = view_width ; 0x44b2cb-0x44b2ce
u32[0x4bf694] scroll_page_step_down = view_height ; 0x44b2d3-0x44b2d6
u32[0x4bf69c] scroll_end_step_across = i32[0x577f74] - view_width ; 0x44b2db-0x44b2e3
u32[0x4bf698] scroll_end_step_down = i32[0x577f78] - view_height ; 0x44b2e8-0x44b2f0
SetCursor 0x465a67(LoadCursorA 0x465947(0, 0x7f00))     # IDC_ARROW ; 0x44b2f5-0x44b302
SettlementViewSpritesCreate 0x44ac60() ; 0x44b307
ScreenSurfaceSelectAsCurrent 0x439f66(0) ; 0x44b30c-0x44b30e
ScreenSurfaceSelectAsCurrent 0x439f66(1) ; 0x44b313-0x44b315
if territory_before == 0 or sx16(i16[territory_before + 0x1a]) != territory_number     # territory number ; 0x44b31a-0x44b329
    AmbienceSettlementStart 0x44f431(0x4f241e + territory_number * 0x6ce)     # also run when territory_number is -1 (the address 0x4f1d50) ; 0x44b32b-0x44b338
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x44b33d-0x44b343
```
