# 0x4648d0 QuickSortStep
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4648d0 |
| Name | QuickSortStep |
| Range | 0x4648d0-0x464ab1 481 sha256:ac36fe62baad748a0f3c2518339f0cee1e946ba19ef794d06db51052cd933b80 |
| System | 0 |
| File | 00_program/0x4648d0_QuickSortStep.md |
| Status | written |
| Build order | 1 |
| Tracker | 2246 |
| Rules | Appendix: Event messages |
| Arguments | cdecl; first:ptr@[ebp+8] (first element of the part to sort, the pivot's place; replaced by the upper part's first element for the next pass); count:u32@[ebp+0xc] (number of elements of the part; rewritten for the next pass) |
| Returns | none |
| Reads | 0x57fbbc:u32 element width of the current sort; 0x57fbb8:ptr compare routine of the current sort (called through it) |
| Writes | none |
| Random | none |
| Calls | indirect@0x4648f6; 0x4648a8 QuickSortElementsSwap; indirect@0x464930; indirect@0x464949; indirect@0x464964; indirect@0x4649c5; indirect@0x4649db; indirect@0x464a18; 0x4648d0 QuickSortStep |
| Called by | 0x4648d0 QuickSortStep; 0x464ab4 QuickSort |
| Data | none |
| Tests |  |

## What it does

Sorts count elements from first in place (Borland C runtime quicksort step): a count of 0 or 1 does nothing; a count of 2 swaps the two when compare(first, second) is above 0. Otherwise, with last = first + (count - 1) x width and middle = first + (count / 2 rounded down) x width, it runs compare(middle, last) > 0 then swap(middle, last); compare(middle, first) > 0 then swap(middle, first), else compare(first, last) > 0 then swap(first, last); so first holds the median, the pivot; a count of 3 then swaps first and middle and stops. Otherwise it partitions: left and pivot_end start at first + width, right at last; each pass scans left upward while compare(left, first) <= 0, swapping an element that compares 0 into pivot_end and moving pivot_end up, and stopping the partition when right <= left before left moves up; then, while right > left, compare(first, right) < 0 moves right down, else it swaps left and right and, unless that compare gave 0, moves both inward, ending the pass; passes repeat while right > left. After the partition, left moves up one more element when compare(left, first) <= 0; the block first up to pivot_end (the pivot and its equals) is swapped pairwise with the elements just below left, from both ends inward, while the low pointer is below pivot_end and the high one at or above it; the lower part (first, (left - pivot_end) / width elements) and the upper part (left, (count x width + first - left) / width elements, the product keeping its lower 32 bits) remain; the smaller part is sorted by a recursive call and the larger by looping back in the same call (the lower part is the one recursed on when both are equal in size).

## How it is used

Called by 0x464ab4 QuickSort and by itself (the smaller part of each split). Every compare goes through the routine at 0x57fbb8 in the argument order given above (the scan down passes the pivot first, the others pass it second); every exchange goes through 0x4648a8 QuickSortElementsSwap, including swaps of an element with itself (left = pivot_end on the first pass).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x4648d0-0x4648d8
ptr first = argument 1     # first element of the part; also the pivot's place ; 0x4648d9
# count is argument 2 ([ebp + 0xc]), the number of elements of the part; it is rewritten at 0x464a7c and 0x464a91 for the next pass
# compare_routine(a, b) is the cdecl routine at u32[0x57fbb8], called with two element pointers; its i32 result is tested signed
step: if count <= 2 (unsigned)                                   ; 0x4648dc-0x4648e0
    if count == 2                                                ; 0x4648e2-0x4648e6
        ptr second = u32[0x57fbbc] element_width + first         ; 0x4648ec-0x4648f2
        if call through u32[0x57fbb8] compare_routine(first, second) > 0 (signed) ; 0x4648f4-0x464901
            QuickSortElementsSwap 0x4648a8(first, second)        ; 0x464907-0x46490e
        end
    end
    return     # jumps to the frame exit; count 0 and 1 sort nothing ; 0x464911
end
u32 count_less_one = count - 1                                   ; 0x464916-0x464919
u32 width = u32[0x57fbbc] element_width                          ; 0x46491a
ptr right = count_less_one * width + first     # the last element; later the scan down; imul, lower 32 bits kept ; 0x46491f-0x464922
ptr middle = (count >> 1) * width + first     # count / 2 rounded down; imul, lower 32 bits kept ; 0x464924-0x46492c
# median of three: the median of the first, middle and last (right) elements ends at first, the pivot
if call through u32[0x57fbb8] compare_routine(middle, right) > 0 (signed)                    ; 0x46492e-0x46493b
    QuickSortElementsSwap 0x4648a8(middle, right)                 ; 0x46493d-0x464944
end
if call through u32[0x57fbb8] compare_routine(middle, first) > 0 (signed)                   ; 0x464947-0x464954
    QuickSortElementsSwap 0x4648a8(middle, first)     # then skips the next test ; 0x464956-0x464960
else
    if call through u32[0x57fbb8] compare_routine(first, right) > 0 (signed)                 ; 0x464962-0x46496f
        QuickSortElementsSwap 0x4648a8(first, right)              ; 0x464971-0x464978
    end
end
if count == 3                                                    ; 0x46497b-0x46497f
    QuickSortElementsSwap 0x4648a8(first, middle)     # the three are now in order ; 0x464981-0x464988
    return     # jumps to the frame exit                         ; 0x46498b
end
# partition (Hoare); elements equal to the pivot are gathered just after it, in first + width up to (not including) pivot_end
ptr pivot_end = u32[0x57fbbc] element_width + first     # local_0x4 ; 0x464990-0x464997
ptr left = pivot_end     # the scan up ; 0x46499a
while right > left (unsigned)     # tested at the end of each pass; the first pass always runs ; 0x464a12-0x464a14
    # scan up while the element at left is not above the pivot; 0x46499c jumps to this test to start the first pass
    while (i32 order = call through u32[0x57fbb8] compare_routine(left, first)) <= 0 (signed)     # order is local_0xc ; 0x46499c, 0x4649c3-0x4649d3
        if order == 0                                            ; 0x46499e-0x4649a2
            QuickSortElementsSwap 0x4648a8(left, pivot_end)     # an equal element joins the block after the pivot ; 0x4649a4-0x4649ae
            pivot_end = pivot_end + u32[0x57fbbc] element_width  ; 0x4649b1-0x4649b6
        end
        if right <= left (unsigned), go to partition_done        ; 0x4649b9-0x4649bb
        left = left + u32[0x57fbbc] element_width                ; 0x4649bd
    end
    # scan down while the pivot is below the element at right
    while right > left (unsigned)     # first test at 0x4649d5, later ones at 0x464a0e ; 0x4649d5-0x4649d7, 0x464a0e-0x464a10
        order = call through u32[0x57fbb8] compare_routine(first, right)     # note the argument order: pivot first ; 0x4649d9-0x4649e4
        if order < 0 (signed)                                    ; 0x4649e7-0x4649e9
            right = right - u32[0x57fbbc] element_width          ; 0x4649eb-0x4649f1
        else
            QuickSortElementsSwap 0x4648a8(left, right)          ; 0x4649f3-0x4649fa
            if order != 0     # an equal element stays at left and is tested again by the scan up ; 0x4649fd-0x464a01
                u32 step_width = u32[0x57fbbc] element_width     ; 0x464a03
                left = left + step_width                         ; 0x464a08
                right = right - step_width                       ; 0x464a0a
            end
            break     # to the test of the pass                  ; 0x464a0c
        end
    end
end
partition_done: if call through u32[0x57fbb8] compare_routine(left, first) <= 0 (signed)    ; 0x464a16-0x464a23
    left = left + u32[0x57fbbc] element_width     # left is now the first element of the upper part ; 0x464a25
end
ptr lower_scan = left - u32[0x57fbbc] element_width     # local_0x8 ; 0x464a2b-0x464a33
ptr pivot_scan = first                                           ; 0x464a36
# move the pivot and its equals (first up to pivot_end) to the top of the lower part, swapping from both ends inward
while pivot_scan < pivot_end (unsigned) and lower_scan >= pivot_end (unsigned)     # tested first: 0x464a38 jumps to the test ; 0x464a38, 0x464a51-0x464a5c
    QuickSortElementsSwap 0x4648a8(pivot_scan, lower_scan)       ; 0x464a3a-0x464a44
    u32 move_width = u32[0x57fbbc] element_width                 ; 0x464a47
    pivot_scan = pivot_scan + move_width                         ; 0x464a4c
    lower_scan = lower_scan - move_width                         ; 0x464a4e
end
u32 lower_count = (left - pivot_end) / u32[0x57fbbc] element_width     # elements below the pivot; unsigned, rounds down ; 0x464a5e-0x464a6d
count = (lower32(count * width) + first - left) / width     # elements above the pivot, from left on; imul low half, then unsigned division rounding down ; 0x464a6f-0x464a7c
if lower_count > count (unsigned)                                ; 0x464a7f-0x464a82
    QuickSortStep 0x4648d0(left, count)     # the smaller upper part first ; 0x464a84-0x464a8e
    count = lower_count                                          ; 0x464a91
    go to step     # the lower part, from first, in this call    ; 0x464a94
end
QuickSortStep 0x4648d0(first, lower_count)     # the lower part first, also when the two parts are equal ; 0x464a99-0x464aa0
first = left                                                     ; 0x464aa3
go to step     # the upper part, count elements from left, in this call ; 0x464aa5
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret      ; 0x464aaa-0x464ab0
```
