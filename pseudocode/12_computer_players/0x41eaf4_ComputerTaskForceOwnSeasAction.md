# 0x41eaf4 ComputerTaskForceOwnSeasAction
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41eaf4 |
| Name | ComputerTaskForceOwnSeasAction |
| Range | 0x41eaf4-0x41ef29 1077 sha256:d3f2441a204412c2cc9b632b9851e9a04e7de92ff9ac67d5f84274cbf13776a9 |
| System | 12 |
| File | 12_computer_players/0x41eaf4_ComputerTaskForceOwnSeasAction.md |
| Status | written |
| Build order | 26 |
| Tracker | 693 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (OwnSeas task-force record, kind 13, 0x84 bytes, in 0x4b6904) |
| Returns | none |
| Reads | task_force + 0x8 (i16 enemy player), + 0xa (i16 player), + 0x10 (ptr destination territory, 0 none), + 0x1c (ptr Sea Transport escorted last time, 0 none), + 0x24 + 2 x slot (i16 member value: above 0 a unit, -class a wanted unit, 0 empty), + 0x44 + 4 x slot (ptr member unit, 0 none), 16 slots; unit + 0x6 (i8 unit type), + 0x7 (i8 class: 3 aircraft, 5 warship), + 0x8 (u8 owner), + 0x38 (ptr territory where the unit started the turn), + 0x3c (ptr current territory, of the escorted transport); territory + 0x1d (u8, bit 0x4 = flag 0x400 enemy seen, bit 0x2 = flag 0x200 refused), + 0x22 (i8 continent), + 0x66 + player (i8 seen level), + 0x6d + player (i8 refuel mark); 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each (territory n at 0x4f241e + n x 0x6ce; the address is used as a number, the loop end); 0x4f2aec:territory record 1 (the address is used as a number, the loop start); 0x498657:i8 unit table row 11 Supernova Spyjet byte 15 technology needed (24-byte rows from 0x498540); 0x49863f:i8 unit table row 10 Starflare Bomber byte 15 technology needed; 0x498687:i8 unit table row 13 Shockwave Dreadnought byte 15 technology needed; 0x49869f:i8 unit table row 14 Shockwave Carrier byte 15 technology needed; 0x498be4:i16 technology table + 0 known-by-player bits (40-byte records, indexed by the technology needed); 0x5728bc:u32 route found flag |
| Writes | task_force + 0x10 (ptr destination territory, 0 none), + 0x18 (u32 attack flag, 0 or 1), + 0x1c (ptr Sea Transport escorted, 0 none), + 0x24 + 2 x slot (i16 member value: 0 for a dropped member or want, -5 a wanted warship, -3 a wanted aircraft); unit + 0x26 (u8 retreat %, 75) of each member; territory + 0x1c (u32 flags, \| 0x200) of an unreachable target or of a destination too far for the aircraft; 0x5728bc:u32 route found flag (set to 0 before the route search) |
| Random | first generator xN @0x41ecbc,0x41eccb,0x41ed4a loop |
| Calls | 0x41e2a8 ComputerTaskForceEnemyChooseAgain; 0x4463e1 SendUnitOrdersAndName; 0x41d0d0 ComputerTaskForceFirstMemberFind; 0x41e8ff ComputerTaskForceEscortTransportFind; 0x41d20c ComputerTaskForceStrength; 0x4350f5 FlagBitsOfAllTerritoriesClear; 0x41e9c2 ComputerTaskForceOwnSeasEnemyTransportTargetPick; 0x41e13a ComputerTaskForceTerritoryOtherPlayersStrengthSum; 0x423a76 StrengthOfNewUnitOfType; 0x422f15 RouteCostsOfPlayerSetAll; 0x443d36 ShippingRouteSearch; 0x440696 FirstGeneratorNext; 0x41e24f ComputerTaskForceNonShipMembersReachDestinationCheck; 0x41c00e ComputerTaskForceMemberRemove; 0x41c4b0 ComputerTaskForceMembersMove |
| Called by | 0x41ef29 ComputerTaskForceActionStep |
| Data | units.csv; technologies.csv |
| Tests | T3-0x41eaf4-01 |

## What it does

Acts for a computer OwnSeas task force (spec F33.15 .336404): it re-chooses the enemy, gives every member retreat 75 and sends its orders, picks a target ocean (a random one at a seen enemy Sea Transport from 0x41e9c2, else the lowest-valued ocean marked 0x400 on the lead's continent) that a tier-2 route from the lead's start territory reaches (else marks it 0x200 and searches again), and then escorts its Sea Transport (+0x1c), attacks the target (+0x18 = 1) or stays at the lead's start territory, comparing 1.5 x the target's value (rounded down) with its own strength. It then trims and refills its slots to 3 warships (1 while escorting) and 3 aircraft (0 when the destination's refuel mark exceeds the best aircraft type the player can build, and then, with neither Shockwave type buildable, it marks the destination 0x200 and searches again), and moves its members (mode 0) when it has a destination.

## How it is used

Phase 2 action of kind 13 in 0x41ef29. Draw order: the enemy choice 0x41e2a8 first (the draws of 0x4140a9 when the enemy is chosen again), then in each pass of the search: at most one draw in the target pick 0x41e9c2 (0x41eac5); with a reachable target and an escort candidate at most one of 0x41ecbc (1 in 2, when the transport was escorted last time) or 0x41eccb (1 in 4, when none was); without escort, 0x41ed4a when the target's value is between its strength and about twice it. A pass repeats after an unreachable target (before this routine's own draws) or after the aircraft mark (after them). The movement 0x41c4b0 and the other callees draw nothing in their own code (their files say Random none).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x38; push ebx; push esi; push edi ; 0x41eaf4-0x41eafc
ptr task_force = argument 1                                  ; 0x41eafd
i32 enemy = sx16(i16[task_force + 0x8])     # enemy player, read before it may be chosen again ; 0x41eb00-0x41eb04
u32[task_force + 0x18] = 0     # attack flag                 ; 0x41eb07-0x41eb09
ComputerTaskForceEnemyChooseAgain 0x41e2a8(task_force)       ; 0x41eb0c-0x41eb0d
i32 slot = 0                                                 ; 0x41eb12
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41eb2e-0x41eb32
    if u32[task_force + slot * 4 + 0x44] != 0     # member unit ; 0x41eb14-0x41eb19
        ptr member = u32[task_force + slot * 4 + 0x44]       ; 0x41eb1b
        u8[member + 0x26] = 75     # retreat %               ; 0x41eb1f
        SendUnitOrdersAndName 0x4463e1(member, 0)     # orders sent, no name ; 0x41eb23-0x41eb29
    end
    slot = slot + 1                                          ; 0x41eb2e
end
ptr lead = ComputerTaskForceFirstMemberFind 0x41d0d0(task_force) ; 0x41eb34-0x41eb3a
if lead == 0, return     # no member: nothing more, jumps to the frame exit ; 0x41eb3c-0x41eb3e
ptr escort = ComputerTaskForceEscortTransportFind 0x41e8ff(task_force, lead)     # Sea Transport to escort, 0 none ; 0x41eb44-0x41eb4b
i32 wanted_strength     # written by the next call, never read ; 0x41eb4e
i32 own_strength = ComputerTaskForceStrength 0x41d20c(task_force, address of wanted_strength) ; 0x41eb51-0x41eb58
FlagBitsOfAllTerritoriesClear 0x4350f5(0xe00)     # flags 0x200, 0x400, 0x800 of every territory ; 0x41eb5b-0x41eb60
search: i32 found = 0     # the search runs again from here after a territory is marked 0x200 ; 0x41eb65-0x41eb67
i32 best_value = 0x7fffffff                                  ; 0x41eb6a
i32 player = sx16(i16[task_force + 0xa])                     ; 0x41eb71-0x41eb75
i32 lead_continent = sx8(i8[u32[lead + 0x38] + 0x22])     # continent of the lead's start-of-turn territory ; 0x41eb78-0x41eb7f
ptr target = ComputerTaskForceOwnSeasEnemyTransportTargetPick 0x41e9c2(task_force, enemy, lead)     # marks seen enemy oceans 0x400 ; 0x41eb82-0x41eb8c
if target != 0                                               ; 0x41eb8f-0x41eb93
    found = 1                                                ; 0x41eb95
    best_value = ComputerTaskForceTerritoryOtherPlayersStrengthSum 0x41e13a(target) ; 0x41eb9c-0x41eba7
else
    ptr territory = 0x4f2aec     # territory record 1        ; 0x41eba9-0x41ebae
    while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # through the territory count; signed product, low 32 bits ; 0x41ec0d-0x41ec22
        if u8[territory + 0x1d] & 4 != 0 and u8[territory + 0x1d] & 2 == 0     # flag 0x400 set, flag 0x200 not set ; 0x41ebb0-0x41ebba
            if sx8(i8[territory + player + 0x66]) >= 2 (signed)     # seen at level 2 or more ; 0x41ebbc-0x41ebc7
                i32 value = ComputerTaskForceTerritoryOtherPlayersStrengthSum 0x41e13a(territory) ; 0x41ebc9-0x41ebcf
            else
                value = StrengthOfNewUnitOfType 0x423a76(sx16(i16[task_force + 0xa]), 12)     # a Sea Transport of the player ; 0x41ebd1-0x41ebd8
            end
            if sx8(i8[territory + 0x22]) == lead_continent or sx8(i8[lead + 0x7]) == 3     # lead's continent, or the lead is an aircraft ; 0x41ebdd-0x41ebed
                if value < best_value (signed) or found == 0 ; 0x41ebef-0x41ebf8
                    found = 1                                ; 0x41ebfa
                    best_value = value                       ; 0x41ec01
                    target = territory                       ; 0x41ec04
                end
            end
        end
        territory = territory + 0x6ce                        ; 0x41ec07
    end
end
u32[task_force + 0x10] = 0     # destination                 ; 0x41ec24-0x41ec26
ptr reachable_target = 0                                     ; 0x41ec29-0x41ec2b
i32 enemy_value = 0                                          ; 0x41ec2e
if found != 0                                                ; 0x41ec30-0x41ec34
    FlagBitsOfAllTerritoriesClear 0x4350f5(0x1000 << u8[lead + 0x8])     # visited bit of the lead's owner ; 0x41ec36-0x41ec41
    RouteCostsOfPlayerSetAll 0x422f15(0, sx8(i8[lead + 0x8]))     # clears the owner's step marks ; 0x41ec46-0x41ec4d
    u32[0x5728bc] = 0     # route found flag                 ; 0x41ec52-0x41ec54
    ShippingRouteSearch 0x443d36(u32[lead + 0x38], target, 0, sx8(i8[lead + 0x8]), 2)     # step 0, tier 2: ocean, own and unowned territories ; 0x41ec59-0x41ec68
    if u32[0x5728bc] == 0     # target not reachable         ; 0x41ec6d-0x41ec74
        u32[target + 0x1c] = u32[target + 0x1c] | 0x200      ; 0x41ec81-0x41ec84
        go to search                                         ; 0x41ec8b
    end
    enemy_value = best_value                                 ; 0x41ec76
    reachable_target = target                                ; 0x41ec79-0x41ec7f
end
enemy_value = enemy_value + (enemy_value >> 1)     # 1.5 x; the shift is signed and rounds toward minus infinity ; 0x41ec90-0x41ec94
u32[task_force + 0x10] = u32[lead + 0x38]     # destination = the lead's start-of-turn territory ; 0x41ec96-0x41ec99
if escort == 0 or u8[u32[escort + 0x3c] + 0x1d] & 2 != 0, go to no_escort     # the transport's territory is marked 0x200 ; 0x41ec9c-0x41ecac
if reachable_target != 0     # with no target it escorts    ; 0x41ecae-0x41ecb2
    if u32[task_force + 0x1c] == escort and FirstGeneratorNext 0x440696() & 1 == 0, go to escort_now     # escorted last time: 1 in 2 ; 0x41ecb4-0x41ecc3
    if u32[task_force + 0x1c] != 0, go to no_escort          ; 0x41ecc5-0x41ecc9
    if FirstGeneratorNext 0x440696() & 3 != 0, go to no_escort     # escorted none: 1 in 4 ; 0x41eccb-0x41ecd2
end
escort_now: u32[task_force + 0x1c] = escort                  ; 0x41ecd4-0x41ecd7
u32[task_force + 0x10] = u32[escort + 0x3c]     # destination = the transport's territory ; 0x41ecda-0x41ece0
go to aircraft_types                                         ; 0x41ece3
no_escort: escort = 0                                        ; 0x41ece8-0x41ecea
u32[task_force + 0x1c] = escort                              ; 0x41eced-0x41ecf0
if enemy_value < own_strength (signed)                       ; 0x41ecf3-0x41ecf6
    if enemy_value < StrengthOfNewUnitOfType 0x423a76(sx16(i16[task_force + 0xa]), sx8(i8[lead + 0x6])) (signed)     # the lead's unit type ; 0x41ecf8-0x41ed09
        u32[task_force + 0x18] = 1     # attack              ; 0x41ed0b
        u32[task_force + 0x10] = reachable_target     # 0 when there is no target ; 0x41ed12-0x41ed18
    else if ComputerTaskForceNonShipMembersReachDestinationCheck 0x41e24f(task_force) != 0 ; 0x41ed1a-0x41ed22
        u32[task_force + 0x18] = 1                           ; 0x41ed24
        u32[task_force + 0x10] = reachable_target            ; 0x41ed2b-0x41ed31
    end
else if (enemy_value >> 1) <= own_strength (signed)     # the shift is signed and rounds toward minus infinity ; 0x41ed33-0x41ed3a
    i32 chance = (own_strength * 5) / enemy_value + 5     # signed division, rounds toward zero, quotient kept ; 0x41ed3c-0x41ed48
    if FirstGeneratorNext 0x440696() mod 100 < chance (unsigned)     # unsigned remainder ; 0x41ed4a-0x41ed5a
        if ComputerTaskForceNonShipMembersReachDestinationCheck 0x41e24f(task_force) != 0 ; 0x41ed5c-0x41ed64
            u32[task_force + 0x18] = 1                       ; 0x41ed66
            u32[task_force + 0x10] = reachable_target        ; 0x41ed6d-0x41ed70
        end
    end
end
aircraft_types: if (1 << u16[task_force + 0xa]) & sx16(i16[0x498be4 + sx8(i8[0x498657]) * 40]) != 0     # technology needed for the Supernova Spyjet (unit table row 11 byte 15) known ; 0x41ed73-0x41ed92
    i32 best_aircraft_type = 11                              ; 0x41ed94-0x41ed99
else if (1 << u16[task_force + 0xa]) & sx16(i16[0x498be4 + sx8(i8[0x49863f]) * 40]) != 0     # technology needed for the Starflare Bomber (row 10) known ; 0x41ed9b-0x41edba
    best_aircraft_type = 10                                  ; 0x41edbc-0x41edc1
else
    best_aircraft_type = 9     # Turbo Wing Fighter          ; 0x41edc3
end
i32 warship_limit = 3     # stored at 0x41edd6             ; 0x41edc8, 0x41edd6
if escort != 0, warship_limit = 1     # 3 + (-2)            ; 0x41edcd-0x41edd3
i32 aircraft_limit = 3     # stored at 0x41edf7            ; 0x41edd9, 0x41edf7
if u32[task_force + 0x10] != 0                               ; 0x41edde-0x41ede2
    ptr destination = u32[task_force + 0x10]                 ; 0x41ede4-0x41ede8
    if best_aircraft_type < sx8(i8[destination + sx16(i16[task_force + 0xa]) + 0x6d]) (signed), aircraft_limit = 0     # the destination's refuel mark of the player; 3 + (-3) ; 0x41edeb-0x41edf4
end
i32 aircraft_count = 0                                       ; 0x41edfa-0x41edfc
i32 warship_count = 0                                        ; 0x41edff-0x41ee01
if aircraft_limit == 0                                       ; 0x41ee04-0x41ee08
    if (1 << u16[task_force + 0xa]) & sx16(i16[0x498be4 + sx8(i8[0x498687]) * 40]) == 0     # technology needed for the Shockwave Dreadnought (row 13) not known ; 0x41ee0a-0x41ee29
        if (1 << u16[task_force + 0xa]) & sx16(i16[0x498be4 + sx8(i8[0x49869f]) * 40]) == 0     # technology needed for the Shockwave Carrier (row 14) not known ; 0x41ee2b-0x41ee4a
            u32[u32[task_force + 0x10] + 0x1c] = u32[u32[task_force + 0x10] + 0x1c] | 0x200     # mark the destination 0x200 ; 0x41ee4c-0x41ee4f
            go to search     # when the pass chose neither escort nor attack the destination is the lead's start territory; unless it is a target candidate or the escort's territory the mark changes nothing the next pass reads, so the pass repeats for ever unless one of its draws changes the choice ; 0x41ee56
        end
    end
end
slot = 0                                                     ; 0x41ee5b
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41eed4-0x41eed8
    if i16[task_force + slot * 2 + 0x24] != 0     # member 16-bit value: above 0 a unit, below 0 a wanted class ; 0x41ee5d-0x41ee63
        if i16[task_force + slot * 2 + 0x24] < 0 (signed)    ; 0x41ee65-0x41ee6b
            i32 class = 0 - sx16(i16[task_force + slot * 2 + 0x24])     # the wanted class ; 0x41ee6d-0x41ee74
        else
            class = sx8(i8[u32[task_force + slot * 4 + 0x44] + 0x7])     # the member unit's class ; 0x41ee76-0x41ee7a
        end
        if class == 3     # aircraft                         ; 0x41ee7e-0x41ee81
            if aircraft_count < aircraft_limit (signed)      ; 0x41eeaf-0x41eeb5
                aircraft_count = aircraft_count + 1          ; 0x41eed1
            else
                if i16[task_force + slot * 2 + 0x24] > 0 (signed), ComputerTaskForceMemberRemove 0x41c00e(u32[task_force + slot * 4 + 0x44]) ; 0x41eeb7-0x41eec3
                i16[task_force + slot * 2 + 0x24] = 0        ; 0x41eec8-0x41eecf
            end
        else if class == 5     # warship                     ; 0x41ee83-0x41ee86
            if warship_count < warship_limit (signed)        ; 0x41ee88-0x41ee8e
                warship_count = warship_count + 1            ; 0x41eeaa-0x41eead
            else
                if i16[task_force + slot * 2 + 0x24] > 0 (signed), ComputerTaskForceMemberRemove 0x41c00e(u32[task_force + slot * 4 + 0x44]) ; 0x41ee90-0x41ee9c
                i16[task_force + slot * 2 + 0x24] = 0        ; 0x41eea1-0x41eea8
            end
        end
    end
    slot = slot + 1                                          ; 0x41eed4
end
slot = 0                                                     ; 0x41eeda
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41ef0a-0x41ef0e
    if i16[task_force + slot * 2 + 0x24] == 0     # empty slot ; 0x41eedc-0x41eee2
        if warship_count < warship_limit (signed)            ; 0x41eee4-0x41eeea
            i16[task_force + slot * 2 + 0x24] = -5     # wants a warship ; 0x41eeec
            warship_count = warship_count + 1                ; 0x41eef3-0x41eef6
        else if aircraft_count < aircraft_limit (signed)     ; 0x41eef8-0x41eefe
            i16[task_force + slot * 2 + 0x24] = -3     # wants an aircraft ; 0x41ef00
            aircraft_count = aircraft_count + 1              ; 0x41ef07
        end
    end
    slot = slot + 1                                          ; 0x41ef0a
end
if u32[task_force + 0x10] != 0, ComputerTaskForceMembersMove 0x41c4b0(task_force, 0, 0)     # mode 0, route flag 0 ; 0x41ef10-0x41ef1b
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x41ef20-0x41ef26
```
