# 0x44bb65 WorldMapViewSatellitePanelDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44bb65 |
| Name | WorldMapViewSatellitePanelDraw |
| Range | 0x44bb65-0x44bbe8 131 sha256:9d5e0293733d0592836e77947d1d7b814d393f9b7afff6e026b868ecb39232fd |
| System | 13 |
| File | 13_interface/0x44bb65_WorldMapViewSatellitePanelDraw.md |
| Status | written |
| Build order | 6 |
| Tracker | 1663 |
| Rules | UI U4.5 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x47faf0:u32 View Stats Bar off; 0x477efc:i32 Satellite Map part left; 0x477f00:i32 Satellite Map part top; 0x477f04:i32 Satellite Map part width; 0x477f08:i32 Satellite Map part height; 0x4dd90c:ptr satellite map picture 'Mini Ter'; 0x577f88:i32 satellite map cell size in pixels; 0x480c64:u32 satellite map drawing mode (0 in the data, never written) |
| Writes | none (the drawing clip box through 0x439eda; the current surface through the drawing callees) |
| Random | none |
| Calls | 0x439eda ClipBoxSetInsideSurface; 0x43a60f ScreenPictureCopyInClipped; 0x44b794 WorldMapViewSatellitePictureDraw |
| Called by | 0x420755; 0x42521a WorldMapViewSatellitePanelRefresh; 0x4253ce MapAreaLayOutAgainAndRedraw |
| Data | none |
| Tests |  |

## What it does

Draws the Satellite Map panel of the stats bar, unless the stats bar is hidden (0x47faf0 not 0): it sets the drawing clip box to the panel, copies in the 'Mini Ter' backdrop picture 0x4dd90c when it exists, then draws the overview map in mode 0 at the fitted cell size, asking 0x44b794 to sample the backdrop itself only when there is no 'Mini Ter' picture.

## How it is used

Called by 0x42521a (satellite map redraw after a scroll or a new selected territory), 0x4253ce (map area laid out again) and the unused debug highlight 0x420755, which then draws the map again in mode 4.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x44bb65-0x44bb6b
if u32[0x47faf0] view_stats_bar_off != 0, return     # the stats bar is hidden: nothing is drawn; jumps to the frame exit ; 0x44bb6c-0x44bb73
i32 x = i32[0x477efc]     # the Satellite Map part, as fitted by 0x44bbe8: left ; 0x44bb75
i32 y = i32[0x477f00]     # top                                  ; 0x44bb7b
i32 width = i32[0x477f04]                                        ; 0x44bb81
i32 height = i32[0x477f08]     # local [ebp-4]                   ; 0x44bb87-0x44bb8c
ClipBoxSetInsideSurface 0x439eda(x, y, width, height)     # the drawing clip box is the panel ; 0x44bb8f-0x44bb95
if u32[0x4dd90c] miniature_terrain_picture != 0     # the 'Mini Ter' picture exists ; 0x44bb9a-0x44bba1
    ScreenPictureCopyInClipped 0x43a60f(u32[0x4dd90c], x, y, width, height, width, 1)     # row length = the panel width; mode 1: opaque ; 0x44bba3-0x44bbb2
end
u32 draw_backdrop = 1 if u32[0x4dd90c] == 0, else 0     # 1: the callee samples the backdrop from the world picture itself ; 0x44bbb7-0x44bbc1
WorldMapViewSatellitePictureDraw 0x44b794(i32[0x477efc], i32[0x477f00], i32[0x577f88] cell_size, u32[0x480c64] mode, draw_backdrop)     # mode 0x480c64 is 0 in the data and never written ; 0x44bbc4-0x44bbdd
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret           ; 0x44bbe2-0x44bbe7
```
