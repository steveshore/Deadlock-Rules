# 0x41d04e ComputerTaskForceMembersInDestinationCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d04e |
| Name | ComputerTaskForceMembersInDestinationCheck |
| Range | 0x41d04e-0x41d08a 60 sha256:9bb7536c472753e3227806fc07019e9f1a2799c6460fc11e1b2cd138cda5d777 |
| System | 12 |
| File | 12_computer_players/0x41d04e_ComputerTaskForceMembersInDestinationCheck.md |
| Status | written |
| Build order | 0 |
| Tracker | 652 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (a task-force record, 0x84 bytes, 0x4b6904 + 0x420 x player + 0x84 x index) |
| Returns | u32@eax 1 when the task force has a destination and at least one member and every member's territory (+0x3c) is the destination; else 0 |
| Reads | task_force+0x10:ptr destination territory (0 none); task_force+0x44:ptr member unit pointers, 16; unit+0x3c:ptr territory whose list holds the unit |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x4166f5 SenatorBobSpyTaskForcesGather; 0x41e079 ComputerTaskForceExpandAction |
| Data | none |
| Tests |  |

## What it does

Tells whether every member of the task force is in its destination territory now (unit +0x3c); a task force with no destination or no member gives 0.

## How it is used

The Expand task force (0x41e079) uses it as its arrival test before Build Settlement; Senator Bob's 0x4166f5 uses it before adding a task force's strength.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x41d04e-0x41d04f
ptr task_force = argument 1                                      ; 0x41d051
u32 result = 0     # stays 0 when there is no destination or no member ; 0x41d054
if u32[task_force + 0x10] != 0     # destination territory set ; 0x41d056-0x41d05a
    i32 slot = 0                                                 ; 0x41d05c
    while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41d07f-0x41d082
        if u32[task_force + 0x44 + slot * 4] != 0     # member pointer (unsigned compare with 0, below or equal) ; 0x41d05e-0x41d063
            ptr unit = u32[task_force + 0x44 + slot * 4]     # held in the result register ; 0x41d065
            if unit != 0     # always true here ; 0x41d069-0x41d06b
                ptr territory = u32[unit + 0x3c]     # the territory whose list holds the unit ; 0x41d06d
                if territory != u32[task_force + 0x10]           ; 0x41d070-0x41d073
                    return 0     # a member is elsewhere; jumps to the frame exit ; 0x41d075-0x41d077
                end
            end
            result = 1                                           ; 0x41d079
        end
        slot = slot + 1                                          ; 0x41d07e
    end
end
return result                                                    ; 0x41d084
frame pop ebp; ret 4                                             ; 0x41d086-0x41d087
```
