# 0x42879b IdleColonistsPutToWork
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42879b |
| Name | IdleColonistsPutToWork |
| Range | 0x42879b-0x4289b2 535 sha256:8de3424dbb2296a1102502357c06a1c051e997c0408e0c170a4507f65d0b9b81 |
| System | 6 |
| File | 06_buildings/0x42879b_IdleColonistsPutToWork.md |
| Status | written |
| Build order | 2 |
| Tracker | 911 |
| Rules | B13 |
| Arguments | stdcall ret 0x14; territory:ptr@[ebp+8] (territory record); count:i32@[ebp+0xc] (how many idle colonists to put to work, -1 for all; kept as the running count); building:ptr@[ebp+0x10] (the building to staff, 0 for none); fill_passes:u32@[ebp+0x14] (not 0: pass 3 runs, and pass 2 when marked_pass is not 0 too); marked_pass:u32@[ebp+0x18] (not 0 together with fill_passes: pass 2 runs) |
| Returns | none |
| Reads | territory+0x154:ptr building on each of the 36 squares (32-byte square records, 0 for none); building+0x5:i8 family; building+0x12:u16 marked for pass 2; building+0x14:i16 labor left; building+0x18:i8 workers |
| Writes | none (the workers change through 0x4281d3 and 0x4286cd) |
| Random | none |
| Calls | 0x4281d3 TerritoryWorkersAssignAutomatically; 0x42868d IdleWorkersInTerritory; 0x4280c8 WorkerLimitOfBuilding; 0x4286cd MoveIdleWorkerToBuilding |
| Called by | 0x4227a4 UnitDisband; 0x429329 BuildingStart; 0x4294c2 AutomaticBuildingPlace; 0x43f847 PopulationGrowthOfAllTerritories; 0x445a07 ReceivePutIdleColonistsToWork; 0x445a88 SendPutIdleColonistsToWork |
| Data | buildings.csv |
| Tests |  |

## What it does

Runs the territory's automatic assignment (0x4281d3), then puts up to count idle colonists (workers in finished housing, 0x42868d; -1 means all) to work, each through 0x4286cd, which moves one worker from the first housing that has workers to a building below its worker limit. With a chosen building it asks min(count, labor left, worker limit) moves for a site, none for a finished building of family 13 or more, and count moves for any other finished building; with no building, pass 1 gives each site in grid order min(labor left - workers, count, worker limit) moves, then pass 2 (arguments 4 and 5 set) one move per round to each marked non-housing building below its limit, and pass 3 (argument 4 set) one per round to each building of families 1 to 12 below its limit, each pass repeating until a round changes count by nothing or count reaches 0. Count is lowered by the moves asked, not by the moves that happened.

## How it is used

Command 31 (computer players only): the sender 0x445a88 applies it at once with fill_passes = marked_pass = 1, the receiver 0x445a07 takes them from message bits 0x4000 and 0x8000. All other callers pass 0, 0: a disbanded Colonizer (0x4227a4, count 1, no building), starting a building (0x429329, count -1 and the new site, human colonies only), automatic placement (0x4294c2, count -1 and the new site), population growth (0x43f847, no building; the count is the new population / 100 less the old population + 100, so it is above 0 only for a colony of 100 colonists or fewer, 0x43f94f-0x43f96b).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx; push esi; push edi ; 0x42879b-0x4287a3
ptr chosen = argument 3     # the building to staff, or 0 for none ; 0x4287a4
ptr territory = argument 1                                       ; 0x4287a7
call 0x4281d3(territory)     # automatic assignment first        ; 0x4287aa-0x4287ab
i32 idle = call 0x42868d(territory)     # workers in finished housing ; 0x4287b0-0x4287b1
i32 count = argument 2     # how many to put to work; -1 means all ; 0x4287b6
if count == -1 or idle < count (signed), count = idle            ; 0x4287b6-0x4287c1
if chosen != 0                                                   ; 0x4287c4-0x4287c6
    if u16[chosen + 0x14] != 0     # labor left: a construction site ; 0x4287c8-0x4287cd
        i32 labor_left = sx16(i16[chosen + 0x14])                ; 0x4287cf-0x4287d3
        if count >= labor_left (signed), count = labor_left      ; 0x4287d6-0x4287e8
        i32 limit = call 0x4280c8(chosen)     # worker limit     ; 0x4287eb-0x4287f1
        if count >= limit (signed), count = limit     # then jumps over the else branch ; 0x4287f4-0x428809
    else
        if sx8(i8[chosen + 0x5]) >= 13 (signed), count = 0     # finished housing (family 13) or defense (family 14) ; 0x42880b-0x428816
    end
    i32 moved = 0                                                ; 0x428819
    while moved < count (signed)     # tested before the body    ; 0x42881b-0x42881e, 0x42882c-0x42882f
        call 0x4286cd(territory, chosen)     # one worker from housing; its result is not used ; 0x428824-0x428826
        moved = moved + 1                                        ; 0x42882b
    end
    return     # jumps to the frame exit                         ; 0x428831
end
# pass 1: every site, in grid order, gets what its labor left still needs
i32 slot = 0                                                     ; 0x428836
while slot < 36 (signed) and count != 0     # tested before the body ; 0x428838, 0x4288bf-0x4288c8
    ptr building = u32[territory + 0x154 + slot * 32]     # the building on square slot (shift by 5 wraps) ; 0x42883d-0x428842
    if building != 0 and sx8(i8[building + 0x18]) < sx16(i16[building + 0x14]) (signed)     # workers below labor left ; 0x428849-0x428857
        i32 need = sx16(i16[building + 0x14]) - sx8(i8[building + 0x18]) ; 0x428859-0x428866
        if need >= count (signed), need = count                  ; 0x428869-0x428878
        limit = call 0x4280c8(building)                          ; 0x42887b-0x428881
        if need >= limit (signed), need = limit     # the limit itself, not the room left under it ; 0x428884-0x428896
        i32 asked = 0                                            ; 0x428899-0x42889b
        while asked < need (signed)     # tested before the body ; 0x42889e-0x4288a4, 0x4288b0-0x4288b6
            call 0x4286cd(territory, building)     # its result is not used ; 0x4288a6-0x4288a8
            asked = asked + 1                                    ; 0x4288ad
        end
        count = count - need     # by the number asked, whether or not each move happened ; 0x4288b8-0x4288bb
    end
    slot = slot + 1                                              ; 0x4288be
end
# pass 2 (arguments 4 and 5 both set): one worker per round to each marked non-housing building below its limit
if argument 4 != 0 and argument 5 != 0 and count > 0 (signed)    ; 0x4288ce-0x4288de
    marked_round: i32 count_before = count     # a round starts  ; 0x4288e0-0x4288e3
    slot = 0                                                     ; 0x4288e6
    while slot < 36 (signed) and count != 0     # tested before the body ; 0x4288e8, 0x428929-0x428932
        building = u32[territory + 0x154 + slot * 32]            ; 0x4288ea-0x4288ef
        if building != 0 and u8[building + 0x5] != 0 and sx8(i8[building + 0x5]) != 13     # a family, not housing ; 0x4288f6-0x428907
            if call 0x4280c8(building) > sx8(i8[building + 0x18]) (signed) and u16[building + 0x12] != 0     # below its limit and marked ; 0x428909-0x42891c
                call 0x4286cd(territory, building)     # its result is not used ; 0x42891e-0x428920
                count = count - 1                                ; 0x428925
            end
        end
        slot = slot + 1                                          ; 0x428928
    end
    if count != count_before and count > 0 (signed), go to marked_round     # until a round lowers count by none ; 0x428934-0x428940
end
# pass 3 (argument 4 set): one worker per round to each building of families 1 to 12 below its limit
if argument 4 != 0 and count > 0 (signed)                        ; 0x428942-0x42894c
    family_round: count_before = count     # a round starts      ; 0x42894e-0x428951
    slot = 0                                                     ; 0x428954
    while slot < 36 (signed) and count != 0     # tested before the body ; 0x428956, 0x428990-0x428999
        building = u32[territory + 0x154 + slot * 32]            ; 0x428958-0x42895d
        if building != 0 and u8[building + 0x5] != 0 and sx8(i8[building + 0x5]) < 13 (signed) ; 0x428964-0x428975
            if call 0x4280c8(building) > sx8(i8[building + 0x18]) (signed)     # below its limit ; 0x428977-0x428983
                call 0x4286cd(territory, building)     # its result is not used ; 0x428985-0x428987
                count = count - 1                                ; 0x42898c
            end
        end
        slot = slot + 1                                          ; 0x42898f
    end
    if count != count_before and count > 0 (signed), go to family_round ; 0x42899b-0x4289a7
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14 ; 0x4289a9-0x4289af
```
