# 0x430962 PointerPictureRedrawInPlace
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430962 |
| Name | PointerPictureRedrawInPlace |
| Range | 0x430962-0x430992 48 sha256:41f87238f6e211385a5b07d863dca656e9f79e19ea5bd58f03e97adebe38f8a3 |
| System | 13 |
| File | 13_interface/0x430962_PointerPictureRedrawInPlace.md |
| Status | written |
| Build order | 4 |
| Tracker | 1039 |
| Rules | UI U3.3 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x4d1e28:ptr pointer picture record + 8 picture; 0x4d1e2c:i32 record + 0xc left; 0x4d1e30:i32 record + 0x10 top |
| Writes | none |
| Random | none |
| Calls | 0x430824 PointerPictureBackgroundSave; 0x430860 PointerPictureDraw |
| Called by | 0x425168 MapAreaRedraw; 0x433abe DemolishPointerPictureAttach |
| Data | none |
| Tests |  |

## What it does

When a picture is on the pointer, saves what lies under it at its kept place and draws it there again.

## How it is used

The map redraw 0x425168 calls it after drawing the view, and the arming of Demolish 0x433abe calls it to show its picture at once.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x430962-0x430963
if ptr[0x4d1e28] picture == 0, return     # no picture on the pointer ; 0x430965-0x43096c
PointerPictureBackgroundSave 0x430824(i32[0x4d1e2c] left, i32[0x4d1e30] top)     # what now lies under the picture's kept place ; 0x43096e-0x43097a
PointerPictureDraw 0x430860(i32[0x4d1e2c] left, i32[0x4d1e30] top) ; 0x43097f-0x43098b
frame pop ebp; ret                                               ; 0x430990-0x430991
```
