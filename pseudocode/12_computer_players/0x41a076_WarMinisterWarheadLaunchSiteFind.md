# 0x41a076 WarMinisterWarheadLaunchSiteFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41a076 |
| Name | WarMinisterWarheadLaunchSiteFind |
| Range | 0x41a076-0x41a3a6 816 sha256:55cd5775103321c4d0c0cc7ddd1cfadc791a83e3e6d1099e3f25ead2a2d1fbfc |
| System | 12 |
| File | 12_computer_players/0x41a076_WarMinisterWarheadLaunchSiteFind.md |
| Status | written |
| Build order | 4 |
| Tracker | 616 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number 0 to 6); target:ptr@[ebp+0xc] (territory record of the warhead task force's destination) |
| Returns | ptr@eax the territory record to launch warheads from (a listed territory, or an unowned territory in pass 3), or 0 when none (also 0 when the player knows the technology of none of the warhead types 16 to 18) |
| Reads | 0x498540:unit table, 24-byte records by unit type (the address is used as a number): + 0xf i8 technology, + 0x10 i8 range, of types 18, 17, 16; 0x498be4:i16 technology table + 0 known-by-player bits (40-byte records); 0x4b4d60:the colony's territory list ring, first entry (entry + 0 territory record, + 4 next entry; the address is used as a number); 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); 0x4f243a:u32 territory records + 0x1c flags (bit 0x1000 << player reached); 0x4f243e:i8 territory records + 0x20 owner (-1 none); 0x4f2a80:i16 territory records + 0x662 + 2 x player route cost; 0x4b6820:u32 route list filled by RouteStepTowardDestination 0x422c72, territory record addresses ended by 0 (the address is passed as a number); 0x4b6824:u32 route list entries from 1 on; territory + 0x154 + 32 x square (ptr building record); building + 0x23 to + 0x26 (u8 queued units); route entry territory + 0x20 (i8 owner) |
| Writes | none (its callees ReachableTerritoriesSearch 0x422f48 set the territory flag bits and route costs, and RouteStepTowardDestination 0x422c72 fills the route list 0x4b6820) |
| Random | none |
| Calls | 0x422f48 ReachableTerritoriesSearch; 0x428d9a FinishedBuildingOfFamilyFind; 0x428eba AutomaticBuildingSiteFind; 0x422c72 RouteStepTowardDestination |
| Called by | 0x41a430 WarMinisterUnitsQueueInBuildings; 0x41b376 WarMinisterWantedBuildingChoose |
| Data | units.csv |
| Tests |  |

## What it does

Finds where a computer player launches warheads at a target territory (spec F33.15 .341202): with the range of the best warhead type it knows (18, 17, then 16), it returns the listed colony territory within range whose finished Missile Base (family 10) has the fewest units queued; else the listed territory within range with a finished family 13 building and room for building type 10 (route cost 2 at once, else cost 1, else the lowest cost); else, for each listed City Center (family 9, up to 20), the cheapest unowned marked territory within range when the route from the target toward that City Center crosses no other player's territory in its first entries; else 0. A route of one entry is judged with entries that earlier routes left in the list; when these reach to entry range + 1 or later, the closing 0 in entry 1 is read as a territory address and the program stops (.341202).

## How it is used

0x41a430 (War unit orders) compares the site with each territory that has a Missile Base, to queue a warhead there (.318809); 0x41b376 (F33.10) makes the site the place for a wanted Missile Base when the site has none (.304622).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x70; push ebx; push esi; push edi ; 0x41a076-0x41a07e
i32 player = argument 1     # player number 0 to 6           ; 0x41a07f
ptr unit_table = 0x498540     # unit table, 24-byte records by unit type ; 0x41a082
ptr list_entry = 0x4b4d60     # the colony's territory list ring, first entry ; 0x41a087
ptr best_site = 0                                            ; 0x41a08e-0x41a090
i32 range = 0                                                ; 0x41a093-0x41a095
i32 best_cost = 10                                           ; 0x41a098
i32 fewest_queued = 5                                        ; 0x41a09d
i32 city_center_count = 0                                    ; 0x41a0a4-0x41a0a6
# city_centers: a list of 20 u32 territory record addresses at [ebp - 0x70]
# the range of the first warhead type, 18 down to 16, whose technology the player knows
i32 warhead_type = 18                                        ; 0x41a0a9
while warhead_type >= 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41a0dc-0x41a0df
{
    u32 player_bit = 1 << player     # wraps                 ; 0x41a0ae-0x41a0b5
    i32 technology = sx8(i8[unit_table + warhead_type * 24 + 0xf])     # the unit type's technology ; 0x41a0b7-0x41a0ba
    if (player_bit & sx16(i16[0x498be4 + technology * 40])) != 0     # technology table + 0 known-by-player bits ; 0x41a0bf-0x41a0cc
    {
        range = sx8(i8[unit_table + warhead_type * 24 + 0x10])     # the unit type's range ; 0x41a0ce-0x41a0d6
        break                                                ; 0x41a0d9
    }
    warhead_type = warhead_type - 1                          ; 0x41a0db
}
if range == 0                                                ; 0x41a0e1-0x41a0e5
{
    return 0                                                 ; 0x41a0e7-0x41a0e9
}
ReachableTerritoriesSearch 0x422f48(argument 2 target, range, 3 air, player, 0x1000 << player)     # shift wraps ; 0x41a0ee-0x41a101
# pass 1: a listed territory within range with a finished Missile Base (family 10) whose queue holds the fewest units
while list_entry != 0x4b4d60     # tested at the end of each pass; the first pass always runs ; 0x41a166-0x41a16e
{
    ptr territory = u32[list_entry + 0]                      ; 0x41a106-0x41a10b
    if sx16(i16[territory + 0x662 + player * 2]) <= range (signed)     # the player's route cost ; 0x41a10e-0x41a11c
    {
        i32 square = FinishedBuildingOfFamilyFind 0x428d9a(territory, 10, 0) ; 0x41a11e-0x41a12a
        if square != -1                                      ; 0x41a12d-0x41a12e
        {
            ptr building = u32[territory + 0x154 + square * 32]     # the square's building record ; 0x41a130-0x41a139
            i32 queued = 0                                   ; 0x41a140
            while u8[building + 0x23 + queued] != 0     # queue bytes + 0x23 to + 0x26 ; 0x41a142-0x41a147
            {
                queued = queued + 1                          ; 0x41a149
                if queued >= 4 (signed), break               ; 0x41a14a-0x41a14d
            }
            if queued < fewest_queued (signed)               ; 0x41a14f-0x41a152
            {
                fewest_queued = queued                       ; 0x41a154
                best_site = territory                        ; 0x41a157-0x41a15a
            }
        }
    }
    list_entry = u32[list_entry + 4]     # next entry          ; 0x41a15d-0x41a163
}
if best_site != 0                                            ; 0x41a170-0x41a174
{
    return best_site                                         ; 0x41a176-0x41a179
}
# pass 2: list the City Centers (family 9); pick a territory within range with a finished family 13 building and room for building type 10
while list_entry != 0x4b4d60     # tested at the end of each pass; the first pass always runs ; 0x41a233-0x41a23b
{
    territory = u32[list_entry + 0]                          ; 0x41a17e-0x41a183
    if FinishedBuildingOfFamilyFind 0x428d9a(territory, 9, 0) != -1 and city_center_count < 20 (signed) ; 0x41a186-0x41a199
    {
        u32[ebp - 0x70 + city_center_count * 4] = territory     # city_centers[city_center_count] ; 0x41a19b-0x41a1a1
        city_center_count = city_center_count + 1            ; 0x41a1a5
    }
    if FinishedBuildingOfFamilyFind 0x428d9a(territory, 13, 0) != -1 ; 0x41a1a8-0x41a1b5
    {
        if sx16(i16[territory + 0x662 + player * 2]) <= range (signed) ; 0x41a1b7-0x41a1c5
        {
            if AutomaticBuildingSiteFind 0x428eba(territory, 10) != -1     # building type 10, Nuclear Plant ; 0x41a1c7-0x41a1d2
            {
                if u16[territory + 0x662 + player * 2] == 2  ; 0x41a1d4-0x41a1e0
                {
                    return territory                         ; 0x41a1e2-0x41a1e5
                }
                if u16[territory + 0x662 + player * 2] == 1 and best_cost != 1 ; 0x41a1ea-0x41a1fb
                {
                    best_cost = 1                            ; 0x41a1fd
                    best_site = territory                    ; 0x41a202-0x41a208
                }
                else if best_cost > sx16(i16[territory + 0x662 + player * 2]) (signed) ; 0x41a20a-0x41a217
                {
                    best_cost = sx16(i16[territory + 0x662 + player * 2]) ; 0x41a219-0x41a21c
                    best_site = territory                    ; 0x41a224-0x41a227
                }
            }
        }
    }
    list_entry = u32[list_entry + 4]     # next entry          ; 0x41a22a-0x41a230
}
if best_site != 0                                            ; 0x41a241-0x41a245
{
    return best_site                                         ; 0x41a247-0x41a24a
}
# pass 3: per listed City Center, an unowned marked territory within range, then a route with no other player's territory in its first entries
i32 index = 0                                                ; 0x41a24f
while index < city_center_count (signed)                     ; 0x41a251-0x41a254, 0x41a392-0x41a395
{
    i32 foreign_found = 0                                    ; 0x41a25a-0x41a25c
    ReachableTerritoriesSearch 0x422f48(u32[ebp - 0x70 + index * 4] city center, 100, 4 ground, player, 0x1000 << player)     # shift wraps ; 0x41a25f-0x41a272
    ReachableTerritoriesSearch 0x422f48(argument 2 target, range, 3 air, player, 0x1000)     # mask not shifted by the player ; 0x41a277-0x41a285
    best_cost = range + 1                                    ; 0x41a28a-0x41a28d
    best_site = 0                                            ; 0x41a28e-0x41a290
    i32 territory_number = 0                                 ; 0x41a293-0x41a295
    while territory_number <= sx16(i16[0x47fb68]) (signed)     # territory count ; 0x41a2f0-0x41a2f9
    {
        if sx8(i8[0x4f243e + territory_number * 0x6ce]) == -1     # territory records + 0x20 owner: unowned ; 0x41a297-0x41a2a6
        {
            if ((0x1000 << player) & u32[0x4f243a + territory_number * 0x6ce]) != 0     # territory records + 0x1c flags; shift wraps ; 0x41a2a8-0x41a2be
            {
                if best_cost > sx16(i16[0x4f2a80 + territory_number * 0x6ce + player * 2]) (signed)     # territory records + 0x662 route cost ; 0x41a2c0-0x41a2d3
                {
                    best_site = 0x4f241e + territory_number * 0x6ce     # the territory record ; 0x41a2d5-0x41a2e1
                    best_cost = sx16(i16[best_site + 0x662 + player * 2]) ; 0x41a2e4-0x41a2e7
                }
            }
        }
        territory_number = territory_number + 1              ; 0x41a2ef
    }
    if best_site != 0                                        ; 0x41a2fb-0x41a2ff
    {
        ReachableTerritoriesSearch 0x422f48(best_site, 100, 4 ground, player, 0x1000 << player)     # shift wraps ; 0x41a305-0x41a317
        RouteStepTowardDestination 0x422c72(u32[ebp - 0x70 + index * 4] city center, argument 2 target, player, 1, 1, 24, 0x4b6820) ; 0x41a31c-0x41a32f
        if u32[0x4b6820] != 0     # route list, first entry     ; 0x41a334-0x41a33b
        {
            # last = the index of the last entry before the 0 that ends the list; the test starts at entry 2
            i32 last = 1                                     ; 0x41a33d-0x41a342
            while u32[0x4b6824 + last * 4] != 0     # route list entry last + 1 ; 0x41a345-0x41a34d
            {
                last = last + 1                              ; 0x41a344
            }
            i32 entry = 0                                    ; 0x41a34f-0x41a351
            while entry < last - (range - 1) (signed)        ; 0x41a37a-0x41a384
            {
                i32 owner = sx8(i8[u32[0x4b6820 + entry * 4] + 0x20])     # the entry's territory owner, read twice; a closing 0 in entry 1 is read as an address: access violation ; 0x41a353-0x41a35a, 0x41a362-0x41a369
                if player != owner and owner != -1           ; 0x41a35e-0x41a360, 0x41a36d-0x41a36e
                {
                    foreign_found = 1                        ; 0x41a370
                    break                                    ; 0x41a377
                }
                entry = entry + 1                            ; 0x41a379
            }
            if foreign_found == 0                            ; 0x41a386-0x41a38a
            {
                return best_site                             ; 0x41a38c-0x41a38f
            }
        }
    }
    index = index + 1                                        ; 0x41a391
}
return 0                                                     ; 0x41a39b
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x41a39d-0x41a3a3
```
