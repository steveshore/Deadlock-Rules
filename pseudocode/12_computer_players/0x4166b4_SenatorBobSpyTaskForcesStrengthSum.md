# 0x4166b4 SenatorBobSpyTaskForcesStrengthSum
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4166b4 |
| Name | SenatorBobSpyTaskForcesStrengthSum |
| Range | 0x4166b4-0x4166f5 65 sha256:669cc8576a06935e196d916723a24b5ad1d4747ca93fa364d31e7667b3f2409d |
| System | 12 |
| File | 12_computer_players/0x4166b4_SenatorBobSpyTaskForcesStrengthSum.md |
| Status | written |
| Build order | 6 |
| Tracker | 549 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | i32@eax the summed strength of the members of all the player's Spy task forces (kind 6) |
| Reads | 0x4b6904:task-force records, 7 players x 8 records of 0x84 bytes, record i of player p at 0x4b6904 + 0x420 x p + 0x84 x i (the address is used as a number); task force + 0 (u32 kind) |
| Writes | none |
| Random | none |
| Calls | 0x41d20c ComputerTaskForceStrength |
| Called by | 0x4166f5 SenatorBobSpyTaskForcesGather |
| Data | none |
| Tests |  |

## What it does

Sums the strength (0x41d20c, the members' unit strengths) of every one of the player's 8 task forces of kind 6 (Spy); the wanted-units strength 0x41d20c also gives is not used.

## How it is used

Gives X of Senator Bob's Spy gathering 0x4166f5 (.356622).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x4166b4-0x4166ba
i32 strength_sum = 0                                         ; 0x4166bb
i32 slot = 0                                                 ; 0x4166bd
while slot < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4166e6-0x4166e9
    ptr task_force = 0x4b6904 + i32 player (argument 1) * 0x420 + slot * 0x84     # computer task-force record; products signed, lower 32 bits kept ; 0x4166bf-0x4166ce
    if u32[task_force + 0] kind == 6     # Spy ; 0x4166d4-0x4166d7
        strength_sum = strength_sum + ComputerTaskForceStrength 0x41d20c(task_force, address of i32 wanted_units_strength_sum [ebp-4])     # the members' strength; the wanted-units sum it writes is not used ; 0x4166d9-0x4166e3
    end
    slot = slot + 1                                          ; 0x4166e5
end
return strength_sum     # in eax                             ; 0x4166eb
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 4     ; 0x4166ed-0x4166f2
```
