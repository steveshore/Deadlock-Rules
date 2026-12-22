# 0x464ab4 QuickSort
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x464ab4 |
| Name | QuickSort |
| Range | 0x464ab4-0x464add 41 sha256:abce46ed56b6bf90aa5ae87cc573f2fac521b1f494bc2c6b352affabfc6fdac7 |
| System | 0 |
| File | 00_program/0x464ab4_QuickSort.md |
| Status | written |
| Build order | 2 |
| Tracker | 2247 |
| Rules |  + F27.1; Appendix: Event messages |
| Arguments | cdecl; base:ptr@[ebp+8] (first element of the array); count:u32@[ebp+0xc] (number of elements); width:u32@[ebp+0x10] (bytes per element; 0 sorts nothing); compare:ptr@[ebp+0x14] (cdecl compare routine called with two element pointers; a result above 0 means the first belongs after the second) |
| Returns | none |
| Reads | none |
| Writes | 0x57fbbc:u32 element width of the current sort (written even when the width is 0); 0x57fbb8:ptr compare routine of the current sort (written only when the width is not 0) |
| Random | none |
| Calls | 0x4648d0 QuickSortStep |
| Called by | 0x4364a1 EventLogSortByPriority; 0x442be2 UnitOrderListBuild; 0x442c3c BuildingOrderListBuild |
| Data | none |
| Tests |  |

## What it does

The C runtime's qsort(base, count, width, compare): it keeps the width at 0x57fbbc and, when the width is not 0, the compare routine at 0x57fbb8, then sorts the count elements from base with 0x4648d0 QuickSortStep. The sort is not stable: elements whose compare gives 0 end in an order set by the steps of 0x4648d0 (median-of-three pivot, Hoare partition that gathers the pivot's equals), which a rewrite must copy to give the same order.

## How it is used

Called with fixed arguments: 0x4364a1 EventLogSortByPriority sorts the event log 0x571db8 (u32[0x5720d8] entries of 16 bytes) with 0x436463 EventLogEntryPriorityCompare; 0x442be2 UnitOrderListBuild sorts the 560 slot numbers 0 to 559 at 0x4de8e8 (4 bytes each) with 0x442bbd UnitSerialNumberCompare; 0x442c3c BuildingOrderListBuild sorts the 1,000 slot numbers 0 to 999 at 0x4dd948 with 0x442c11 BuildingNumberCompare. No random number is drawn; the order of equal keys depends only on the order the elements start in.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x464ab4-0x464ab5
u32 width = argument 3     # bytes per element                   ; 0x464ab7
u32[0x57fbbc] element_width = width     # stored even when it is 0 ; 0x464aba
if width != 0                                                    ; 0x464abf-0x464ac1
    u32[0x57fbb8] compare_routine = argument 4                   ; 0x464ac3-0x464ac6
    QuickSortStep 0x4648d0(argument 1, argument 2)     # first element, number of elements ; 0x464acb-0x464ad8
end
frame pop ebp; ret                                               ; 0x464adb-0x464adc
```
