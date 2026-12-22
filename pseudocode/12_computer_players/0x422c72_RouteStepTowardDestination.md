# 0x422c72 RouteStepTowardDestination
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x422c72 |
| Name | RouteStepTowardDestination |
| Range | 0x422c72-0x422f15 675 sha256:3b7ae8c10d10e19d6d72b4c80458dc55442bb1f87563decc3a4209edbe5bedcc |
| System | 12 |
| File | 12_computer_players/0x422c72_RouteStepTowardDestination.md |
| Status | written |
| Build order | 2 |
| Tracker | 774 |
| Rules | F33.15 |
| Arguments | stdcall ret 0x1c; destination:ptr@[ebp+8] (destination territory record); start:ptr@[ebp+0xc] (start territory record, where the unit stands); player:i32@[ebp+0x10] (player number 0 to 6); range:i32@[ebp+0x14] (the most route cost a step may have: the unit type's range byte 0x498550 from 0x412293, 1 from 0x41a076 and 0x41bccf); route_flag:u32@[ebp+0x18] (0 lets the destination itself be the step when it is within range, 1 never); unit_type:i32@[ebp+0x1c] (unit type 0 to 24); route_list:ptr@[ebp+0x20] (u32 list of territory record addresses to fill, 0 for none) |
| Returns | i32@eax the territory number (+0x1a) of the step: the destination in the direct case, else the territory where the walk stopped; -1 when there is no route |
| Reads | 0x47fb68:i16 territory count; 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c, by the player argument; 3 or more is a computer); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); territory + 0x1a (i16 territory number), + 0x1c (u32 flags, bit 0x1000 << player visited), + 0x1d (u8, bit 0 = flag 0x100), + 0x20 (i8 owner, -1 none), + 0x5c0 (7 u16 values of neighbor bits, bit b of value w = territory 16 x w + b), + 0x648 (u32 unit strength of the other players in the territory, 0 none), + 0x662 + 2 x player (i16 route cost of the player, from ReachableTerritoriesSearch 0x422f48) |
| Writes | territory + 0x1c:u32 flags, bit 0x1000 << player set on each territory the walk stands on (FlagBitsOfAllTerritoriesClear 0x4350f5 first clears it in all); route_list + 4 x n:u32 territory record addresses, ended by 0 |
| Random | none |
| Calls | 0x4350f5 FlagBitsOfAllTerritoriesClear; 0x422521 TerritoryHasRoomForUnitType |
| Called by | 0x412293 UnitMoveTowardDestination; 0x41a076 WarMinisterWarheadLaunchSiteFind; 0x41bccf ComputerPlayerAircraftRefuelSiteRequest |
| Data | none |
| Tests |  |

## What it does

Finds the one step a unit takes toward a destination (spec F33.15 .322764): it walks back from the destination over neighbors no farther from the start, scoring each (1 at the best route cost so far, 2 nearer, 4 room for the unit type, 8 unowned, 16 own; below 8 counts 0 except for unit type 3), takes the highest (the first on ties) as the next territory, and stops at the first chosen territory within range where the unit type has room; every new best is added to the route list. With route flag 0 and the destination within range the destination is the step at once, after one pass over its neighbors, and the list becomes the destination, then the start when it borders the destination or else the destination's best neighbor, then 0.

## How it is used

UnitMoveTowardDestination 0x412293 passes the unit type's range and the task force's route flag and reads the list to find the territory to enter; 0x41a076 and 0x41bccf pass range 1, flag 1, unit type 24 and the list 0x4b6820 after their own ReachableTerritoriesSearch 0x422f48 (range 100, mode 4), whose route costs this walk reads.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x28; push ebx; push esi; push edi ; 0x422c72-0x422c7a
u32 list_count = 0                                           ; 0x422c7b-0x422c7d
ptr destination = argument 1; ptr current = destination     # the walk starts at the destination ; 0x422c80-0x422c83
i32 direct = 0                                               ; 0x422c86-0x422c88
i32 start_borders_destination = 0                            ; 0x422c8b-0x422c8d
i32 player = argument 3; FlagBitsOfAllTerritoriesClear 0x4350f5(0x1000 << player)     # shift wraps; clears the walk's visit marks ; 0x422c90-0x422c9b
u32 route_flag = argument 5; i32 range = argument 4; if route_flag == 0 and sx16(i16[destination + 0x662 + player * 2]) <= range (signed) ; 0x422ca0-0x422cb7
    direct = 1     # the destination itself is the step       ; 0x422cb9
end
while direct == 0     # tested at the end of each pass; the first pass always runs ; 0x422e8b-0x422e8f
    u32[current + 0x1c] = u32[current + 0x1c] | (0x1000 << player)     # mark the current territory visited ; 0x422cc0-0x422ccd
    i32 current_cost = sx16(i16[current + 0x662 + player * 2])     # route cost from the start ; 0x422cd0-0x422cde
    i32 best_score = 0                                       ; 0x422ce1-0x422ce3
    i32 best_cost = current_cost                             ; 0x422ce6-0x422ce9
    ptr best = 0                                             ; 0x422cec-0x422cee
    i32 group = 0                                            ; 0x422cf1-0x422cf3
    while group < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x422e56-0x422e5a
        u16 bits = u16[current + 0x5c0 + group * 2]     # neighbor bits of territories 16 x group to 16 x group + 15 ; 0x422cf6-0x422cfc
        i32 bit = 0                                          ; 0x422d04
        while bits != 0 and bit < 16 (signed)     # tested first: the code jumps to the test ; 0x422d06, 0x422e45-0x422e4d
            if (bits & 1) != 0                               ; 0x422d0b-0x422d0e
                i32 number = group * 16 + bit                ; 0x422d14-0x422d1a
                if number <= sx16(i16[0x47fb68]) (signed)     # territory count ; 0x422d1c-0x422d25
                    ptr neighbor = 0x4f241e + number * 0x6ce     # territory record (signed multiply, lower 32 bits kept) ; 0x422d2b-0x422d31
                    ptr start = argument 2; if neighbor == start and direct != 0 ; 0x422d37-0x422d40
                        start_borders_destination = 1        ; 0x422d42
                    end
                    if neighbor != start and neighbor != destination and (u32[neighbor + 0x1c] & (0x1000 << player)) == 0 and (u8[neighbor + 0x1d] & 1) == 0     # not visited, no flag 0x100 ; 0x422d49-0x422d72
                        i32 cost = sx16(i16[neighbor + 0x662 + player * 2]) ; 0x422d78-0x422d7b
                        if cost <= current_cost (signed)     # no farther from the start than the current territory ; 0x422d83-0x422d86
                            i32 score = 0                    ; 0x422d8c-0x422d8e
                            if cost == best_cost, score = score | 1     # cost read again ; 0x422d91-0x422da1
                            if cost < best_cost (signed), score = score | 2     # cost read again ; 0x422da5-0x422db5
                            i32 unit_type = argument 6; if TerritoryHasRoomForUnitType 0x422521(neighbor, unit_type) != 0, score = score | 4 ; 0x422db9-0x422dc6
                            if sx8(i8[neighbor + 0x20]) == -1     # unowned ; 0x422dca-0x422dcf
                                if sx8(i8[0x4ed50d + player * 0x25e]) < 3 (signed) or u32[neighbor + 0x648] == 0     # player type below 3 (not a computer), else +0x648 must be 0 ; 0x422dd1-0x422dec
                                    score = score | 8        ; 0x422dee
                                end
                            end
                            if sx8(i8[neighbor + 0x20]) == player, score = score | 0x10     # own territory ; 0x422df2-0x422dfb
                            if unit_type != 3 and score < 8 (signed), score = 0     # unit type 3 Battle Trooper keeps a low score ; 0x422dff-0x422e0d
                            if score > best_score (signed)   ; 0x422e10-0x422e16
                                best_cost = cost     # cost read again ; 0x422e18-0x422e23
                                best_score = score           ; 0x422e26-0x422e29
                                best = neighbor             ; 0x422e2c
                                ptr route_list = argument 7; if route_list != 0 ; 0x422e2f-0x422e33
                                    u32[route_list + list_count * 4] = neighbor     # no bound on the list ; 0x422e35-0x422e3b
                                    list_count = list_count + 1 ; 0x422e3e
                                end
                            end
                        end
                    end
                end
            end
            bit = bit + 1                                    ; 0x422e41
            bits = trunc16(sx16(bits) >> 1)     # sar: rounds toward minus infinity, so bit 15 stays set and the bit < 16 test ends the loop ; 0x422e42
        end
        group = group + 1                                    ; 0x422e53
    end
    current = best                                           ; 0x422e60-0x422e63
    if best == start or best == 0, leave the loop     # best is never start: the start is skipped above ; 0x422e66-0x422e72
    if best_cost <= range (signed) and TerritoryHasRoomForUnitType 0x422521(best, unit_type) != 0, leave the loop     # the step is found ; 0x422e74-0x422e89
end
if direct != 0                                               ; 0x422e95-0x422e99
    if route_list != 0                                       ; 0x422e9b-0x422e9f
        u32[route_list] = destination                        ; 0x422ea1-0x422ea7
        if start_borders_destination != 0                    ; 0x422ea9-0x422ead
            u32[route_list + 4] = start                      ; 0x422eaf-0x422eb5
            u32[route_list + 8] = 0                          ; 0x422eb8-0x422ec0
        else
            u32[route_list + 4] = best     # the destination's best neighbor, 0 when none ; 0x422ec2-0x422ec8
            u32[route_list + 8] = 0                          ; 0x422ecb-0x422ed0
        end
    end
    return sx16(i16[destination + 0x1a])     # the destination's territory number ; 0x422ed3-0x422eda
end
if best == 0     # no candidate: no route                     ; 0x422edc-0x422ee0
    if route_list != 0, u32[route_list] = 0                  ; 0x422ee2-0x422eed
    return -1                                                ; 0x422eef-0x422ef2
end
if route_list != 0, u32[route_list + list_count * 4] = 0     # ends the list ; 0x422ef4-0x422f02
return sx16(i16[current + 0x1a])     # the step's territory number ; 0x422f05-0x422f08
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x1c ; 0x422f0c-0x422f12
```
