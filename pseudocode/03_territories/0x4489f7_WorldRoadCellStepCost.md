# 0x4489f7 WorldRoadCellStepCost
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4489f7 |
| Name | WorldRoadCellStepCost |
| Range | 0x4489f7-0x448a1b 36 sha256:c8c28c90afeed6b04ecb2b7a4b5dfc4d2ee2eee8ad572ca367d900113fcef5cf |
| System | 3 |
| File | 03_territories/0x4489f7_WorldRoadCellStepCost.md |
| Status | written |
| Build order | 0 |
| Tracker | 1610 |
| Rules | W4 |
| Arguments | stdcall ret 8; x:i32@[ebp+8] (world cell x); y:i32@[ebp+0xc] (world cell y) |
| Returns | i32@eax the cost of stepping into the cell: 10, 4, 3, 2, 3 or 5 |
| Reads | 0x4ee5a3:i8 world cell + 0x5 ground kind (cells 0x4ee59e, 10 bytes each, 0x190 a row); 0x480a5c:i16 world road cost by ground kind (6 values: 10, 4, 3, 2, 3, 5) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x448a1b WorldRoadDistanceSearch |
| Data | formula_tables.json#tables.world_road_cost |
| Tests |  |

## What it does

Gives the world road search's cost of stepping into a cell: table 0x480a5c by the cell's ground kind (byte + 5: ocean 10, swamp 4, forest 3, plains 2, variant 3, mountains 5). It does not check the cell's bounds; its only caller tests the cell with 0x448993 first.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4489f7-0x4489f8
i32 x = argument 1                                               ; 0x4489fa-0x4489fd
i32 y = argument 2                                               ; 0x448a00
i32 ground_kind = sx8(i8[0x4ee5a3 + y * 0x190 + x * 10])     # world cell + 5; imul keeps the lower 32 bits; no bounds check ; 0x448a04-0x448a0b
return sx16(i16[0x480a5c + ground_kind * 2])     # 10, 4, 3, 2, 3, 5 ; 0x448a0f
frame pop ebp; ret 8                                             ; 0x448a17-0x448a18
```
