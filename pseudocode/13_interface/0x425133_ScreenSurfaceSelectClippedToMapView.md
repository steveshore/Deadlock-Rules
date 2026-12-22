# 0x425133 ScreenSurfaceSelectClippedToMapView
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x425133 |
| Name | ScreenSurfaceSelectClippedToMapView |
| Range | 0x425133-0x425168 53 sha256:5d6608a2afda0286c025c3034ee57ffc5cf4aa0e6c3c645014a0bf3dcbbfd6c7 |
| System | 13 |
| File | 13_interface/0x425133_ScreenSurfaceSelectClippedToMapView.md |
| Status | written |
| Build order | 2 |
| Tracker | 823 |
| Rules | UI U3.3 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x477edc:i32 map view left (screen part 0, record 0x477ed4, rectangle at + 8); 0x477ee0:i32 map view top; 0x477ee4:i32 map view width; 0x477ee8:i32 map view height; 0x478024:i32 vertical scroll bar width (0 when there is none); 0x478028:i32 horizontal scroll bar height (0 when there is none) |
| Writes | none (the current surface and the clip box through 0x439f66 and 0x439eda) |
| Random | none |
| Calls | 0x439f66 ScreenSurfaceSelectAsCurrent; 0x439eda ClipBoxSetInsideSurface |
| Called by | 0x425168 MapAreaRedraw; 0x425b38 MapAreaPointerMove; 0x430728 PointerPictureBackgroundRestore; 0x430824 PointerPictureBackgroundSave; 0x430860 PointerPictureDraw |
| Data | none |
| Tests |  |

## What it does

Makes screen surface 1 (the map picture) the current surface and sets the drawing clip box to the map view without its scroll bars.

## How it is used

Runs before the map is redrawn (0x425168), when the pointer moves over it (0x425b38), and before the picture on the pointer is drawn or the area under it saved or put back (UI U3.3 .134768).

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x425133-0x425134
ScreenSurfaceSelectAsCurrent 0x439f66(1)     # surface 1, the map picture ; 0x425136-0x425138
i32 height = i32[0x477ee8] - i32[0x478028]     # map view height less the horizontal scroll bar's height ; 0x42513d-0x425148
i32 width = i32[0x477ee4] - i32[0x478024]     # map view width less the vertical scroll bar's width ; 0x425149-0x425154
ClipBoxSetInsideSurface 0x439eda(i32[0x477edc], i32[0x477ee0], width, height)     # map view left and top ; 0x425155-0x425161
frame pop ebp; ret                                           ; 0x425166-0x425167
```
