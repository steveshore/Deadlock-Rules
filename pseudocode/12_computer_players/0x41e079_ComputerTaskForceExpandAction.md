# 0x41e079 ComputerTaskForceExpandAction
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41e079 |
| Name | ComputerTaskForceExpandAction |
| Range | 0x41e079-0x41e103 138 sha256:9d98c515694750ef99cbbfcbfe50b041f03c0973e7c316e37ce6f62e9eb745c0 |
| System | 12 |
| File | 12_computer_players/0x41e079_ComputerTaskForceExpandAction.md |
| Status | written |
| Build order | 26 |
| Tracker | 679 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (an Expand task-force record, 0x84 bytes, 0x4b6904 + 0x420 x player + 0x84 x index) |
| Returns | none (eax keeps what the last call left) |
| Reads | task_force + 0xa (i16 player number), + 0x10 (ptr destination territory record, 0 none); territory + 0x20 (i8 owner, -1 none), + 0x648 (i32 other players' unit strength) |
| Writes | task_force + 0x10 (ptr destination: the new target from 0x41e049, or 0 when the target is dropped; ComputerTaskForceEnd 0x41cf43 clears the whole record when the task force ends) |
| Random | none |
| Calls | 0x41e049 ComputerTaskForceExpandNewTargetFind; 0x4500ff ComputerTaskForceSoftenForTerritoryRequest; 0x41c4b0 ComputerTaskForceMembersMove; 0x41d04e ComputerTaskForceMembersInDestinationCheck; 0x41cf76 ComputerTaskForceMembersMissionSet; 0x41cf43 ComputerTaskForceEnd |
| Called by | 0x41ef29 ComputerTaskForceActionStep |
| Data | none |
| Tests |  |

## What it does

The phase 1 action of an Expand task force (kind 1): it takes a new target (0x41e049) when it has none or another colony owns its target, drops a target where other players' units stand (+0x648 above 0) and asks for a Soften task force there (0x4500ff, enemy -1), and ends when left with no target. Otherwise it moves its members toward the target, and once every member is there they take mission 8 Build Settlement and the task force ends.

## How it is used

Called by the task-force action step 0x41ef29 (jump table 0x41ef4c) for kind 1 in phase 1.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                                ; 0x41e079-0x41e07c
ptr task_force = argument 1     # an Expand task-force record, 0x84 bytes ; 0x41e07d
# a new target when it has none, or when another colony owns it (owner not -1 and not the task force's player)
if u32[task_force + 0x10] == 0 or (sx8(i8[u32[task_force + 0x10] + 0x20]) + 1 != 0 and sx8(i8[u32[task_force + 0x10] + 0x20]) != sx16(i16[task_force + 0xa]))     # destination territory; its owner; the task force's player ; 0x41e080-0x41e09d
    u32[task_force + 0x10] = ComputerTaskForceExpandNewTargetFind 0x41e049(task_force)     # 0 when none is found ; 0x41e09f-0x41e0a5
if u32[task_force + 0x10] != 0 and i32[u32[task_force + 0x10] + 0x648] > 0 (signed)     # other players' unit strength in the target ; 0x41e0a8-0x41e0b8
{
    ComputerTaskForceSoftenForTerritoryRequest 0x4500ff(sx16(i16[task_force + 0xa]), -1, u32[task_force + 0x10])     # enemy -1; the result is not used ; 0x41e0ba-0x41e0c4
    u32[task_force + 0x10] = 0     # the target is dropped ; 0x41e0c9-0x41e0cb
}
if u32[task_force + 0x10] != 0                                        ; 0x41e0ce-0x41e0d2
{
    ComputerTaskForceMembersMove 0x41c4b0(task_force, 0, 0)     # route flag 0, every member ; 0x41e0d4-0x41e0d9
    if ComputerTaskForceMembersInDestinationCheck 0x41d04e(task_force) != 0     # every member is in the target ; 0x41e0de-0x41e0e6
    {
        ComputerTaskForceMembersMissionSet 0x41cf76(task_force, 8)     # mission 8 Build Settlement ; 0x41e0e8-0x41e0eb
        ComputerTaskForceEnd 0x41cf43(task_force)                     ; 0x41e0f0-0x41e0f6
    }
}
else
{
    ComputerTaskForceEnd 0x41cf43(task_force)     # left with no target ; 0x41e0f8-0x41e0f9
}
frame pop ebx; pop ebp; ret 4                                         ; 0x41e0fe-0x41e100
```
