# 0x439f66 ScreenSurfaceSelectAsCurrent
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x439f66 |
| Name | ScreenSurfaceSelectAsCurrent |
| Range | 0x439f66-0x439fba 84 sha256:9e9fc9e6c926909bebba3b5332053bbb8d7c571cdf6f2bc539464292150843f8 |
| System | 13 |
| File | 13_interface/0x439f66_ScreenSurfaceSelectAsCurrent.md |
| Status | written |
| Build order | 1 |
| Tracker | 1242 |
| Rules | UI U9.2 |
| Arguments | stdcall ret 4; surface_number:i32@[ebp+8] (drawing surface, index in the table 0x4dcd84) |
| Returns | none |
| Reads | 0x4dcd84:drawing surface records, 28 bytes each (+ 0 ptr pixels, + 4 ptr row table, + 8 i32 row step, + 0xc i32 width, + 0x10 i32 height) |
| Writes | 0x4d2d80:i32 current surface number; 0x4d2d6c:ptr current surface pixels; 0x4d2d70:ptr current surface row table; 0x4d2d74:i32 current surface width; 0x4d2d78:i32 current surface height; 0x4d2d7c:i32 current surface row step; through 0x439eda: the drawing clip box 0x4dce9c-0x4dceac |
| Random | none |
| Calls | 0x439eda ClipBoxSetInsideSurface |
| Called by | 0x421070 OffScreenPictureWindowSurfaceMake; 0x424174 PlayerTurnBoxesDraw; 0x424d2f MapAreaLayoutForCurrentView; 0x425133 ScreenSurfaceSelectClippedToMapView; 0x4253ce MapAreaLayOutAgainAndRedraw; 0x427324 SkirineenTechnologyDialogPicturePanelDraw; 0x43029d; 0x431c82 WorldMapViewTopDownDraw; 0x432dfc WorldMapViewIsometricDraw; 0x43a8e2 ScreenPictureCopyToDeviceContext; 0x43b40e HelpDialogPicturePanelDraw; 0x43c940 StillPictureWindowMake; 0x44ab03 SettlementViewAnimationTick; 0x44af56; 0x44b0d5 SettlementViewSetUpAtWorldCell; 0x44b346 BattleViewSetUpForReplayedBattle; 0x44bf9e ToolbarLayoutAndDraw; 0x44d167 MessagePictureWindowMake; 0x452f95 BattleReplayFrameStep; 0x453013 BattleReplayRunToEndButton; 0x4536db VideoCaptionDraw; 0x4537db VideoFrameDraw; 0x453b84 VideoWindowPaint; 0x4546ad AdvisorClipStillPictureShow; 0x45aa34 ResearchDialogPicturePanelDraw; 0x45ed10 TerritoryPickerMapDraw |
| Data | none |
| Tests |  |

## What it does

Makes the given drawing surface the current one: stores its number, pixels, row table, width, height and row step in the current-surface variables and sets the drawing clip box to the whole surface.

## How it is used

Shared by every drawing routine that draws into an off-screen surface (main window, stats bar, world map views, territory-picker maps, battle screen, video and advisor pictures); most select a surface, draw, then select surface 1 again.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x439f66-0x439f67
i32 surface_number = argument 1                              ; 0x439f69
ptr surface = 0x4dcd84 + surface_number * 28     # drawing surface record, 28 bytes each ; 0x439f6c-0x439f6f
i32[0x4d2d80] current_surface_number = surface_number        ; 0x439f75
ptr[0x4d2d6c] current_surface_pixels = ptr[surface + 0]      ; 0x439f7b-0x439f7d
ptr[0x4d2d70] current_surface_row_table = ptr[surface + 4]   ; 0x439f83-0x439f86
i32[0x4d2d74] current_surface_width = i32[surface + 0xc]     ; 0x439f8c-0x439f8f
i32[0x4d2d78] current_surface_height = i32[surface + 0x10]   ; 0x439f95-0x439f98
i32[0x4d2d7c] current_surface_row_step = i32[surface + 8]    ; 0x439f9e-0x439fa1
ClipBoxSetInsideSurface 0x439eda(0, 0, i32[surface + 0xc], i32[surface + 0x10])     # left, top, width, height: the drawing clip box becomes the whole surface ; 0x439fa7-0x439fb1
frame pop ebp; ret 4                                         ; 0x439fb6-0x439fb7
```
