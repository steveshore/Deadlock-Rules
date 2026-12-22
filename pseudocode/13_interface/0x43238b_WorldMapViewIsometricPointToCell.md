# 0x43238b WorldMapViewIsometricPointToCell
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43238b |
| Name | WorldMapViewIsometricPointToCell |
| Range | 0x43238b-0x4323ef 100 sha256:0aa09da637fdad79c5b35e6499604e3595de0363a57e075125ce7d8c6bb2aa74 |
| System | 13 |
| File | 13_interface/0x43238b_WorldMapViewIsometricPointToCell.md |
| Status | written |
| Build order | 0 |
| Tracker | 1074 |
| Rules | UI U4.3 |
| Arguments | stdcall ret 0x10; point_x:i32@[ebp+8] (x of the point inside the view); point_y:i32@[ebp+0xc] (y of the point inside the view); cell_x_out:ptr@[ebp+0x10] (receives the cell column); cell_y_out:ptr@[ebp+0x14] (receives the cell row) |
| Returns | none (the cell goes out through cell_x_out and cell_y_out; eax holds cell_y_out at the return) |
| Reads | 0x47a70c:i32 isometric view origin column; 0x47a710:i32 isometric view origin row |
| Writes | cell_x_out (argument 3):i32 cell column; cell_y_out (argument 4):i32 cell row |
| Random | none |
| Calls | none |
| Called by | 0x425b7d MapAreaPointerRightButtonDown; 0x434387 UnitDropOnWorldMapTerritory; 0x434649 ColonistsDropOnWorldMapTerritory; 0x434904 StockpileDropOnWorldMapTerritory; 0x434bed WorldMapViewPointerLeftButtonDown; 0x434fc5 WorldMapViewPointerDoubleClick; 0x44b794 WorldMapViewSatellitePictureDraw |
| Data | none |
| Tests |  |

## What it does

Turns a point inside the isometric world view into the cell under it (UI U4.3 .61406): with a = origin column x 32 + x and b = origin row x 32 + y (32-bit, wrapping) and h = a / 2, the cell column is (h + b + 1,280) / 32 - 40 and the cell row is (b + 1,280 - h) / 32 - 40, every division signed and rounding toward zero. It makes no bounds test: a point off the world gives a cell outside it.

## How it is used

The press, double-click, right-click and drop routines pass the pointer's point relative to the view (from the part test 0x424ff8); the Satellite Map frame 0x44b794 passes the view's four corners (0, 0), (0, height), (width, 0), (width, height) from 0x477ee4 and 0x477ee8 (0x44b8c6-0x44b919).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x43238b-0x43238e
i32 world_x = i32[0x47a70c] * 32 + argument 1     # origin column x 32 (shl 5, wraps) + the point's x inside the view ; 0x43238f-0x432397
i32 world_y = i32[0x47a710] * 32 + argument 2     # origin row x 32 (shl 5, wraps) + the point's y inside the view ; 0x43239a-0x4323a3
i32 half_x = world_x / 2     # signed, rounds toward zero: sar 1, then the shifted-out bit added back when the result is negative ; 0x4323a6-0x4323ac
i32 sum = half_x + world_y + 0x500     # + 1,280 ; 0x4323af-0x4323b1
sum = sum / 32     # signed, rounds toward zero: 31 added first when negative, then sar 5 ; 0x4323b7-0x4323be
i32 cell_x = sum - 0x28     # - 40 ; 0x4323c1
ptr cell_x_out = argument 3                                    ; 0x4323c4
i32[cell_x_out] = cell_x                                       ; 0x4323c7
i32 difference = world_y + 0x500     # + 1,280 ; 0x4323c9
half_x = world_x / 2     # computed again the same way: signed, rounds toward zero (sar 1, then the shifted-out bit added back when negative) ; 0x4323cf-0x4323d3
difference = difference - half_x                               ; 0x4323d6
difference = difference / 32     # signed, rounds toward zero: 31 added first when negative, then sar 5 ; 0x4323d8-0x4323df
i32 cell_y = difference - 0x28     # - 40 ; 0x4323e2
ptr cell_y_out = argument 4                                    ; 0x4323e5
i32[cell_y_out] = cell_y                                       ; 0x4323e8
frame pop ebx; pop ebp; ret 0x10                               ; 0x4323ea-0x4323ec
```
