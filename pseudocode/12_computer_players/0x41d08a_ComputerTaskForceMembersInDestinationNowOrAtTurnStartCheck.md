# 0x41d08a ComputerTaskForceMembersInDestinationNowOrAtTurnStartCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d08a |
| Name | ComputerTaskForceMembersInDestinationNowOrAtTurnStartCheck |
| Range | 0x41d08a-0x41d0d0 70 sha256:29ff454061b53165170a88851718b0cd6fc5f15033b76a0f24946523a62c17a8 |
| System | 12 |
| File | 12_computer_players/0x41d08a_ComputerTaskForceMembersInDestinationNowOrAtTurnStartCheck.md |
| Status | written |
| Build order | 0 |
| Tracker | 653 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (a task-force record, 0x84 bytes, 0x4b6904 + 0x420 x player + 0x84 x index) |
| Returns | u32@eax 1 when the task force has a destination and at least one member and every member is in the destination (+0x3c) or started the turn there (+0x38); else 0 |
| Reads | task_force+0x10:ptr destination territory (0 none); task_force+0x44:ptr member unit pointers, 16; unit+0x3c:ptr territory whose list holds the unit; unit+0x38:ptr start territory |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x41da1e ComputerTaskForceColonizeContinentAndTransportUnitsAction |
| Data | none |
| Tests |  |

## What it does

Tells whether every member of the task force is in its destination territory, or started the turn there (unit +0x38); a task force with no destination or no member gives 0.

## How it is used

The Colonize Cont. and Transport Units step (0x41da1e, state 1) uses it to see whether all members are at the pickup territory.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x41d08a-0x41d08d
ptr task_force = argument 1                                      ; 0x41d08e
u32 result = 0     # stays 0 when there is no destination or no member ; 0x41d091
if u32[task_force + 0x10] != 0     # destination territory set ; 0x41d093-0x41d097
    i32 slot = 0                                                 ; 0x41d099
    while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41d0c4-0x41d0c7
        if u32[task_force + 0x44 + slot * 4] != 0     # member pointer (unsigned compare with 0, below or equal) ; 0x41d09b-0x41d0a0
            ptr unit = u32[task_force + 0x44 + slot * 4]     # held in the result register ; 0x41d0a2
            if unit != 0     # always true here ; 0x41d0a6-0x41d0a8
                ptr territory = u32[unit + 0x3c]     # the territory whose list holds the unit ; 0x41d0aa
                if territory != u32[task_force + 0x10]           ; 0x41d0ad-0x41d0b0
                    ptr start_territory = u32[unit + 0x38]     # where the unit started the turn ; 0x41d0b2
                    if start_territory != u32[task_force + 0x10] ; 0x41d0b5-0x41d0b8
                        return 0     # a member is neither in nor started in the destination; jumps to the frame exit ; 0x41d0ba-0x41d0bc
                    end
                end
            end
            result = 1                                           ; 0x41d0be
        end
        slot = slot + 1                                          ; 0x41d0c3
    end
end
return result                                                    ; 0x41d0c9
frame pop ebx; pop ebp; ret 4                                    ; 0x41d0cb-0x41d0cd
```
