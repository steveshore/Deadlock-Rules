# 0x43bfed WorldTerritoryCellIndexFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43bfed |
| Name | WorldTerritoryCellIndexFind |
| Range | 0x43bfed-0x43c02e 65 sha256:6aad31a8381e5ae06b8a98a26e30392fbb08dff5b2065f6f1b2c1054af9af773 |
| System | 1 |
| File | 01_setup_world/0x43bfed_WorldTerritoryCellIndexFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 1286 |
| Rules | F18.2 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record); x:i32@[ebp+0xc] (world cell column); y:i32@[ebp+0x10] (world cell row) |
| Returns | i32@eax the index of world cell (x, y) in the territory's cell list, 0 to count - 1, or -1 when the territory does not hold it |
| Reads | territory+0x7e:i8 world cell count (read signed); territory+0x80:ptr world cells of the territory (4 bytes each); world cell+0:i8 column x, +1:i8 row y |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x43c02e WorldTerritoryMarkerCellSet; 0x43c080 WorldTerritoryInlandSpotFind |
| Data | none |
| Tests |  |

## What it does

Looks through the territory's list of world cells in order and gives the index of the first one at column x and row y, or -1 when none is.

## How it is used

The records step's inland spot search 0x43c080 calls it twice per candidate block (the block to the right of it, then the block up and left of it, whose index becomes +0x75), and 0x43c02e calls it for the marker cell (x + 1, y + 2 from the inland spot) and stores the result at +0x74 (-1 fails it).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x43bfed-0x43bff1
i32 y = argument 3                                               ; 0x43bff2
i32 x = argument 2                                               ; 0x43bff5
ptr territory = argument 1                                       ; 0x43bff8
i32 cell_index = 0                                               ; 0x43bffb
while cell_index < sx8(i8[territory + 0x7e]) (signed)     # world cell count; tested before each pass ; 0x43bffd, 0x43c01d-0x43c023
{
    if sx8(i8[u32[territory + 0x80 + cell_index * 4] + 0]) == x and sx8(i8[u32[territory + 0x80 + cell_index * 4] + 1]) == y     # the listed world cell's column and row ; 0x43bfff-0x43c018
    {
        return cell_index     # jumps to the frame exit          ; 0x43c01a
    }
    cell_index = cell_index + 1                                  ; 0x43c01c
}
return -1                                                        ; 0x43c025
frame pop esi; pop ebx; pop ebp; ret 0xc                         ; 0x43c028-0x43c02b
```
