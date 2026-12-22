# 0x442c3c BuildingOrderListBuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x442c3c |
| Name | BuildingOrderListBuild |
| Range | 0x442c3c-0x442c6b 47 sha256:47c9231ce1de90875ace3a8cf7338792fc7909878740d68cd24e2759b47b9f73 |
| System | 2 |
| File | 02_turn_flow/0x442c3c_BuildingOrderListBuild.md |
| Status | written |
| Build order | 3 |
| Tracker | 1427 |
| Rules | F27.1; F23.5 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4dd948:i32 building order list, 1,000 record numbers (the address is used as a number, passed to qsort) |
| Writes | 0x4dd948-0x4de8e8:i32 building order list, 1,000 record numbers (set to 0 to 999, then sorted by qsort 0x464ab4) |
| Random | none |
| Calls | 0x464ab4 QuickSort |
| Called by | 0x42a07a ConstructionSiteMaterialsGather; 0x42a13c QueuedUnitMaterialsGather; 0x442c6b UnitAndBuildingOrderListsBuild |
| Data | none |
| Tests |  |

## What it does

Fills the building order list 0x4dd948 with the building record numbers 0 to 999 in turn and sorts it with the C runtime qsort 0x464ab4 (1,000 items of 4 bytes, compare routine BuildingNumberCompare 0x442c11), so the buildings come lowest building number (building record + 0, unsigned 16-bit) first (spec F27.1 .183219, F23.5 .209066). Buildings with equal numbers, empty slots among them, end in the order the steps of QuickSortStep 0x4648d0 leave when they start from the order 0 to 999: the sort is not stable and draws no random number, so a rewrite must copy those steps.

## How it is used

Called each turn by UnitAndBuildingOrderListsBuild 0x442c6b, and again at the start of each material gathering step L-10 and L-11 (0x42a07a at 0x42a083, 0x42a13c at 0x42a145), which take the buildings in this order.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x442c3c-0x442c3d
i32 slot = 0                                                     ; 0x442c3f
while slot < 1000 (signed)     # tested at the end of each pass; the first pass always runs ; 0x442c49-0x442c4e
    i32[0x4dd948 + slot * 4] = slot     # building order list: every building record number 0 to 999 in turn ; 0x442c41
    slot = slot + 1                                              ; 0x442c48
end
# QuickSort 0x464ab4 (the C runtime's qsort): 1,000 items of 4 bytes, compare routine BuildingNumberCompare 0x442c11 (unsigned 16-bit building number, building record + 0, lowest first).
# Buildings with equal numbers (empty slots, and buildings of different colonies whose counters meet) end in the order the steps of QuickSortStep 0x4648d0 leave them, starting from 0 to 999 in turn.
QuickSort 0x464ab4(0x4dd948, 1000, 4, 0x442c11)     # qsort(list, count, item size, compare); add esp, 0x10 after ; 0x442c50-0x442c66
frame pop ebp; ret                                               ; 0x442c69-0x442c6a
```
