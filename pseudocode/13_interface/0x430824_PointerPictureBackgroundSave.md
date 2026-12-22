# 0x430824 PointerPictureBackgroundSave
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430824 |
| Name | PointerPictureBackgroundSave |
| Range | 0x430824-0x430860 60 sha256:3169e364141e7012d508cc1f017fc425ef40d4fcb70170bd7a87e29130ea49f8 |
| System | 13 |
| File | 13_interface/0x430824_PointerPictureBackgroundSave.md |
| Status | written |
| Build order | 3 |
| Tracker | 1037 |
| Rules | UI U3.3 |
| Arguments | stdcall ret 8; x:i32@[ebp+8] (left column of the picture in the map-area window); y:i32@[ebp+0xc] (its top row) |
| Returns | none |
| Reads | 0x4d1e20:ptr pointer picture record + 0 save-under buffer; 0x4d1e34:i32 record + 0x14 width; 0x4d1e38:i32 record + 0x18 height |
| Writes | 0x4d1e24:u32 record + 4 saved flag (1); the save-under buffer (through 0x43a6fe) |
| Random | none |
| Calls | 0x425133 ScreenSurfaceSelectClippedToMapView; 0x43a6fe ScreenAreaCopyOutClipped |
| Called by | 0x430962 PointerPictureRedrawInPlace; 0x430992 PointerPictureMoveToPoint |
| Data | none |
| Tests |  |

## What it does

When the record 0x4d1e20 has a save-under buffer, copies the screen area of the picture's size at (x, y) from surface 1, clipped to the map view, into that buffer and sets the saved flag.

## How it is used

Called each time just before 0x430860 draws the picture at the same place.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x430824-0x430825
if ptr[0x4d1e20] save_under_buffer == 0, return     # no picture on the pointer (pointer picture record + 0) ; 0x430827-0x43082e
ScreenSurfaceSelectClippedToMapView 0x425133()     # surface 1, clipped to the map view less its scroll bars ; 0x430830
ScreenAreaCopyOutClipped 0x43a6fe(ptr[0x4d1e20] save_under_buffer, argument 1, argument 2, i32[0x4d1e34] width, i32[0x4d1e38] height)     # copies the screen area at x (argument 1), y (argument 2) of the picture's size into the buffer ; 0x430835-0x43084d
u32[0x4d1e24] saved_flag = 1                                     ; 0x430852
frame pop ebp; ret 8                                             ; 0x43085c-0x43085d
```
