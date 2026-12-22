# 0x448dbe SettlementRoadCostSearchStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448dbe |
| Name | SettlementRoadCostSearchStart |
| Range | 0x448dbe-0x448e01 67 sha256:dd8ef6e03a8716dee457315822843c883d190046c0d8a6ce8614bdfad2889655 |
| System | 3 |
| File | 03_territories/0x448dbe_SettlementRoadCostSearchStart.md |
| Status | written |
| Build order | 1 |
| Tracker | 1616 |
| Rules | W4 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record); start_square:i32@[ebp+0xc] (0 to 35, the Housing square); target_square:i32@[ebp+0x10] (0 to 35) |
| Returns | none |
| Reads | none |
| Writes | 0x5751d4:i32 best cost to the target (0x7fff); 0x5751d8:i32 target square; 0x5751dc:ptr territory being searched; territory+0x152 + 32 x square:u16 path cost of each of the 36 squares (square record + 0x12, set to 0x7fff) |
| Random | none |
| Calls | 0x448cc1 SettlementRoadCostSearchStep |
| Called by | 0x448edc SettlementRoadsRebuild |
| Data | none |
| Tests |  |

## What it does

Sets the path cost of all 36 squares and the best cost to 0x7fff (not reached), stores the target square and the territory, and runs the cost search 0x448cc1 from the start square at cost 0.

## How it is used

Called by 0x448edc with the first Housing square as start and each other building's square as target; 0x448e01 then lays the road from the target back.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x448dbe-0x448dbf
ptr territory = argument 1                                       ; 0x448dc1
i32 square = 0                                                   ; 0x448dc4
while square < 36 (signed)     # tested after each pass          ; 0x448dd6-0x448dd9
{
    u16[territory + 0x140 + square * 32 + 0x12] = 0x7fff     # path cost of every square: not reached ; 0x448dc6-0x448dcb
    square = square + 1                                          ; 0x448dd5
}
u32[0x5751d4] = 0x7fff     # best cost to the target: none yet   ; 0x448ddb
u32[0x5751d8] = argument 3     # target square                   ; 0x448de5-0x448de8
u32[0x5751dc] = territory     # searched territory               ; 0x448ded
SettlementRoadCostSearchStep 0x448cc1(argument 2, 0)     # from the start square at cost 0; result not used ; 0x448df3-0x448df8
frame pop ebp; ret 0xc                                           ; 0x448dfd-0x448dfe
```
