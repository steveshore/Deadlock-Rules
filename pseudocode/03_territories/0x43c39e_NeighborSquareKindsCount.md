# 0x43c39e NeighborSquareKindsCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43c39e |
| Name | NeighborSquareKindsCount |
| Range | 0x43c39e-0x43c420 130 sha256:a85257bd4d1285a46010f9141907d9a85857a5d24e346b5821644999170aeeac |
| System | 3 |
| File | 03_territories/0x43c39e_NeighborSquareKindsCount.md |
| Status | written |
| Build order | 0 |
| Tracker | 1292 |
| Rules | Formulas 1 (.47299) |
| Arguments | stdcall ret 0x10; territory:ptr@[ebp+8] (territory record); column:i32@[ebp+0xc] (column 0 to 5 of the center square); row:i32@[ebp+0x10] (row 0 to 5 of the center square); counts:ptr@[ebp+0x14] (8 32-bit counts by kind, zeroed by the caller) |
| Returns | none |
| Reads | territory+0x142:i16 square kind and marks (square + 2; squares at + 0x140, 32 bytes each, square = row x 6 + column); counts+0x0:i32 8 counts |
| Writes | counts+0x0:i32 8 counts: kinds 0 to 5, 6 unusable square (kind 0xfff), 7 off the grid |
| Random | none |
| Calls | none |
| Called by | 0x43c64d SquareValuesOfAllTerritoriesSetUp |
| Data | none |
| Tests |  |

## What it does

Adds one to counts[kind] for each square of the 3 x 3 block around a square of the 6 x 6 grid, and one more for the center square, so 10 counts are added in all (Formulas 1). The kind is the low 12 bits of square + 2; a square off the grid counts as 7 (edge) and an unusable square (0xfff) as 6 (water).

## How it is used

The square values setup 0x43c64d calls it for each of the 36 squares and turns the counts into the five square values. It draws no random number; the setup's draws are made before it, by 0x43c563.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi               ; 0x43c39e-0x43c3a2
i32 column = argument 2     # column 0 to 5 of the square at the center ; 0x43c3a3
i32 row = argument 3 - 1     # from the row above the center (argument 3, row 0 to 5) ; 0x43c3a6-0x43c3a9
while row <= argument 3 + 1 (signed)     # test at the loop end ; 0x43c3aa, 0x43c412-0x43c418
    i32 x = column - 1     # from the column to the left        ; 0x43c3ac
    while x <= column + 1 (signed)     # test at the loop end   ; 0x43c3af, 0x43c40a-0x43c40f
        if x < 0 or row < 0 or x > 5 or row > 5 (all signed)     # off the 6 x 6 grid ; 0x43c3b1-0x43c3c1
            i32 kind = 7     # edge                             ; 0x43c3c3
        else                                                    ; 0x43c3c8
            kind = sx16(i16[argument 1 territory + 0x142 + (row * 6 + x) * 32]) & 0xfff     # square + 2 kind (squares at territory + 0x140, 32 bytes each) ; 0x43c3ca-0x43c3e1
            if kind == 0xfff, kind = 6     # unusable square: counted as water ; 0x43c3e7-0x43c3ef
        end
        i32[argument 4 counts + kind * 4] = i32[argument 4 counts + kind * 4] + 1     # counts: 8 32-bit numbers by kind ; 0x43c3f4-0x43c3f7
        if x == column and row == argument 3     # the center square counts twice ; 0x43c3fa-0x43c401
            i32[argument 4 counts + kind * 4] = i32[argument 4 counts + kind * 4] + 1 ; 0x43c403-0x43c406
        end
        x = x + 1                                               ; 0x43c409
    end
    row = row + 1                                               ; 0x43c411
end
frame pop esi; pop ebx; pop ebp; ret 0x10                       ; 0x43c41a-0x43c41d
```
