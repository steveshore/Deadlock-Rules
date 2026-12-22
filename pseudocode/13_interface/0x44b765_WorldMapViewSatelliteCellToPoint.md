# 0x44b765 WorldMapViewSatelliteCellToPoint
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44b765 |
| Name | WorldMapViewSatelliteCellToPoint |
| Range | 0x44b765-0x44b794 47 sha256:8e5a405d43b30de2e496ba5298f764547f43694750fff83527c11d4bb2e142ae |
| System | 13 |
| File | 13_interface/0x44b765_WorldMapViewSatelliteCellToPoint.md |
| Status | written |
| Build order | 0 |
| Tracker | 1661 |
| Rules | UI U4.5 |
| Arguments | stdcall ret 0x10; column:i32@[ebp+8] (world cell column); row:i32@[ebp+0xc] (world cell row); point_x_out:ptr@[ebp+0x10] (receives x); point_y_out:ptr@[ebp+0x14] (receives y) |
| Returns | none (the point goes out through point_x_out and point_y_out; eax holds y) |
| Reads | 0x577f88:i32 satellite map cell size in pixels; 0x477efc:i32 Satellite Map panel left edge in the window; 0x477f00:i32 Satellite Map panel top edge in the window |
| Writes | the point, through point_x_out and point_y_out |
| Random | none |
| Calls | none |
| Called by | 0x44b794 WorldMapViewSatellitePictureDraw |
| Data | none |
| Tests |  |

## What it does

Turns a world cell into its point on the Satellite Map panel: column and row times the panel's cell size, plus the panel's corner.

## How it is used

Scales the corners of the isometric view's diamond.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x44b765-0x44b766
i32 point_x = argument 1 * i32[0x577f88] cell_size + i32[0x477efc] panel_left     # signed, lower 32 bits kept ; 0x44b768-0x44b771
ptr point_x_out = argument 3                                 ; 0x44b777
i32[point_x_out] = point_x                                   ; 0x44b77a
i32 point_y = argument 2 * i32[0x577f88] cell_size + i32[0x477f00] panel_top     # signed, lower 32 bits kept ; 0x44b77c-0x44b785
ptr point_y_out = argument 4                                 ; 0x44b78b
i32[point_y_out] = point_y                                   ; 0x44b78e
frame pop ebp; ret 0x10                                      ; 0x44b790-0x44b791
```
