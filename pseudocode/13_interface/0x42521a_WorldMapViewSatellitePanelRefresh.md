# 0x42521a WorldMapViewSatellitePanelRefresh
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42521a |
| Name | WorldMapViewSatellitePanelRefresh |
| Range | 0x42521a-0x425287 109 sha256:794ecf0e280b0ba3ec0b8c1b649a1a97193f010a6d2815be30f7fe3734dd4896 |
| System | 13 |
| File | 13_interface/0x42521a_WorldMapViewSatellitePanelRefresh.md |
| Status | written |
| Build order | 7 |
| Tracker | 826 |
| Rules | UI U4.1 |
| Arguments | cdecl; none |
| Returns | none (eax is left as 0x4543dc returned it, or as the caller left it when View Stats Bar 0x47faf0 is not 0) |
| Reads | 0x47faf0:u32 View Stats Bar setting (not 0: nothing is done; 1 hidden, 2 battle replay); 0x477efc:i32 Satellite Map part left; 0x477f00:i32 Satellite Map part top; 0x477f04:i32 Satellite Map part width; 0x477f08:i32 Satellite Map part height (stats-bar part 1, record 0x477ed4 + 1 x 32, rectangle at + 8); 0x4780cc-0x4780dc: 16 bytes, all 0, copied into the local rectangle and then overwritten; 0x4dd8cc:u32 map-area window handle (class XenoBackground) |
| Writes | none (its local rectangle only) |
| Random | none |
| Calls | 0x44bb65 WorldMapViewSatellitePanelDraw; 0x465929; 0x4543dc MovieWindowInvalidate |
| Called by | 0x425841 MapAreaScrollBarVerticalMessage; 0x425940 MapAreaScrollBarHorizontalMessage; 0x43235c BordersSettingCycle; 0x434bed WorldMapViewPointerLeftButtonDown; 0x435117 SelectedTerritorySet; 0x43544b MapAreaScrollBySteps; 0x4362ca AllPlayersOrdersGive |
| Data | none |
| Tests |  |

## What it does

Unless the stats bar is off, draws the Satellite Map part of the stats bar again (0x44bb65), marks its rectangle of the map-area window for repainting without erasing and repaints the movie window (0x4543dc).

## How it is used

Runs right after a map redraw (0x425168) when the view origin (scroll bars 0x425841 and 0x425940, scroll steps 0x43544b), the selected territory (0x434bed, 0x435117) or the borders setting (0x43235c) has changed, and at the start of the orders step (0x4362ca).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push esi; push edi     # locals: rectangle (16 bytes at [ebp-0x10]) ; 0x42521a-0x425221
if u32[0x47faf0] != 0, return     # View Stats Bar off (1 hidden, 2 battle replay): jumps to the frame exit ; 0x425222-0x425229
copy 16 bytes from 0x4780cc to rectangle     # rep movsd of 4 32-bit values, all 0; every field is overwritten next ; 0x42522b-0x425238
i32[rectangle + 0] = i32[0x477efc]     # Satellite Map part rectangle (stats-bar part 1 record 0x477ed4 + 1 x 32, + 8): left ; 0x42523a-0x42523f
i32[rectangle + 4] = i32[0x477f00]     # top                 ; 0x425242-0x425247
i32[rectangle + 8] = i32[0x477efc] + i32[0x477f04]     # right = left + width ; 0x42524a-0x425255
i32[rectangle + 0xc] = i32[0x477f00] + i32[0x477f08]     # bottom = top + height ; 0x425258-0x425263
WorldMapViewSatellitePanelDraw 0x44bb65()                    ; 0x425266
InvalidateRect 0x465929(u32[0x4dd8cc] map_area_window, rectangle, 0)     # no erase ; 0x42526b-0x425277
MovieWindowInvalidate 0x4543dc()     # repaints the movie window 0x4a75fc when it is open ; 0x42527c
frame pop edi; pop esi; mov esp, ebp; pop ebp; ret           ; 0x425281-0x425286
```
