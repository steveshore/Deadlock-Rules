# 0x4323ef WorldMapViewIsometricCellToPoint
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4323ef |
| Name | WorldMapViewIsometricCellToPoint |
| Range | 0x4323ef-0x432438 73 sha256:f75410503729d4649ff0a82d8a858536cc1f589d6fe786fb8bba87458965019b |
| System | 13 |
| File | 13_interface/0x4323ef_WorldMapViewIsometricCellToPoint.md |
| Status | written |
| Build order | 0 |
| Tracker | 1075 |
| Rules |  |
| Arguments | stdcall ret 0x10; cell_x:i32@[ebp+8] (cell column); cell_y:i32@[ebp+0xc] (cell row); point_x_out:ptr@[ebp+0x10] (receives x in the window); point_y_out:ptr@[ebp+0x14] (receives y in the window) |
| Returns | none (the point goes out through point_x_out and point_y_out; eax holds point_y_out at the return) |
| Reads | 0x47a70c:i32 isometric view origin column; 0x47a710:i32 isometric view origin row; 0x477edc:i32 view left edge in the window (screen-part record 0x477ed4 + 8); 0x477ee0:i32 view top edge in the window (screen-part record 0x477ed4 + 0xc) |
| Writes | point_x_out (argument 3):i32 x in the window; point_y_out (argument 4):i32 y in the window |
| Random | none |
| Calls | none |
| Called by | 0x430cff WorldMapViewUnitIconAtStackPlaceDraw; 0x4318af WorldMapViewBuildingIconsDraw; 0x431a70 WorldMapViewStockpilesDraw; 0x431c08 WorldMapViewTerritoryNameDraw; 0x432b3a WorldMapViewIsometricSettlementMarkerDraw |
| Data | none |
| Tests |  |

## What it does

Gives the window point of isometric cell (column c, row r) (UI U4.3 .61406): x = (c - r) x 32 - origin column x 32 + view left, y = (c + r) x 16 - origin row x 32 + view top + 32, all 32-bit and wrapping; the point lies at the diamond's bottom corner, the corner shared with the diamond of cell (c + 1, r + 1): taken relative to the view, 0x43238b turns it back into (c + 1, r + 1), not (c, r) (UI .61406 says where it falls on the drawn diamond).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x4323ef-0x4323f2
i32 cell_y = argument 2                                        ; 0x4323f3
i32 cell_x = argument 1                                        ; 0x4323f6
i32 point_x = (cell_x - cell_y) * 32     # shl 5, wraps ; 0x4323f9-0x4323fd
point_x = point_x - i32[0x47a70c] * 32     # origin column x 32, shl 5 wraps ; 0x432400-0x432409
point_x = point_x + i32[0x477edc]     # the view's left edge in the window ; 0x43240b
ptr point_x_out = argument 3                                   ; 0x432411
i32[point_x_out] = point_x                                     ; 0x432414
i32 point_y = (cell_y + cell_x) * 16     # shl 4, wraps ; 0x432416-0x432418
point_y = point_y - i32[0x47a710] * 32     # origin row x 32, shl 5 wraps ; 0x43241b-0x432423
point_y = point_y + i32[0x477ee0] + 0x20     # the view's top edge in the window, + 32 ; 0x432425-0x43242b
ptr point_y_out = argument 4                                   ; 0x43242e
i32[point_y_out] = point_y                                     ; 0x432431
frame pop ebx; pop ebp; ret 0x10                               ; 0x432433-0x432435
```
