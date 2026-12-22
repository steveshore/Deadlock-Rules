# 0x4506ff ComputerTaskForceAttackTargetChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4506ff |
| Name | ComputerTaskForceAttackTargetChoose |
| Range | 0x4506ff-0x450a29 810 sha256:8a84e7f693b0c811edbea937be0cb1610292770e9fbd232233be724e57a00d28 |
| System | 12 |
| File | 12_computer_players/0x4506ff_ComputerTaskForceAttackTargetChoose.md |
| Status | written |
| Build order | 25 |
| Tracker | 1788 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; task_force:ptr@[ebp+8] (task-force record, 0x84 bytes, of an Attack, Ghosts or Suicide task force); enemy_strength_out:ptr@[ebp+0xc] (32-bit number that receives the chosen target's strength x 1.5, rounded down; not written when the enemy is dropped) |
| Returns | ptr@eax the target territory record: the kept destination, the best reachable candidate, the best candidate on the first member's continent when a route reaches it, or the partner's territory of a Transfer; 0 when there is none (no member left, no partner named, or the enemy dropped) |
| Reads | 0x47fb68:i16 territory count; 0x4f2aec:territory record 1, the scan start (the address is used as a number); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number: the scan ends at record territory count); 0x5728bc:u32 route found flag; 0x57e854-0x57e870:i32 finished City Center count per colony slot (7, indexed by the enemy); 0x57e870:i32 City Center victory target; 0x47fb5c:u8 computer flags (bit 0x40: computers ally against humans); 0x4b4d60:the colony's territory list ring, first entry (the address is used as a number, passed to 0x4503bf); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); task_force+0x0:u32 kind (9 Ghosts); task_force+0x8:i16 enemy player; task_force+0xa:i16 player; task_force+0x10:ptr destination territory (0 none); unit+0x8:i8 owner (player number) of the first member; unit+0x38:ptr start-of-turn territory of the first member; territory+0x1d:u8 bit 0 the unused flag (flag 0x100 of + 0x1c); territory+0x20:i8 owner (-1 none); territory+0x21:u8 terrain (0 ocean); territory+0x22:i8 continent; territory+0x66:i8 seen level per player (7 bytes, 0 to 4); territory+0x7e:u8 world cell count (0 = not in use); territory+0x5d0:u32 continents next to the territory (bit per continent); territory+0x5d8:i8 land group number; territory+0x648:i32 strength of units the player does not own |
| Writes | 0x5728bc:u32 route found flag (set to 0, then by ShippingRouteSearch 0x443d36); u32[enemy_strength_out] (argument 2); by FlagBitsOfAllTerritoriesClear 0x4350f5 and ShippingRouteSearch 0x443d36: territory+0x1c flag bit 0x1000 << first member's owner (cleared in all, set on visited ones); by RouteCostsOfPlayerSetAll 0x422f15 and ShippingRouteSearch 0x443d36: territory+0x662 + 2 x first member's owner (u16 route cost and step mark); by ComputerTaskForceAttackTransferPartnerChoose 0x4503bf: the player's route costs and flag bit 0x1000 << player; by ComputerTaskForceMembersMissionSet 0x41cf76: unit+0x25 mission of the members; by ComputerTaskForceMemberRemove 0x41c00e: the first member's slot and unit+0x36; by ComputerPlayerEnemyDrop 0x4143c0: 0x4b5330 enemy mask of the player |
| Random | none |
| Calls | 0x41d0d0 ComputerTaskForceFirstMemberFind; 0x41e13a ComputerTaskForceTerritoryOtherPlayersStrengthSum; 0x41d281 ComputerTaskForceStrengthWithoutShips; 0x41e15a ComputerTaskForceTerritoryInOrNextToLandGroupTest; 0x4350f5 FlagBitsOfAllTerritoriesClear; 0x422f15 RouteCostsOfPlayerSetAll; 0x443d36 ShippingRouteSearch; 0x4503bf ComputerTaskForceAttackTransferPartnerChoose; 0x41cf76 ComputerTaskForceMembersMissionSet; 0x4143c0 ComputerPlayerEnemyDrop; 0x41c00e ComputerTaskForceMemberRemove |
| Called by | 0x450ccc ComputerTaskForceSuicideAction; 0x450d1b ComputerTaskForceAttackAndGhostsAction |
| Data | none |
| Tests | T3-0x4506ff-01 |

## What it does

Chooses the target territory of a computer Attack, Ghosts or Suicide task force (spec F33.15 .323992): it keeps the destination while that is the enemy's, seen at level 3 or more, and the task force's strength without ships beats 1.5 x its strength or no units are wanted; else, over territories 1 to the count that are the enemy's (or unowned with + 0x648 above 0), seen, in use and not flagged unused, valued at their strength but at least 100 (250 when seen below level 2), it takes the lowest reachable one, enemy-owned before unowned and the first of equals, else the lowest on the first member's continent when a tier-1 route (0x443d36) reaches it, else (enemy within 2 City Centers of the victory target, or computers ally against humans) a Transfer partner's territory from 0x4503bf with the members' mission set to 13 + that partner's race, else it drops the enemy (0x4143c0) and returns 0. With no candidate on the first member's continent and none reachable the first member leaves the task force and the whole choice runs again; the strength written through argument 2 is the chosen value plus half of it rounded down (0 for a Transfer or no target).

## How it is used

Called by the Suicide action 0x450ccc (a 1 in 4 chance each turn while its countdown is 0 or more; the strength is not used) and the Attack and Ghosts action 0x450d1b, which compares the strength with the task force's own; the result goes to the task force's destination + 0x10.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x40; push ebx; push esi; push edi ; 0x4506ff-0x450707
ptr target = 0     # the territory returned                     ; 0x450708
i32 strength = 0     # the target's strength, before the half is added ; 0x45070a
i32 enemy = sx16(i16[task_force + 0x8])     # task_force = argument 1; + 0x8 enemy player ; 0x45070c-0x450713
retry: ptr lead = ComputerTaskForceFirstMemberFind 0x41d0d0(task_force)     # the first member unit ; 0x450716-0x45071e
if lead == 0, go to done     # no member left: returns 0, enemy strength 0 ; 0x450720-0x450722
// keep the destination while it is the enemy's, seen at level 3 or more, and beaten or no units are wanted
if ptr[task_force + 0x10] != 0 and sx8(i8[ptr[task_force + 0x10] + 0x20]) == enemy and sx8(i8[ptr[task_force + 0x10] + 0x66 + sx16(i16[task_force + 0xa])]) >= 3 (signed)     # + 0x10 destination, + 0xa player; territory + 0x20 owner, + 0x66 seen level per player ; 0x450728-0x450755
    strength = ComputerTaskForceTerritoryOtherPlayersStrengthSum 0x41e13a(ptr[task_force + 0x10]) ; 0x450757-0x450762
    strength = strength + (strength >> 1)     # 1.5 x; sar rounds toward minus infinity ; 0x450764-0x450768
    i32 own_strength = ComputerTaskForceStrengthWithoutShips 0x41d281(task_force, address of u32 wanted_strength) ; 0x45076a-0x450771
    if own_strength > strength (signed) or wanted_strength == 0 or sx8(i8[ptr[task_force + 0x10] + 0x66 + sx16(i16[task_force + 0xa])]) < 3 (signed)     # the last test never holds: the same test passed at 0x450752 ; 0x450776-0x450795
        u32[argument 2] = strength     # enemy strength out         ; 0x450797-0x45079a
        return ptr[task_force + 0x10]     # jumps to the frame exit ; 0x45079c-0x4507a2
    end
end
u32 reachable_found = 0                                          ; 0x4507a7-0x4507a9
u32 continent_found = 0                                          ; 0x4507ac-0x4507ae
i32 reachable_value = 0x7fffffff                                 ; 0x4507b1
i32 continent_value = 0x7fffffff                                 ; 0x4507b8
ptr reachable_target = 0                                         ; 0x4507bf-0x4507c1
ptr continent_target = 0                                         ; 0x4507c4-0x4507c6
i32 player = sx16(i16[task_force + 0xa])                         ; 0x4507c9-0x4507d0
i32 land_group = sx8(i8[ptr[lead + 0x38] + 0x5d8])     # lead + 0x38 start-of-turn territory; territory + 0x5d8 land group ; 0x4507d3-0x4507dd
i32 lead_continent = sx8(i8[ptr[lead + 0x38] + 0x22])     # territory + 0x22 continent ; 0x4507e0-0x4507e7
u32 enemy_owned_found = 0                                        ; 0x4507ea-0x4507ec
ptr territory = 0x4f2aec     # territory record 1               ; 0x4507ef
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # 0x47fb68 territory count; records 1 through the count; tested before each pass (0x4507f4 jumps to the test) ; 0x4507f4, 0x450906-0x45091b
    // a candidate: the enemy's, or unowned with strength of units the player does not own; seen; in use; not flagged unused
    if (sx8(i8[territory + 0x20]) == enemy or (sx8(i8[territory + 0x20]) + 1 == 0 and i32[territory + 0x648] > 0 (signed))) and u8[territory + 0x66 + player] != 0 and u8[territory + 0x7e] != 0 and (u8[territory + 0x1d] & 1) == 0 ; 0x4507f9-0x450836
        if sx8(i8[territory + 0x66 + player]) >= 2 (signed)     ; 0x45083c-0x450847
            i32 territory_strength = ComputerTaskForceTerritoryOtherPlayersStrengthSum 0x41e13a(territory) ; 0x450849-0x45084f
            i32 floor = 100                                      ; 0x450852
            i32 value = floor if floor > territory_strength (signed), else territory_strength     # at least 100 ; 0x450859-0x45086b
        else
            i32 value = 250     # seen below level 2                 ; 0x45086d
        end
        if u8[ptr[lead + 0x38] + 0x22] == u8[territory + 0x22]     # on the lead's continent ; 0x450872-0x45087b
            if value < continent_value (signed) or continent_found == 0     ; 0x45087d-0x450886
                continent_found = 1                              ; 0x450888
                continent_value = value                          ; 0x45088f
                continent_target = territory                     ; 0x450892
            end
        end
        // reachable: in or next to the lead's land group, or any for Ghosts (kind 9), or bordering the lead's continent when the lead is on ocean (+ 0x21 terrain 0)
        if ComputerTaskForceTerritoryInOrNextToLandGroupTest 0x41e15a(territory, land_group) != 0 or u32[task_force + 0x0] == 9 or (u8[ptr[lead + 0x38] + 0x21] == 0 and ((1 << (lead_continent mod 32)) & u32[territory + 0x5d0]) != 0)     # + 0x5d0 continents next to the territory ; 0x450895-0x4508c3
            if sx8(i8[territory + 0x20]) == enemy                ; 0x4508c5-0x4508cc
                if enemy_owned_found == 0                        ; 0x4508ce-0x4508d2
                    enemy_owned_found = 1                        ; 0x4508d4
                    reachable_found = 0     # the unowned ones taken so far give way ; 0x4508db-0x4508e0
                end
            else
                if enemy_owned_found != 0, go to next     # an unowned one after an enemy-owned one is skipped ; 0x4508e2-0x4508e6
            end
            if value < reachable_value (signed) or reachable_found == 0     # the first of equals stays ; 0x4508e8-0x4508f1
                reachable_found = 1                              ; 0x4508f3
                reachable_value = value                          ; 0x4508fa
                reachable_target = territory                     ; 0x4508fd
            end
        end
    end
    next: territory = territory + 0x6ce                          ; 0x450900
end
target = 0                                                       ; 0x450921
strength = 0                                                     ; 0x450923
if reachable_found != 0                                          ; 0x450925-0x450929
    strength = reachable_value                                   ; 0x45092b
    target = reachable_target                                    ; 0x45092e
    go to done                                                   ; 0x450931
end
if continent_found == 0     # no candidate on the lead's continent and none reachable ; 0x450936-0x45093a
    ComputerTaskForceMemberRemove 0x41c00e(lead)     # the lead leaves the task force ; 0x450a08-0x450a09
    go to retry                                                  ; 0x450a0e
end
// a ground route (tier 1) from the lead's start territory to the best one on its continent, for the lead's owner (unit + 0x8)
FlagBitsOfAllTerritoriesClear 0x4350f5(0x1000 << (u8[lead + 0x8] mod 32)) ; 0x450940-0x45094b
RouteCostsOfPlayerSetAll 0x422f15(0, sx8(i8[lead + 0x8]))       ; 0x450950-0x450957
u32[0x5728bc] = 0     # route found flag                         ; 0x45095c-0x45095e
ShippingRouteSearch 0x443d36(ptr[lead + 0x38], continent_target, 0, sx8(i8[lead + 0x8]), 1)     # step 0, tier 1 ; 0x450963-0x450972
if u32[0x5728bc] != 0     # a route was found                    ; 0x450977-0x45097e
    strength = continent_value                                   ; 0x450980
    target = continent_target                                    ; 0x450983
    go to done                                                   ; 0x450986
end
// 0x57e854 finished City Center count per colony, 0x57e870 City Center victory target, 0x47fb5c bit 0x40 computers ally against humans
if i32[0x57e854 + enemy * 4] >= i32[0x57e870] - 2 (signed) or (u8[0x47fb5c] & 0x40) != 0 ; 0x45098b-0x4509a9
    i32 partner = ComputerTaskForceAttackTransferPartnerChoose 0x4503bf(player, enemy, sx8(i8[ptr[lead + 0x38] + 0x22]), 0x4b4d60, address of ptr partner_territory)     # 0x4b4d60 the colony's territory list ring, first entry ; 0x4509ab-0x4509c7
    if partner + 1 != 0     # a partner was named (not -1); with none the routine returns 0, enemy strength 0 ; 0x4509ca-0x4509cb
        strength = 0                                             ; 0x4509cd
        target = partner_territory                               ; 0x4509cf
        ComputerTaskForceMembersMissionSet 0x41cf76(task_force, sx8(i8[0x4ed50e + partner * 0x25e]) + 13)     # Transfer: 13 + the partner's race (player records + 2) ; 0x4509d2-0x4509e8
    end
    go to done                                                   ; 0x4509ed
end
ComputerPlayerEnemyDrop 0x4143c0(sx16(i16[task_force + 0xa]), sx16(i16[task_force + 0x8])) ; 0x4509ef-0x4509ff
return 0     # argument 2 is not written; jumps to the frame exit ; 0x450a04-0x450a06
done: strength = strength + (strength >> 1)     # 1.5 x; sar rounds toward minus infinity ; 0x450a13-0x450a17
u32[argument 2] = strength     # enemy strength out              ; 0x450a19-0x450a1c
return target                                                    ; 0x450a1e
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8    ; 0x450a20-0x450a26
```
