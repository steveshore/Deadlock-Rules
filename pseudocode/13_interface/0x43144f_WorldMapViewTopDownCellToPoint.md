# 0x43144f WorldMapViewTopDownCellToPoint
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43144f |
| Name | WorldMapViewTopDownCellToPoint |
| Range | 0x43144f-0x431484 53 sha256:bd3cc99c9b3435e2b075721477d832f24f59a8a58b376cb766f9643fb60eddb3 |
| System | 13 |
| File | 13_interface/0x43144f_WorldMapViewTopDownCellToPoint.md |
| Status | written |
| Build order | 0 |
| Tracker | 1062 |
| Rules |  |
| Arguments | stdcall ret 0x10; cell_column:i32@[ebp+8]; cell_row:i32@[ebp+0xc]; point_x_out:ptr@[ebp+0x10] (receives x in the window); point_y_out:ptr@[ebp+0x14] (receives y in the window) |
| Returns | none (the point goes out through point_x_out and point_y_out) |
| Reads | 0x477edc:i32 view left edge in the window (screen-part record 0x477ed4 + 8); 0x477ee0:i32 view top edge in the window (+ 0xc); 0x478018:i32 top-down view scroll position, columns; 0x47801c:i32 top-down view scroll position, rows |
| Writes | i32[point_x_out], i32[point_y_out] |
| Random | none |
| Calls | none |
| Called by | 0x430cff WorldMapViewUnitIconAtStackPlaceDraw; 0x43161d WorldMapViewTopDownSettlementMarkerDraw; 0x4318af WorldMapViewBuildingIconsDraw; 0x431a70 WorldMapViewStockpilesDraw; 0x431c08 WorldMapViewTerritoryNameDraw |
| Data | none |
| Tests |  |

## What it does

Turns a world cell into the window point of its top left corner in the top-down view: x = (column - scroll column) x 32 + view left, y = (row - scroll row) x 32 + view top.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43144f-0x431450
i32[argument 3] = ((argument 1 - i32[0x478018] scroll_column) << 5) + i32[0x477edc] view_left     # x of the cell's left edge in the window: 32 pixels a column ; 0x431452-0x431467
i32[argument 4] = ((argument 2 - i32[0x47801c] scroll_row) << 5) + i32[0x477ee0] view_top     # y of the cell's top edge in the window: 32 pixels a row ; 0x431469-0x43147e
frame pop ebp; ret 0x10                                          ; 0x431480-0x431481
```
