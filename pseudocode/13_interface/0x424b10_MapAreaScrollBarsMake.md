# 0x424b10 MapAreaScrollBarsMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x424b10 |
| Name | MapAreaScrollBarsMake |
| Range | 0x424b10-0x424d2f 543 sha256:c2b74a452a700bb8aaf6c771fcdc247231fdbc2e7b97d98d6740ff62a2c4e082 |
| System | 13 |
| File | 13_interface/0x424b10_MapAreaScrollBarsMake.md |
| Status | written |
| Build order | 0 |
| Tracker | 816 |
| Rules | UI U4.1 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x478024:i32 vertical scroll bar width (0 when there is none); 0x478028:i32 horizontal scroll bar height (0 when there is none); 0x477ed4:screen part 0 record, the map view (the address is used as a number); 0x477edc:i32 map view left (screen part 0 + 0x8); 0x477ee0:i32 map view top; 0x477ee4:i32 map view width; 0x477ee8:i32 map view height; 0x4dd8cc:u32 map-area window handle (class XenoBackground); 0x4dd8bc:u32 program handle; 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle); 0x47faf4:u32 isometric world view switch (0 top-down); 0x4bf688:u32 vertical scroll bar window (0 when there is none); 0x4bf684:u32 horizontal scroll bar window (0 when there is none); 0x47fb6b:i8 world height in cells; 0x4bf680:i32 visible rows of the top-down view; 0x47801c:i32 top-down view scroll position, rows; 0x4d1e54:i32 isometric view origin y upper limit; 0x47a710:i32 isometric view origin y; 0x4bf698:i32 scroll end step down; 0x480a7c:i32 settlement view scroll offset down, pixels; 0x47fb6a:i8 world width in cells; 0x4bf67c:i32 visible columns of the top-down view; 0x478018:i32 top-down view scroll position, columns; 0x4d1e4c:i32 isometric view origin x upper limit; 0x4d1e48:i32 isometric view origin x lower limit; 0x47a70c:i32 isometric view origin x; 0x4bf69c:i32 scroll end step across; 0x480a78:i32 settlement view scroll offset across, pixels |
| Writes | 0x4bf688:u32 vertical scroll bar window; 0x4bf684:u32 horizontal scroll bar window |
| Random | none |
| Calls | 0x4659d1; 0x465a25; 0x465a0d; 0x4659fb |
| Called by | 0x4253ce MapAreaLayOutAgainAndRedraw |
| Data | strings.json#tables.code_literals |
| Tests |  |

## What it does

Makes each map-area scroll bar whose size is not 0 as a SCROLLBAR child window: the vertical one (id 2) along the right edge of the map view, as high as the view less the horizontal bar, and the horizontal one (id 1) along its bottom edge, as wide as the view. It then sets each bar's range and thumb for the view shown (top-down world, isometric world or settlement).

## How it is used

The relayout 0x4253ce calls it after the view-size routines have set the bar sizes; a battle view never has bars (UI U4.1).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x424b10-0x424b13
ptr map_part = 0x477ed4     # screen part 0, the map view: + 0x8 left, + 0xc top, + 0x10 width, + 0x14 height ; 0x424b14
if i32[0x478024] vertical_scroll_bar_width != 0              ; 0x424b19-0x424b20
    # arguments of CreateWindowExA: extended style, class, title, style, left, top, width, height, parent, id, program, data
    # style 0x50000001 = child, visible, vertical scroll bar; id 2
    u32[0x4bf688] vertical_scroll_bar = CreateWindowExA 0x4659d1(0, 0x478162 "SCROLLBAR", 0, 0x50000001, i32[map_part + 0x8] + i32[map_part + 0x10] - i32[0x478024], i32[map_part + 0xc], i32[0x478024], i32[map_part + 0x14] - i32[0x478028], u32[0x4dd8cc] map_area_window, 2, u32[0x4dd8bc] program_handle, 0) ; 0x424b26-0x424b69
    ShowScrollBar 0x465a25(u32[0x4bf688], 2, 1)     # 2 = the window is itself a scroll bar; 1 = show ; 0x424b6e-0x424b78
    if u32[0x47fa9c] view == 0     # world view              ; 0x424b7d-0x424b84
        if u32[0x47faf4] isometric_switch == 0     # top-down ; 0x424b86-0x424b8d
            SetScrollRange 0x465a0d(u32[0x4bf688], 2, 0, sx8(i8[0x47fb6b] world_height) - i32[0x4bf680] visible_rows, 0)     # least position, greatest position, no redraw ; 0x424b8f-0x424ba9
            SetScrollPos 0x4659fb(u32[0x4bf688], 2, i32[0x47801c] scroll_row, 1)     # 1 = redraw; then jumps to the horizontal bar ; 0x424bae-0x424bc3
        else
            # isometric
            SetScrollRange 0x465a0d(u32[0x4bf688], 2, 0, i32[0x4d1e54] isometric_origin_y_upper_limit, 0) ; 0x424bc5-0x424bd7
            SetScrollPos 0x4659fb(u32[0x4bf688], 2, i32[0x47a710] isometric_origin_y, 1)     # then jumps to the horizontal bar ; 0x424bdc-0x424bf1
        end
    else
        # settlement view (and battle view, which never has scroll bars)
        SetScrollRange 0x465a0d(u32[0x4bf688], 2, 0, i32[0x4bf698] scroll_end_step_down, 0) ; 0x424bf3-0x424c05
        SetScrollPos 0x4659fb(u32[0x4bf688], 2, i32[0x480a7c] settlement_scroll_down, 1) ; 0x424c0a-0x424c1a
    end
end
if i32[0x478028] horizontal_scroll_bar_height != 0     # 0 jumps to the frame exit ; 0x424c1f-0x424c26
    # style 0x50000000 = child, visible, horizontal scroll bar; id 1; the bar is as wide as the part, so it also runs under the vertical bar
    u32[0x4bf684] horizontal_scroll_bar = CreateWindowExA 0x4659d1(0, 0x478162 "SCROLLBAR", 0, 0x50000000, i32[map_part + 0x8], i32[map_part + 0xc] + i32[map_part + 0x14] - i32[0x478028], i32[map_part + 0x10], i32[0x478028], u32[0x4dd8cc] map_area_window, 1, u32[0x4dd8bc] program_handle, 0) ; 0x424c2c-0x424c68
    ShowScrollBar 0x465a25(u32[0x4bf684], 2, 1)              ; 0x424c6d-0x424c77
    if u32[0x47fa9c] view == 0     # world view              ; 0x424c7c-0x424c83
        if u32[0x47faf4] isometric_switch == 0     # top-down ; 0x424c85-0x424c8c
            SetScrollRange 0x465a0d(u32[0x4bf684], 2, 0, sx8(i8[0x47fb6a] world_width) - i32[0x4bf67c] visible_columns, 0) ; 0x424c8e-0x424ca8
            SetScrollPos 0x4659fb(u32[0x4bf684], 2, i32[0x478018] scroll_column, 1) ; 0x424cad-0x424cbd
            frame pop ebx; pop ebp; ret     # returns here   ; 0x424cc2-0x424cc4
        else
            # isometric
            SetScrollRange 0x465a0d(u32[0x4bf684], 2, 0, i32[0x4d1e4c] isometric_origin_x_upper_limit - i32[0x4d1e48] isometric_origin_x_lower_limit, 0) ; 0x424cc5-0x424cdd
            SetScrollPos 0x4659fb(u32[0x4bf684], 2, i32[0x47a70c] isometric_origin_x - i32[0x4d1e48], 1) ; 0x424ce2-0x424cf8
            frame pop ebx; pop ebp; ret     # returns here   ; 0x424cfd-0x424cff
        end
    else
        # settlement view
        SetScrollRange 0x465a0d(u32[0x4bf684], 2, 0, i32[0x4bf69c] scroll_end_step_across, 0) ; 0x424d00-0x424d12
        SetScrollPos 0x4659fb(u32[0x4bf684], 2, i32[0x480a78] settlement_scroll_across, 1) ; 0x424d17-0x424d27
    end
end
frame pop ebx; pop ebp; ret                                  ; 0x424d2c-0x424d2e
```
