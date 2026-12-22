# 0x41684e ComputerTaskForceSpyAction
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41684e |
| Name | ComputerTaskForceSpyAction |
| Range | 0x41684e-0x416b34 742 sha256:b284793aaa23cfef9070554f105a810a4ffa364d81dc90be54ffff609334b074 |
| System | 12 |
| File | 12_computer_players/0x41684e_ComputerTaskForceSpyAction.md |
| Status | written |
| Build order | 26 |
| Tracker | 551 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (a Spy task-force record, kind 6, 0x84 bytes, 0x4b6904 + 0x420 x player + 0x84 x index) |
| Returns | none (eax keeps what the last call left) |
| Reads | task_force+0x44:ptr first member unit (0 none; only this member is read); task_force+0x24:u16 first slot value (-7 asks for a Scout); unit+0x6:i8 unit type; unit+0x8:i8 owner (player number); unit+0x28:i16 experience; unit+0x38:ptr territory where it started the turn; 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x498550:i8 unit table byte 16 move points (24-byte records from 0x498540, by unit type); 0x498551:i8 unit table byte 17 move type (24-byte records from 0x498540, by unit type); 0x47fb68:i16 territory count; 0x4f241e:ptr territory records, 0x6ce bytes each, record 0 to the count (the address is used as a number); territory + 0x20 (i8 owner, -1 none), + 0x22 (u8 continent), + 0x66 + player (i8 seen level of each player), + 0x662 + 2 x player (i16 route cost), + 0x27 (i8 morale), + 0x30 (i16 population), + 0x3a + 4 x resource (i32 stock of resources 1 to 10; + 0x3e food); 0x4b5330:u32 enemy masks, one per player (0x4b5330 + 4 x player) |
| Writes | task_force+0x10:ptr destination territory (0 when no territory scored above 0); task_force+0x24:u16 first slot value set to -7 (0xfff9) when there is no first member |
| Random | first generator xN @0x41699a loop; first generator x2 @0x4169f3,0x416a22 |
| Calls | 0x455cde MissionAllowedForUnit; 0x41cf43 ComputerTaskForceEnd; 0x430287 DebugLogMessageWrite; 0x422f48 ReachableTerritoriesSearch; 0x440696 FirstGeneratorNext; 0x41e24f ComputerTaskForceNonShipMembersReachDestinationCheck; 0x4239d9 UnitRankFromExperience; 0x430f04 UnitCountsByStackCategoryInTerritory; 0x41cf76 ComputerTaskForceMembersMissionSet; 0x41c4b0 ComputerTaskForceMembersMove |
| Called by | 0x41ef29 ComputerTaskForceActionStep |
| Data | units.csv |
| Tests | T3-0x41684e-01 |

## What it does

Runs a Spy task force for one turn (spec F33.15 .332263), looking only at its first member: with no member the first slot asks for a Scout (-7); when that unit may not take Spy the task force ends with a DEBUG.TXT line. Otherwise it picks as destination the territory of another player with the highest score (0x200 reachable this turn, 0x100 same continent, 4 owner an enemy, 2 seen below level 3, 1 not the unit's own territory, ORed with a draw 0 to 6; strictly greater, from 0), picks Spy or Steal Technology, then, on a roll against the unit's rank, the allowed covert mission of highest value (Poison Land, Subvert, Mechanical Sabotage, Steal Resources), gives it to the members (0x41cf76) and moves them toward the destination (0x41c4b0, every member).

## How it is used

The task-force action step 0x41ef29 calls it for kind 6. Draw order (its own draws; no callee draws): one first-generator draw for each territory record, in record order, owned by a player other than the unit's owner (0x41699a, mod 7); then one at 0x4169f3 (and 1) only when Steal Technology is allowed and 0x41e24f gives 1; then one at 0x416a22 (and 3) only when 0x41e24f gives 1.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x4c; push ebx; push esi; push edi ; 0x41684e-0x416856
ptr task_force = argument 1                                  ; 0x416857
ptr spy = u32[task_force + 0x44]     # first member unit; only this one counts ; 0x41685a
if spy != 0                                                  ; 0x41685d-0x41685f
{
    i32 owner_row = sx8(i8[spy + 0x8]) * 0x12f     # owner's player number; signed, lower 32 bits kept ; 0x416865-0x416869
    i32 race = sx8(i8[owner_row * 2 + 0x4ed50e])     # 0x4ed50e player records + 2 race ; 0x41686f
    if MissionAllowedForUnit 0x455cde(spy, 1, race) == 0     # Spy not allowed ; 0x416877-0x416882
    {
        ComputerTaskForceEnd 0x41cf43(task_force)            ; 0x416884-0x416887
        DebugLogMessageWrite 0x430287(0x475a84)     # DEBUG.TXT line "non-spy unit in spy task force." ; 0x41688c-0x416891
        return     # through the frame at 0x416b2b         ; 0x416896
    }
    i32 poison_land_allowed = MissionAllowedForUnit 0x455cde(spy, 3, race) ; 0x41689b-0x4168a4
    i32 subvert_allowed = MissionAllowedForUnit 0x455cde(spy, 2, race) ; 0x4168a7-0x4168b0
    i32 sabotage_allowed = MissionAllowedForUnit 0x455cde(spy, 6, race)     # Mechanical Sabotage ; 0x4168b3-0x4168bc
    i32 steal_resources_allowed = MissionAllowedForUnit 0x455cde(spy, 5, race) ; 0x4168bf-0x4168c8
    i32 steal_technology_allowed = MissionAllowedForUnit 0x455cde(spy, 4, race) ; 0x4168cb-0x4168d4
    i32 mission = 1     # Spy                                ; 0x4168d7
    ptr best_territory = 0                                   ; 0x4168de-0x4168e0
    i32 best_value = 0                                       ; 0x4168e3-0x4168e5
    u32 search_flag = 0x1000 << u8[spy + 0x8]     # wraps  ; 0x4168e8-0x4168f2
    i32 player = sx8(i8[spy + 0x8])                          ; 0x4168f3-0x4168f7
    i32 move_type = sx8(i8[sx8(i8[spy + 0x6]) * 24 + 0x498551])     # 0x498551 unit table byte 17 move type, by unit type ; 0x4168f8-0x416907
    # route costs of the player from the territory where the unit started the turn (+ 0x38), budget 100
    ReachableTerritoriesSearch 0x422f48(u32[spy + 0x38], 0x64, move_type, player, search_flag) ; 0x416908-0x41690d
    ptr territory = 0x4f241e     # 0x4f241e territory records, 0x6ce bytes each ; 0x416912
    # records 0 to the territory count, both included; tested before each pass (the jump at 0x416917 goes to the test)
    while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # 0x47fb68 territory count; signed product, lower 32 bits kept ; 0x416917, 0x4169bb-0x4169d0
    {
        i32 value = 0                                        ; 0x41691c
        if sx8(i8[territory + 0x20]) + 1 != 0     # owned by someone (owner not -1) ; 0x41691e-0x416923
        {
            if u8[territory + 0x20] != u8[spy + 0x8]     # owned by another player ; 0x416929-0x41692f
            {
                if territory != u32[spy + 0x38], value = value | 1     # not the unit's territory ; 0x416931-0x416936
                if sx8(i8[territory + sx8(i8[spy + 0x8]) + 0x66]) < 3 (signed), value = value | 2     # seen by the player below level 3 ; 0x416939-0x416947
                if (1 << u8[territory + 0x20]) & u32[sx8(i8[spy + 0x8]) * 4 + 0x4b5330] != 0, value = value | 4     # 0x4b5330 enemy masks: the owner is the player's enemy ; 0x41694a-0x416961
                if u8[u32[spy + 0x38] + 0x22] == u8[territory + 0x22], value = value | 0x100     # same continent as the unit's territory ; 0x416964-0x41696f
                i32 route_cost = sx16(i16[territory + sx8(i8[spy + 0x8]) * 2 + 0x662])     # the player's route cost ; 0x416975-0x416979
                i32 move_points = sx8(i8[sx8(i8[spy + 0x6]) * 24 + 0x498550])     # 0x498550 unit table byte 16 move points ; 0x416981-0x416988
                if route_cost <= move_points (signed), value = value | 0x200     # reachable within one turn's move ; 0x416990-0x416994
                u32 draw = FirstGeneratorNext 0x440696()     ; 0x41699a
                value = value | (draw mod 7)     # unsigned remainder 0 to 6, ORed over the low flags ; 0x41699f-0x4169a8
            }
        }
        if value > best_value (signed)                       ; 0x4169aa-0x4169ad
        {
            best_territory = territory                       ; 0x4169af
            best_value = value                               ; 0x4169b2
        }
        territory = territory + 0x6ce                        ; 0x4169b5
    }
    u32[task_force + 0x10] = best_territory     # destination, 0 when no territory scored above 0 ; 0x4169d6-0x4169dc
    ptr destination = best_territory                         ; 0x4169df
    if steal_technology_allowed != 0                         ; 0x4169e1-0x4169e5
    {
        if ComputerTaskForceNonShipMembersReachDestinationCheck 0x41e24f(task_force) != 0 ; 0x4169e7-0x4169f1
        {
            u32 coin = FirstGeneratorNext 0x440696() & 1     ; 0x4169f3-0x4169fa
            i32 rank = UnitRankFromExperience 0x4239d9(sx16(i16[spy + 0x28])) ; 0x4169fd-0x416a02
            if coin < rank (unsigned), mission = 4     # Steal Technology ; 0x416a07-0x416a0b
        }
    }
    if ComputerTaskForceNonShipMembersReachDestinationCheck 0x41e24f(task_force) != 0 ; 0x416a12-0x416a1c
    {
        u32 roll = FirstGeneratorNext 0x440696() & 3         ; 0x416a22-0x416a29
        i32 rank = UnitRankFromExperience 0x4239d9(sx16(i16[spy + 0x28])) ; 0x416a2c-0x416a31
        if roll <= rank (unsigned)                           ; 0x416a36-0x416a38
        {
            best_value = 0                                   ; 0x416a3e-0x416a40
            # one value register is carried from test to test: a mission that is not allowed leaves the previous value, which is never above best_value
            i32 value = 20                                   ; 0x416a43
            if poison_land_allowed != 0, value = i32[destination + 0x3e] / 2     # food stock (resource 1); signed, rounds toward zero: sar, then jns over the adc, which adds the carry only when the value is negative ; 0x416a48-0x416a55
            if value > best_value (signed)                   ; 0x416a58-0x416a5b
            {
                best_value = value                           ; 0x416a5d
                mission = 3     # Poison Land                ; 0x416a60
            }
            if subvert_allowed != 0                          ; 0x416a67-0x416a6b
            {
                # population x morale: lower 32 bits of the signed product, divided by 100 rounding toward zero (quotient kept)
                value = (sx16(i16[destination + 0x30]) * sx8(i8[destination + 0x27])) / 100 ; 0x416a6d-0x416a7f
            }
            if value > best_value (signed)                   ; 0x416a81-0x416a84
            {
                best_value = value                           ; 0x416a86
                mission = 2     # Subvert                    ; 0x416a89
            }
            if sabotage_allowed != 0                         ; 0x416a90-0x416a94
            {
                # i32 invaders[4] at local_0x38 and i32 defenders[4] at local_0x4c: neither is cleared, and the call only adds to them
                UnitCountsByStackCategoryInTerritory 0x430f04(destination, address of invaders, address of defenders) ; 0x416a96-0x416a9f
                value = defenders[1] + defenders[2] + defenders[3]     # local_0x48 + local_0x44 + local_0x40 ; 0x416aa4-0x416aaa
            }
            if value > best_value (signed)                   ; 0x416aad-0x416ab0
            {
                best_value = value                           ; 0x416ab2
                mission = 6     # Mechanical Sabotage        ; 0x416ab5
            }
            if steal_resources_allowed != 0                  ; 0x416abc-0x416ac0
            {
                i32 largest_stock = 0                        ; 0x416ac2
                i32 largest_resource = 0                     ; 0x416ac4-0x416ac6
                i32 resource = 1                             ; 0x416ac9
                while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x416adf-0x416ae2
                {
                    ptr record = best_territory     # the unit's register is reused; the unit is not read again ; 0x416ace
                    if largest_stock < i32[record + resource * 4 + 0x3a] (signed)     # stock of resource 1 to 10 ; 0x416ad1-0x416ad5
                    {
                        largest_stock = i32[destination + resource * 4 + 0x3a] ; 0x416ad7
                        largest_resource = resource          ; 0x416adb
                    }
                    resource = resource + 1                  ; 0x416ade
                }
                if largest_resource != 0, value = largest_stock / 2     # signed, rounds toward zero: sar, then jns over the adc, which adds the carry only when the value is negative ; 0x416ae4-0x416af0
            }
            if value > best_value (signed), mission = 5     # Steal Resources ; 0x416af3-0x416af8
        }
    }
    ComputerTaskForceMembersMissionSet 0x41cf76(task_force, mission) ; 0x416aff-0x416b05
    ComputerTaskForceMembersMove 0x41c4b0(task_force, 0, 0)     # every member, route flag 0; then to the frame ; 0x416b0a-0x416b16
}
else
{
    # no first member: the first slot asks for a Scout (slot 16-bit value -7), written only when it is not -7 already
    if u16[task_force + 0x24] != 0xfff9, u16[task_force + 0x24] = 0xfff9 ; 0x416b18-0x416b25
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x416b2b-0x416b31
```
