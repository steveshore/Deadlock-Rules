# 0x425168 MapAreaRedraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x425168 |
| Name | MapAreaRedraw |
| Range | 0x425168-0x425210 168 sha256:8282e48b3dacd84a367947e7cdfd401dc7671fd13568b31d409b239b58acd7e9 |
| System | 13 |
| File | 13_interface/0x425168_MapAreaRedraw.md |
| Status | written |
| Build order | 9 |
| Tracker | 824 |
| Rules | UI U4 |
| Arguments | cdecl, no arguments |
| Returns | none |
| Reads | 0x477ed4:address screen-part records, 0x20 bytes each (record 0 is the map view: +8 left edge 0x477edc, +0xc top edge 0x477ee0, +0x10 width with scroll bars 0x477ee4, +0x14 height with scroll bars 0x477ee8); 0x47fa9c:u32 view (0 world, 2 battle, any other the settlement view); 0x47faf4:u32 isometric world view switch (0 top-down); 0x4780bc:16 bytes copied into the local rectangle, every field then overwritten (read only here); 0x478024:i32 vertical scroll bar width (0 when there is none); 0x478028:i32 horizontal scroll bar height (0 when there is none); 0x4dd8cc:u32 map-area window (class XenoBackground) |
| Writes | none (the map picture, surface 1, through the callees; the view less its scroll bars is invalidated in the map-area window) |
| Random | none |
| Calls | 0x425133 ScreenSurfaceSelectClippedToMapView; 0x431c82 WorldMapViewTopDownDraw; 0x432dfc WorldMapViewIsometricDraw; 0x44a66f SettlementViewDraw; 0x44ac60 SettlementViewSpritesCreate; 0x430962 PointerPictureRedrawInPlace; 0x465929; 0x4543dc MovieWindowInvalidate |
| Called by | 0x425210; 0x425841 MapAreaScrollBarVerticalMessage; 0x425940 MapAreaScrollBarHorizontalMessage; 0x426620 SkirineenResourceTradeApply; 0x427fc0 SkirineenMercenaryPurchaseApply; 0x430561 DebugSwitchesCommand; 0x43235c BordersSettingCycle; 0x433690 SelectedUnitDisbandCommand; 0x4339cd DemolishClickOnSettlementSquare; 0x433b44 ColonistDropOnSettlementSquare; 0x433f8f BuildingOrdersDialogOpen; 0x434387 UnitDropOnWorldMapTerritory; 0x434649 ColonistsDropOnWorldMapTerritory; 0x434904 StockpileDropOnWorldMapTerritory; 0x434bed WorldMapViewPointerLeftButtonDown; 0x435117 SelectedTerritorySet; 0x43544b MapAreaScrollBySteps; 0x435a36 UnitsOrStockpilesOnMapToggle; 0x435e0a BuildingSetDownClickOnSettlementSquare; 0x4362ca AllPlayersOrdersGive; 0x444805 HousingFillCheat; 0x44aea1 FlatBuildingsToggle; 0x457318 BuildingProductionDialogCommand; 0x45d51a PersonalSettingsDialogCommand |
| Data | none |
| Tests |  |

## What it does

Redraws the map area's current view on the map picture (surface 1, clipped to the view less its scroll bars by 0x425133): in the world view the top-down (0x431c82) or isometric (0x432dfc) drawing by 0x47faf4; in the battle view (2) the settlement drawing 0x44a66f alone; in the settlement view (1, and any other value) the sprites remade by 0x44ac60 and then 0x44a66f. It then redraws the picture on the pointer in place (0x430962), invalidates the view less its scroll bars in the map-area window 0x4dd8cc without erasing, and invalidates the movie window (0x4543dc) so one over the map is repainted.

## How it is used

Run after anything that changes what the map shows (the window relayout 0x4253ce draws on its own): the scroll bar thumb moves 0x425841, 0x425940; the arrow keys 0x43544b; a new selected territory 0x435117; a press on the world map 0x434bed; the drops on the map (0x434387, 0x434649, 0x434904, 0x4339cd, 0x433b44, 0x435e0a); the Skirineen trades 0x426620, 0x427fc0; Change Borders (B, 0x43235c), Del (0x433690), units or stockpiles (0x435a36), Show Flat Buildings (F, 0x44aea1), a building's orders box (0x433f8f, OK 0x457318), Personal Settings OK (0x45d51a), command 962 (0x444805), debug switch 992 (0x430561), the orders of all players 0x4362ca; 0x425210 (no caller) only calls it. Draw order: it draws nothing itself; in the isometric world view 0x432dfc's sound tick 0x44e7fa can make first-generator draws in its music tick 0x44f5a3 (at most one per tick, only when a track ends during the drawing, as 0x432dfc says); in the settlement view 0x44ac60 draws, for each road traffic mover it adds in drawing order, the mover's speed (0x451ee5) and then its first way (0x451dea), and then 0x421ac3(1) draws once for each random script entry (0x421d17) in sprite-list order; the top-down world view and the battle view draw nothing, nor do 0x425133, 0x44a66f, 0x430962 and 0x4543dc.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x425168-0x425170
ptr map_part = 0x477ed4     # screen-part record 0, the map view (0x20 bytes: + 8 left, + 0xc top, + 0x10 width, + 0x14 height) ; 0x425171
ScreenSurfaceSelectClippedToMapView 0x425133()     # surface 1, clipped to the view less its scroll bars ; 0x425176
if u32[0x47fa9c] view == 0     # world view ; 0x42517b-0x425182
{
    if u32[0x47faf4] isometric world view switch == 0 ; 0x425184-0x42518b
    {
        WorldMapViewTopDownDraw 0x431c82()     # then on to the pointer picture ; 0x42518d-0x425192
    }
    else
    {
        WorldMapViewIsometricDraw 0x432dfc()     # then on to the pointer picture ; 0x425194-0x425199
    }
}
else if u32[0x47fa9c] view == 2     # battle view: the sprites are not remade ; 0x42519b-0x4251a2
{
    SettlementViewDraw 0x44a66f()     # then on to the pointer picture ; 0x4251a4-0x4251a9
}
else
{
    # settlement view (view 1, and any other value)
    SettlementViewSpritesCreate 0x44ac60() ; 0x4251ab
    SettlementViewDraw 0x44a66f() ; 0x4251b0
}
PointerPictureRedrawInPlace 0x430962() ; 0x4251b5
rectangle = the 16 bytes at 0x4780bc     # rectangle: 16 bytes at [ebp-0x10], left, top, right, bottom; all four fields are overwritten below, so this copy has no effect ; 0x4251ba-0x4251c7
i32 rectangle.left = i32[map_part + 0x8]     # 0x477edc ; 0x4251c9-0x4251cc
i32 rectangle.top = i32[map_part + 0xc]     # 0x477ee0 ; 0x4251cf-0x4251d2
i32 rectangle.right = i32[map_part + 0x8] + i32[map_part + 0x10] - i32[0x478024] vertical scroll bar width ; 0x4251d5-0x4251e1
i32 rectangle.bottom = i32[map_part + 0xc] + i32[map_part + 0x14] - i32[0x478028] horizontal scroll bar height ; 0x4251e4-0x4251f0
InvalidateRect 0x465929(u32[0x4dd8cc] map-area window, address of rectangle, 0)     # repaint the view less its scroll bars, without erasing ; 0x4251f3-0x4251ff
MovieWindowInvalidate 0x4543dc() ; 0x425204
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret ; 0x425209-0x42520f
```
