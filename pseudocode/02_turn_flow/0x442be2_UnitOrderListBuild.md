# 0x442be2 UnitOrderListBuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x442be2 |
| Name | UnitOrderListBuild |
| Range | 0x442be2-0x442c11 47 sha256:2f4d8a7c7782d10685dbf12f6be5456153d287a50eb294020d7068deaaac4486 |
| System | 2 |
| File | 02_turn_flow/0x442be2_UnitOrderListBuild.md |
| Status | written |
| Build order | 3 |
| Tracker | 1425 |
| Rules | F27.1 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4de8e8:i32 unit order list, 560 record numbers (the address is used as a number, passed to qsort) |
| Writes | 0x4de8e8-0x4df1a8:i32 unit order list, 560 record numbers (set to 0 to 559, then sorted by qsort 0x464ab4) |
| Random | none |
| Calls | 0x464ab4 QuickSort |
| Called by | 0x42351d TerritoryUnitPlacementCheck; 0x4345df HumanUnitsMoveTowardDestinations; 0x43f9c8 UnitUpkeepOfPlayer; 0x43fa10 UnitUpkeepPay; 0x442c6b UnitAndBuildingOrderListsBuild |
| Data | none |
| Tests |  |

## What it does

Fills the unit order list 0x4de8e8 with the unit record numbers 0 to 559 in turn and sorts it with the C runtime qsort 0x464ab4 (560 items of 4 bytes, compare routine UnitSerialNumberCompare 0x442bbd), so the units come lowest serial number (unit record + 0, unsigned 16-bit) first (spec F27.1 .183219). Units with equal serial numbers, empty slots among them, end in the order the steps of QuickSortStep 0x4648d0 leave when they start from the order 0 to 559: the sort is not stable and draws no random number, so a rewrite must copy those steps.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x442be2-0x442be3
i32 slot = 0                                                     ; 0x442be5
while slot < 560 (signed)     # tested at the end of each pass; the first pass always runs ; 0x442bef-0x442bf4
    i32[0x4de8e8 + slot * 4] = slot     # unit order list: every unit record number 0 to 559 in turn ; 0x442be7
    slot = slot + 1                                              ; 0x442bee
end
# QuickSort 0x464ab4 (the C runtime's qsort): 560 items of 4 bytes, compare routine UnitSerialNumberCompare 0x442bbd (unsigned 16-bit serial number, unit record + 0, lowest first).
# Units with equal serial numbers (empty slots, and units of different colonies whose counters meet) end in the order the steps of QuickSortStep 0x4648d0 leave them, starting from 0 to 559 in turn.
QuickSort 0x464ab4(0x4de8e8, 560, 4, 0x442bbd)     # qsort(list, count, item size, compare); add esp, 0x10 after ; 0x442bf6-0x442c0c
frame pop ebp; ret                                               ; 0x442c0f-0x442c10
```
