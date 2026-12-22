# 0x4247b3 StatsBarProductionDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4247b3 |
| Name | StatsBarProductionDraw |
| Range | 0x4247b3-0x424ac0 781 sha256:0c38ad264201066f299ab259f5b72939a8f1c2ec4f7a6a27dbf1e163e6add796 |
| System | 13 |
| File | 13_interface/0x4247b3_StatsBarProductionDraw.md |
| Status | written |
| Build order | 17 |
| Tracker | 813 |
| Rules | UI U2.4 |
| Arguments | cdecl; none |
| Returns | none (eax is left as 0x4543dc returned it, or as the caller left it when View Stats Bar 0x47faf0 is not 0) |
| Reads | 0x47faf0:u32 View Stats Bar setting (not 0: nothing is drawn); 0x477f5c:i32 Production part left; 0x477f60:i32 Production part top; 0x477f64:i32 Production part width; 0x477f68:i32 Production part height (stats-bar part 4, record 0x477ed4 + 4 x 32, rectangle at + 8); 0x47809c-0x4780ac: 16 bytes, all 0, copied into the local rectangle and then overwritten; 0x4dd920:u32 local player number; 0x48272c-0x48275c: frame records of sprite group 9, Space backgrounds, frames 0 to 2 (16 bytes each: + 0 i16 hot spot x, + 2 i16 hot spot y, + 4 i16 width, + 6 i16 height, + 8 ptr pixels); 0x477f74-0x478014: stockpile slot table, 10 slots of 16 bytes: 0x477f74 + 16 x slot i32 column (-2 to 2), 0x477f78 + 16 x slot i32 row (0 to 3), 0x477f7c + 16 x slot i32 resource (1 to 10), 0x477f80 + 16 x slot i32 icon frame (indexed); 0x48276c: frame records of sprite group 8, Resource icons (16 bytes each, the same fields), indexed by the icon frame; summary + 0x20 + 4 x resource (i32 colony stock) and + 0x4c + 4 x resource (i32 net change this turn), from ColonySummaryBuild; 0x47815b: text '%s'; 0x47815e: text '+%s'; 0x4dd8fc:u32 screen font slot (put back at the end); 0x4dd8cc:u32 map-area window handle (class XenoBackground) |
| Writes | 0x4bf6a0-0x4bf6c8:i32 stockpile icon left edge inside the Production part, by slot 0 to 9 (read by the balloon text 0x42545f); 0x4bf6c8-0x4bf6f0:i32 stockpile icon top edge inside the part, by slot; through ColonySummaryBuild 0x43f4b5: the local player record + 0x3c (research points) and, for each territory of the local colony through 0x43f3b8, the forecast + 0x69c, the wanted levels + 0x670 and what territory production 0x42a312 changes (it runs the automatic assignment 0x4281d3 first; trade + 0x2a); draws on the current surface |
| Random | none |
| Calls | 0x43f4b5 ColonySummaryBuild; 0x439eda ClipBoxSetInsideSurface; 0x43a565 BoxFillByModeInClipBox; 0x43a60f ScreenPictureCopyInClipped; 0x44fa8b FontSelect; 0x441405 NumberToTextWithThousandsCommas; 0x461e8c; 0x44fb7e TextDrawCenteredInBox; 0x465929; 0x4543dc MovieWindowInvalidate |
| Called by | 0x425287 StatsBarProductionRedraw; 0x4253ce MapAreaLayOutAgainAndRedraw |
| Data | sprite_groups.json#groups |
| Tests |  |

## What it does

Draws the stats bar's Production part (part 4) unless View Stats Bar 0x47faf0 is not 0: with W and H the part's width and height + 1 it fills the part with palette 0, draws sprite group 9 frame 0 along the bottom edge from the left, frame 1 in the top-left and frame 2 in the top-right corner, then for each of the 10 slots of table 0x477f74 the resource icon (group 8) at its point plus the frame's hot spot, x = left + (((W - 90) / 4 + 34) x column + W) / 2 and y = top + (row + 1) x ((H - 120) / 5 + 30) - 8, 4 pixels up for slots 2 to 4 and 3 down for slots 5 to 7, keeping the icon's place in the part (0x4bf6a0, 0x4bf6c8), and in font slot 0 the local colony's stock with thousands commas in palette 0xff centered in the box (x + 2, y - 2, 2 wide, 10 high) and its net change in the box (x + 2, y + 6): '+n' (also '+0') in 0xea, a negative number in 0xda. Every division rounds toward zero; then it puts back the screen font slot, invalidates the part (one pixel wider and higher) on the map-area window and repaints the movie window (0x4543dc).

## How it is used

Called by the Production part redraw 0x425287 and by the map-area relayout 0x4253ce while the stats bar is shown (after the Satellite Map panel, before the Morale and Research parts). It has no draw site of its own and draws no random number: its only path toward a draw is ColonySummaryBuild 0x43f4b5 > 0x43f3b8 ColonySummaryAddTerritory > 0x42a312 (territory production only as a forecast, second argument 0, passes 1 and 2), which skips its only draw, the Art roll at 0x42a497 (RandomBelowLimit 0x440678, second generator; skipped at 0x42a47c), so that path draws no random number; no other callee draws. Each draw rebuilds the local colony's summary, so it also re-runs territory production as a forecast for every territory of that colony.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xbc; push ebx; push esi; push edi     # locals: summary (0x78 bytes at [ebp-0xbc]), rect (16 bytes at [ebp-0x44]), line_text (8 bytes at [ebp-0x34]), change_text (8 bytes at [ebp-0x2c]), stock_text (8 bytes at [ebp-0x24]) ; 0x4247b3-0x4247be
if u32[0x47faf0] != 0, return     # View Stats Bar off (1 hidden, 2 battle replay): jumps to the frame exit at 0x424ab9 ; 0x4247bf-0x4247c6
i32 left = i32[0x477f5c]     # Production part rectangle (stats-bar part 4 record 0x477ed4 + 4 x 32, + 8): left ; 0x4247cc-0x4247d1
i32 top = i32[0x477f60]     # top ; 0x4247d4-0x4247d9
i32 box_width = i32[0x477f64] + 1     # the part's width + 1 (W) ; 0x4247dc-0x4247e2
i32 box_height = i32[0x477f68] + 1     # the part's height + 1 (H) ; 0x4247e5-0x4247eb
copy 16 bytes from 0x47809c to rect     # rep movsd of 4 32-bit values, all 0; every field is overwritten next ; 0x4247ec-0x4247f9
i32[rect + 0] = left                                             ; 0x4247fb-0x4247fe
i32[rect + 4] = top                                              ; 0x424801-0x424804
i32[rect + 8] = left + box_width     # right: one pixel past the part's own right edge ; 0x424807-0x42480d
i32[rect + 0xc] = top + box_height     # bottom: one pixel past the part's own bottom edge ; 0x424810-0x424815
ColonySummaryBuild 0x43f4b5(summary, u32[0x4dd920])     # local player number; also rewrites that player's research points (+0x3c) ; 0x424818-0x424825
ClipBoxSetInsideSurface 0x439eda(left, top, box_width, box_height)     # on the current surface (surface 1, the map area) ; 0x42482a-0x424834
BoxFillByModeInClipBox 0x43a565(left, top, box_width, box_height, 0, 1)     # box fill mode 1: palette 0 ; 0x424839-0x424847
ptr backdrop_frames = 0x48272c     # frame records of sprite group 9, Space backgrounds, 16 bytes each ; 0x42484c
i32 centering_offset = (0x12c - sx16(i16[backdrop_frames + 4])) / 2     # (300 - frame 0 width) halved; sar with the jns/adc fix: rounds toward zero; 0 for the 300-wide frame ; 0x424851-0x424863
i32 zero = 0                                                     ; 0x424866-0x424868
i32 source_offset = centering_offset     # the larger of 0 and the offset, read through the address picked ; 0x42486b, 0x424878-0x42487b
if zero > centering_offset (signed), source_offset = zero     # the address of zero is picked ; 0x42486e-0x424876
# frame 0 (300 x 91) along the bottom edge from the left; the source row step is the frame width
ScreenPictureCopyInClipped 0x43a60f(u32[backdrop_frames + 8] + source_offset, left, top + box_height - sx16(i16[backdrop_frames + 6]), sx16(i16[backdrop_frames + 4]), sx16(i16[backdrop_frames + 6]), sx16(i16[backdrop_frames + 4]), 0)     # mode 0: pixel 0 transparent ; 0x42487d-0x4248a1
# frame 1 (109 x 100) in the top-left corner
ScreenPictureCopyInClipped 0x43a60f(u32[backdrop_frames + 0x18], left, top, sx16(i16[backdrop_frames + 0x14]), sx16(i16[backdrop_frames + 0x16]), sx16(i16[backdrop_frames + 0x14]), 0)     # mode 0 ; 0x4248a6-0x4248c0
# frame 2 (133 x 100) in the top-right corner: left + W - frame width - 1 = left + part width - frame width
ScreenPictureCopyInClipped 0x43a60f(u32[backdrop_frames + 0x28], left + box_width - sx16(i16[backdrop_frames + 0x24]) - 1, top, sx16(i16[backdrop_frames + 0x24]), sx16(i16[backdrop_frames + 0x26]), sx16(i16[backdrop_frames + 0x24]), 0)     # mode 0 ; 0x4248c5-0x4248ea
i32 column_spread = (box_width - 0x5a) / 4     # (W - 90) / 4; sar with the add-3 fix for a negative value: rounds toward zero ; 0x4248ef-0x4248ff
i32 row_spread = (box_height - 0x78) / 5     # (H - 120) / 5; idiv: rounds toward zero, the remainder is dropped ; 0x424902-0x42490d
FontSelect 0x44fa8b(0)     # font slot 0 ; 0x424910-0x424912
i32 slot = 0     # stockpile slot 0 to 9 of table 0x477f74 ; 0x424917
while slot < 10 (signed)     # tested at the end of each pass; the first pass always runs ; 0x424a8f-0x424a92
    i32 column = i32[0x477f74 + slot * 0x10]     # slot + 0: column -2 to 2 ; 0x424919-0x42491e
    i32 row = i32[0x477f78 + slot * 0x10]     # slot + 4: row 0 to 3 ; 0x424924-0x424929
    ptr icon_frame = 0x48276c + i32[0x477f80 + slot * 0x10] * 0x10     # slot + 0xc: frame number in sprite group 8, Resource icons (16-byte frame records from 0x48276c) ; 0x42492f-0x42493d
    i32 point_y = lower32((row + 1) * (row_spread + 0x1e)) + top - 8     # imul, signed, lower 32 bits kept ; 0x424943-0x424952
    i32 point_x = (lower32((column_spread + 0x22) * column) + box_width) / 2 + left     # imul, signed, lower 32 bits kept; sar with the jns/adc fix: rounds toward zero ; 0x424955-0x424968
    if slot >= 2 (signed) and slot <= 4 (signed), point_y = point_y - 4     # slots 2 to 4: row 1 moves 4 pixels up ; 0x42496b-0x424975
    if slot >= 5 (signed) and slot <= 7 (signed), point_y = point_y + 3     # slots 5 to 7: row 2 moves 3 pixels down ; 0x424978-0x424982
    i32[0x4bf6a0 + slot * 4] = point_x - left + sx16(i16[icon_frame + 0])     # icon left edge inside the part: point plus the frame's hot spot x ; 0x424985-0x42498f
    i32[0x4bf6c8 + slot * 4] = point_y - top + sx16(i16[icon_frame + 2])     # icon top edge inside the part: point plus the frame's hot spot y ; 0x424996-0x4249a1
    ScreenPictureCopyInClipped 0x43a60f(u32[icon_frame + 8], point_x + sx16(i16[icon_frame + 0]), point_y + sx16(i16[icon_frame + 2]), sx16(i16[icon_frame + 4]), sx16(i16[icon_frame + 6]), sx16(i16[icon_frame + 4]), 0)     # the resource icon, mode 0: pixel 0 transparent ; 0x4249a8-0x4249c9
    i32 resource = i32[0x477f7c + slot * 0x10]     # slot + 8: resource 1 to 10 ; 0x4249d2-0x4249d7
    NumberToTextWithThousandsCommas 0x441405(i32[summary + 0x20 + resource * 4], stock_text)     # colony stock of the resource; the 8-byte buffer at [ebp-0x24] is followed by row_spread at [ebp-0x1c] ; 0x4249ce-0x4249d1, 0x4249dd-0x4249e4
    call 0x461e8c(line_text, "%s" 0x47815b, stock_text)     # C runtime sprintf; the caller removes the 3 arguments ; 0x4249e9-0x4249fb
    TextDrawCenteredInBox 0x44fb7e(point_x + 2, point_y - 2, 2, 0xa, line_text, 0xff)     # the stock, centered in a box 2 wide and 10 high, palette 0xff ; 0x4249fe-0x424a13
    i32 resource_again = i32[0x477f7c + slot * 0x10]             ; 0x424a1c-0x424a21
    NumberToTextWithThousandsCommas 0x441405(i32[summary + 0x4c + resource_again * 4], change_text)     # colony net change of the resource this turn ; 0x424a18-0x424a1b, 0x424a27-0x424a2b
    i32 resource_test = i32[0x477f7c + slot * 0x10]              ; 0x424a30-0x424a35
    if i32[summary + 0x4c + resource_test * 4] < 0 (signed)      ; 0x424a3b-0x424a40
        call 0x461e8c(line_text, "%s" 0x47815b, change_text)     # C runtime sprintf: the negative number with its minus sign ; 0x424a42-0x424a54
        u32 change_color = 0xda     # then jumps over the else part ; 0x424a57-0x424a5c
    else
        call 0x461e8c(line_text, "+%s" 0x47815e, change_text)     # C runtime sprintf: 0 shows as "+0" ; 0x424a5e-0x424a70
        change_color = 0xea                                      ; 0x424a73
    end
    TextDrawCenteredInBox 0x44fb7e(point_x + 2, point_y + 6, 2, 0xa, line_text, change_color)     # the net change, in a box 2 wide and 10 high below the stock ; 0x424a78-0x424a89
    slot = slot + 1                                              ; 0x424a8e
end
FontSelect 0x44fa8b(u32[0x4dd8fc])     # put back the screen font slot ; 0x424a98-0x424a9e
InvalidateRect 0x465929(u32[0x4dd8cc], rect, 0)     # map-area window, the part's rectangle, no erase ; 0x424aa3-0x424aaf
MovieWindowInvalidate 0x4543dc()     # repaint the movie window 0x4a75fc when it is open ; 0x424ab4
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret      ; 0x424ab9-0x424abf
```
