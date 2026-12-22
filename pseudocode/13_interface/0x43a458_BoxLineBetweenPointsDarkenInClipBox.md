# 0x43a458 BoxLineBetweenPointsDarkenInClipBox
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43a458 |
| Name | BoxLineBetweenPointsDarkenInClipBox |
| Range | 0x43a458-0x43a48b 51 sha256:fa8ce47cc995fcd9239e8096ce087d89cbb4b00067544b3f7e22a4a8f0ecb327 |
| System | 13 |
| File | 13_interface/0x43a458_BoxLineBetweenPointsDarkenInClipBox.md |
| Status | written |
| Build order | 1 |
| Tracker | 1249 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x14; x1:i32@[ebp+8] (start column); y1:i32@[ebp+0xc] (start row); x2:i32@[ebp+0x10] (end column); y2:i32@[ebp+0x14] (end row); color:u32@[ebp+0x18] (passed on to 0x4550db, which does not use it) |
| Returns | none |
| Reads | 0x4dce9c:i32 drawing clip box left; 0x4dcea0:i32 drawing clip box top; 0x4dcea4:i32 drawing clip box right (first column outside); 0x4dcea8:i32 drawing clip box bottom (first row outside) |
| Writes | none (the current surface's pixels, through the line routine) |
| Random | none |
| Calls | 0x4550db BoxLineBetweenPointsDarkenClipped |
| Called by | 0x4329c5 WorldMapViewIsometricCellBordersDraw |
| Data | none |
| Tests |  |

## What it does

Darkens the pixels of a straight line from (x1, y1) to (x2, y2) by four shades, each pixel checked against the drawing clip box (0x4550db); the color argument has no effect.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x43a458-0x43a459
# arguments 1 to 5: x1, y1, x2, y2, color (0x4550db does not use it); then the drawing clip box 0x4dce9c left, 0x4dcea0 top, 0x4dcea4 right, 0x4dcea8 bottom
BoxLineBetweenPointsDarkenClipped 0x4550db(argument 1, argument 2, argument 3, argument 4, argument 5, i32[0x4dce9c], i32[0x4dcea0], i32[0x4dcea4], i32[0x4dcea8]) ; 0x43a45b-0x43a482
frame pop ebp; ret 0x14                                      ; 0x43a487-0x43a488
```
