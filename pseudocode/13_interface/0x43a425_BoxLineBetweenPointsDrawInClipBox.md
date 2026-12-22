# 0x43a425 BoxLineBetweenPointsDrawInClipBox
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43a425 |
| Name | BoxLineBetweenPointsDrawInClipBox |
| Range | 0x43a425-0x43a458 51 sha256:c3107526144581149a93d864150cd69ff54e2a3d50eee65deedc601a5c6d5348 |
| System | 13 |
| File | 13_interface/0x43a425_BoxLineBetweenPointsDrawInClipBox.md |
| Status | written |
| Build order | 1 |
| Tracker | 1248 |
| Rules | UI U9.2 |
| Arguments | stdcall ret 0x14; x1:i32@[ebp+8] (start column); y1:i32@[ebp+0xc] (start row); x2:i32@[ebp+0x10] (end column); y2:i32@[ebp+0x14] (end row); color:u32@[ebp+0x18] (palette index) |
| Returns | none |
| Reads | 0x4dce9c:i32 drawing clip box left; 0x4dcea0:i32 drawing clip box top; 0x4dcea4:i32 drawing clip box right (first column outside); 0x4dcea8:i32 drawing clip box bottom (first row outside) |
| Writes | none (the current surface's pixels, through the line routine) |
| Random | none |
| Calls | 0x454fd6 BoxLineBetweenPointsDrawClipped |
| Called by | 0x4329c5 WorldMapViewIsometricCellBordersDraw; 0x449e73 SettlementPictureSquareOutlineDraw; 0x44b794 WorldMapViewSatellitePictureDraw |
| Data | none |
| Tests |  |

## What it does

Draws a straight line from (x1, y1) to (x2, y2) in a palette color, each pixel checked against the drawing clip box (0x454fd6).

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x43a425-0x43a426
# arguments 1 to 5: x1, y1, x2, y2, color (palette index); then the drawing clip box 0x4dce9c left, 0x4dcea0 top, 0x4dcea4 right, 0x4dcea8 bottom
BoxLineBetweenPointsDrawClipped 0x454fd6(argument 1, argument 2, argument 3, argument 4, argument 5, i32[0x4dce9c], i32[0x4dcea0], i32[0x4dcea4], i32[0x4dcea8]) ; 0x43a428-0x43a44f
frame pop ebp; ret 0x14                                      ; 0x43a454-0x43a455
```
