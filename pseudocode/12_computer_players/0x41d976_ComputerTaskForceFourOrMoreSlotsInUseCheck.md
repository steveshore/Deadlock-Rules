# 0x41d976 ComputerTaskForceFourOrMoreSlotsInUseCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d976 |
| Name | ComputerTaskForceFourOrMoreSlotsInUseCheck |
| Range | 0x41d976-0x41d9a1 43 sha256:891472d8cdfb383e0f43bdf698788e9ad945dc5b17469fbef6b4bb4018d63e6c |
| System | 12 |
| File | 12_computer_players/0x41d976_ComputerTaskForceFourOrMoreSlotsInUseCheck.md |
| Status | written |
| Build order | 0 |
| Tracker | 671 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (a task-force record, 0x84 bytes, 0x4b6904 + 0x420 x player + 0x84 x index) |
| Returns | u32@eax 1 when 4 or more of the 16 member values are non-zero; else 0 |
| Reads | task_force+0x24:u16 member values, 16 (unit number, -class for a unit still wanted, 0 empty) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x41d13c ComputerTaskForceTransportUnitsToJoinFind; 0x41da1e ComputerTaskForceColonizeContinentAndTransportUnitsAction |
| Data | none |
| Tests |  |

## What it does

Tells whether the task force has 4 or more slots in use; a slot that still wants a unit (-class) counts as in use.

## How it is used

The Transport Units hand-off 0x41d13c takes only a task force with fewer than 4 slots in use; 0x41da1e keeps a Transport Units task force waiting while it has fewer than 4.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x41d976-0x41d977
ptr task_force = argument 1                                      ; 0x41d979
i32 used = 0                                                     ; 0x41d97c
i32 slot = 0                                                     ; 0x41d97e
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41d98a-0x41d98d
    if u16[task_force + 0x24 + slot * 2] != 0     # member 16-bit value: a unit number or -class wanted ; 0x41d980-0x41d986
        used = used + 1                                          ; 0x41d988
    end
    slot = slot + 1                                              ; 0x41d989
end
if used >= 4 (signed)                                            ; 0x41d98f-0x41d992
    return 1     # jumps to the frame exit                       ; 0x41d994-0x41d999
end
return 0                                                         ; 0x41d99b
frame pop ebp; ret 4                                             ; 0x41d99d-0x41d99e
```
