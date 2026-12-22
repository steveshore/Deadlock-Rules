# 0x4256bd MapAreaWindowSizeChanged
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4256bd |
| Name | MapAreaWindowSizeChanged |
| Range | 0x4256bd-0x4256e1 36 sha256:7fbf128680924b5ca9ca3076158f48be0010844fefca71425991ecc968ffde85 |
| System | 13 |
| File | 13_interface/0x4256bd_MapAreaWindowSizeChanged.md |
| Status | written |
| Build order | 19 |
| Tracker | 834 |
| Rules | UI U2 |
| Arguments | stdcall ret 8; window:u32@[ebp+8] (the map-area window handle); size:u32@[ebp+0xc] (the WM_SIZE lParam: client width in the low 16 bits, height in the high 16 bits) |
| Returns | none (eax is 0 when no picture was made, else as 0x4253ce left it; the window procedure returns 0 itself) |
| Reads | none |
| Writes | 0x4dd8cc:u32 map-area window handle (class XenoBackground; stored only when a picture was made) |
| Random | none |
| Calls | 0x421070 OffScreenPictureWindowSurfaceMake; 0x4253ce MapAreaLayOutAgainAndRedraw |
| Called by | 0x425ebc MapAreaWindowProcedure |
| Data | none |
| Tests |  |

## What it does

The map-area window's WM_SIZE step: remakes the window's off-screen picture at the new client size (OffScreenPictureWindowSurfaceMake 0x421070) and, only when a picture was made, keeps the window handle in 0x4dd8cc and lays the map area out again and redraws it (MapAreaLayOutAgainAndRedraw 0x4253ce). Unlike the toolbar's 0x44c31c it keeps no width or height: the layout takes the size from the surface.

## How it is used

The WM_SIZE (5) case of the map-area window procedure 0x425ebc, called with the same two arguments both while the busy flag 0x47fa90 is clear (0x425f4a) and while it is set (0x42600a); the procedure then returns 0. Windows sends WM_SIZE from inside CreateWindowExA for a window made without WS_MINIMIZE or WS_MAXIMIZE, so the first call comes while 0x442586 makes the window (0x4425da), before that routine stores the same handle (0x4425df) and before the toolbar window exists (0x442615) (standard Windows behavior, not checked in play); the window keeps its size afterwards. Draw order: this routine makes no draw of its own (0x421070 draws nothing); its draws are those of the relayout 0x4253ce in the view shown: in the settlement view (1) the first-generator draws of 0x424d2f > 0x44b0d5 (the picture 0x44aed7 > 0x449bd3 with 0x448f63, 0x4496e9 and the music tick 0x44e7fa > 0x44f5a3; the moving sprites 0x44ac60; the ambience 0x44f431 only when the shown territory changed); in the battle replay view (2) those of 0x424d2f > 0x44b346 (the picture 0x44aed7, then the battle sprites' scripts 0x421ac3(1)) and no stats-bar part; in the world view (0) none in 0x424d2f, then the isometric drawing 0x432dfc (0x47faf4 not 0) calls the sound tick 0x44e7fa every fourth run of diamonds, whose music tick 0x44f5a3 makes at most one first-generator draw per call, while the top-down drawing 0x431c82 draws nothing; then, in the world or settlement view while the stats bar is shown (0x47faf0 = 0), 0x4247b3 > ColonySummaryBuild 0x43f4b5 > 0x43f3b8 > TerritoryProductionBarsApply 0x42a312 and the same path again through 0x4242c8; both reach 0x42a312 only as a forecast (second argument 0), which skips its only draw, the Art roll at 0x42a497 (RandomBelowLimit 0x440678, second generator; skipped at 0x42a47c), so that path draws no random number.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x4256bd-0x4256c0
u32 window = argument 1     # the map-area window handle         ; 0x4256c1
ptr surface = OffScreenPictureWindowSurfaceMake 0x421070(window, argument 2)     # argument 2: the WM_SIZE lParam, client width in the low 16 bits, height in the high 16 bits ; 0x4256c4-0x4256c8
if surface != 0     # a picture of the new size was made         ; 0x4256cd-0x4256cf
    u32[0x4dd8cc] = window     # map-area window handle          ; 0x4256d1
    MapAreaLayOutAgainAndRedraw 0x4253ce()                          ; 0x4256d7
end
frame pop ebx; pop ebp; ret 8                                    ; 0x4256dc-0x4256de
```
