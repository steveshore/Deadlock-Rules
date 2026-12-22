# 0x431418 WorldMapViewTopDownPointToCell
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x431418 |
| Name | WorldMapViewTopDownPointToCell |
| Range | 0x431418-0x43144f 55 sha256:0fd84e56fce6dbd9f99289be7959e38a1dcb7ff4ea7c9734d3f43477510c4882 |
| System | 13 |
| File | 13_interface/0x431418_WorldMapViewTopDownPointToCell.md |
| Status | written |
| Build order | 0 |
| Tracker | 1061 |
| Rules | UI U4.2 |
| Arguments | stdcall ret 0x10; x:i32@[ebp+8] (pixels from the view's left edge); y:i32@[ebp+0xc] (pixels from the view's top edge); column_out:ptr@[ebp+0x10] (receives the cell column); row_out:ptr@[ebp+0x14] (receives the cell row) |
| Returns | none (the cell goes out through column_out and row_out) |
| Reads | 0x478018:i32 top-down view scroll position, columns; 0x47801c:i32 top-down view scroll position, rows |
| Writes | i32[column_out], i32[row_out] |
| Random | none |
| Calls | none |
| Called by | 0x425b7d MapAreaPointerRightButtonDown; 0x434387 UnitDropOnWorldMapTerritory; 0x434649 ColonistsDropOnWorldMapTerritory; 0x434904 StockpileDropOnWorldMapTerritory; 0x434bed WorldMapViewPointerLeftButtonDown; 0x434fc5 WorldMapViewPointerDoubleClick |
| Data | none |
| Tests |  |

## What it does

Turns a point in the top-down world view, counted from the view's corner, into a world cell: column = x / 32 + scroll column, row = y / 32 + scroll row (divisions round toward zero).

## How it is used

The point comes from the screen-part routine 0x424ff8.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x431418-0x431419
i32[argument 3] = argument 1 / 32 + i32[0x478018] scroll_column     # column: x, counted from the view's left edge, divided by 32 (signed, rounds toward zero: 31 added first when negative) ; 0x43141b-0x431431
i32[argument 4] = argument 2 / 32 + i32[0x47801c] scroll_row     # row: y, counted from the view's top edge, divided the same way ; 0x431433-0x431449
frame pop ebp; ret 0x10                                          ; 0x43144b-0x43144c
```
