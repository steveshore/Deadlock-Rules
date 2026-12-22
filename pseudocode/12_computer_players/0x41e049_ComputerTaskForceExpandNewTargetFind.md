# 0x41e049 ComputerTaskForceExpandNewTargetFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41e049 |
| Name | ComputerTaskForceExpandNewTargetFind |
| Range | 0x41e049-0x41e079 48 sha256:1c17b0334f46d9f34fed887243fc5d53b78ffcb931606897da7343a3ec9f9994 |
| System | 12 |
| File | 12_computer_players/0x41e049_ComputerTaskForceExpandNewTargetFind.md |
| Status | written |
| Build order | 5 |
| Tracker | 678 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (an Expand task-force record, 0x4b6904 + 0x420 x player + 0x84 x index) |
| Returns | ptr@eax the new target territory found by 0x41df7a, or 0 when the task force has no member or no territory qualifies |
| Reads | task_force + 0x4 (u32 purpose, 0 housing to 5 mine for endurium, set at creation by 0x41bc04), + 0x18 (i32 lowest value a target must beat, set at creation by 0x41bc04); unit + 0x3c (ptr current territory) of the first member; territory + 0x5d8 (i8 land group number) |
| Writes | none |
| Random | none |
| Calls | 0x41d0d0 ComputerTaskForceFirstMemberFind; 0x41df7a ComputerTaskForceExpandTargetFind |
| Called by | 0x41e079 ComputerTaskForceExpandAction |
| Data | none |
| Tests |  |

## What it does

Finds a new target for an Expand task force: takes its first member (ComputerTaskForceFirstMemberFind), and searches the land group of that unit's current territory with the task force's purpose and lowest value (0x41df7a); returns 0 when the task force has no member.

## How it is used

The Expand action 0x41e079 calls it when the task force has no target or the target is owned by another colony, and stores the result as the destination (+0x10).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x41e049-0x41e04c
ptr task_force = argument 1                                      ; 0x41e04d
ptr first_member = ComputerTaskForceFirstMemberFind 0x41d0d0(task_force)     # first member unit, 0 when none ; 0x41e050-0x41e051
if first_member == 0                                             ; 0x41e056-0x41e058
    return 0                                                     ; 0x41e072
end
ptr territory = u32[first_member + 0x3c]     # the unit's current territory ; 0x41e060
i32 land_group = sx8(i8[territory + 0x5d8])     # land group number of that territory ; 0x41e063
ptr target = ComputerTaskForceExpandTargetFind 0x41df7a(land_group, u32[task_force + 0x4] purpose, u32[task_force + 0x18] lowest value to beat) ; 0x41e05a-0x41e05d, 0x41e06a-0x41e06b
return target     # 0 when no territory qualifies ; 0x41e070
frame pop ebx; pop ebp; ret 4                                    ; 0x41e074-0x41e076
```
