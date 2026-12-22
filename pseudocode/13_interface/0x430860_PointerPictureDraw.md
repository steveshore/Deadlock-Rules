# 0x430860 PointerPictureDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430860 |
| Name | PointerPictureDraw |
| Range | 0x430860-0x430962 258 sha256:104c06e654e9d3c28fea28493fe89049edc8ac81098e46b2d4dec4bd4a37dd36 |
| System | 13 |
| File | 13_interface/0x430860_PointerPictureDraw.md |
| Status | written |
| Build order | 3 |
| Tracker | 1038 |
| Rules | UI U3.3 |
| Arguments | stdcall ret 8; x:i32@[ebp+8] (left column of the picture in the map-area window); y:i32@[ebp+0xc] (its top row) |
| Returns | none |
| Reads | 0x4d1e20:address of the pointer picture record, 40 bytes; 0x4d1e28:ptr record + 8 picture; 0x4d1e34:i32 record + 0x14 width; 0x4d1e38:i32 record + 0x18 height; 0x4d1e40:u32 record + 0x20 window; 0x477edc:i32 view left edge in the window (screen-part record 0x477ed4 + 8); 0x477ee0:i32 view top edge in the window (+ 0xc); 0x477ee4:i32 view width with its scroll bar (+ 0x10); 0x477ee8:i32 view height with its scroll bar (+ 0x14); 0x47a574:i32 four 32-bit zeros, the start values of the rectangle (copied to [ebp-0x28], all overwritten) |
| Writes | [ebp-0x28] the rectangle passed to InvalidateRect |
| Random | none |
| Calls | 0x425133 ScreenSurfaceSelectClippedToMapView; 0x43a60f ScreenPictureCopyInClipped; 0x465929 |
| Called by | 0x430962 PointerPictureRedrawInPlace; 0x430992 PointerPictureMoveToPoint |
| Data | none |
| Tests |  |

## What it does

Draws the picture on the pointer at (x, y) on surface 1, clipped to the map view, with pixel 0 transparent, and marks its rectangle, cut to the view with its scroll bars, for repainting without erasing. It does nothing when there is no picture or its width or height is 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x28; push ebx; push esi; push edi     # 0x28 bytes of locals ; 0x430860-0x430868
ptr record = 0x4d1e20     # the pointer picture record (40 bytes); left = argument 1, top = argument 2 ; 0x430869
if ptr[record + 8] picture == 0, return     # no picture on the pointer ; 0x43086e-0x430872
if i32[record + 0x14] width == 0, return                         ; 0x430878-0x43087c
if i32[record + 0x18] height == 0, return                        ; 0x430882-0x430886
ScreenSurfaceSelectClippedToMapView 0x425133()     # surface 1, clipped to the map view less its scroll bars ; 0x43088c
ScreenPictureCopyInClipped 0x43a60f(ptr[record + 8], argument 1, argument 2, i32[record + 0x14], i32[record + 0x18], i32[record + 0x14], 0)     # the picture at left, top: width, height, row length = width, mode 0 (pixel 0 transparent) ; 0x430891-0x4308a5
# the rectangle to repaint: the picture cut to the view with its scroll bars
i32 view_left = i32[0x477edc]     # local [ebp-4]                ; 0x4308aa-0x4308af
i32 view_top = i32[0x477ee0]     # local [ebp-8]                 ; 0x4308b2-0x4308b7
i32 view_right = i32[0x477edc] + i32[0x477ee4]     # left + width; local [ebp-0xc] ; 0x4308ba-0x4308c5
i32 view_bottom = i32[0x477ee0] + i32[0x477ee8]     # top + height; local [ebp-0x10] ; 0x4308c8-0x4308d3
i32 rectangle[4] at [ebp - 0x28] = the four 32-bit values at 0x47a574 (all 0)     # left, top, right, bottom; rep movsd, 4 x 4 bytes; all four are set below ; 0x4308d6-0x4308e3
rectangle.left = the larger of view_left and argument 1 (signed)     # view_left when view_left > argument 1, else argument 1 ; 0x4308e5-0x4308f7
rectangle.top = the larger of view_top and argument 2 (signed)     # [ebp-0x24] ; 0x4308fa-0x43090c
i32 right = argument 1 + i32[record + 0x14]     # local [ebp-0x14] ; 0x43090f-0x430915
rectangle.right = the smaller of view_right and right (signed)     # [ebp-0x20] ; 0x430918-0x43092a
i32 bottom = argument 2 + i32[record + 0x18]     # local [ebp-0x18] ; 0x43092d-0x430933
rectangle.bottom = the smaller of view_bottom and bottom (signed)     # [ebp-0x1c] ; 0x430936-0x430948
InvalidateRect 0x465929(u32[record + 0x20] window, address of rectangle, 0)     # 0: the background is not erased; called even when the cut rectangle is empty ; 0x43094b-0x430954
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8    ; 0x430959-0x43095f
```
