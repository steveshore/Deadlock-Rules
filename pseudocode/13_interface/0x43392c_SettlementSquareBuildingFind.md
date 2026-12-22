# 0x43392c SettlementSquareBuildingFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43392c |
| Name | SettlementSquareBuildingFind |
| Range | 0x43392c-0x4339cd 161 sha256:a50735a793b22698c31619c9793ed66e786dc51389c32d0fe5a97a3ca9248d8d |
| System | 13 |
| File | 13_interface/0x43392c_SettlementSquareBuildingFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 1099 |
| Rules | Formulas 36 |
| Arguments | stdcall ret 4; square:i32@[ebp+8] (square number 0 to 35 of the settlement grid, 6 x row + column) |
| Returns | ptr@eax the building record that covers the square, or 0 when none |
| Reads | 0x577f7c:ptr territory of the settlement view; territory + 0x142 + 32 x square (i16 square kind and marks, square +0x2); territory + 0x154 + 32 x n (ptr building anchored on square n, square +0x14) for n = square, square - 1, square + 5 and square + 6 |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x425b7d MapAreaPointerRightButtonDown; 0x4339cd DemolishClickOnSettlementSquare; 0x433b44 ColonistDropOnSettlementSquare; 0x433e99 SettlementViewPointerLeftButtonDown; 0x434052 SettlementViewPointerDoubleClick |
| Data | none |
| Tests |  |

## What it does

Finds the building on a square of the settlement view's territory from the square's 2 x 2 mark bits (kind 16-bit value & 0xf000): 0x1000 (anchor) its own building; 0x2000 (right square) the building of square - 1; 0x4000 (square above, or a one-square building) its own building, or when that is 0 the building of square + 6; 0x8000 (above right) the building of square + 5. No mark, or two mark bits together, gives 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                          ; 0x43392c-0x43392f
i32 square = argument 1     # square number 0 to 35 (6 x row + column) ; 0x433930
ptr building = 0                                                ; 0x433933
# squares of 32 bytes from territory + 0x140: + 0x142 is a square's kind and marks 16-bit value (+0x2), + 0x154 its building (+0x14)
ptr territory = u32[0x577f7c] settlement_view_territory         ; 0x43393a
i32 mark = sx16(i16[territory + square * 32 + 0x142]) & 0xf000     # the 2 x 2 building mark bits ; 0x433935-0x433937, 0x433940-0x433948
if mark == 0x1000     # anchor square: its own building      ; 0x43394e-0x433954
    building = u32[u32[0x577f7c] + square * 32 + 0x154]         ; 0x433970-0x43397f
else if mark == 0x2000     # right square: the building of the square before it (square - 1) ; 0x433956-0x43395c
    building = u32[u32[0x577f7c] + square * 32 + 0x134]         ; 0x433981-0x433990
else if mark == 0x4000     # square above the anchor, or a one-square building ; 0x43395e-0x433964
    building = u32[u32[0x577f7c] + square * 32 + 0x154]     # its own building first ; 0x433992-0x43399d
    if building == 0                                            ; 0x4339a4-0x4339a6
        building = u32[u32[0x577f7c] + square * 32 + 0x214]     # else the building of the square one row on (square + 6), the anchor ; 0x4339a8-0x4339b7
    end
else if mark == 0x8000     # square above right: the building of square + 5, the anchor (any other mark value (none, or two bits together) jumps to the exit with 0) ; 0x433966-0x43396e
    building = u32[u32[0x577f7c] + square * 32 + 0x1f4]         ; 0x4339b9-0x4339c1
end
return building                                                 ; 0x4339c8
frame pop ebx; pop ebp; ret 4                                   ; 0x4339c9-0x4339ca
```
