# 0x428e44 BuildingFootprintCoversBonusSquare
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x428e44 |
| Name | BuildingFootprintCoversBonusSquare |
| Range | 0x428e44-0x428eba 118 sha256:318a79f1487293aba40b58900b3f63e0a14f7f729fdee4c1ddcdbed174f90f1d |
| System | 1 |
| File | 01_setup_world/0x428e44_BuildingFootprintCoversBonusSquare.md |
| Status | written |
| Build order | 0 |
| Tracker | 922 |
| Rules | Formulas 35 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record); building_type:i32@[ebp+0xc] (building type); square:i32@[ebp+0x10] (anchor square 0 to 35 of the 6 x 6 grid) |
| Returns | i32@eax 1 when a square of the footprint has a bonus; else 0 |
| Reads | 0x4979ad:i8 building table byte 9 size (0x4979a4 + 40 x type; 1 or 2); territory+0x140+4:u8 square records (36 of 32 bytes from territory + 0x140) + 4 bonus byte |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x428eba AutomaticBuildingSiteFind |
| Data | buildings.csv |
| Tests |  |

## What it does

Tells whether the footprint of a building type placed with its anchor at a square covers a bonus square (Formulas 35): with row = square / 6 and column = square mod 6, it checks rows row down to row - size + 1 and columns column to column + size - 1 and returns 1 at the first square whose bonus byte (+4) is not 0; else 0. It does no check of the grid's edges.

## How it is used

Called only by the automatic placement 0x428eba, for a square the placement check 0x428f5b has passed (so the footprint lies on the grid): a legal square that covers no bonus square is taken at once.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi       ; 0x428e44-0x428e49
i32 square = argument 3                                          ; 0x428e4a
i32 building_type = argument 2                                   ; 0x428e4d
i32 size = sx8(i8[0x4979ad + building_type * 40])     # building table byte 9 size (1 or 2) ; 0x428e50-0x428e53
i32 first_column = square mod 6     # signed idiv; the remainder is kept and takes the sign of the dividend ; 0x428e5b-0x428e65
i32 first_row = square / 6     # signed idiv, rounds toward zero; the quotient is kept (local_0x4) ; 0x428e67-0x428e71
i32 row = first_row                                              ; 0x428e74
while row > first_row - size (signed)     # jumps to this test first; rows first_row down to first_row - size + 1 ; 0x428e77, 0x428ea8-0x428eaf
    i32 column = first_column                                    ; 0x428e79
    while column < size + first_column (signed)     # jumps to this test first ; 0x428e7b, 0x428ea0-0x428ea5
        ptr square_record = argument 1 + 0x140 + ((row * 6 + column) << 5)     # territory + 0x140 + 32 x square number ; 0x428e7d-0x428e8c
        if u8[square_record + 4] != 0     # bonus byte: a bonus square ; 0x428e92-0x428e96
            return 1     # jumps to the frame exit               ; 0x428e98-0x428e9d
        end
        column = column + 1                                      ; 0x428e9f
    end
    row = row - 1                                                ; 0x428ea7
end
return 0                                                         ; 0x428eb1
frame pop esi; pop ebx; pop ecx; pop ebp; ret 0xc     # returns eax ; 0x428eb3-0x428eb7
```
