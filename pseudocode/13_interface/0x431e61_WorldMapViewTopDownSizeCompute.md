# 0x431e61 WorldMapViewTopDownSizeCompute
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x431e61 |
| Name | WorldMapViewTopDownSizeCompute |
| Range | 0x431e61-0x432062 513 sha256:7b6af6fc0aa6fef8165802dae477ef7d125c5532982f0e524abf3f909adc3239 |
| System | 13 |
| File | 13_interface/0x431e61_WorldMapViewTopDownSizeCompute.md |
| Status | written |
| Build order | 0 |
| Tracker | 1071 |
| Rules | UI U4.1 |
| Arguments | stdcall ret 4; stats_bar_setting:u32@[ebp+8] (the View Stats Bar setting 0x47faf0: 1 hidden, any other value leaves room for the stats column) |
| Returns | none |
| Reads | 0x4d2d74:i32 current surface width; 0x4d2d78:i32 current surface height; 0x4bf678:i32 stats column width; 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x478020:i32 view size in quarters of the map area (2 to 4); 0x478024:i32 vertical scroll bar width (0 from the relayout, or as just set); 0x478028:i32 horizontal scroll bar height (the same); 0x477ee4:i32 view width (as just set); 0x477ee8:i32 view height (as just set) |
| Writes | 0x478024:i32 vertical scroll bar width (only when the bar is needed); 0x478028:i32 horizontal scroll bar height (only when the bar is needed); 0x4bf67c:i32 visible columns; 0x4bf680:i32 visible rows; 0x477ee4:i32 view width; 0x477ee8:i32 view height; 0x477edc:i32 view left edge in the window; 0x477ee0:i32 view top edge in the window; 0x4bf690:i32 page step across; 0x4bf694:i32 page step down; 0x4bf69c:i32 end step across; 0x4bf698:i32 end step down |
| Random | none |
| Calls | 0x46595f |
| Called by | 0x424d2f MapAreaLayoutForCurrentView |
| Data | none |
| Tests |  |

## What it does

Lays out the top-down world view in the map area: works out the usable area, adds the scroll bars that the world picture needs, cuts the area to whole 32-pixel cells, and sets the visible columns and rows, the view's size and centered corner, and the page and end steps of the scroll bars.

## How it is used

The relayout 0x424d2f calls it when the world view is top-down (0x47faf4 = 0), else the isometric 0x43317b; 0x4253ce has cleared both scroll bar sizes before.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x18; push ebx; push esi ; 0x431e61-0x431e68
i32 horizontal_bar_height = GetSystemMetrics 0x46595f(3)     # 3 SM_CYHSCROLL ; 0x431e69-0x431e70
i32 vertical_bar_width = GetSystemMetrics 0x46595f(2)     # 2 SM_CXVSCROLL ; 0x431e72-0x431e74
if argument 1 == 1     # the stats bar is hidden                 ; 0x431e79-0x431e7d
    i32 area_width = i32[0x4d2d74] - 24     # current surface width less 12 pixels on each side ; 0x431e7f-0x431e88
else
    area_width = i32[0x4d2d74] - i32[0x4bf678] - 36     # also less the stats column and 12 pixels more ; 0x431e8a-0x431e96
end
i32 area_height = i32[0x4d2d78] - 24                             ; 0x431e99-0x431e9f
i32 world_width = sx8(i8[0x47fb6a]) << 5     # the world picture: 32 pixels a cell; local [ebp-4] ; 0x431ea2-0x431eac
i32 world_height = sx8(i8[0x47fb6b]) << 5     # local [ebp-8]    ; 0x431eaf-0x431eb9
i32 usable_width = area_width * i32[0x478020] view_quarters / 4     # 2 to 4 quarters of the area (product signed, lower 32 bits kept; the division rounds toward zero); local [ebp-0xc] ; 0x431ebc-0x431ecf
i32 usable_height = area_height * i32[0x478020] view_quarters / 4     # the same way; local [ebp-0x10] ; 0x431ed2-0x431ee5
# the two bar sizes are only set here, never cleared: the relayout 0x4253ce clears both before
if world_width > usable_width (signed)                           ; 0x431ee8-0x431eee
    i32[0x478028] = horizontal_bar_height                        ; 0x431ef0
end
if world_height + i32[0x478028] > usable_height (signed)         ; 0x431ef6-0x431f02
    i32[0x478024] = vertical_bar_width                           ; 0x431f04
    if i32[0x478028] == 0 and world_width + i32[0x478024] > usable_width (signed)     # the vertical bar takes the room the width needed ; 0x431f09-0x431f1e
        i32[0x478028] = horizontal_bar_height                    ; 0x431f20
    end
end
i32 whole_columns = (usable_width - i32[0x478024]) / 32     # signed, rounds toward zero ; 0x431f26-0x431f36
i32 whole_rows = (usable_height - i32[0x478028]) / 32     # signed, rounds toward zero ; 0x431f39-0x431f49
i32 whole_columns_width = whole_columns << 5     # local [ebp-0x14] ; 0x431f4c-0x431f51
usable_width = the smaller of usable_width and whole_columns_width (signed) ; 0x431f54-0x431f66
i32 whole_rows_height = whole_rows << 5     # local [ebp-0x18]   ; 0x431f69-0x431f6e
usable_height = the smaller of usable_height and whole_rows_height (signed) ; 0x431f71-0x431f83
i32[0x4bf67c] visible_columns = (the smaller of usable_width and world_width (signed)) / 32     # signed, rounds toward zero ; 0x431f86-0x431fa2
i32[0x4bf680] visible_rows = (the smaller of usable_height and world_height (signed)) / 32     # signed, rounds toward zero ; 0x431fa8-0x431fc4
i32[0x477ee4] view_width = (the smaller of world_width and usable_width (signed)) + i32[0x478024]     # the shown part plus the vertical bar ; 0x431fca-0x431fe2
i32[0x477ee8] view_height = (the smaller of world_height and usable_height (signed)) + i32[0x478028]     # the shown part plus the horizontal bar ; 0x431fe8-0x432000
i32[0x477edc] view_left = (area_width - i32[0x477ee4]) / 2 + 12     # centered in the area; the division is signed and rounds toward zero ; 0x432006-0x432016
i32[0x477ee0] view_top = (area_height - i32[0x477ee8]) / 2 + 12     # the same way ; 0x43201c-0x43202c
i32[0x4bf690] page_step_across = whole_columns     # not limited to the world's columns ; 0x432032
i32[0x4bf694] page_step_down = whole_rows                        ; 0x432037
i32[0x4bf69c] end_step_across = sx8(i8[0x47fb6a]) - whole_columns     # below 0 when more columns fit than the world has ; 0x43203d-0x432046
i32[0x4bf698] end_step_down = sx8(i8[0x47fb6b]) - whole_rows     # below 0 when more rows fit than the world has ; 0x43204c-0x432055
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4             ; 0x43205a-0x43205f
```
