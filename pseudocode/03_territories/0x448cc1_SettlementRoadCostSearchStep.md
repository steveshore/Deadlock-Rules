# 0x448cc1 SettlementRoadCostSearchStep
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448cc1 |
| Name | SettlementRoadCostSearchStep |
| Range | 0x448cc1-0x448dbe 253 sha256:a34ed882c732581a2476152c9a59a975333556c98a22dab60436cfd6100243dc |
| System | 3 |
| File | 03_territories/0x448cc1_SettlementRoadCostSearchStep.md |
| Status | written |
| Build order | 0 |
| Tracker | 1615 |
| Rules | W4 |
| Arguments | stdcall ret 8; square:i32@[ebp+8] (settlement square 0 to 35, 6 x row + column); cost:i32@[ebp+0xc] (path cost of reaching it) |
| Returns | none |
| Reads | 0x5751dc:ptr territory being searched; 0x5751d8:i32 target square; 0x5751d4:i32 best cost to the target so far; 0x480a34:i16 column step by direction (4 values: 0, 1, 0, -1); 0x480a3c:i16 row step by direction (4 values: -1, 0, 1, 0); 0x480a44:i32 step cost by square kind (6 values: 2, 4, 5, 8, 10, 2); square records territory + 0x140 + 32 x square, square = 6 x row + column, 0 to 35: square + 2 (i16 kind in the low 12 bits, marks in the high 4 bits), +0x10 (u8 road links), +0x12 (i16 path cost) |
| Writes | 0x5751d4:i32 best cost to the target (when the square is the target); square +0x12:u16 path cost (square records territory + 0x140 + 32 x square, square = 6 x row + column, 0 to 35) |
| Random | none |
| Calls | 0x448cc1 SettlementRoadCostSearchStep |
| Called by | 0x448cc1 SettlementRoadCostSearchStep; 0x448dbe SettlementRoadCostSearchStart |
| Data | formula_tables.json#tables.settlement_road_cost |
| Tests |  |

## What it does

One step of the settlement road cost search: stores the cost on the square; at the target square it becomes the best cost and the search stops there; otherwise, for each of the 4 neighbors on the 6 x 6 grid (up, right, down, left) whose marks are not 0x2000, the cost of the step in is 1 if the neighbor already has road links, 25 if its kind is 0xfff, else the kind's cost from 0x480a44; the routine calls itself on the neighbor when the new cost is below both the neighbor's cost so far and the best cost to the target.

## How it is used

Started by 0x448dbe at cost 0 from the start square; the search is depth first and recursive, so a square can be reached again later at a lower cost and searched again.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx, esi, edi  ; 0x448cc1-0x448cc9
i32 cost = argument 2                                            ; 0x448cca
i32 square = argument 1     # 0 to 35, 6 x row + column          ; 0x448ccd
i32 column = square % 6     # signed remainder, takes the sign of the dividend ; 0x448cd0-0x448cda
i32 row = square / 6     # signed, rounds toward zero            ; 0x448cdd-0x448ce7
u16[u32[0x5751dc] + 0x140 + square * 32 + 0x12] = trunc16(cost)     # searched territory: path cost of the square ; 0x448cea-0x448cf5
if square == u32[0x5751d8]     # the target square               ; 0x448cfd-0x448d03
{
    u32[0x5751d4] = cost     # best cost to the target           ; 0x448d05
    return                                                       ; 0x448d0b
}
i32 direction = 0                                                ; 0x448d10
while direction < 4 (signed)     # tested after each pass ; 0x448dac-0x448daf
{
    i32 next_column = sx16(i16[0x480a34 + direction * 2]) + column     # column step of the direction ; 0x448d12-0x448d1a
    i32 next_row = sx16(i16[0x480a3c + direction * 2]) + row     # row step of the direction ; 0x448d1d-0x448d25
    if next_column >= 0 and next_column <= 5 and next_row >= 0 and next_row <= 5 (signed)     # on the 6 x 6 grid ; 0x448d28-0x448d38
    {
        i32 next_square = next_row * 6 + next_column             ; 0x448d3a-0x448d41
        ptr next = u32[0x5751dc] + 0x140 + next_square * 32     # its square record ; 0x448d43-0x448d4e
        i32 kind = sx16(i16[next + 2]) & 0xfff                   ; 0x448d53-0x448d57
        i32 marks = sx16(i16[next + 2]) & 0xf000                 ; 0x448d5d-0x448d67
        if marks != 0x2000     # a 0x2000 square is never entered ; 0x448d6a-0x448d71
        {
            if u8[next + 0x10] != 0     # the square already has road links ; 0x448d73-0x448d77
            {
                i32 next_cost = cost + 1                         ; 0x448d79-0x448d7c
            }
            else if kind == 0xfff     # unusable square          ; 0x448d7e-0x448d84
            {
                next_cost = cost + 25                            ; 0x448d86-0x448d89
            }
            else
            {
                next_cost = i32[0x480a44 + kind * 4] + cost     # step cost by kind: 2, 4, 5, 8, 10, 2 ; 0x448d8b-0x448d92
            }
            if next_cost < sx16(i16[next + 0x12]) (signed) and next_cost < i32[0x5751d4] (signed)     # cheaper than its cost so far and than the best to the target ; 0x448d94-0x448da2
            {
                SettlementRoadCostSearchStep 0x448cc1(next_square, next_cost)     # recursive ; 0x448da4-0x448da6
            }
        }
    }
    direction = direction + 1                                    ; 0x448dab
}
frame pop edi, esi, ebx; mov esp, ebp; pop ebp; ret 8             ; 0x448db5-0x448dbb
```
