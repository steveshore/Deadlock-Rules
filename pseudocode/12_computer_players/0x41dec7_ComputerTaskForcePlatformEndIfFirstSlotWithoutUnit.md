# 0x41dec7 ComputerTaskForcePlatformEndIfFirstSlotWithoutUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41dec7 |
| Name | ComputerTaskForcePlatformEndIfFirstSlotWithoutUnit |
| Range | 0x41dec7-0x41dedd 22 sha256:2a6db346e13a64ba08a0c746d38d123e2df6cf0174a7791d22bb807db1242d00 |
| System | 12 |
| File | 12_computer_players/0x41dec7_ComputerTaskForcePlatformEndIfFirstSlotWithoutUnit.md |
| Status | written |
| Build order | 1 |
| Tracker | 675 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (a Platform task-force record, kind 8, 0x84 bytes, 0x4b6904 + 0x420 x player + 0x84 x index) |
| Returns | none (eax holds the record address on both paths; the dispatcher 0x41ef29 does not use it) |
| Reads | task_force+0x44:ptr member unit pointer of the first slot |
| Writes | none (ComputerTaskForceEnd 0x41cf43 clears the record and its members' task-force numbers) |
| Random | none |
| Calls | 0x41cf43 ComputerTaskForceEnd |
| Called by | 0x41ef29 ComputerTaskForceActionStep |
| Data | none |
| Tests |  |

## What it does

Ends a Platform task force (0x41cf43) when its first slot holds no unit (member unit pointer +0x44 is 0); otherwise does nothing.

## How it is used

The Platform step of the per-phase dispatcher 0x41ef29: it runs in phase 1 for kind 8, after the stale members were dropped (0x41c0b8); its pair for Suicide is 0x450d05 (phase 0, kind 14).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x41dec7-0x41dec8
ptr task_force = argument 1                                      ; 0x41deca
if u32[task_force + 0x44] == 0     # the first slot's member unit pointer: the first slot holds no unit ; 0x41decd-0x41ded1
    ComputerTaskForceEnd 0x41cf43(task_force)     # returns the record address in eax, as eax held before ; 0x41ded3-0x41ded4
end
frame pop ebp; ret 4     # eax holds the record address either way ; 0x41ded9-0x41deda
```
