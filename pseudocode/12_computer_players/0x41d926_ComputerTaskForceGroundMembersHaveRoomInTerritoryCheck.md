# 0x41d926 ComputerTaskForceGroundMembersHaveRoomInTerritoryCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d926 |
| Name | ComputerTaskForceGroundMembersHaveRoomInTerritoryCheck |
| Range | 0x41d926-0x41d976 80 sha256:2efe3a558692cf74468f97d62fee78ee754c68f003275b2f43c548643edaf0cb |
| System | 12 |
| File | 12_computer_players/0x41d926_ComputerTaskForceGroundMembersHaveRoomInTerritoryCheck.md |
| Status | written |
| Build order | 2 |
| Tracker | 670 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record: the task force's destination); task_force:ptr@[ebp+0xc] (a task-force record) |
| Returns | u32@eax 1 when every ground member (movement type 1) in slots 1 to 15 has room in the territory, also when there is none; 0 at the first one that has no room |
| Reads | task_force+0x44:ptr member unit pointers, 16 (slots 1 to 15 read; slot 0, the Sea Transport, skipped); unit+0x6:i8 unit type; 0x498551:i8 unit table byte 17 movement type (24-byte records from 0x498540; 1 ground) |
| Writes | none |
| Random | none |
| Calls | 0x422521 TerritoryHasRoomForUnitType |
| Called by | 0x41da1e ComputerTaskForceColonizeContinentAndTransportUnitsAction |
| Data | units.csv |
| Tests |  |

## What it does

Tells whether each ground member of a task force (slots 1 to 15, movement type 1) has room in the territory, asking TerritoryHasRoomForUnitType 0x422521 for each one in slot order; returns 0 at the first that has none, else 1.

## How it is used

Called by the Colonize Cont. and Transport Units step 0x41da1e (0x41dd85) in state 2 when the destination borders the transport's territory: a 0 makes the task force a Platform task force (kind 8) (spec F33.15 .334299, Movement).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x41d926-0x41d92b
ptr territory = argument 1     # the territory to test (the task force's destination) ; 0x41d92c
i32 slot = 1     # slot 0 (the Sea Transport) is skipped         ; 0x41d92f
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41d965-0x41d968
    ptr task_force = argument 2                                  ; 0x41d934
    ptr member = u32[task_force + 0x44 + slot * 4]     # member unit pointers, 16 ; 0x41d937
    if member != 0                                               ; 0x41d93b-0x41d93d
        i32 unit_type = sx8(i8[member + 0x6])     # unit type    ; 0x41d93f
        if sx8(i8[0x498551 + unit_type * 24]) == 1     # unit table byte 17 movement type: 1 ground ; 0x41d943-0x41d94f
            if TerritoryHasRoomForUnitType 0x422521(territory, sx8(i8[member + 0x6])) == 0, return 0     # jumps to the frame exit ; 0x41d951-0x41d962
        end
    end
    slot = slot + 1                                              ; 0x41d964
end
return 1                                                         ; 0x41d96a
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x41d96f-0x41d973
```
