# 0x44b740 WorldMapViewSatellitePointToCell
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44b740 |
| Name | WorldMapViewSatellitePointToCell |
| Range | 0x44b740-0x44b765 37 sha256:e9562acf78f9444e4d0c3c7c3852eefab7a8a0f0c559cf94b1687e478b49725a |
| System | 13 |
| File | 13_interface/0x44b740_WorldMapViewSatellitePointToCell.md |
| Status | written |
| Build order | 0 |
| Tracker | 1660 |
| Rules | F37.13 |
| Arguments | stdcall ret 0x10; x:i32@[ebp+8] (pixel column inside the satellite map part, 0 or more); y:i32@[ebp+0xc] (pixel row inside the part, 0 or more); column_out:ptr@[ebp+0x10] (receives the world cell column); row_out:ptr@[ebp+0x14] (receives the world cell row) |
| Returns | none (the cell column and row through column_out and row_out) |
| Reads | 0x577f88:i32 satellite map cell size in pixels (min of part width / world columns and part height / world rows, set by 0x44bbe8) |
| Writes | column_out + 0:i32 world cell column; row_out + 0:i32 world cell row |
| Random | none |
| Calls | none |
| Called by | 0x42545f BalloonHelpScreenPartTextAtPoint; 0x425a5b MapAreaPointerLeftButtonDown; 0x425de4 MapAreaPointerDoubleClick |
| Data | none |
| Tests |  |

## What it does

Turns a point of the satellite map into the world cell under it: column = x / cell size, row = y / cell size (0x577f88), each a signed division that rounds toward zero.

## How it is used

Called by the map-area press 0x425a5b and double-click 0x425de4 handlers and by 0x42545f (F37.10) with the point 0x424ff8 gives for the satellite part (relative to the part, so never negative; the part's left edge is moved by 0x44bbe8 to center the picture); the callers then read the world cell at 0x4ee5a0 + row x 400 + column x 10.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44b740-0x44b741
i32 x = argument 1     # pixel column inside the satellite map part ; 0x44b743
i32 column = x / i32[0x577f88]     # satellite map cell size in pixels; signed, rounds toward zero, remainder dropped ; 0x44b746-0x44b747
ptr column_out = argument 3                                      ; 0x44b74d
i32[column_out] = column                                         ; 0x44b750
i32 y = argument 2     # pixel row inside the satellite map part ; 0x44b752
i32 row = y / i32[0x577f88]     # signed, rounds toward zero, remainder dropped ; 0x44b755-0x44b756
ptr row_out = argument 4                                         ; 0x44b75c
i32[row_out] = row                                               ; 0x44b75f
frame pop ebp; ret 0x10                                          ; 0x44b761-0x44b762
```
