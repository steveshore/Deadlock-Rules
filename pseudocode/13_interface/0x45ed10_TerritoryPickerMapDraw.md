# 0x45ed10 TerritoryPickerMapDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45ed10 |
| Name | TerritoryPickerMapDraw |
| Range | 0x45ed10-0x45ed91 129 sha256:f6c284db2d2d57d60c419a9b8c12ae1f2c92b911fefcc5086115f84d1c8163c2 |
| System | 13 |
| File | 13_interface/0x45ed10_TerritoryPickerMapDraw.md |
| Status | written |
| Build order | 6 |
| Tracker | 2060 |
| Rules | UI U4.5 |
| Arguments | cdecl; none |
| Returns | none (eax holds what the last call left) |
| Reads | 0x57f814:u32 territory-picker map window (0 none; its window long 12 holds its screen surface number); 0x4af4d8:u32 Combat Report picker flag; 0x57f810:i32 territory-picker map scale (pixels per world cell); 0x57f818:i32 territory-picker map width in pixels; 0x57f81c:i32 territory-picker map height in pixels |
| Writes | none (it draws on the map window's surface) |
| Random | none |
| Calls | 0x465935; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x44b794 WorldMapViewSatellitePictureDraw; 0x43a1b8 BoxOutlineDrawInClipBox; 0x465929 |
| Called by | 0x45c808 LandingTimerTick; 0x45ccc4 LandingHomeTerritoryApply; 0x45ed91 TerritoryPickerMapWindowMake; 0x45eeeb TerritoryPickerMapClick; 0x45efa5 CombatReportPickerMapClick |
| Data | none |
| Tests |  |

## What it does

Draws a territory picker's map on its map window's own surface: the overview map with its backdrop, in mode 2 for the Combat Report picker and mode 3 for the others, then a sunken bevel round it, and has the window repainted. Nothing is drawn when there is no map window.

## How it is used

Called when the map window is made (0x45ed91), after a click moves the pick (0x45eeeb, 0x45efa5), and in the landing stage by 0x45c808 and 0x45ccc4.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x45ed10-0x45ed11
if u32[0x57f814] != 0     # 0x57f814 territory-picker map window ; 0x45ed13-0x45ed1a
    u32 surface = GetWindowLongA 0x465935(u32[0x57f814], 12)     # window long 12: the number of the map window's own screen surface; not tested for 0 ; 0x45ed1c-0x45ed24
    ScreenSurfaceSelectAsCurrent 0x439f66(surface) ; 0x45ed29-0x45ed2a
    if u32[0x4af4d8] != 0     # 0x4af4d8 Combat Report picker flag ; 0x45ed2f-0x45ed36
        WorldMapViewSatellitePictureDraw 0x44b794(0, 0, u32[0x57f810], 2, 1)     # x, y, 0x57f810 map scale in pixels per world cell, mode 2 (the picked and the battle territories), with the backdrop ; 0x45ed38-0x45ed4b
    else
        WorldMapViewSatellitePictureDraw 0x44b794(0, 0, u32[0x57f810], 3, 1)     # the same in mode 3, for every other picker ; 0x45ed4d-0x45ed5b
    end
    BoxOutlineDrawInClipBox 0x43a1b8(0, 0, u32[0x57f818], u32[0x57f81c], 1, 2)     # x, y, 0x57f818 map width, 0x57f81c map height, 1 sunken, mode 2 a bevel ; 0x45ed60-0x45ed74
    InvalidateRect 0x465929(u32[0x57f814], 0, 0)     # the whole window, without erasing ; 0x45ed79-0x45ed83
    ScreenSurfaceSelectAsCurrent 0x439f66(1)     # back to surface 1 ; 0x45ed88-0x45ed8a
end
frame pop ebp; ret ; 0x45ed8f-0x45ed90
```
