# 0x41d65e ComputerTaskForceBoardingUnitJoinOrDisband
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d65e |
| Name | ComputerTaskForceBoardingUnitJoinOrDisband |
| Range | 0x41d65e-0x41d6f7 153 sha256:dfc1d8de06bebf319087e910e279221dcac6f1cab0973253f4bcadebf431c92d |
| System | 12 |
| File | 12_computer_players/0x41d65e_ComputerTaskForceBoardingUnitJoinOrDisband.md |
| Status | written |
| Build order | 22 |
| Tracker | 665 |
| Rules | F12.2 |
| Arguments | stdcall ret 8; transport:ptr@[ebp+8] (the Sea Transport boarded, unit record); unit:ptr@[ebp+0xc] (the unit boarding, unit record, whose task force differs from the transport's) |
| Returns | none |
| Reads | transport + 0x36 (u16 task-force number 1 to 8, 0 = none), + 0x8 (i8 owner); 0x4b6880:task-force records minus one record (record i, 1 to 8, of player p at 0x4b6880 + 0x420 x p + 0x84 x i, so record 1 of player 0 is 0x4b6904; the address is used as a number); task force + 0 (u32 kind); unit + 0x7 (i8 class) |
| Writes | none |
| Random | none |
| Calls | 0x41c00e ComputerTaskForceMemberRemove; 0x44575c SendUnitDisband; 0x455cc5 SpyMissionAllowedForUnit; 0x41c110 ComputerTaskForceUnitAdd |
| Called by | 0x42243d UnitBoardSeaTransport |
| Data | none |
| Tests |  |

## What it does

When a unit boards a Sea Transport of another task force: if the transport is in no task force the unit leaves its task force (0x41c00e) and is disbanded (command 20, 0x44575c). Otherwise, when the transport's task force is an Attack, Transport Units, Platform or Suicide one (kinds 3, 5, 8, 14) and the unit is infantry, artillery or Command Corps (classes 1, 2, 6), or it is a Ghosts one (kind 9) and the unit may spy (0x455cc5), the unit leaves its task force and is added to the transport's (0x41c110); in every other case it leaves its task force and is disbanded.

## How it is used

Called by the boarding 0x42243d (0x42245e) when the transport's task-force 16-bit value differs from the unit's; the boarding goes on after a disband (F12.2 .224930).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                ; 0x41d65e-0x41d662
ptr unit = argument 2     # the unit boarding                    ; 0x41d663
ptr transport = argument 1     # the Sea Transport it boards     ; 0x41d666
if u16[transport + 0x36] == 0     # the transport is in no task force ; 0x41d669-0x41d66e
    ComputerTaskForceMemberRemove 0x41c00e(unit)                 ; 0x41d670-0x41d671
    SendUnitDisband 0x44575c(unit)                               ; 0x41d676-0x41d677
    return     # jumps to the frame exit                         ; 0x41d67c
end
// the transport's task-force record: owner +0x8, task force number +0x36 (1 to 8); record 1 of player 0 is at 0x4b6904
ptr task_force = 0x4b6880 + sx8(i8[transport + 0x8]) * 0x420 + sx16(i16[transport + 0x36]) * 0x84     # multiplies signed, lower 32 bits kept ; 0x41d67e-0x41d694
u8 class_fits = (u32[task_force] == 3 or u32[task_force] == 5 or u32[task_force] == 8 or u32[task_force] == 14) and (sx8(i8[unit + 0x7]) == 1 or sx8(i8[unit + 0x7]) == 2 or sx8(i8[unit + 0x7]) == 6)     # kind Attack, Transport Units, Platform or Suicide, and class infantry, artillery or Command Corps ; 0x41d69a-0x41d6c5
if class_fits != 0 or (u32[task_force] == 9 and SpyMissionAllowedForUnit 0x455cc5(unit) != 0)     # or kind Ghosts and the unit may spy; the call is made only when class_fits is 0 and the kind is 9 ; 0x41d6c7-0x41d6d4
    ComputerTaskForceMemberRemove 0x41c00e(unit)                 ; 0x41d6d6-0x41d6d7
    ComputerTaskForceUnitAdd 0x41c110(task_force, unit)          ; 0x41d6dc-0x41d6de
    return     # jumps to the frame exit                         ; 0x41d6e3
end
ComputerTaskForceMemberRemove 0x41c00e(unit)                     ; 0x41d6e5-0x41d6e6
SendUnitDisband 0x44575c(unit)                                   ; 0x41d6eb-0x41d6ec
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x41d6f1-0x41d6f4
```
