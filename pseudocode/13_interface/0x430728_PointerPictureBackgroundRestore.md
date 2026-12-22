# 0x430728 PointerPictureBackgroundRestore
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430728 |
| Name | PointerPictureBackgroundRestore |
| Range | 0x430728-0x430824 252 sha256:16eaf66039c8ffdcc9cc7b4e9bde3b5c073d80510e1b30136fb77fe033f0ba7d |
| System | 13 |
| File | 13_interface/0x430728_PointerPictureBackgroundRestore.md |
| Status | written |
| Build order | 3 |
| Tracker | 1036 |
| Rules | UI U3.3 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x4d1e20:address of the pointer picture record, 40 bytes; 0x4d1e20:ptr record + 0 save-under buffer; 0x4d1e24:u32 record + 4 saved flag; 0x4d1e2c:i32 record + 0xc left; 0x4d1e30:i32 record + 0x10 top; 0x4d1e34:i32 record + 0x14 width; 0x4d1e38:i32 record + 0x18 height; 0x4d1e40:u32 record + 0x20 window; 0x477edc:i32 view left edge in the window (screen-part record 0x477ed4 + 8); 0x477ee0:i32 view top edge in the window (+ 0xc); 0x477ee4:i32 view width with its scroll bar (+ 0x10); 0x477ee8:i32 view height with its scroll bar (+ 0x14); 0x47a564:i32 four 32-bit zeros, the start values of the rectangle (copied to [ebp-0x30], all overwritten) |
| Writes | 0x4d1e24:u32 record + 4 saved flag (0); [ebp-0x30] the rectangle passed to InvalidateRect |
| Random | none |
| Calls | 0x425133 ScreenSurfaceSelectClippedToMapView; 0x43a60f ScreenPictureCopyInClipped; 0x465929 |
| Called by | 0x430992 PointerPictureMoveToPoint; 0x430a1d PointerPictureRemove |
| Data | none |
| Tests |  |

## What it does

Puts back what lay under the picture on the pointer, when a background is saved (record 0x4d1e20 + 4): copies the save-under buffer back opaque at the picture's place on surface 1, clipped to the map view, and clears the saved flag. It then marks the picture's rectangle, cut to the view with its scroll bars, for repainting without erasing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x30; push ebx; push esi; push edi     # 0x30 bytes of locals ; 0x430728-0x430730
ptr record = 0x4d1e20     # the pointer picture record (40 bytes) ; 0x430731
if u32[record + 4] saved_flag == 0, return     # nothing is saved under the picture: no draw and no invalidation ; 0x430736-0x43073a
ScreenSurfaceSelectClippedToMapView 0x425133()     # surface 1, clipped to the map view less its scroll bars ; 0x430740
i32 left = i32[record + 0xc]     # the picture's left column in the window; local [ebp-4] ; 0x430745-0x430748
i32 top = i32[record + 0x10]     # the picture's top row; local [ebp-8] ; 0x43074b-0x43074e
ScreenPictureCopyInClipped 0x43a60f(ptr[record + 0], left, top, i32[record + 0x14], i32[record + 0x18], i32[record + 0x14], 1)     # the save-under buffer put back: x, y, width, height, row length = width, mode 1 (opaque) ; 0x430751-0x430764
u32[record + 4] saved_flag = 0                                   ; 0x430769-0x43076b
# the rectangle to repaint: the picture cut to the view with its scroll bars
i32 view_left = i32[0x477edc]     # local [ebp-0xc]              ; 0x43076e-0x430773
i32 view_top = i32[0x477ee0]     # local [ebp-0x10]              ; 0x430776-0x43077b
i32 view_right = i32[0x477edc] + i32[0x477ee4]     # left + width; local [ebp-0x14] ; 0x43077e-0x430789
i32 view_bottom = i32[0x477ee0] + i32[0x477ee8]     # top + height; local [ebp-0x18] ; 0x43078c-0x430797
i32 rectangle[4] at [ebp - 0x30] = the four 32-bit values at 0x47a564 (all 0)     # left, top, right, bottom; rep movsd, 4 x 4 bytes; all four are set below ; 0x43079a-0x4307a7
rectangle.left = the larger of view_left and left (signed)     # view_left when view_left > left, else left ; 0x4307a9-0x4307bb
rectangle.top = the larger of view_top and top (signed)     # [ebp-0x2c] ; 0x4307be-0x4307d0
i32 right = left + i32[record + 0x14]     # local [ebp-0x1c]     ; 0x4307d3-0x4307d9
rectangle.right = the smaller of view_right and right (signed)     # [ebp-0x28] ; 0x4307dc-0x4307ee
i32 bottom = top + i32[record + 0x18]     # local [ebp-0x20]     ; 0x4307f1-0x4307f7
rectangle.bottom = the smaller of view_bottom and bottom (signed)     # [ebp-0x24] ; 0x4307fa-0x43080c
InvalidateRect 0x465929(u32[record + 0x20] window, address of rectangle, 0)     # 0: the background is not erased; called even when the cut rectangle is empty ; 0x43080f-0x430818
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret      ; 0x43081d-0x430823
```
