# 0x42a312 TerritoryProductionBarsApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42a312 |
| Name | TerritoryProductionBarsApply |
| Range | 0x42a312-0x42a92f 1565 sha256:6923bec46a4ff2cb9d35a0083f5a6a3af09a8e645a0fabe1b11bd4bc8fa02779 |
| System | 4 |
| File | 04_economy/0x42a312_TerritoryProductionBarsApply.md |
| Status | written |
| Build order | 14 |
| Tracker | 946 |
| Rules | Formulas 2; 31; F23.5; Appendix Save file layout + W4; F33.13; F33.15 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record with an owner); apply:u32@[ebp+0xc] (not 0 = the turn's production: pays in and runs construction, upgrade, units and art; 0 = forecast only); pass:u32@[ebp+0x10] (1 = every bar but steel and triidium, 2 = the steel and triidium bars) |
| Returns | none (eax is left as the last step left it; no caller reads it) |
| Reads | territory + 0x20 (i8 owner), + 0x154 + 32 x square (ptr building anchored on square 0 to 35), + 0x4a (i32 iron stock), + 0x52 (i32 endurium stock); building + 0x2 (u8 flags: 0x4 switched on, 0x2 all materials in, 0x40 finished before), + 0x4 (i8 type), + 0x7 (i8 anchor square), + 0x14 (i16 labor left), + 0x16 (i16 upgrade progress), + 0x1e (5 x i8 bar kinds), + 0x1f (u8 kind of bar 1); player + 0x1 (i8 player type); 0x4ed50c:player records of 0x25e bytes, slots 0 to 6 (the address is used as a number); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4979a4:ptr building table name text (40-byte records, by building type); 0x4979ad:i8 building table byte 9 size; 0x4979cc:ptr building table name text of the next type (record + 0x28); 0x4979d5:i8 building table size of the next type (record + 0x31); 0x499c20:u32 tutorial runs; 0x4ed500:u32 turn number; 0x4dd920:i32 local player; 0x4a1068:ptr race name texts (one per race) |
| Writes | apply not 0, pass 1: building + 0x14 (u16 labor left), + 0x16 (u16 upgrade progress), + 0x4 (u8 type, + 1 on an upgrade), + 0x7 (u8 anchor square, on an upgrade from 2 x 2 to one square), + 0x19 (5 x u8 bar shares), + 0x2 (u16 flags, bit 0x40 set at the first finish); apply not 0: player + 0xc (i32 treasury), + 0x3c (u16 research points), territory + 0x3a + 4 x resource (i32 stocks of resources 1 to 10; in pass 2 iron + 0x4a, steel + 0x4e, endurium + 0x52, triidium + 0x56); apply 0: territory + 0x69c + 4 x resource (i32 forecast of resources 1 to 10, added to); pass 1 whatever apply: territory + 0x2a (u16 trade), + 0x2c (u16 culture), + 0x2e (u16 research); through the callees: building + 0x18 workers and territory + 0x27 morale (0x4281d3), building + 0x1e bar kinds and + 0x19 shares (0x429ad6, 0x428559), the square records and road links of the territory (0x428bea, 0x429057, 0x448edc), the unit queue and new units (0x4298d5), the stocks and the treasury of a shipment (0x4440a0), the message log (0x437021) |
| Random | second generator xN @0x42a497 loop |
| Calls | 0x4281d3 TerritoryWorkersAssignAutomatically; 0x45f34c; 0x429d62 BarOutputsOfBuilding; 0x440678 RandomBelowLimit; 0x437021 EventMessagePost; 0x42864f UpgradeLaborOfBuilding; 0x428bea BuildingFootprintClear; 0x42a21d BestSquareForUpgradedBuilding; 0x429057 BuildingFootprintMark; 0x448edc SettlementRoadsRebuild; 0x429ad6 BuildingBarKindsSet; 0x428559 BuildingBarSharesReset; 0x4298d5 UnitQueueBuildUnits; 0x4440a0 MaterialCollectByShipping |
| Called by | 0x418f43 LaborMinisterBuildingsStaff; 0x42a92f ProductionPassOfAllTerritories; 0x43f3b8 ColonySummaryAddTerritory |
| Data | buildings.csv; races.csv |
| Tests | T3-0x42a312-01 |

## What it does

Applies one production pass to one territory (spec F23.5 .207058, Formulas 31): after the automatic worker assignment 0x4281d3 it walks squares 0 to 35 and, for each switched-on building with all its materials, works out the five bar outputs once (0x429d62) and handles bars 0 to 4 by their kind. Pass 1 sums food, energy, wood, iron, endurium, electronic parts, anti-matter pods, trade, culture and research (each output taken as its low 16 bits, sign-extended) and, only when apply is not 0, rolls art (one draw below 100 per art bar, compared unsigned with the whole output; message 49 and one art object on a pass), lowers a site's labor left (16-bit, floor 0; in the tutorial's turn 1 the local player's sites finish at once) and on 0 resets its bars and posts message 50, 51, 53 or 54, adds upgrade labor (16-bit) and on reaching 3 x the labor difference turns the building into the next type (a 2 x 2 building whose next type has size 1 is moved to its best square; message 58; roads rebuilt), and spends unit output on the queue (0x4298d5). Pass 2 sums the steel and triidium bars as 32-bit numbers. Then with apply 0 the low 16 bits of every sum are added to the forecast (+ 0x69c; steel and triidium taken off iron and endurium with no stock test); with apply not 0 trade goes to the treasury (32 bits), research to player + 0x3c (16 bits, wraps), the sums to the stocks, and in pass 2 missing iron and endurium are shipped in (0x4440a0), the conversion is cut to the stock and moved as its low 16 bits, sign-extended. Pass 1 always stores trade, culture and research as 16-bit numbers in territory + 0x2a, + 0x2c, + 0x2e.

## How it is used

The production step 0x42a92f calls it for every owned territory with apply 1, pass 1 (L-4) and pass 2 (L-9). The colony summary 0x43f3b8 calls it with (territory, 0, 1) and then (territory, 0, 2) (0x43f43b, 0x43f445) and the Labor minister 0x418f43 with (territory, 0, 1) (0x4190c9, 0x41912d), so these forecasts draw nothing and change only the workers, the forecast and the three pass 1 records. Draw order: the routine's own draw is RandomBelowLimit 0x440678(100) at 0x42a497 (one draw of the second generator), made only when apply is not 0 and the pass is 1, once for every bar of kind 8 it reaches, squares 0 to 35 and within a building bars 0 to 4; a building finished at bar 0 in this call has its later bars read with their new kinds, so its art bar draws too. The callees draw nothing here: 0x4281d3, 0x429d62, 0x42864f, 0x428bea, 0x42a21d, 0x429057, 0x448edc, 0x429ad6, 0x428559, 0x4298d5 and 0x4440a0 have no draw; EventMessagePost 0x437021 draws nothing itself, and a computer colony's message reaction (0x4153dd, 0x415138, first generator, host only) has no draw for messages 49, 50, 51 and 58 posted here or 52, 55, 56 and 57 posted by 0x4298d5, while messages 53 and 54 go to the local player, who gets the log and no reaction.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x60; push ebx; push esi; push edi ; 0x42a312-0x42a31a
# argument 2: the apply flag (0 = forecast only, not 0 = the turn's production); argument 3: the pass (1 or 2)
ptr territory = argument 1     # territory record                ; 0x42a31b
ptr player = 0x4ed50c + sx8(i8[territory + 0x20]) * 0x25e     # the owner's player record (606-byte records); product signed, lower 32 bits kept ; 0x42a31e-0x42a32e
TerritoryWorkersAssignAutomatically 0x4281d3(territory)     # always first, in both passes and in a forecast ; 0x42a331-0x42a334
call 0x45f34c(address of resource_sums, 0, 0x2c)     # C runtime memset, cdecl: i32 resource_sums[0..10] at [ebp - 0x4c] all 0; entry r is the sum for resource r (1 food, 2 energy, 3 wood, 4 iron, 6 endurium, 8 electronic parts, 9 anti-matter pods, 10 art objects; 0, 5 and 7 stay 0) ; 0x42a339-0x42a346
i32 trade_sum = 0     # [ebp - 0x10]                             ; 0x42a349-0x42a34b
i32 culture_sum = 0     # [ebp - 0xc]                            ; 0x42a34e
i32 research_sum = 0     # [ebp - 0x8]                           ; 0x42a351
i32 triidium_sum = 0     # [ebp - 0x18]                          ; 0x42a354-0x42a356
i32 steel_sum = 0     # [ebp - 0x14]                             ; 0x42a359
i32 square = 0     # square 0 to 35 of the settlement grid       ; 0x42a35c
while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42a7c8-0x42a7cb
    ptr building = ptr[territory + 0x154 + square * 32]     # building anchored on the square (square record + 0x14) ; 0x42a35e-0x42a366
    if building != 0 and u8[building + 0x4] != 0 and (u8[building + 0x2] & 4) != 0 and (u8[building + 0x2] & 2) != 0     # a building of a type, switched on, all materials in; else on to the next square ; 0x42a36d-0x42a38d
        BarOutputsOfBuilding 0x429d62(player, territory, square, address of outputs, 0)     # i32 outputs[0..4] at [ebp - 0x60]: the actual output of each bar, worked out once per building before any bar is applied ; 0x42a393-0x42a3a0
        i32 bar = 0                                              ; 0x42a3a5
        while bar < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42a7be-0x42a7c1
            i32 kind = sx8(i8[building + 0x1e + bar])     # bar kind, read anew for every bar (case 2 can change the kinds of the later bars) ; 0x42a3a7
            if kind <= 17 (unsigned)     # a kind above 17, or a negative one, does nothing ; 0x42a3ac-0x42a3af
                switch kind     # jump table 0x42a3bc, 18 entries; cases checked against d.sh func ; 0x42a3b5
                case 0, 1: nothing     # the table sends both straight to the end of the bar; the jump just after the table (0x42a404) is reached by no case ; 0x42a3b5
                case 4: if argument 3 == 1, resource_sums[6] = resource_sums[6] + sx16(trunc16(outputs[bar]))     # endurium, pass 1; the low 16 bits of the output, sign-extended, added as 32 bits ; 0x42a409-0x42a41b
                case 3: if argument 3 == 1, resource_sums[4] = resource_sums[4] + sx16(trunc16(outputs[bar]))     # iron, pass 1 ; 0x42a420-0x42a432
                case 12: if argument 3 == 1, resource_sums[1] = resource_sums[1] + sx16(trunc16(outputs[bar]))     # food, pass 1 ; 0x42a437-0x42a449
                case 13: if argument 3 == 1, resource_sums[3] = resource_sums[3] + sx16(trunc16(outputs[bar]))     # wood, pass 1 ; 0x42a44e-0x42a460
                case 15: if argument 3 == 1, resource_sums[2] = resource_sums[2] + sx16(trunc16(outputs[bar]))     # energy, pass 1 ; 0x42a465-0x42a477
                case 8: if argument 2 != 0 and argument 3 == 1     # art: only when applying (argument 2 not 0) in pass 1 ; 0x42a47c-0x42a48a
                        i32 roll = RandomBelowLimit 0x440678(100, 0x478533)     # 0 to 99; the second argument is the text 'Art', never read; the routine's only draw ; 0x42a490-0x42a497
                        if roll < outputs[bar] (unsigned, all 32 bits of the output)     # chance % = the art output; an output of 0 never passes, 100 or more (or a negative one) always passes ; 0x42a49c-0x42a4a0
                            resource_sums[10] = resource_sums[10] + 1     # one art object ; 0x42a4a6
                            EventMessagePost 0x437021(sx8(i8[territory + 0x20]), 0x31, territory, 0, 0, 0)     # message 49 to the owner; then the end of the bar ; 0x42a4a9-0x42a4c1
                        end
                    end
                case 6: if argument 3 == 1, resource_sums[8] = resource_sums[8] + sx16(trunc16(outputs[bar]))     # electronic parts, pass 1 ; 0x42a4c6-0x42a4d8
                case 16: if argument 3 == 1, resource_sums[9] = resource_sums[9] + sx16(trunc16(outputs[bar]))     # anti-matter pods, pass 1 ; 0x42a4dd-0x42a4ef
                case 17: if argument 2 != 0 and argument 3 == 1     # upgrade: only when applying in pass 1 ; 0x42a4f4-0x42a502
                        if UpgradeLaborOfBuilding 0x42864f(building) != -1     # -1: the building cannot upgrade ; 0x42a508-0x42a50f
                            u16[building + 0x16] = trunc16(u16[building + 0x16] + trunc16(outputs[bar]))     # upgrade progress; 16-bit add, wraps ; 0x42a515-0x42a51a
                            if UpgradeLaborOfBuilding 0x42864f(building) <= sx16(i16[building + 0x16]) (signed)     # the labor needed is reached; asked a second time ; 0x42a51e-0x42a52a
                                if sx8(i8[0x4979ad + sx8(i8[building + 0x4]) * 40]) == 2 and sx8(i8[0x4979d5 + sx8(i8[building + 0x4]) * 40]) == 1     # building table size of this type is 2 and of the next type (the next record's byte 9) is 1 ; 0x42a530-0x42a554
                                    i32 column = sx8(i8[building + 0x7]) % 6     # anchor square; signed division, the remainder kept (it takes the sign of the dividend) ; 0x42a556-0x42a562
                                    i32 row = sx8(i8[building + 0x7]) / 6     # the same division again, the quotient kept (rounds toward zero); column saved on the stack meanwhile ; 0x42a564-0x42a571
                                    BuildingFootprintClear 0x428bea(territory, column, row, 2)     # the old 2 x 2 footprint ; 0x42a572-0x42a579
                                    u8[building + 0x7] = trunc8(BestSquareForUpgradedBuilding 0x42a21d(territory, building))     # the one square the building keeps ; 0x42a57e-0x42a587
                                    BuildingFootprintMark 0x429057(territory, building, sx8(i8[building + 0x7]), 1)     # the building is now held by that square's slot; when it is the right square (anchor + 1) this square loop reaches the building a second time ; 0x42a58a-0x42a595
                                end
                                EventMessagePost 0x437021(sx8(i8[territory + 0x20]), 0x3a, ptr[0x4979a4 + sx8(i8[building + 0x4]) * 40], territory, ptr[0x4979cc + sx8(i8[building + 0x4]) * 40], 0)     # message 58 to the owner: this type's name text, the territory, the next type's name text (the next record's first field) ; 0x42a59a-0x42a5c5
                                u8[building + 0x4] = trunc8(u8[building + 0x4] + 1)     # the building becomes the next type ; 0x42a5ca
                                u16[building + 0x16] = 0     # upgrade progress; what was above the labor needed is dropped ; 0x42a5cd
                                u8[building + 0x19] = 0     # share of bar 0 (the Upgrade bar); the bar kinds + 0x1e and the other shares are left as they are ; 0x42a5d3
                                SettlementRoadsRebuild 0x448edc(territory)     # then the end of the bar ; 0x42a5d7-0x42a5df
                            end
                        end
                    end
                case 2: if argument 2 != 0 and argument 3 == 1     # construction: only when applying in pass 1 ; 0x42a5e4-0x42a5f2
                        if u32[0x499c20] != 0 and u32[0x4ed500] == 1 and sx8(i8[territory + 0x20]) == i32[0x4dd920]     # the tutorial runs, turn 1, the owner is the local player ; 0x42a5f8-0x42a617
                            u16[building + 0x14] = 0     # labor left: finished at once ; 0x42a619-0x42a61f
                        else
                            u16[building + 0x14] = trunc16(u16[building + 0x14] - trunc16(outputs[bar]))     # labor left; 16-bit subtraction, wraps ; 0x42a621-0x42a626
                            i32 floor = 0     # [ebp - 0x1c]             ; 0x42a62a-0x42a62c
                            i32 labor_left = sx16(i16[building + 0x14])     # [ebp - 0x20] ; 0x42a62f-0x42a633
                            u16[building + 0x14] = trunc16(labor_left > floor (signed) ? labor_left : floor)     # the larger of the two, picked by address; a negative labor left becomes 0 ; 0x42a636-0x42a649
                        end
                        if u16[building + 0x14] == 0     # finished (or repaired) ; 0x42a64d-0x42a652
                            BuildingBarKindsSet 0x429ad6(player, building)     # the bar kinds + 0x1e become the finished building's; the bar loop goes on with these new kinds and the outputs worked out before (0 for bars 1 to 4 of a site) ; 0x42a658-0x42a65c
                            if sx8(i8[player + 0x1]) >= 3 (signed)     # player type: a computer colony ; 0x42a661-0x42a66b
                                call 0x45f34c(building + 0x19, 0, 5)     # C runtime memset, cdecl: the five bar shares to 0 ; 0x42a66d-0x42a67a
                                if u8[building + 0x1f] == 0     # bar 1 has no kind ; 0x42a67d-0x42a681
                                    u8[building + 0x19] = 100     # share of bar 0 ; 0x42a683-0x42a687
                                else
                                    u8[building + 0x1a] = 100     # share of bar 1 ; 0x42a689-0x42a68d
                                end
                            else
                                BuildingBarSharesReset 0x428559(building)     # a human colony ; 0x42a68f-0x42a690
                            end
                            if sx8(i8[building + 0x4]) == 0x21     # a City Center (type 33) ; 0x42a695-0x42a69c
                                if sx8(i8[territory + 0x20]) == i32[0x4dd920]     # the owner is the local player ; 0x42a69e-0x42a6ab
                                    EventMessagePost 0x437021(i32[0x4dd920], 0x36, territory, 0, 0, 0)     # message 54 to the local player ; 0x42a6ad-0x42a6c3
                                else
                                    EventMessagePost 0x437021(i32[0x4dd920], 0x35, ptr[0x4a1068 + sx8(i8[0x4ed50e + sx8(i8[territory + 0x20]) * 0x25e]) * 4], 0, 0, 0)     # message 53 to the local player, with the name text of the owner's race (player record + 2); the index is computed as owner * 0x12f * 2 ; 0x42a6c8-0x42a6f7
                                end
                            else
                                if (u8[building + 0x2] & 0x40) == 0     # never finished before ; 0x42a6fc-0x42a700
                                    EventMessagePost 0x437021(sx8(i8[territory + 0x20]), 0x32, ptr[0x4979a4 + sx8(i8[building + 0x4]) * 40], territory, 0, 0)     # message 50 to the owner: the type's name text, the territory ; 0x42a702-0x42a721
                                    u16[building + 0x2] = u16[building + 0x2] | 0x40     # 16-bit or; then the end of the bar ; 0x42a726-0x42a72b
                                else
                                    EventMessagePost 0x437021(sx8(i8[territory + 0x20]), 0x33, ptr[0x4979a4 + sx8(i8[building + 0x4]) * 40], territory, 0, 0)     # message 51 to the owner: a damaged building finished again ; 0x42a730-0x42a754
                                end
                            end
                        end
                    end
                case 11: if argument 2 != 0 and argument 3 == 1     # units: only when applying in pass 1 ; 0x42a756-0x42a760
                        UnitQueueBuildUnits 0x4298d5(territory, building, outputs[bar])     # all 32 bits of the output ; 0x42a762-0x42a76f
                    end
                case 5: if argument 3 == 1, research_sum = research_sum + sx16(trunc16(outputs[bar]))     # research, pass 1 ; 0x42a771-0x42a77f
                case 7: if argument 3 == 1, culture_sum = culture_sum + sx16(trunc16(outputs[bar]))     # culture, pass 1 ; 0x42a781-0x42a78f
                case 14: if argument 3 == 1, trade_sum = trade_sum + sx16(trunc16(outputs[bar]))     # trade, pass 1 ; 0x42a791-0x42a79f
                case 9: if argument 3 == 2, steel_sum = steel_sum + outputs[bar]     # steel, pass 2; all 32 bits of the output ; 0x42a7a1-0x42a7ae
                case 10: if argument 3 == 2, triidium_sum = triidium_sum + outputs[bar]     # triidium, pass 2; all 32 bits of the output ; 0x42a7b0-0x42a7ba
                end
            end
            bar = bar + 1     # the end of the bar: every case comes here ; 0x42a7bd
        end
    end
    square = square + 1                                          ; 0x42a7c7
end
if argument 2 == 0     # forecast: nothing is paid in, the sums go to the territory's forecast ; 0x42a7d1-0x42a7d5
    i32 resource = 1                                             ; 0x42a7d7
    while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42a7ec-0x42a7ef
        i32[territory + 0x69c + resource * 4] = i32[territory + 0x69c + resource * 4] + sx16(trunc16(resource_sums[resource]))     # forecast of resources 1 to 10; the low 16 bits of the sum, sign-extended ; 0x42a7dc-0x42a7e4
        resource = resource + 1                                  ; 0x42a7eb
    end
    i32[territory + 0x6ac] = i32[territory + 0x6ac] - sx16(trunc16(steel_sum))     # forecast of iron (resource 4); no test of the stock, nothing shipped ; 0x42a7f1-0x42a7f8
    i32[territory + 0x6b0] = i32[territory + 0x6b0] + sx16(trunc16(steel_sum))     # forecast of steel (resource 5) ; 0x42a7fe-0x42a805
    i32[territory + 0x6b4] = i32[territory + 0x6b4] - sx16(trunc16(triidium_sum))     # forecast of endurium (resource 6) ; 0x42a80b-0x42a812
    i32[territory + 0x6b8] = i32[territory + 0x6b8] + sx16(trunc16(triidium_sum))     # forecast of triidium (resource 7); then on to the pass 1 records ; 0x42a818-0x42a825
else
    i32[player + 0xc] = i32[player + 0xc] + trade_sum     # treasury; all 32 bits ; 0x42a82a-0x42a830
    u16[player + 0x3c] = trunc16(u16[player + 0x3c] + trunc16(research_sum))     # the colony's research points; 16-bit add, wraps ; 0x42a833-0x42a83a
    i32 resource = 1                                             ; 0x42a83e
    while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42a850-0x42a853
        i32[territory + 0x3a + resource * 4] = i32[territory + 0x3a + resource * 4] + sx16(trunc16(resource_sums[resource]))     # stock of resources 1 to 10; the low 16 bits of the sum, sign-extended ; 0x42a843-0x42a84b
        resource = resource + 1                                  ; 0x42a84f
    end
    if argument 3 == 2     # pass 2: steel and triidium         ; 0x42a855-0x42a859
        if i32[territory + 0x4a] < steel_sum (signed)     # iron stock short ; 0x42a85f-0x42a868
            MaterialCollectByShipping 0x4440a0(territory, 4, steel_sum - i32[territory + 0x4a], 1)     # ship in the missing iron and pay; the result is not read ; 0x42a86a-0x42a87b
        end
        if i32[territory + 0x52] < triidium_sum (signed)     # endurium stock short ; 0x42a880-0x42a889
            MaterialCollectByShipping 0x4440a0(territory, 6, triidium_sum - i32[territory + 0x52], 1)     # ship in the missing endurium and pay; the result is not read ; 0x42a88b-0x42a89c
        end
        steel_sum = i32[territory + 0x4a] > steel_sum (signed) ? steel_sum : i32[territory + 0x4a]     # the smaller of the iron stock and the sum, picked by address; all 32 bits ; 0x42a8a1-0x42a8b9
        triidium_sum = i32[territory + 0x52] > triidium_sum (signed) ? triidium_sum : i32[territory + 0x52]     # the smaller of the endurium stock and the sum ; 0x42a8bc-0x42a8d4
        i32[territory + 0x4a] = i32[territory + 0x4a] - sx16(trunc16(steel_sum))     # iron stock; the low 16 bits of the amount, sign-extended ; 0x42a8d7-0x42a8de
        i32[territory + 0x4e] = i32[territory + 0x4e] + sx16(trunc16(steel_sum))     # steel stock ; 0x42a8e1-0x42a8e8
        i32[territory + 0x52] = i32[territory + 0x52] - sx16(trunc16(triidium_sum))     # endurium stock ; 0x42a8eb-0x42a8f2
        i32[territory + 0x56] = i32[territory + 0x56] + sx16(trunc16(triidium_sum))     # triidium stock ; 0x42a8f5-0x42a8fc
    end
end
if argument 3 == 1     # pass 1, in a forecast too: this turn's records ; 0x42a8ff-0x42a903
    u16[territory + 0x2a] = trunc16(trade_sum)     # trade       ; 0x42a905-0x42a90c
    u16[territory + 0x2c] = trunc16(culture_sum)     # culture   ; 0x42a910-0x42a917
    u16[territory + 0x2e] = trunc16(research_sum)     # research ; 0x42a91b-0x42a922
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x42a926-0x42a92c
```
