# 0x41cfcb ComputerTaskForceFillAll
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41cfcb |
| Name | ComputerTaskForceFillAll |
| Range | 0x41cfcb-0x41d000 53 sha256:50e6a7c98e9e25a2eece51df2e56fd9e1298ebac1ab9bf938996abb6a36bcb4c |
| System | 12 |
| File | 12_computer_players/0x41cfcb_ComputerTaskForceFillAll.md |
| Status | written |
| Build order | 5 |
| Tracker | 650 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | none |
| Reads | 0x4b6904:task-force records, 7 players x 8 records of 0x84 bytes, record i of player p at 0x4b6904 + 0x420 x p + 0x84 x i (the address is used as a number): record + 0 (u32 kind, 0 = no task force) |
| Writes | none |
| Random | none |
| Calls | 0x41c2f8 ComputerTaskForceFill |
| Called by | 0x41b97b WarMinisterScore |
| Data | none |
| Tests |  |

## What it does

Fills each of the player's 8 task-force records that holds a task force (kind not 0), in record order, through 0x41c2f8.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x41cfcb-0x41cfcf
i32 player = argument 1                                          ; 0x41cfd0
i32 index = 0                                                    ; 0x41cfd3
while index < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41cff5-0x41cff8
    ptr task_force = 0x4b6904 + player * 0x420 + index * 0x84     # task-force records, 8 per player; signed multiplies, lower 32 bits kept ; 0x41cfd5-0x41cfe3
    if u32[task_force + 0x0] != 0     # kind, 0 = no task force in the record ; 0x41cfe9-0x41cfec
        ComputerTaskForceFill 0x41c2f8(task_force)     # fill the task force's slots ; 0x41cfee-0x41cfef
    end
    index = index + 1                                            ; 0x41cff4
end
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x41cffa-0x41cffd
```
