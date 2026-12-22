# 0x415fa4 ComputerPlayerBudgetPoolReduceByCost
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x415fa4 |
| Name | ComputerPlayerBudgetPoolReduceByCost |
| Range | 0x415fa4-0x415fe8 68 sha256:b1b5c034b381ff6263b409503d645f5502932fa161199ef5d24143a5dc14612c |
| System | 12 |
| File | 12_computer_players/0x415fa4_ComputerPlayerBudgetPoolReduceByCost.md |
| Status | written |
| Build order | 0 |
| Tracker | 540 |
| Rules | F33.16 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (not read); cost:ptr@[ebp+0xc] (cost record: + 0 labor, not read; + 4 + 4 x r amount of resource r, r 0 to 10) |
| Returns | none |
| Reads | 0x4b51c4-0x4b51f0:i32 the colony's budget pool, 11 32-bit numbers (0 credits to 10 art); cost + 4 + 4 x r:i32 cost of resource r |
| Writes | 0x4b51c4-0x4b51f0:i32 the colony's budget pool, 11 32-bit numbers (0 credits to 10 art), each set to the larger of 0 and pool - cost |
| Random | none |
| Calls | none |
| Called by | 0x416039 ComputerPlayerBuildUpBuildingStart; 0x41609e ComputerPlayerBuildUpUnitQueue |
| Data | none |
| Tests |  |

## What it does

Takes a cost out of the budget pool: for each resource r 0 to 10, the pool entry becomes pool[r] - cost[r] (32-bit signed, wrapping), or 0 when that is below 0. Byte for byte the same code as 0x415de6.

## How it is used

Called after a successful start: at 0x41607c after the building start command 0x4457ff succeeds (in 0x416039) and at 0x416180 after the unit queueing command 0x445b6b succeeds (in 0x41609e).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi   ; 0x415fa4-0x415fab
ptr cost = argument 2     # cost record: + 0 labor (not read), + 4 + 4 x r amount of resource r ; 0x415fac
ptr pool = 0x4b51c4                                              ; 0x415faf
ptr difference_place = address of local_0x4                      ; 0x415fb4
i32 resource = 0                                                 ; 0x415fb7
while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x415fdb-0x415fde
    i32 difference = i32[pool + resource * 4]     # kept in local_0x4 ; 0x415fb9
    difference = difference - i32[cost + 4 + resource * 4]       ; 0x415fbc
    i32[difference_place] = difference                           ; 0x415fc0
    i32 zero = 0     # kept in local_0x8                         ; 0x415fc2-0x415fc4
    if zero > i32[difference_place] (signed)                     ; 0x415fc7-0x415fcc
        ptr chosen = address of local_0x8     # the zero         ; 0x415fce-0x415fd1
    else
        chosen = difference_place                                ; 0x415fd3
    end
    i32[pool + resource * 4] = i32[chosen]     # so the pool entry becomes the larger of 0 and the difference ; 0x415fd5-0x415fd7
    resource = resource + 1                                      ; 0x415fda
end
frame pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 8         ; 0x415fe0-0x415fe5
```
