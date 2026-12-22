# 0x44bbe8 OverviewMapFitToWorldAndPictureMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44bbe8 |
| Name | OverviewMapFitToWorldAndPictureMake |
| Range | 0x44bbe8-0x44bcb9 209 sha256:e5fef5ddb66d0d0ce22c246d3b4270e2bc1ff6cd8d6657f5b2254b88be661e64 |
| System | 13 |
| File | 13_interface/0x44bbe8_OverviewMapFitToWorldAndPictureMake.md |
| Status | written |
| Build order | 3 |
| Tracker | 1664 |
| Rules | UI U2.4 |
| Arguments | stdcall ret 4; stats_bar_off:u32@[ebp+8] (the View Stats Bar setting 0x47faf0; not 0: nothing is done) |
| Returns | none |
| Reads | 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x477efc:i32 Satellite Map part left; 0x477f04:i32 Satellite Map part width; 0x477f08:i32 Satellite Map part height; 0x577f88:i32 satellite map cell size in pixels (read back); 0x4dd90c:ptr satellite map picture 'Mini Ter' (0: not made); 0x480c78:text 'Mini Ter' (the address is passed only) |
| Writes | 0x577f88:i32 satellite map cell size in pixels; 0x477efc:i32 Satellite Map part left; 0x477f04:i32 Satellite Map part width; 0x477f08:i32 Satellite Map part height; 0x4dd90c:ptr satellite map picture 'Mini Ter' (its pixels through 0x43ef69) |
| Random | none |
| Calls | 0x41f1a0 MemoryAllocationTableAllocate; 0x43ef69 OverviewMapBackdropSampleScaled |
| Called by | 0x424d2f MapAreaLayoutForCurrentView |
| Data | none |
| Tests |  |

## What it does

Fits the stats bar's Satellite Map part to the world: one cell is the smaller of part width / world columns and part height / world rows, the part becomes columns x cell by rows x cell and moves right by half the width given up (each division rounds toward zero). When the picture 'Mini Ter' 0x4dd90c does not exist yet it is allocated at that size and filled from the world picture. Nothing is done when the argument is not 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi    ; 0x44bbe8-0x44bbef
if argument 1 != 0, return     # the View Stats Bar setting 0x47faf0: not 0 = the stats bar is hidden; jumps to the frame exit ; 0x44bbf0-0x44bbf4
i32 cell_by_height = i32[0x477f08] part_height / sx8(i8[0x47fb6b] world_rows)     # cdq, idiv: signed, rounds toward zero, quotient kept; local [ebp-4] ; 0x44bbfa-0x44bc0d
i32 cell_by_width = i32[0x477f04] part_width / sx8(i8[0x47fb6a] world_columns)     # the same division; local [ebp-8] ; 0x44bc10-0x44bc23
i32 cell_size = cell_by_height     # the smaller of the two, by a signed test ; 0x44bc33
if cell_by_width < cell_by_height (signed), cell_size = cell_by_width ; 0x44bc26-0x44bc31
i32[0x577f88] = cell_size     # satellite map cell size in pixels ; 0x44bc36-0x44bc38
i32 map_width = sx8(i8[0x47fb6a]) * i32[0x577f88]     # signed, lower 32 bits kept ; 0x44bc3d-0x44bc44
i32 map_height = sx8(i8[0x47fb6b]) * i32[0x577f88]     # signed, lower 32 bits kept ; 0x44bc4b-0x44bc52
i32[0x477efc] = i32[0x477efc] + (i32[0x477f04] - map_width) / 2     # the part moves right by half the width given up (sar with correction: rounds toward zero); its top 0x477f00 stays ; 0x44bc59-0x44bc67
i32[0x477f04] = map_width                                        ; 0x44bc6d
i32[0x477f08] = map_height                                       ; 0x44bc73
if u32[0x4dd90c] == 0     # the 'Mini Ter' picture is made only once, at the first fit of a game ; 0x44bc79-0x44bc80
    u32[0x4dd90c] = MemoryAllocationTableAllocate 0x41f1a0(0x480c78 "Mini Ter", map_width * map_height)     # one palette index per pixel; the product's lower 32 bits; 0 when the allocation fails ; 0x44bc82-0x44bc91
    if u32[0x4dd90c] != 0                                        ; 0x44bc96-0x44bc9d
        OverviewMapBackdropSampleScaled 0x43ef69(u32[0x4dd90c], i32[0x577f88], map_width)     # target, pixels per cell, target row length ; 0x44bc9f-0x44bcac
    end
end
frame pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4         ; 0x44bcb1-0x44bcb6
```
