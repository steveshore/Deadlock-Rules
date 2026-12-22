# 0x428bea BuildingFootprintClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x428bea |
| Name | BuildingFootprintClear |
| Range | 0x428bea-0x428c4a 96 sha256:2c0501e0448bf8f0129548488909d1c3b0b45ae108fce484076871d6d6f2f190 |
| System | 3 |
| File | 03_territories/0x428bea_BuildingFootprintClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 916 |
| Rules | G2 |
| Arguments | stdcall ret 0x10; territory:ptr@[ebp+8] (territory record); column:i32@[ebp+0xc] (anchor square % 6); row:i32@[ebp+0x10] (anchor square / 6); size:i32@[ebp+0x14] (side of the footprint, 1 or 2: building table byte 9) |
| Returns | none |
| Reads | territory + 0x140 + 32 x (6 row + column) square records: + 0x2 (u16 kind and marks) |
| Writes | territory + 0x140 + 32 x (6 row + column) square records: + 0x2 (u16 kind and marks, top 4 bits cleared) for every square of the footprint; anchor square record + 0x14 (ptr building anchored = 0) |
| Random | none |
| Calls | none |
| Called by | 0x428c4a BuildingOnSquareRemove; 0x42a312 TerritoryProductionBarsApply |
| Data | none |
| Tests | T3-0x428bea-01 |

## What it does

Clears a building's footprint on the 6 x 6 settlement grid of a territory: over the size x size squares from the anchor square rightward and upward (rows row, row - 1, ...), the square 16-bit value + 2 keeps only its low 12 bits (the occupied marks in the top 4 bits are cleared); then the anchor square's building pointer (+ 0x14) is set to 0.

## How it is used

Called by the removal of a building from a square 0x428c4a (with the building's own size, before its record is freed by 0x428b39) and by 0x42a312 (with size 2, for a building whose building table byte 0x31 is 1, before 0x42a21d places the upgraded building).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x428bea-0x428bef
i32 size = argument 4     # side of the footprint in squares, 1 or 2 ; 0x428bf0
i32 column = argument 2     # anchor square % 6                  ; 0x428bf3
i32 row = argument 3     # anchor square / 6                     ; 0x428bf6
# rows from the anchor row upward (row, row - 1, ...), columns from the anchor column rightward
while row > argument 3 - size (signed)     # tested first (jmp at 0x428bf9) ; 0x428bf9, 0x428c21-0x428c28
{
    i32 x = column                                               ; 0x428bfb-0x428bfd
    while x < size + column (signed)     # tested first           ; 0x428c19-0x428c1e
    {
        ptr territory = argument 1                               ; 0x428c0b
        u16[territory + 0x142 + (row * 6 + x) * 32] = u16[territory + 0x142 + (row * 6 + x) * 32] & 0xfff     # square record + 2: clear the top 4 bits (the occupied marks) ; 0x428bff-0x428c08, 0x428c0e
        x = x + 1                                                ; 0x428c18
    }
    row = row - 1                                                ; 0x428c20
}
u32[argument 1 + 0x154 + (argument 3 * 6 + column) * 32] = 0     # anchor square record + 0x14: no building anchored ; 0x428c2a-0x428c3c
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x10               ; 0x428c43-0x428c47
```
