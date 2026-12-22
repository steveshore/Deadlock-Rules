# 0x424d2f MapAreaLayoutForCurrentView
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x424d2f |
| Name | MapAreaLayoutForCurrentView |
| Range | 0x424d2f-0x424ff8 713 sha256:f03c17b2ccef1afb91362635ab4bc21a9ea8c79afc76527e516f687aa9ed95fe |
| System | 13 |
| File | 13_interface/0x424d2f_MapAreaLayoutForCurrentView.md |
| Status | written |
| Build order | 9 |
| Tracker | 817 |
| Rules | UI U2.4 |
| Arguments | stdcall ret 4; stats_bar_setting:u32@[ebp+8] (the View Stats Bar setting 0x47faf0 its caller passes: 0 stats bar shown, 1 hidden by Space, 2 during a battle replay) |
| Returns | none |
| Reads | 0x4dd8ec:i32 screen width; 0x4bf674:i32 satellite map part height S (as just set); 0x4bf678:i32 stats column width (as just set); 0x4780ac:i32 a rectangle of 4 zero values (left and top used); 0x4d2d74:i32 current surface width; 0x4d2d78:i32 current surface height; 0x4df1a8:background picture, 128 x 64 (the address is passed only); 0x47fa9c:u32 view (1 settlement, 2 battle replay, any other value the world view); 0x478014:i32 current territory number; 0x4f241e:address territory records, 0x6ce bytes each (the address is used as a number); territory + 0x74 (i8 entry of the settlement cell), + 0x80 (cell pointer list; cell + 0 i8 column, + 1 i8 row); 0x57e834:ptr replayed battle record (+ 0x2 ptr territory, + 0xb u8 settlement field flag); 0x47faf4:u32 isometric world view switch (0 top-down); 0x478018:u32 top-down view scroll position, columns; 0x47801c:u32 top-down view scroll position, rows; 0x477ed4-0x477f74:screen-part records, 5 of 0x20 bytes (+0 on, +4 framed: 1 for parts 0, 1 and 4 in the data and never written, +8 x, +0xc y, +0x10 width, +0x14 height) |
| Writes | 0x4bf674:i32 satellite map part height S (300 on a screen wider than 1,000 pixels, else 150); 0x4bf678:i32 stats column width (the larger of 180 and S); 0x477ed4:u32 screen parts + 0x0 on flags of parts 0 to 4 (0x477ed4, 0x477ef4, 0x477f14, 0x477f34 and 0x477f54; all 1 with the stats bar shown; else only part 0); with the stats bar shown: 0x477efc-0x477f0c:i32 part 1 Satellite Map x, y, width, height (then refitted by 0x44bbe8); 0x477f1c-0x477f2c:i32 part 2 Morale rectangle; 0x477f3c-0x477f4c:i32 part 3 Research rectangle; 0x477f5c-0x477f6c:i32 part 4 Production rectangle; through callees: the surface 16-bit values (0x439f66), the settlement or battle view set-up (0x44b0d5, 0x44b346: view rectangle of part 0, picture, toolbar, sprites, ambience), the world view size, part 0 rectangle and scroll steps (0x431e61, 0x43317b), the top-down origin 0x478018, 0x47801c (0x435171), the satellite map fit (0x44bbe8) |
| Random | none |
| Calls | 0x439f66 ScreenSurfaceSelectAsCurrent; 0x43b0c1 BoxFillWithTiledPicture; 0x439fda PanelFrameDrawInClipBox; 0x44b0d5 SettlementViewSetUpAtWorldCell; 0x44b346 BattleViewSetUpForReplayedBattle; 0x44f3c6 AmbienceSlotsStop; 0x43be42 ToolbarListAndSpriteSetLoadForView; 0x431e61 WorldMapViewTopDownSizeCompute; 0x43317b WorldMapViewIsometricSizeCompute; 0x435171 WorldMapViewTopDownOriginSet; 0x44bbe8 OverviewMapFitToWorldAndPictureMake |
| Called by | 0x4253ce MapAreaLayOutAgainAndRedraw |
| Data | none |
| Tests |  |

## What it does

Lays out the map area for the current view (U2.4): tiles the whole surface with the background picture inside a raised frame, sets up the view 0x47fa9c (settlement view 0x44b0d5 at the current territory's settlement cell; battle replay view 0x44b346 at the replayed battle's territory, one column further right for a battle off the settlement field; else the world view's toolbar and sprite set and its top-down or isometric size), stops the ambience slots in the world and battle views, holds the top-down scroll position inside the world, then switches the stats-bar parts on and places them (or, while the View Stats Bar setting is not 0, switches on only part 0) and draws a sunken frame round each part that is on, framed and has a size. The stats column is the larger of 180 and S wide, S being 300 on a screen wider than 1,000 pixels and 150 otherwise.

## How it is used

Called only by the map-area relayout 0x4253ce (at 0x4253e1), which first drops anything on the pointer (0x430a1d) and removes the scroll bars (0x424ac7), passes the View Stats Bar setting 0x47faf0, and after this routine redraws the view and the stats-bar parts and makes the scroll bars (0x424b10); that relayout runs from 14 places, among them a change of the map area's size (0x4256d7), Top-down World (0x435b11), Zoom In and Out to Settlement (0x435b18), View Stats Bar (0x4250e8, after 0x4250e1 switches 0x47faf0 between 0 and 1) and the battle replay start 0x452e86 (0x452f45, after it sets 0x47faf0 to 2 at 0x452f2f). Draw order (first generator 0x440696, all through callees; this routine has no draw site): in the settlement view (0x47fa9c = 1) the draws of 0x44b0d5 in its order (the picture 0x44aed7 with the noise-table, smoothing and SoundTick music draws, then the moving sprites 0x44ac60, then, only when the shown territory changed, the ambience 0x44f431); in the battle replay view (2) the draws of 0x44b346 in its order (the picture 0x44aed7, then the battle sprites' script draws in 0x421ac3(1)); in the world view none (0x43be42, 0x431e61, 0x43317b, 0x44f3c6, 0x435171, 0x44bbe8 and the drawing helpers draw nothing).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx; push esi; push edi ; 0x424d2f-0x424d37
u32 stats_bar_setting = argument 1     # View Stats Bar 0x47faf0: 0 shown, 1 hidden (Space), 2 during a battle replay ; 0x424d38
ptr parts = 0x477ed4     # screen-part records, 5 of 0x20 bytes: +0 on, +4 framed, +8 x, +0xc y, +0x10 width, +0x14 height ; 0x424d3b
ptr column_width = 0x4bf678     # stats column width ; 0x424d40
ScreenSurfaceSelectAsCurrent 0x439f66(1)                     ; 0x424d45-0x424d47
if i32[0x4dd8ec] > 1000 (signed)     # screen width ; 0x424d4c-0x424d56
{
    i32[0x4bf674] = 300     # satellite map part height S ; 0x424d58-0x424d62
}
else
{
    i32[0x4bf674] = 150                                      ; 0x424d64
}
i32 least_width = 180                                        ; 0x424d6e
# the column width is the larger of 180 and S: the address of the larger is taken, then read
if least_width > i32[0x4bf674] (signed)                      ; 0x424d75-0x424d7e
{
    ptr larger = address of least_width                      ; 0x424d80-0x424d83
}
else
{
    ptr larger = 0x4bf674                                      ; 0x424d85
}
i32[column_width] = i32[larger]     # 300 on a screen wider than 1,000, else 180 ; 0x424d8a-0x424d8c
# the whole surface's rectangle (left, top, right, bottom): left and top from the zero rectangle 0x4780ac, right and bottom the surface size
i32 rectangle[4] = copy of the 4 words at 0x4780ac     # 0, 0, 0, 0 ; 0x424d8e-0x424da0
rectangle[2] = i32[0x4d2d74]     # right = current surface width ; 0x424da1-0x424da6
rectangle[3] = i32[0x4d2d78]     # bottom = current surface height ; 0x424da9-0x424dae
BoxFillWithTiledPicture 0x43b0c1(0x4df1a8, address of rectangle, 128, 64)     # 0x4df1a8 background picture, 128 x 64 ; 0x424db1-0x424dc1
PanelFrameDrawInClipBox 0x439fda(0, 0, i32[0x4d2d74], i32[0x4d2d78], 1)     # raised frame round the whole surface ; 0x424dc6-0x424dd8
if u32[0x47fa9c] == 1     # view: settlement ; 0x424ddd-0x424de4
{
    ptr territory = 0x4f241e + i32[0x478014] * 0x6ce     # current territory number; signed, low 32 bits kept ; 0x424de6-0x424df0
    i32 cell_column = sx8(i8[u32[territory + 0x80 + sx8(i8[territory + 0x74]) * 4]])     # settlement cell (cell list +0x80, entry +0x74): column ; 0x424df6-0x424e04
    i32 cell_row = sx8(i8[u32[territory + 0x80 + sx8(i8[territory + 0x74]) * 4] + 1])     # its row ; 0x424e07-0x424e12
    SettlementViewSetUpAtWorldCell 0x44b0d5(stats_bar_setting, cell_column, cell_row) ; 0x424e16-0x424e20
}
else if u32[0x47fa9c] == 2     # view: battle replay ; 0x424e22-0x424e29
{
    ptr battle_territory = u32[u32[0x57e834] + 0x2]     # replayed battle record: its territory ; 0x424e2b-0x424e30
    i32 cell_column = sx8(i8[u32[battle_territory + 0x80 + sx8(i8[battle_territory + 0x74]) * 4]]) ; 0x424e33-0x424e41
    i32 cell_row = sx8(i8[u32[battle_territory + 0x80 + sx8(i8[battle_territory + 0x74]) * 4] + 1]) ; 0x424e44-0x424e4f
    if u8[u32[0x57e834] + 0xb] == 0, cell_column = cell_column + 1     # battle off the settlement field: one column further right ; 0x424e53-0x424e5f
    BattleViewSetUpForReplayedBattle 0x44b346(stats_bar_setting, cell_column, cell_row, battle_territory) ; 0x424e62-0x424e68
    AmbienceSlotsStop 0x44f3c6()                             ; 0x424e6d-0x424e72
}
else
{
    # view 0, the world view (and any other value)
    ToolbarListAndSpriteSetLoadForView 0x43be42(1)           ; 0x424e74-0x424e76
    if u32[0x47faf4] == 0     # isometric world view switch: 0 top-down ; 0x424e7b-0x424e82
    {
        WorldMapViewTopDownSizeCompute 0x431e61(stats_bar_setting) ; 0x424e84-0x424e8a
    }
    else
    {
        WorldMapViewIsometricSizeCompute 0x43317b(stats_bar_setting) ; 0x424e8c-0x424e8d
    }
    AmbienceSlotsStop 0x44f3c6()                             ; 0x424e92
}
WorldMapViewTopDownOriginSet 0x435171(u32[0x478018], u32[0x47801c])     # top-down scroll position, columns and rows, held inside the world again ; 0x424e97-0x424ea3
if stats_bar_setting != 0     # stats bar off: only the map part is on ; 0x424ea8-0x424eaa
{
    i32 part = 0                                             ; 0x424eac
    while part < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x424eb9-0x424ebc
    {
        u32[parts + part * 0x20] = 0     # part off ; 0x424eae-0x424eb5
        part = part + 1                                      ; 0x424eb8
    }
    u32[parts] = 1     # part 0, World Map, on ; 0x424ebe-0x424ec4
}
else
{
    # part 1, Satellite Map: right of the map area, at y 12, the column's width, S high (then fitted to the world)
    i32[parts + 0x28] = i32[0x4d2d74] - 12 - i32[column_width] ; 0x424ec9-0x424ed3
    i32[parts + 0x2c] = 12                                   ; 0x424ed6
    i32[parts + 0x30] = i32[column_width]                    ; 0x424edd-0x424edf
    i32[parts + 0x34] = i32[0x4bf674]                        ; 0x424ee2-0x424ee7
    OverviewMapFitToWorldAndPictureMake 0x44bbe8(stats_bar_setting)     # 0 here, so it refits part 1 ; 0x424eea-0x424eeb
    # part 4, Production: from S + 78 down to 12 above the bottom
    i32[parts + 0x88] = i32[0x4d2d74] - 12 - i32[column_width] ; 0x424ef0-0x424efa
    i32[parts + 0x8c] = i32[0x4bf674] + 78                   ; 0x424f00-0x424f08
    i32[parts + 0x90] = i32[column_width]                    ; 0x424f0e-0x424f10
    i32[parts + 0x94] = i32[0x4d2d78] - i32[parts + 0x8c] - 12 ; 0x424f16-0x424f24
    # part 2, Morale: at S + 18, 24 high
    i32[parts + 0x48] = i32[0x4d2d74] - 12 - i32[column_width] ; 0x424f2a-0x424f34
    i32[parts + 0x4c] = i32[0x4bf674] + 18                   ; 0x424f37-0x424f3f
    i32[parts + 0x50] = i32[column_width]                    ; 0x424f42-0x424f44
    i32[parts + 0x54] = 24                                   ; 0x424f47
    # part 3, Research: at S + 48, 24 high
    i32[parts + 0x68] = i32[0x4d2d74] - 12 - i32[column_width] ; 0x424f4e-0x424f58
    i32[parts + 0x6c] = i32[0x4bf674] + 48                   ; 0x424f5b-0x424f63
    i32[parts + 0x70] = i32[column_width]                    ; 0x424f66-0x424f68
    i32[parts + 0x74] = 24                                   ; 0x424f6b
    i32 part = 0                                             ; 0x424f72
    while part < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x424f81-0x424f84
    {
        u32[parts + part * 0x20] = 1     # part on ; 0x424f74-0x424f79
        part = part + 1                                      ; 0x424f80
    }
}
i32 part = 0                                                 ; 0x424f86
while part < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x424fe3-0x424fe6
{
    ptr record = parts + part * 0x20     # (part << 5, worked out again for each field) ; 0x424f88-0x424f8a
    if u32[record] != 0 and i32[record + 0x10] > 0 (signed) and i32[record + 0x14] > 0 (signed) and u32[record + 0x4] != 0     # on, has a width and a height, framed ; 0x424f8d-0x424fb5
    {
        PanelFrameDrawInClipBox 0x439fda(i32[record + 0x8], i32[record + 0xc], i32[record + 0x10], i32[record + 0x14], 0)     # x, y, width, height; sunken frame outside the part ; 0x424fb7-0x424fdd
    }
    part = part + 1                                          ; 0x424fe2
}
ScreenSurfaceSelectAsCurrent 0x439f66(1)                     ; 0x424fe8-0x424fea
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x424fef-0x424ff5
```
