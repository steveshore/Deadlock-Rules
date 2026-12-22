# 0x41cf76 ComputerTaskForceMembersMissionSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41cf76 |
| Name | ComputerTaskForceMembersMissionSet |
| Range | 0x41cf76-0x41cfcb 85 sha256:a4e4bf87381dca6da3e88118f0925dbc72c59d889dfc19cd571e63301fcebcc7 |
| System | 12 |
| File | 12_computer_players/0x41cf76_ComputerTaskForceMembersMissionSet.md |
| Status | written |
| Build order | 24 |
| Tracker | 649 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; task_force:ptr@[ebp+8] (task-force record, 0x84 bytes); mission:u32@[ebp+0xc] (mission number as in MissionAllowedForUnit 0x455cde: 0 none, 8 Build Settlement, 13 and up Transfer; passed whole to 0x455cde, its low byte stored) |
| Returns | none (eax keeps what the last call left) |
| Reads | task_force+0xa:i16 player; task_force+0x44:ptr member unit pointers, 16 (0 none); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c) |
| Writes | unit+0x25:u8 mission, of each member that may take the mission |
| Random | none |
| Calls | 0x455cde MissionAllowedForUnit; 0x4463e1 SendUnitOrdersAndName |
| Called by | 0x4166f5 SenatorBobSpyTaskForcesGather; 0x41684e ComputerTaskForceSpyAction; 0x41d000 ComputerTaskForcesActionsRun; 0x41da1e ComputerTaskForceColonizeContinentAndTransportUnitsAction; 0x41e079 ComputerTaskForceExpandAction; 0x4506ff ComputerTaskForceAttackTargetChoose |
| Data | none |
| Tests | T3-0x41cf76-01 |

## What it does

Gives every member of a computer task force (the 16 slots +0x44) the mission passed, where MissionAllowedForUnit 0x455cde allows it for the unit with the race of the task force's player: the unit's mission +0x25 is set and its orders are sent (SendUnitOrdersAndName 0x4463e1, no name). A member that may not take the mission keeps its own and is not sent.

## How it is used

The task-force step 0x41d000 calls it with 0 (No Mission) in phase 0, for each task force right before that task force's phase 0 action (0x41d02c-0x41d036), so after the phase 0 actions of the task forces before it, and Senator Bob's Spy gathering 0x4166f5 also with 0; Expand 0x41e079 and Colonize Cont. 0x41da1e give 8 (Build Settlement) on arrival; Spy 0x41684e gives the spy mission it chose; the Attack and Ghosts target step 0x4506ff gives 13 + the other player's race (Transfer).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x41cf76-0x41cf7b
ptr task_force = argument 1     # the task-force record (0x84 bytes) ; 0x41cf7c
i32 slot = 0                                                     ; 0x41cf7f
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41cfbf-0x41cfc2
    if u32[task_force + 0x44 + slot * 4] != 0     # member pointer of the slot; the compare is unsigned "at most 0", so only 0 is skipped ; 0x41cf81-0x41cf86
        ptr unit = u32[task_force + 0x44 + slot * 4]             ; 0x41cf88
        if unit != 0     # the same test again                   ; 0x41cf8c-0x41cf8e
            i32 race = sx8(i8[0x4ed50e + sx16(i16[task_force + 0xa]) * 0x25e])     # player records + 2 race, of the task force's player (0x12f x 2 bytes per record, product signed, lower 32 bits kept) ; 0x41cf90-0x41cf9a
            if MissionAllowedForUnit 0x455cde(unit, argument 2, race) != 0     # argument 2 is the mission number, passed whole ; 0x41cfa2-0x41cfae
                u8[unit + 0x25] = trunc8(argument 2)     # mission ; 0x41cfb0-0x41cfb3
                SendUnitOrdersAndName 0x4463e1(unit, 0)     # sends battle order, mission, retreat and task force; no name ; 0x41cfb6-0x41cfb9
            end
        end
    end
    slot = slot + 1                                              ; 0x41cfbe
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 8     # eax holds what the last call left ; 0x41cfc4-0x41cfc8
```
