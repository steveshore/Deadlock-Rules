# 0x41bccf ComputerPlayerAircraftRefuelSiteRequest
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41bccf |
| Name | ComputerPlayerAircraftRefuelSiteRequest |
| Range | 0x41bccf-0x41bf95 710 sha256:e1b3ae17935f06b7a4c8bac98d31db5a72f3e993ab86f67c3b99b220771ab8a0 |
| System | 12 |
| File | 12_computer_players/0x41bccf_ComputerPlayerAircraftRefuelSiteRequest.md |
| Status | written |
| Build order | 5 |
| Tracker | 633 |
| Rules | F33.15 |
| Arguments | stdcall ret 0x10; player:i32@[ebp+8] (player number 0 to 6, a computer player); start:ptr@[ebp+0xc] (territory record the aircraft starts from, the unit's +0x40; replaced by the nearest land territory when it is an ocean); destination:ptr@[ebp+0x10] (territory record the task force is going to); unit_type:i32@[ebp+0x14] (the aircraft's unit type) |
| Returns | none |
| Reads | 0x498e8c:i16 Neutrionic Fuel known-by bits (technology 17); 0x498550:i8 unit table byte 16 move points (24-byte records from 0x498540); 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); 0x4f243f:u8 territory records + 0x21 terrain (0 ocean); 0x4f2a80:i16 territory records + 0x662 + 2 x player route cost of the player (from ReachableTerritoriesSearch 0x422f48); 0x4f248b:i8 territory records + 0x6d + player refuel mark of the player; 0x4b6820:u32 route list of territory record addresses ended by 0 (filled by RouteStepTowardDestination 0x422c72), 0x4b6824 the entry after each; 0x4b6904:task-force records, 8 per player of 0x84 bytes at 0x4b6904 + 0x420 x player + 0x84 x slot (the address is used as a number): record + 0 (u32 kind, 1 Expand); 0x4b6914:u32 task-force records + 0x10 destination (0x4b6904 + 0x10); 0x4ed512:i16 player records + 6 home territory number (0x25e-byte records from 0x4ed50c); 0x4ed5bd:i8 player records + 0xb1 weight of a new Expand task force; 0x4f29f6:i8 territory records + 0x5d8 land group; route territory + 0x20 (i8 owner, -1 none), + 0x6d + player (i8 refuel mark), + 0x662 + 2 x player (i16 route cost); site + 0x20 (i8 owner) |
| Writes | argument 2 (start, on the stack): the nearest land territory when the start is an ocean; 0x4ed600:u16 player records + 0xf4 War's wanted building, set to 27 Fuel Depot; 0x4b6804:ptr War's wanted-building territory, one per player (4 bytes each); 0x4b6820:u32 route list (by RouteStepTowardDestination 0x422c72); new task force + 0x4 (u32 purpose, 0), + 0x10 (ptr destination, the site) |
| Random | none |
| Calls | 0x422f48 ReachableTerritoriesSearch; 0x422c72 RouteStepTowardDestination; 0x428d62 BuildingOfFamilyFind; 0x41cec4 ComputerTaskForceCreate |
| Called by | 0x41c4b0 ComputerTaskForceMembersMove |
| Data | units.csv; buildings.csv; technologies.csv |
| Tests |  |

## What it does

When a move order for a computer aircraft fails, whatever the reason (0x41c56d-0x41c5a0; mostly because the step is beyond its fuel reach, spec F33.15 .323376), it finds a refuel site: reach = unit type - 7 (+1 with Neutrionic Fuel); from an ocean it first moves the start to the nearest land territory within the type's move points whose refuel mark is not above the type; it plans a route from the start to the destination (ground costs, as a Colonizer, range 1, flag 1) and walks it from the start end, keeping territories that are unowned or its own, not the destination and within reach (air route cost, budget 6) of the first route territory beyond fuel reach; the last kept is the site. An own site with Housing and no Fuel Depot gets War's wanted building set to a Fuel Depot there, and an own site with Housing that already has a Fuel Depot (finished or not) gets nothing; any other site gets a new Expand task force (kind 1, weight player + 0xb1, region the home territory's land group) unless an Expand task force already has it as its destination.

## How it is used

Called by the task-force movement 0x41c4b0 for a computer player's aircraft (class 3) whose move order 0x412293 failed, with the unit's owner, its start territory (+0x40), the task force's destination and the unit type.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi; push edi ; 0x41bccf-0x41bcd7
i32 player = argument 1     # player number 0 to 6           ; 0x41bcd8
i32 reach = argument 4 - 7     # argument 4 unit_type: the aircraft's unit type ; 0x41bcdb-0x41bce1
i32 fuel_bonus = 1                                           ; 0x41bce4
if (1 << player) & sx16(i16[0x498e8c]) == 0     # Neutrionic Fuel known-by bits: not known ; 0x41bce9-0x41bcfb
    fuel_bonus = 0                                           ; 0x41bcfd
end
reach = reach + fuel_bonus                                   ; 0x41bcfe
i32 steps_from_first_beyond = 0                              ; 0x41bd01-0x41bd03
ptr start = argument 2     # start territory record          ; 0x41bd06
if u8[start + 0x21] == 0     # terrain 0: the start is an ocean ; 0x41bd09-0x41bd0d
    i32 move_points = sx8(i8[0x498550 + argument 4 * 24])     # unit table byte 16 move points ; 0x41bd13-0x41bd19
    ReachableTerritoriesSearch 0x422f48(start, move_points, 3, player, 0x1000 << player)     # path mode 3 air ; 0x41bd21-0x41bd32
    i32 nearest_land = -1                                    ; 0x41bd37
    i32 best_cost = move_points + 1                          ; 0x41bd3a
    i32 territory_number = 0                                 ; 0x41bd3d
    while territory_number <= sx16(i16[0x47fb68])     # territory count; signed; records 0 to the count, both included; jumps to this test first ; 0x41bd3f, 0x41bda5-0x41bdae
        ptr territory = 0x4f241e + territory_number * 0x6ce     # product signed, lower 32 bits kept ; 0x41bd41, 0x41bd51, 0x41bd66, 0x41bd7c, 0x41bd91
        if u8[territory + 0x21] != 0     # land               ; 0x41bd47-0x41bd4f
            i32 cost = sx16(i16[territory + 0x662 + player * 2])     # route cost of the player ; 0x41bd57-0x41bd5e, 0x41bd82-0x41bd89
            if move_points >= cost (signed)                  ; 0x41bd62-0x41bd64
                if sx8(i8[territory + 0x6d + player]) <= argument 4 (signed)     # refuel mark of the player against the unit type ; 0x41bd6c-0x41bd7a
                    if best_cost > cost (signed)             ; 0x41bd8d-0x41bd8f
                        best_cost = sx16(i16[territory + 0x662 + player * 2]) ; 0x41bd97-0x41bd9e
                        nearest_land = territory_number      ; 0x41bda2
                    end
                end
            end
        end
        territory_number = territory_number + 1              ; 0x41bda4
    end
    if nearest_land == -1, return     # no land territory found: nothing is done ; 0x41bdb0-0x41bdb3
    start = 0x4f241e + nearest_land * 0x6ce     # product signed, lower 32 bits kept; written back into argument 2 ; 0x41bdb9-0x41bdc5
end
ReachableTerritoriesSearch 0x422f48(start, 100, 4, player, 0x1000 << player)     # path mode 4 ground ; 0x41bdc8-0x41bdda
RouteStepTowardDestination 0x422c72(argument 3, start, player, 1, 1, 24, 0x4b6820)     # destination = argument 3; range 1, route flag 1, unit type 24 Colonizer; the route list goes to 0x4b6820; the step returned is not used ; 0x41bddf-0x41bdf1
if u32[0x4b6820] == 0, return     # route list empty: no route ; 0x41bdf6-0x41bdfd
i32 index = 0                                                ; 0x41be03
while u32[0x4b6824 + index * 4] != 0     # the entry after this one; jumps to this test first ; 0x41be05, 0x41be08-0x41be10
    index = index + 1                                        ; 0x41be07
end
ptr route_territory = u32[0x4b6820 + index * 4]     # the last entry, the end of the route nearest the start; never 0 ; 0x41be12
ptr site = route_territory                                   ; 0x41be19
ptr first_beyond = 0     # first route territory beyond fuel reach ; 0x41be1c-0x41be1e
while steps_from_first_beyond <= reach (signed) and route_territory != argument 3 and route_territory != 0 and (sx8(i8[route_territory + 0x20]) == -1 or sx8(i8[route_territory + 0x20]) == player)     # owner none or the player; jumps to this test first ; 0x41be21, 0x41be75-0x41be93
    if first_beyond == 0 and sx8(i8[route_territory + 0x6d + player]) > argument 4 (signed)     # refuel mark beyond the unit type ; 0x41be23-0x41be31
        first_beyond = route_territory                       ; 0x41be33
    end
    site = route_territory                                   ; 0x41be36
    if index == 0                                            ; 0x41be39-0x41be3b
        route_territory = 0                                  ; 0x41be3d-0x41be3f
    else
        index = index - 1                                    ; 0x41be41
        route_territory = u32[0x4b6820 + index * 4]     # one entry nearer the destination ; 0x41be42
    end
    if first_beyond != 0 and route_territory != 0            ; 0x41be49-0x41be51
        ReachableTerritoriesSearch 0x422f48(first_beyond, 6, 3, player, 0x1000 << player)     # path mode 3 air, budget 6 ; 0x41be53-0x41be65
        steps_from_first_beyond = sx16(i16[route_territory + 0x662 + player * 2])     # route cost from the first territory beyond reach ; 0x41be6a-0x41be72
    end
end
if site == 0     # never true: site starts as the route's last entry, which is not 0 ; 0x41be95-0x41be9a
    if BuildingOfFamilyFind 0x428d62(start, 12, 0) != -1, return     # a Fuel Depot (family 12) on the start ; 0x41be9c-0x41bea9
    if BuildingOfFamilyFind 0x428d62(start, 12, 0) != -1, return     # the same test again ; 0x41beaf-0x41bebc
    site = start                                             ; 0x41bec2
end
if sx8(i8[site + 0x20]) == player     # the site is the player's own ; 0x41bec5-0x41becb
    if BuildingOfFamilyFind 0x428d62(site, 13, 0) != -1     # Housing (family 13), finished or not ; 0x41becd-0x41bed8
        if BuildingOfFamilyFind 0x428d62(site, 12, 0) != -1, return     # a Fuel Depot is there already, finished or not ; 0x41beda-0x41bee5
        u16[0x4ed600 + player * 0x25e] = 27     # player record + 0xf4: War's wanted building becomes 27 Fuel Depot; product signed, lower 32 bits kept ; 0x41beeb-0x41bef1
        u32[0x4b6804 + player * 4] = site     # where War's wanted building goes ; 0x41befb
        return                                               ; 0x41bf02
    end
end
i32 slot = 0                                                 ; 0x41bf07
while slot < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41bf3d-0x41bf40
    ptr record = 0x4b6904 + player * 0x420 + slot * 0x84     # worked out as (slot << 5) + slot values of 4 bytes and player * 0x84 * 8 ; 0x41bf09-0x41bf16, 0x41bf23-0x41bf30
    if u32[record] == 1 and u32[record + 0x10] == site, return     # an Expand task force already has this destination ; 0x41bf1d-0x41bf21, 0x41bf37-0x41bf3a
    slot = slot + 1                                          ; 0x41bf3c
end
i32 home_number = sx16(i16[0x4ed512 + player * 0x25e])     # player record + 6: home territory ; 0x41bf42-0x41bf48
i32 region = sx8(i8[0x4f29f6 + home_number * 0x6ce])     # territory record + 0x5d8: land group of the home territory ; 0x41bf50-0x41bf5e
i32 weight = sx8(i8[0x4ed5bd + player * 0x25e])     # player record + 0xb1 ; 0x41bf61-0x41bf67
ptr task_force = ComputerTaskForceCreate 0x41cec4(player, region, -1, site, 1, weight)     # a new Expand task force (kind 1), no enemy; 0 when none is formed ; 0x41bf6f-0x41bf79
if task_force != 0                                           ; 0x41bf7e-0x41bf82
    u32[task_force + 0x4] = 0     # purpose                  ; 0x41bf84-0x41bf86
    u32[task_force + 0x10] = site     # destination          ; 0x41bf89
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x41bf8c-0x41bf92
```
