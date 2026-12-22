# 0x41cf43 ComputerTaskForceEnd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41cf43 |
| Name | ComputerTaskForceEnd |
| Range | 0x41cf43-0x41cf76 51 sha256:d7a8ebfa3cf41178095fdbc8ed90725b4ecb0391f004e9c974a9e7522c5f5153 |
| System | 12 |
| File | 12_computer_players/0x41cf43_ComputerTaskForceEnd.md |
| Status | written |
| Build order | 0 |
| Tracker | 648 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (a task-force record, 0x84 bytes, 0x4b6904 + 0x420 x player + 0x84 x index) |
| Returns | none (eax keeps the record address that memset 0x45f34c returns; no caller is known to use it) |
| Reads | task_force+0x44:ptr member unit pointers, 16 |
| Writes | unit+0x36:u16 task-force number + 1 of each member (set to 0); task_force+0x0-0x84 the whole record (set to 0 by memset 0x45f34c) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x4143c0 ComputerPlayerEnemyDrop; 0x414f00 ComputerPlayerPersonalityChange; 0x41684e ComputerTaskForceSpyAction; 0x41bf98 ComputerTaskForceSlotOfLowestWeightClaim; 0x41cd5f ComputerPlayerEnemyAttackTaskForcesUpdate; 0x41da1e ComputerTaskForceColonizeContinentAndTransportUnitsAction; 0x41dec7 ComputerTaskForcePlatformEndIfFirstSlotWithoutUnit; 0x41e079 ComputerTaskForceExpandAction; 0x41e307 ComputerTaskForceSoftenAction; 0x41ef29 ComputerTaskForceActionStep; 0x45020c ComputerTaskForceAttackPlatformsTakeOver; 0x450b7e ComputerTaskForceAttackSplitIntoSuicide; 0x450d05 ComputerTaskForceSuicideEndIfCountdownBelowZero; 0x450d1b ComputerTaskForceAttackAndGhostsAction |
| Data | none |
| Tests | T3-0x41cf43-01 |

## What it does

Ends a task force: every member unit (non-zero pointer in +0x44) gets task-force number 0, then the whole 0x84-byte record is cleared, which makes its kind 0 (None) and its weight 0.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x41cf43-0x41cf44
ptr task_force = argument 1     # the task-force record (0x84 bytes) ; 0x41cf46
i32 slot = 0                                                     ; 0x41cf49
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41cf5d-0x41cf60
    if u32[task_force + 0x44 + slot * 4] != 0     # member pointer of the slot ; 0x41cf4b-0x41cf50
        ptr unit = u32[task_force + 0x44 + slot * 4]             ; 0x41cf52
        u16[unit + 0x36] = 0     # the unit's task-force number + 1: now in no task force ; 0x41cf56
    end
    slot = slot + 1                                              ; 0x41cf5c
end
call 0x45f34c(task_force, 0, 0x84)     # C runtime memset: the whole record set to 0 (kind 0 None, weight 0) ; 0x41cf62-0x41cf6f
frame pop ebp; ret 4     # eax keeps memset's result, the record address ; 0x41cf72-0x41cf73
```
