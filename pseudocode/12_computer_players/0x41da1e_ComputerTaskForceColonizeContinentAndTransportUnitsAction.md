# 0x41da1e ComputerTaskForceColonizeContinentAndTransportUnitsAction
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41da1e |
| Name | ComputerTaskForceColonizeContinentAndTransportUnitsAction |
| Range | 0x41da1e-0x41ddd2 948 sha256:afecec3d1ade8ea8180ac1e6c778230bf80e6ba0f2928d5e02f7729abe044b9e |
| System | 12 |
| File | 12_computer_players/0x41da1e_ComputerTaskForceColonizeContinentAndTransportUnitsAction.md |
| Status | written |
| Build order | 26 |
| Tracker | 673 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (a task-force record, 0x84 bytes, 0x4b6904 + 0x420 x player + 0x84 x index; kind 4 Colonize Cont. or 5 Transport Units) |
| Returns | none (eax keeps what the last call left) |
| Reads | 0x4b8f90:u32 continent records + 0x18 level per player (0x4b8f78 + 0x14e x continent + 0x18 + 4 x player; compared unsigned with 2); task_force+0x0:u32 kind (4 Colonize Cont., 5 Transport Units); task_force+0xa:i16 player; task_force+0x10:ptr destination territory; task_force+0x14:u32 target continent; task_force+0x18:u32 state (0 to the pickup, 1 at the pickup, 2 to the landing); task_force+0x1c:u32 unit count last seen; task_force+0x20:i32 wait countdown; task_force+0x24:i16 member values, 16 (unit number above 0, minus class for a wanted unit, 0 empty); task_force+0x44:ptr member unit pointers, 16 (slot 0 the Sea Transport, slot 1 the first cargo member); unit+0x7:i8 class (4 Sea Transport); unit+0x38:ptr start territory; unit+0x3c:ptr territory whose list holds the unit; unit+0x48:ptr the unit's ship (0 when not carried); territory+0x20:i8 owner (-1 none); territory+0x21:u8 terrain (0 ocean); territory+0x22:i8 continent number; territory+0x5d8:i8 land group |
| Writes | task_force+0x0:u32 kind (set to 8 Platform); task_force+0x10:ptr destination territory; task_force+0x18:u32 state (0, 1 or 2); task_force+0x1c:u32 unit count last seen; task_force+0x20:i32 wait countdown (3, or 1 less); task_force+0x24:u16 member value of a member that leaves or is disbanded (0, or minus the member's class); task_force+0x44:ptr member unit pointer of a member that leaves or is disbanded (set to 0); unit+0x36:u16 task-force number + 1 of a member that leaves by land group (set to 0) |
| Random | none |
| Calls | 0x41cf43 ComputerTaskForceEnd; 0x41d9a1 ComputerTaskForceColonizeContinentArtilleryRequest; 0x41d7f2 ComputerTaskForcePickupOceanTerritoryFind; 0x41d08a ComputerTaskForceMembersInDestinationNowOrAtTurnStartCheck; 0x41d976 ComputerTaskForceFourOrMoreSlotsInUseCheck; 0x41d850 ComputerTaskForceLandingTerritoryFind; 0x4224a2 UnitLeaveShip; 0x44575c SendUnitDisband; 0x41c00e ComputerTaskForceMemberRemove; 0x41cf76 ComputerTaskForceMembersMissionSet; 0x41c4b0 ComputerTaskForceMembersMove; 0x41d8c3 ComputerTaskForceTerritoryBordersTerritoryCheck; 0x422ff1 UnitIsOnCovertMission; 0x41d926 ComputerTaskForceGroundMembersHaveRoomInTerritoryCheck |
| Called by | 0x41ef29 ComputerTaskForceActionStep |
| Data | none |
| Tests |  |

## What it does

The phase 1 action of a Colonize Cont. or Transport Units task force (spec F33.15 .334299): it ends when the player's level on the target continent is below 2, drops members on land outside the first land member's land group, then by state picks the ocean pickup next to that group (state 0), waits there and picks the landing on the target continent (state 1; Colonize Cont. disbands its carried members and ends at another player's landing), or gives Build Settlement and ends once unloaded (state 2). Last it moves the members: all of them in states 0 and 1; in state 2 the cargo when the landing borders the transport, or it becomes a Platform task force (kind 8) without moving when a ground member has no room there or the landing is another player's and a member is not covert; otherwise the ships and aircraft.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x41da1e-0x41da26
ptr task_force = argument 1     # task-force record, kind 4 Colonize Cont. or 5 Transport Units ; 0x41da27
i32 target_continent = u32[task_force + 0x14]     # target continent ; 0x41da2a
i32 land_group = -1     # land group (+0x5d8) of the first member whose start territory is land; none yet ; 0x41da2d
i32 member_count = 0     # local_0x8 ; 0x41da30-0x41da32
u32 level = u32[0x4b8f90 + target_continent * 0x14e + sx16(i16[task_force + 0xa]) * 4]     # continent records + 0x18 level per player; task_force + 0xa player ; 0x41da35-0x41da46
if level < 2 (unsigned)     # level - 2 borrows ; 0x41da49-0x41da4e
{
    ComputerTaskForceEnd 0x41cf43(task_force) ; 0x41da50-0x41da51
    return ; 0x41da56
}
if ComputerTaskForceColonizeContinentArtilleryRequest 0x41d9a1(task_force) != 0     # Colonize Cont. only: a slot wants artillery ; 0x41da5b-0x41da63
    u32[task_force + 0x18] = 0     # state: back to 0 ; 0x41da65-0x41da67

# Members on land outside the land group of the first member on land leave (slots 1 to 15; slot 0 is the Sea Transport)
i32 slot = 1 ; 0x41da6a
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41dad5-0x41dad8
{
    ptr member = u32[task_force + 0x44 + slot * 4]     # member unit pointer ; 0x41da6f
    if member != 0 ; 0x41da73-0x41da75
    {
        member_count = member_count + 1 ; 0x41da77
        if land_group == -1 ; 0x41da7a-0x41da7d
        {
            if u8[u32[member + 0x38] + 0x21] != 0     # the member's start territory (+0x38) is land (terrain 0 = ocean) ; 0x41da7f-0x41da86
                land_group = sx8(i8[u32[member + 0x38] + 0x5d8])     # its land group ; 0x41da88-0x41da92
        }
        else if sx8(i8[u32[member + 0x38] + 0x5d8]) != land_group and u8[u32[member + 0x38] + 0x21] != 0     # start territory on land in another land group: the member leaves ; 0x41da94-0x41daa9
        {
            u16[member + 0x36] = 0     # task-force number + 1 ; 0x41daab
            u32[task_force + 0x44 + slot * 4] = 0 ; 0x41dab1-0x41dab3
            if u32[task_force + 0x0] == 5     # kind Transport Units: the slot is freed ; 0x41dab7-0x41daba
            {
                u16[task_force + 0x24 + slot * 2] = 0     # member 16-bit value: empty ; 0x41dabc
                member_count = member_count - 1 ; 0x41dac3-0x41dac6
            }
            else
                u16[task_force + 0x24 + slot * 2] = trunc16(0 - sx8(i8[member + 0x7]))     # wants the member's own class again (minus class) ; 0x41dac8-0x41dacf
        }
    }
    slot = slot + 1 ; 0x41dad4
}
if u32[task_force + 0x0] == 5 and member_count == 0     # Transport Units with no member left ; 0x41dada-0x41dae3
{
    ComputerTaskForceEnd 0x41cf43(task_force) ; 0x41dae5-0x41dae6
    return ; 0x41daeb
}

u32 state = u32[task_force + 0x18] ; 0x41daf0
if state == 0     # state - 1 borrows ; 0x41daf3-0x41daf6
{
    if u32[task_force + 0x44] != 0 and u32[task_force + 0x48] != 0     # a transport in slot 0 and a member in slot 1; else nothing changes and the members move ; 0x41db06-0x41db14
    {
        i32 wanted_slot = 2 ; 0x41db1a
        while wanted_slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41db2c-0x41db2f
        {
            if i16[task_force + 0x24 + wanted_slot * 2] < 0 (signed), return     # a slot 2 to 15 still wants a unit: no move this turn ; 0x41db1f-0x41db25
            wanted_slot = wanted_slot + 1 ; 0x41db2b
        }
        i32 sea_continent = sx8(i8[u32[u32[task_force + 0x44] + 0x38] + 0x22])     # continent of the transport's start territory ; 0x41db31-0x41db37
        ptr pickup = ComputerTaskForcePickupOceanTerritoryFind 0x41d7f2(land_group, sea_continent)     # land_group may still be -1 ; 0x41db3b-0x41db42
        if pickup != 0 ; 0x41db45-0x41db47
        {
            u32[task_force + 0x10] = pickup     # destination ; 0x41db49-0x41db4c
            u32[task_force + 0x18] = 1     # state 1 ; 0x41db4f-0x41db56
        }
        else
            ComputerTaskForceEnd 0x41cf43(task_force) ; 0x41db5b-0x41db61
    }
}
else if state == 1 ; 0x41daf8
{
    if u32[task_force + 0x44] == 0     # no transport ; 0x41db66-0x41db6a
    {
        ComputerTaskForceEnd 0x41cf43(task_force) ; 0x41db6c-0x41db6d
        return ; 0x41db72
    }
    if ComputerTaskForceMembersInDestinationNowOrAtTurnStartCheck 0x41d08a(task_force) != 0     # every member at the pickup ; 0x41db77-0x41db7f
    {
        if u32[task_force + 0x0] == 5     # Transport Units: wait for more units ; 0x41db85-0x41db88
        {
            i32 unit_count = 0 ; 0x41db8a
            i32 count_slot = 0 ; 0x41db8c
            while count_slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41db98-0x41db9b
            {
                if i16[task_force + 0x24 + count_slot * 2] > 0 (signed)     # the slot holds a unit ; 0x41db8e-0x41db94
                    unit_count = unit_count + 1 ; 0x41db96
                count_slot = count_slot + 1 ; 0x41db97
            }
            if unit_count != u32[task_force + 0x1c]     # unit count last seen ; 0x41db9d-0x41dba0
            {
                u32[task_force + 0x1c] = unit_count ; 0x41dba2
                u32[task_force + 0x20] = 3     # wait countdown ; 0x41dba5-0x41dbac
            }
            else
                u32[task_force + 0x20] = u32[task_force + 0x20] - 1 ; 0x41dbae
            if i32[task_force + 0x20] > 0 (signed) ; 0x41dbb1-0x41dbb5
                if ComputerTaskForceFourOrMoreSlotsInUseCheck 0x41d976(task_force) == 0, go to moves     # fewer than 4 slots in use: wait ; 0x41dbb7-0x41dbbf
        }
        ptr landing = ComputerTaskForceLandingTerritoryFind 0x41d850(task_force, sx8(i8[u32[u32[task_force + 0x44] + 0x38] + 0x22]), u32[task_force + 0x14], 1)     # sea continent of the transport's start territory, target continent, owner test on ; 0x41dbc5-0x41dbdb
        if landing == 0 ; 0x41dbde-0x41dbe0
            ComputerTaskForceEnd 0x41cf43(task_force) ; 0x41dc79-0x41dc7f
        else if sx8(i8[landing + 0x20]) == sx16(i16[task_force + 0xa]) or sx8(i8[landing + 0x20]) == -1     # landing owner: the player or nobody ; 0x41dbe6-0x41dbfd
        {
            u32[task_force + 0x10] = landing     # destination ; 0x41dbff-0x41dc02
            u32[task_force + 0x18] = 2     # state 2 ; 0x41dc05-0x41dc0c
        }
        else if u32[task_force + 0x0] == 4     # Colonize Cont. at another player's landing: unload, disband and end ; 0x41dc11-0x41dc14
        {
            i32 cargo_slot = 0 ; 0x41dc16
            while cargo_slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41dc57-0x41dc5a
            {
                if i16[task_force + 0x24 + cargo_slot * 2] > 0 (signed) and sx8(i8[u32[task_force + 0x44 + cargo_slot * 4] + 0x7]) != 4 and u32[u32[task_force + 0x44 + cargo_slot * 4] + 0x48] != 0     # holds a unit that is not a transport and is carried ; 0x41dc18-0x41dc35
                {
                    UnitLeaveShip 0x4224a2(u32[task_force + 0x44 + cargo_slot * 4]) ; 0x41dc37-0x41dc3b
                    SendUnitDisband 0x44575c(u32[task_force + 0x44 + cargo_slot * 4]) ; 0x41dc40-0x41dc44
                    u32[task_force + 0x44 + cargo_slot * 4] = 0 ; 0x41dc49-0x41dc4b
                    u16[task_force + 0x24 + cargo_slot * 2] = 0 ; 0x41dc4f
                }
                cargo_slot = cargo_slot + 1 ; 0x41dc56
            }
            ComputerTaskForceEnd 0x41cf43(task_force) ; 0x41dc5c-0x41dc62
        }
        else
        {
            u32[task_force + 0x10] = landing     # Transport Units goes to another player's landing too ; 0x41dc67-0x41dc6a
            u32[task_force + 0x18] = 2     # state 2 ; 0x41dc6d-0x41dc74
        }
    }
    else
    {
        # not all members at the pickup: it is worked out again
        ptr new_pickup = ComputerTaskForcePickupOceanTerritoryFind 0x41d7f2(land_group, sx8(i8[u32[u32[task_force + 0x44] + 0x38] + 0x22]))     # land_group may still be -1 ; 0x41dc84-0x41dc90
        u32[task_force + 0x10] = new_pickup     # destination ; 0x41dc95
        if new_pickup == 0 ; 0x41dc98-0x41dc9a
        {
            member_count = 0 ; 0x41dc9c-0x41dc9e
            i32 member_slot = 1 ; 0x41dca1
            while member_slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41dccb-0x41dcce
            {
                if u32[task_force + 0x44 + member_slot * 4] != 0 ; 0x41dca6-0x41dcab
                {
                    if u32[u32[task_force + 0x44 + member_slot * 4] + 0x3c] != u32[u32[task_force + 0x44] + 0x3c]     # not in the transport's territory ; 0x41dcad-0x41dcba
                        ComputerTaskForceMemberRemove 0x41c00e(u32[task_force + 0x44 + member_slot * 4]) ; 0x41dcbc-0x41dcc5
                    else
                        member_count = member_count + 1 ; 0x41dcc7
                }
                member_slot = member_slot + 1 ; 0x41dcca
            }
            if member_count == 0 ; 0x41dcd0-0x41dcd4
                ComputerTaskForceEnd 0x41cf43(task_force) ; 0x41dcd6-0x41dcdc
        }
    }
}
else if state == 2     # any other state goes straight to the moves ; 0x41dafa-0x41db01
{
    if u32[task_force + 0x44] == 0 or u32[task_force + 0x48] == 0 or u32[u32[task_force + 0x44] + 0x3c] != u32[u32[task_force + 0x48] + 0x3c]     # transport or slot 1 empty, or not in the same territory: unloaded ; 0x41dcde-0x41dcf6
    {
        ComputerTaskForceMembersMissionSet 0x41cf76(task_force, 8)     # Build Settlement where allowed ; 0x41dcf8-0x41dcfb
        ComputerTaskForceEnd 0x41cf43(task_force) ; 0x41dd00-0x41dd01
    }
}

# Movement (an ended task force has state 0 here)
moves: if i32[task_force + 0x18] < 2 (signed) ; 0x41dd06-0x41dd0a
{
    ComputerTaskForceMembersMove 0x41c4b0(task_force, 0, 0)     # every member ; 0x41dd0c-0x41dd11
    return ; 0x41dd16
}
if u32[task_force + 0x44] != 0     # a transport ; 0x41dd1b-0x41dd1f
{
    u32 borders = ComputerTaskForceTerritoryBordersTerritoryCheck 0x41d8c3(u32[task_force + 0x10], u32[u32[task_force + 0x44] + 0x3c])     # destination against the transport's territory ; 0x41dd25-0x41dd2e
    if borders == 0 ; 0x41dd33-0x41dd35
        borders = ComputerTaskForceTerritoryBordersTerritoryCheck 0x41d8c3(u32[task_force + 0x10], u32[u32[task_force + 0x44] + 0x38])     # against its start territory ; 0x41dd37-0x41dd40
    if borders != 0 ; 0x41dd45-0x41dd47
    {
        u32 all_covert = 1     # every member that is not a transport is on a covert mission ; 0x41dd49
        i32 covert_slot = 0 ; 0x41dd4e
        while covert_slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41dd76-0x41dd79
        {
            if u32[task_force + 0x44 + covert_slot * 4] != 0 and sx8(i8[u32[task_force + 0x44 + covert_slot * 4] + 0x7]) != 4 and UnitIsOnCovertMission 0x422ff1(u32[task_force + 0x44 + covert_slot * 4]) == 0 ; 0x41dd50-0x41dd6f
            {
                all_covert = 0 ; 0x41dd71
                break ; 0x41dd73
            }
            covert_slot = covert_slot + 1 ; 0x41dd75
        }
        if i32[task_force + 0x18] > 1 (signed)     # always true here: the state is 2 or more ; 0x41dd7b-0x41dd7f
        {
            if ComputerTaskForceGroundMembersHaveRoomInTerritoryCheck 0x41d926(u32[task_force + 0x10], task_force) == 0 or (sx8(i8[u32[task_force + 0x10] + 0x20]) != -1 and sx8(i8[u32[task_force + 0x10] + 0x20]) != sx16(i16[task_force + 0xa]) and all_covert == 0)     # no room, or another player's destination and a member not covert ; 0x41dd81-0x41dda9
            {
                u32[task_force + 0x0] = 8     # kind: Platform; no move this turn ; 0x41ddab
                return ; 0x41ddb1
            }
        }
        ComputerTaskForceMembersMove 0x41c4b0(task_force, 0, 2)     # the cargo: every member that is not aircraft, Sea Transport or warship ; 0x41ddb3-0x41ddb8
        return ; 0x41ddbd
    }
}
ComputerTaskForceMembersMove 0x41c4b0(task_force, 0, 1)     # ships and aircraft ; 0x41ddbf-0x41ddc4
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4 ; 0x41ddc9-0x41ddcf
```
