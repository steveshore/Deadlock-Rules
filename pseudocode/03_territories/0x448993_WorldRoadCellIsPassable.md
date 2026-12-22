# 0x448993 WorldRoadCellIsPassable
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448993 |
| Name | WorldRoadCellIsPassable |
| Range | 0x448993-0x4489f7 100 sha256:1e824205a29ef0bbc696224247290571f18abc5d3f962ac5fef45d62e86594cf |
| System | 3 |
| File | 03_territories/0x448993_WorldRoadCellIsPassable.md |
| Status | written |
| Build order | 0 |
| Tracker | 1609 |
| Rules | W4 |
| Arguments | stdcall ret 8; x:i32@[ebp+8] (world cell x); y:i32@[ebp+0xc] (world cell y) |
| Returns | i32@eax 1 when the world road may pass the cell, else 0 |
| Reads | 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4ee5a0:i16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, 0x190 a row); 0x4f241e territory records of 0x6ce bytes (the address is used as a number): territory + 0x30 (u16 population), + 0x20 (i8 owner); 0x4dd920:i32 local player |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x448a1b WorldRoadDistanceSearch |
| Data | none |
| Tests |  |

## What it does

Says whether the world road search may enter a cell: 1 when the cell is inside the map (x 0 up to, but not including, the width; y likewise with the height) and its territory has colonists (+ 0x30 not 0) and belongs to the local player (+ 0x20), else 0.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x448993-0x448994
i32 y = argument 2                                               ; 0x448996
i32 x = argument 1                                               ; 0x448999
if x < 0 (signed), return 0                                      ; 0x44899c-0x44899e
if x >= sx8(i8[0x47fb6a]) (signed), return 0     # world width ; 0x4489a0-0x4489a9
if y < 0 (signed), return 0                                      ; 0x4489ab-0x4489ad
if y >= sx8(i8[0x47fb6b]) (signed), return 0     # world height ; 0x4489af-0x4489b8
i32 territory_number = sx16(i16[0x4ee5a0 + y * 0x190 + x * 10])     # world cell + 2; imul keeps the lower 32 bits ; 0x4489ba-0x4489c7
ptr territory = 0x4f241e + territory_number * 0x6ce              ; 0x4489cb-0x4489d1
if u16[territory + 0x30] == 0, return 0     # no colonists ; 0x4489d7-0x4489dc
if sx8(i8[territory + 0x20]) != i32[0x4dd920], return 0     # owner is not the local player ; 0x4489de-0x4489e8
return 1                                                         ; 0x4489ea-0x4489ef
# every "return 0" above jumps here
return 0                                                         ; 0x4489f1
frame pop ebp; ret 8                                             ; 0x4489f3-0x4489f4
```
