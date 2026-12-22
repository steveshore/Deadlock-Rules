# 0x41d000 ComputerTaskForcesActionsRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d000 |
| Name | ComputerTaskForcesActionsRun |
| Range | 0x41d000-0x41d04e 78 sha256:4a71fd992d958b906583bad6c14e7e06861a267f6048dfdd7f367ba745db2a65 |
| System | 12 |
| File | 12_computer_players/0x41d000_ComputerTaskForcesActionsRun.md |
| Status | written |
| Build order | 29 |
| Tracker | 651 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number 0 to 6) |
| Returns | none |
| Reads | 0x499c20:u32 tutorial runs; 0x4b6904:task-force records, 7 players x 8 records of 0x84 bytes (the address is used as a number: 0x4b6904 + 0x420 x player + 0x84 x number) |
| Writes | none directly; through callees: the members' missions (0x41cf76 in phase 0) and each task force's action (0x41ef29) |
| Random | none |
| Calls | 0x41cf76 ComputerTaskForceMembersMissionSet; 0x41ef29 ComputerTaskForceActionStep |
| Called by | 0x417800 ComputerPlayerOpeningScriptRun; 0x41bbb3 WarMinisterFollowUp |
| Data | none |
| Tests |  |

## What it does

Unless the tutorial runs (0x499c20), makes the player's task forces act in three phases: for phase 0, 1 and 2, task forces 0 to 7 in order, each gets ComputerTaskForceActionStep 0x41ef29(task force, phase); in phase 0 each task force's members are first given No Mission where allowed (0x41cf76(task force, 0)), right before that task force acts.

## How it is used

Runs once per computer turn: from the War minister's follow-up 0x41bbb3, or, while the opening script still runs, from the opening script runner 0x417800 (the turn then skips the minister steps). It draws no random number itself; the draws of the actions (see 0x41ef29) come phase by phase, task force 0 to 7 within each phase.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi    ; 0x41d000-0x41d005
if u32[0x499c20] tutorial_runs == 0     # the whole step is skipped while the tutorial runs ; 0x41d006-0x41d00d
    i32 phase = 0                                              ; 0x41d00f
    while phase <= 2 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41d042-0x41d045
        i32 number = 0     # task force 0 to 7                 ; 0x41d011
        while number < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41d03c-0x41d03f
            ptr task_force = 0x4b6904 + argument 1 * 0x420 + number * 0x84     # task-force records: player (argument 1) x 0x420, task force x 0x84; products signed, lower 32 bits kept ; 0x41d013-0x41d022
            if phase == 0                                      ; 0x41d028-0x41d02a
                ComputerTaskForceMembersMissionSet 0x41cf76(task_force, 0)     # No Mission where allowed ; 0x41d02c-0x41d02f
            ComputerTaskForceActionStep 0x41ef29(task_force, phase) ; 0x41d034-0x41d036
            number = number + 1                                ; 0x41d03b
        end
        phase = phase + 1                                      ; 0x41d041
    end
frame pop edi; pop esi; pop ebx; pop ebp; ret 4               ; 0x41d047-0x41d04b
```
