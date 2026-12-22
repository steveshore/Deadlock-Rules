# 0x415de6 ComputerPlayerBudgetPoolReduceByRefusedCost
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x415de6 |
| Name | ComputerPlayerBudgetPoolReduceByRefusedCost |
| Range | 0x415de6-0x415e2a 68 sha256:b1b5c034b381ff6263b409503d645f5502932fa161199ef5d24143a5dc14612c |
| System | 12 |
| File | 12_computer_players/0x415de6_ComputerPlayerBudgetPoolReduceByRefusedCost.md |
| Status | written |
| Build order | 0 |
| Tracker | 537 |
| Rules | F33.16 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (not read); cost:ptr@[ebp+0xc] (cost record: + 0 labor, not read; + 4 + 4 x r amount of resource r, r 0 to 10) |
| Returns | none |
| Reads | 0x4b51c4-0x4b51f0:i32 the colony's budget pool, 11 32-bit numbers (0 credits to 10 art); cost + 4 + 4 x r:i32 cost of resource r |
| Writes | 0x4b51c4-0x4b51f0:i32 the colony's budget pool, 11 32-bit numbers (0 credits to 10 art), each set to the larger of 0 and pool - cost |
| Random | none |
| Calls | none |
| Called by | 0x41634e ComputerPlayerBuildUpBuildingsStart; 0x4163b4 ComputerPlayerBuildUpScriptRun |
| Data | none |
| Tests | T3-0x415de6-01 |

## What it does

Sets the cost of a refused start aside: for each resource r 0 to 10, the budget pool entry becomes pool[r] - cost[r] (32-bit signed, wrapping), or 0 when that is below 0. Byte for byte the same code as 0x415fa4.

## How it is used

Called by the build-up script steps when a start fails: at 0x41639e after the building start 0x416039 fails (in 0x41634e) and at 0x416601 after the unit queueing 0x41609e fails (in 0x4163b4); the script then stops for the turn.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi   ; 0x415de6-0x415ded
ptr cost = argument 2     # cost record: + 0 labor (not read), + 4 + 4 x r amount of resource r ; 0x415dee
ptr pool = 0x4b51c4                                              ; 0x415df1
ptr difference_place = address of local_0x4                      ; 0x415df6
i32 resource = 0                                                 ; 0x415df9
while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x415e1d-0x415e20
    i32 difference = i32[pool + resource * 4]     # kept in local_0x4 ; 0x415dfb
    difference = difference - i32[cost + 4 + resource * 4]       ; 0x415dfe
    i32[difference_place] = difference                           ; 0x415e02
    i32 zero = 0     # kept in local_0x8                         ; 0x415e04-0x415e06
    if zero > i32[difference_place] (signed)                     ; 0x415e09-0x415e0e
        ptr chosen = address of local_0x8     # the zero         ; 0x415e10-0x415e13
    else
        chosen = difference_place                                ; 0x415e15
    end
    i32[pool + resource * 4] = i32[chosen]     # so the pool entry becomes the larger of 0 and the difference ; 0x415e17-0x415e19
    resource = resource + 1                                      ; 0x415e1c
end
frame pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 8         ; 0x415e22-0x415e27
```
