# 0x41e24f ComputerTaskForceNonShipMembersReachDestinationCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41e24f |
| Name | ComputerTaskForceNonShipMembersReachDestinationCheck |
| Range | 0x41e24f-0x41e2a8 89 sha256:63b36b40c3d1689af7c139d19062a0ff5d69e6aef4f4a6b15b1651f338b09a32 |
| System | 12 |
| File | 12_computer_players/0x41e24f_ComputerTaskForceNonShipMembersReachDestinationCheck.md |
| Status | written |
| Build order | 5 |
| Tracker | 684 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (task-force record, 0x84 bytes, in 0x4b6904) |
| Returns | i32@eax 1 when the task force has a destination and every member that does not move by sea can reach it this turn (also 1 with no such member); 0 when it has no destination or a member cannot |
| Reads | task_force + 0x10 (ptr destination, 0 none), + 0x24 + 2 x slot (i16 member value, above 0 a unit's number), + 0x44 + 4 x slot (ptr member unit), 16 slots; unit + 0x6 (i8 unit type); 0x498551:i8 unit table byte 17 move type (1 ground, 2 sea, 3 air; 24-byte records from 0x498540) |
| Writes | none |
| Random | none |
| Calls | 0x41e1c4 UnitCanMoveToTerritory |
| Called by | 0x41684e ComputerTaskForceSpyAction; 0x41e307 ComputerTaskForceSoftenAction; 0x41e4e3 ComputerTaskForceReserveAndDefendAction; 0x41e6cf ComputerTaskForcePummelAction; 0x41eaf4 ComputerTaskForceOwnSeasAction; 0x4505c0 ComputerTaskForceStrike |
| Data | units.csv |
| Tests | T3-0x41e24f-01 |

## What it does

Says whether every non-ship member of a task force can move straight to its destination this turn (spec F33.15 .326108): with no destination it gives 0; otherwise for each of the 16 slots whose member 16-bit value is above 0 and whose unit's move type is not 2 (sea) it asks UnitCanMoveToTerritory 0x41e1c4, giving 0 at the first member that cannot, else 1.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x41e24f-0x41e253
ptr task_force = argument 1     # task-force record          ; 0x41e254
if u32[task_force + 0x10] == 0, return 0     # no destination ; 0x41e257-0x41e25b, 0x41e2a0
i32 slot = 0                                                 ; 0x41e25d
while slot < 0x10 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41e294-0x41e297
    if sx16(i16[task_force + 0x24 + slot * 2]) > 0 (signed)     # member 16-bit value: a unit's number, so a member ; 0x41e25f-0x41e265
        ptr unit = u32[task_force + 0x44 + slot * 4]     # member unit pointer ; 0x41e267
        if sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24]) != 2     # unit table byte 17 move type of the unit type: not sea ; 0x41e26b-0x41e27d
            if UnitCanMoveToTerritory 0x41e1c4(unit, u32[task_force + 0x10]) == 0, return 0     # this member cannot reach the destination this turn ; 0x41e27f-0x41e291
        end
    end
    slot = slot + 1                                          ; 0x41e293
end
return 1                                                     ; 0x41e299-0x41e29e
frame pop esi; pop ebx; pop ebp; ret 4                       ; 0x41e2a2-0x41e2a5
```
