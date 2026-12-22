# 0x42b830 BattleFieldBuildingBlockMark
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42b830 |
| Name | BattleFieldBuildingBlockMark |
| Range | 0x42b830-0x42b876 70 sha256:65960b7ff8901de4e3f77d08602a62253d1abd206fe7ec5930eed3c602685fc6 |
| System | 13 |
| File | 13_interface/0x42b830_BattleFieldBuildingBlockMark.md |
| Status | written |
| Build order | 0 |
| Tracker | 967 |
| Rules | UI U9.1 |
| Arguments | stdcall ret 0xc; column:i32@[ebp+8] (first battle field column of the block); row:i32@[ebp+0xc] (first battle field row of the block); size:i32@[ebp+0x10] (building table byte 9 size: 1 or 2 squares across) |
| Returns | none |
| Reads | 0x4d10cc:u8 battle field cells (27 x 18 bytes, + 27 x row + column; the address is used as a number) |
| Writes | 0x4d10cc:u8 battle field cells, bits 0x1 (occupied) and 0x2 (building) set in each cell of the block: rows row to row + 3 x size - 2 and columns column to column + 3 x size - 2 |
| Random | none |
| Calls | none |
| Called by | 0x42c024 BattleBuildingOrFortificationAddFromBuilding; 0x42f7fc BattleReplayFieldAndUnitsReset |
| Data | battle_tables.json#tables.field_shape |
| Tests | T3-0x42b830-01 |

## What it does

Marks a square block of battle field cells as taken by a building: in each of the (3 x size - 1) x (3 x size - 1) cells from the given column and row (2 x 2 for a one-square building, 5 x 5 for a 2 x 2 one) bits 0x1 and 0x2 are set. Nothing is checked against the field's edges.

## How it is used

Called when a building joins a land battle (0x42c024) and, on a battle replay's field reset 0x42f7fc, again for each battle building of the record and with size 1 (a 2 x 2 block) for each fortification unit (unit table byte 11 = 10) at its cell.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi     ; 0x42b830-0x42b835
i32 size = argument 3     # building table byte 9 size: 1 or 2 squares across ; 0x42b836
i32 first_column = argument 1                                  ; 0x42b839
ptr cells = 0x4d10cc     # battle field cells (27 a row), the address used as a number ; 0x42b83c
i32 extent = size * 3 - 1     # cells each way: 2 for one square, 5 for two ; 0x42b841-0x42b845
i32 row = argument 2                                           ; 0x42b847
while row < argument 2 + extent (signed)     # tested before each pass ; 0x42b84a, 0x42b866-0x42b86d
    i32 column = first_column                                  ; 0x42b84c
    while column < extent + first_column (signed)     # tested before each pass ; 0x42b84e, 0x42b85e-0x42b863
        u8[cells + row * 27 + column] = u8[cells + row * 27 + column] | 3     # bit 0x1 occupied, bit 0x2 building ; 0x42b850-0x42b859
        column = column + 1                                    ; 0x42b85d
    end
    row = row + 1                                              ; 0x42b865
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc              ; 0x42b86f-0x42b873
```
