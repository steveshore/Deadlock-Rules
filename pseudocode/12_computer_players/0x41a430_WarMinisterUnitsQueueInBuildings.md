# 0x41a430 WarMinisterUnitsQueueInBuildings
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41a430 |
| Name | WarMinisterUnitsQueueInBuildings |
| Range | 0x41a430-0x41abde 1966 sha256:86fb0059714848dbea874bc800e210df2a675b92e4b915eb81f135829e29f174 |
| System | 12 |
| File | 12_computer_players/0x41a430_WarMinisterUnitsQueueInBuildings.md |
| Status | written |
| Build order | 25 |
| Tracker | 618 |
| Rules | F33.15 + B5; B8 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the War minister's slot in the player record, player + 0x5a + 0x56 x slot) |
| Returns | none (eax is left as the last call or instruction left it) |
| Reads | 0x521e3e:building records, 1,000 of 0x114 bytes (the address is used as a number, the walk starts at record 0); 0x56545e:end of the building records (the address is used as a number, the loop end); building + 0x5 (i8 family: 4 Factory, 7 Shipyard, 8 Airport, 9 City Center, 10 Missile Base), + 0x8 (i16 territory number), + 0xe (i8 owning minister, 1 War), + 0x14 (u16 labor left, 0 when finished), + 0x23 + place (i8 queued unit type, places 0 to 3), + 0x2 (u16 flags value); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number): territory + 0x20 (i8 owner), + 0x22 (i8 continent), + 0x5d4 (u32 continents across its seas); 0x4b8f84:u32 continent records + 0xc continents two steps away, not itself (0x14e bytes per continent from 0x4b8f78); 0x49854b:i8 unit table byte 11 class (rows of 24 bytes from 0x498540); 0x4b59ee:i16, 0x4b59f0:i16, 0x4b59f2:i16, 0x4b59f4:i16, 0x4b59f6:i16, 0x4b59f8:i16, 0x4b59fa:i16, 0x4b59fc:i16 War minister's unit needs classes 1 to 8 (needs 0x4b59ec + 22 x continent + 2 x class); 0x4b5cbe:i16 War minister's unit need of row 32 (the whole colony) class 9 (warhead); 0x4b5d72:i16 War minister's units on order 0x4b5cc2 read swapped as 0x4b5cc2 + 22 x class + 2 x continent, class 8 (Colonizer); 0x4b5f98:ptr War's current player record (set by the caller); 0x4b6904:task-force records, 7 players x 8 records of 0x84 bytes (the address is used as a number); slot + 0x42 (i16 War's labor, workers given) |
| Writes | building + 0x2 (u16 flags value: flag 0x8 circular queue cleared); 0x4b59ee:i16, 0x4b59f0:i16, 0x4b59f2:i16, 0x4b59f4:i16, 0x4b59f6:i16, 0x4b59f8:i16, 0x4b59fa:i16, 0x4b59fc:i16 War minister's unit needs classes 1 to 8 (lowered by 1 per queued unit; classes 4 and 5 also lowered by the Shipyard's queued transports and warships); 0x4b5cbe:i16 War minister's warhead need of row 32 (lowered by 1 per queued warhead); 0x4b68e8:ptr task-force cursor of the player (0x4b68e8 + 4 x player, set to the player's first record); slot + 0x42 (i16 War's labor, lowered by 1 per queued Colonizer) |
| Random | none |
| Calls | 0x445d30 SendBuildingSettings; 0x429547 PriceOfUnitType; 0x41242e ComputerPlayerBudgetCoversCostCheck; 0x4124cc ComputerPlayerBudgetSpendOnCost; 0x445b6b SendQueueUnit; 0x41d6f8 WarMinisterTaskForceLaunchOceanSet; 0x41d0f1 ComputerTaskForceOfKindFind; 0x41cec4 ComputerTaskForceCreate; 0x41a076 WarMinisterWarheadLaunchSiteFind; 0x419fb8 WarMinisterWarheadTaskForceDestinationNext |
| Called by | 0x41ba63 WarMinisterOrders |
| Data | units.csv |
| Tests |  |

## What it does

The War minister's unit orders (spec F33.15): in two passes over the player's finished War buildings it clears each one's circular-queue flag (command 26) and queues units (command 23) against the unit needs, per continent row: the first pass the building's own continent and the whole colony (row 32), the second the continents two steps away (a Shipyard: across its seas, territory + 0x5d4); City Centers queue Command Corps, Colonizers and Scouts, Factories artillery then infantry, Airports aircraft, Shipyards a Sea Transport or warships, and Missile Bases (first pass only) one warhead per warhead task force launching from their territory, or one when none does. Each unit tries the best type first and a lower one only on a technology refusal; it is checked against War's budget, paid and its need lowered by 1.

## How it is used

Called once per orders step by the War minister's orders routine 0x41ba63 with the player number and War's slot, which sets u32[0x4b5f98] to the player's record just before; the needs it lowers were worked out by 0x41b78c in the score step.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x50; push ebx; push esi; push edi ; 0x41a430-0x41a438
# player = argument 1 (player number); slot = argument 2 (the War minister's slot in the player record); price = the 13 32-bit numbers at [ebp-0x50] (local_0x50) that PriceOfUnitType fills
# needs: i16[0x4b59ec + 22 x continent + 2 x class], War minister's unit needs, rows 0 to 31 continents, row 32 the whole colony; classes 1 infantry, 2 artillery, 3 aircraft, 4 Sea Transport, 5 warship, 6 Command Corps, 7 Scout, 8 Colonizer, 9 warhead
i32 pass = 0     # local_0x4: 0 first pass, 1 second pass        ; 0x41a439-0x41a43b
while pass < 2 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41abcb-0x41abcf
    ptr building = 0x521e3e     # building records, 1,000 of 0x114 bytes; the walk starts at record 0 (edi) ; 0x41a43e
    while building < 0x56545e (unsigned)     # end of the building records; the first test is reached by the jump at 0x41a443 ; 0x41a443, 0x41abbc-0x41abc2
        if building == 0, go to next_building     # never true   ; 0x41a448-0x41a44a
        if u16[building + 0x14] != 0, go to next_building     # labor left: not finished ; 0x41a450-0x41a455
        if sx8(i8[building + 0xe]) - 1 != 0, go to next_building     # owning minister is not 1 War ; 0x41a45b-0x41a460
        ptr territory = 0x4f241e + sx16(i16[building + 0x8]) * 0x6ce     # territory record of the building (territory number + 0x8); product signed, lower 32 bits kept (ebx) ; 0x41a466-0x41a470
        if sx8(i8[territory + 0x20]) != player, go to next_building     # owner is not the player ; 0x41a476-0x41a47d
        u16[building + 0x2] = u16[building + 0x2] & 0xfff7     # clears flag 0x8, the circular queue (B8); the switched-on flag 0x4 is not touched ; 0x41a483
        SendBuildingSettings 0x445d30(territory, building)     # command 26 ; 0x41a488-0x41a48a
        u32 family_case = sx8(i8[building + 0x5]) - 4     # building family ; 0x41a48f-0x41a493
        if family_case > 8 (unsigned), go to next_building     # family below 4 or above 12 ; 0x41a496-0x41a499
        switch on family_case (table 0x41a4a6): case 0 (family 4 Factory) -> factory; cases 1, 2, 7, 8 (families 5, 6, 11, 12) -> next_building; case 3 (family 7 Shipyard) -> shipyard; case 4 (family 8 Airport) -> airport; case 5 (family 9 City Center) -> city_center; case 6 (family 10 Missile Base) -> missile_base ; 0x41a49f
        # table 0x41a4a6, 36 bytes (jump)

        city_center: i32 continent = 0     # esi                 ; 0x41a4ca
        while continent <= 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41a64b-0x41a64e
            # first pass: the building's own continent (territory + 0x22) and the whole colony (row 32); second pass: every other continent whose bit is set in the own continent's two-steps mask (continent record + 0xc, u32[0x4b8f84 + 0x14e x continent]); the shift count is below 32 there
            if (pass == 0 and (continent == sx8(i8[territory + 0x22]) or continent == 32)) or (pass == 1 and continent != sx8(i8[territory + 0x22]) and continent != 32 and ((1 << continent) & u32[0x4b8f84 + sx8(i8[territory + 0x22]) * 0x14e]) != 0) ; 0x41a4cc-0x41a518
                if i16[0x4b59f8 + continent * 22] != 0     # need of class 6 (Command Corps) on this row ; 0x41a51e-0x41a52a
                    PriceOfUnitType 0x429547(u32[0x4b5f98], 15, price)     # War's current player record; type 15 Command Corps ; 0x41a52c-0x41a538
                    u32 refusal = ComputerPlayerBudgetCoversCostCheck 0x41242e(u32[0x4b5f98], slot, territory, price, 0) ; 0x41a53d-0x41a54d
                    if refusal == 0     # affordable              ; 0x41a552-0x41a554
                        ComputerPlayerBudgetSpendOnCost 0x4124cc(slot, price)     # paid before the queueing; SendQueueUnit's result is not looked at ; 0x41a556-0x41a55d
                        SendQueueUnit 0x445b6b(territory, u32[0x4b5f98], building, 15)     # command 23 ; 0x41a562-0x41a56c
                        i16[0x4b59f8 + continent * 22] = trunc16(i16[0x4b59f8 + continent * 22] - 1) ; 0x41a571-0x41a574
                    end
                end
                if i16[0x4b59fc + continent * 22] > i16[0x4b5d72 + continent * 2] (signed, 16-bit)     # need of class 8 (Colonizer) above the on-order 16-bit value read swapped (0x4b5cc2 + 22 x 8 + 2 x continent) ; 0x41a57c-0x41a58f
                    PriceOfUnitType 0x429547(u32[0x4b5f98], 24, price)     # type 24 Colonizer ; 0x41a591-0x41a59d
                    refusal = ComputerPlayerBudgetCoversCostCheck 0x41242e(u32[0x4b5f98], slot, territory, price, 0) ; 0x41a5a2-0x41a5b2
                    if refusal == 0                              ; 0x41a5b7-0x41a5b9
                        i32 queue_result = SendQueueUnit 0x445b6b(territory, u32[0x4b5f98], building, 24)     # queued first ; 0x41a5bb-0x41a5c5
                        if queue_result == 0     # queued and paid: only then is the budget spent ; 0x41a5ca-0x41a5cc
                            ComputerPlayerBudgetSpendOnCost 0x4124cc(slot, price) ; 0x41a5ce-0x41a5d5
                            i16[0x4b59fc + continent * 22] = trunc16(i16[0x4b59fc + continent * 22] - 1) ; 0x41a5da-0x41a5dd
                            i16[slot + 0x42] = trunc16(i16[slot + 0x42] - 1)     # War's labor (workers given) ; 0x41a5e5-0x41a5e8
                        end
                    end
                end
                if i16[0x4b59fa + continent * 22] != 0     # need of class 7 (Scout) ; 0x41a5ec-0x41a5f8
                    PriceOfUnitType 0x429547(u32[0x4b5f98], 23, price)     # type 23 Scout ; 0x41a5fa-0x41a606
                    refusal = ComputerPlayerBudgetCoversCostCheck 0x41242e(u32[0x4b5f98], slot, territory, price, 0) ; 0x41a60b-0x41a61b
                    if refusal == 0                              ; 0x41a620-0x41a622
                        ComputerPlayerBudgetSpendOnCost 0x4124cc(slot, price) ; 0x41a624-0x41a62b
                        SendQueueUnit 0x445b6b(territory, u32[0x4b5f98], building, 23)     # result not looked at ; 0x41a630-0x41a63a
                        i16[0x4b59fa + continent * 22] = trunc16(i16[0x4b59fa + continent * 22] - 1) ; 0x41a63f-0x41a642
                    end
                end
            end
            continent = continent + 1                            ; 0x41a64a
        end
        go to next_building                                      ; 0x41a654

        factory: continent = 0                                   ; 0x41a659
        while continent <= 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41a7d6-0x41a7d9
            # the same continent test as at the City Center
            if (pass == 0 and (continent == sx8(i8[territory + 0x22]) or continent == 32)) or (pass == 1 and continent != sx8(i8[territory + 0x22]) and continent != 32 and ((1 << continent) & u32[0x4b8f84 + sx8(i8[territory + 0x22]) * 0x14e]) != 0) ; 0x41a65b-0x41a6a7
                if i16[0x4b59f0 + continent * 22] != 0     # need of class 2 (artillery) ; 0x41a6ad-0x41a6b9
                    i32 artillery_rank = 3     # local_0x8: types 8, 7, 6, 5 from the best down ; 0x41a6bb
                    while artillery_rank >= 0 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41a726-0x41a72a
                        PriceOfUnitType 0x429547(u32[0x4b5f98], artillery_rank + 5, price) ; 0x41a6c2-0x41a6d3
                        refusal = ComputerPlayerBudgetCoversCostCheck 0x41242e(u32[0x4b5f98], slot, territory, price, 0) ; 0x41a6d8-0x41a6e8
                        if (refusal & 0xf000) == 0     # not a technology refusal (bits 0x1000 to 0x8000, tested as ah & 0xf0) ; 0x41a6ed-0x41a6f0
                            if refusal != 0, go to infantry     # any other refusal stops the artillery ; 0x41a6f2-0x41a6f4
                            ComputerPlayerBudgetSpendOnCost 0x4124cc(slot, price) ; 0x41a6f6-0x41a6fd
                            SendQueueUnit 0x445b6b(territory, u32[0x4b5f98], building, artillery_rank + 5)     # result not looked at ; 0x41a702-0x41a711
                            i16[0x4b59f0 + continent * 22] = trunc16(i16[0x4b59f0 + continent * 22] - 1) ; 0x41a716-0x41a719
                            go to infantry                       ; 0x41a721
                        end
                        artillery_rank = artillery_rank - 1     # the colony lacks this type's technology: try the next lower type ; 0x41a723
                    end
                end
                infantry: if i16[0x4b59ee + continent * 22] != 0     # need of class 1 (infantry) ; 0x41a72c-0x41a738
                    # infantry is queued when its need is at least twice the artillery need (as lowered above) or exactly 1
                    if sx16(i16[0x4b59ee + continent * 22]) >= sx16(i16[0x4b59f0 + continent * 22]) * 2 (signed) or i16[0x4b59ee + continent * 22] == 1 ; 0x41a73e-0x41a766
                        i32 infantry_rank = 3     # local_0xc: types 4, 3, 2, 1 from the best down ; 0x41a768
                        while infantry_rank >= 0 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41a7cf-0x41a7d3
                            PriceOfUnitType 0x429547(u32[0x4b5f98], infantry_rank + 1, price) ; 0x41a76f-0x41a77e
                            refusal = ComputerPlayerBudgetCoversCostCheck 0x41242e(u32[0x4b5f98], slot, territory, price, 0) ; 0x41a783-0x41a793
                            if (refusal & 0xf000) == 0     # not a technology refusal ; 0x41a798-0x41a79b
                                if refusal != 0, go to factory_next_continent ; 0x41a79d-0x41a79f
                                ComputerPlayerBudgetSpendOnCost 0x4124cc(slot, price) ; 0x41a7a1-0x41a7a8
                                SendQueueUnit 0x445b6b(territory, u32[0x4b5f98], building, infantry_rank + 1)     # result not looked at ; 0x41a7ad-0x41a7ba
                                i16[0x4b59ee + continent * 22] = trunc16(i16[0x4b59ee + continent * 22] - 1) ; 0x41a7bf-0x41a7c2
                                go to factory_next_continent     ; 0x41a7ca
                            end
                            infantry_rank = infantry_rank - 1    ; 0x41a7cc
                        end
                    end
                end
            end
            factory_next_continent: continent = continent + 1    ; 0x41a7d5
        end
        go to next_building                                      ; 0x41a7df

        shipyard: continent = 0                                  ; 0x41a7e4
        while continent <= 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41a9a0-0x41a9a3
            # first pass: own continent and row 32; second pass: every other continent whose bit is set in the territory's across-sea mask (territory + 0x5d4)
            if (pass == 0 and (continent == sx8(i8[territory + 0x22]) or continent == 32)) or (pass == 1 and continent != sx8(i8[territory + 0x22]) and continent != 32 and ((1 << continent) & u32[territory + 0x5d4]) != 0) ; 0x41a7e6-0x41a827
                u16 queued_transports = 0     # local_0xe          ; 0x41a82d
                u16 queued_warships = 0     # local_0x10           ; 0x41a833
                i32 place = 0                                    ; 0x41a839
                while place < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41a870-0x41a873
                    if sx8(i8[0x49854b + sx8(i8[building + 0x23 + place]) * 24]) == 4     # class (unit table byte 11) of the queued unit type: Sea Transport ; 0x41a83b-0x41a84e
                        queued_transports = trunc16(queued_transports + 1) ; 0x41a850
                    else if sx8(i8[0x49854b + sx8(i8[building + 0x23 + place]) * 24]) == 5     # warship; the jump at 0x41a854 skips this test after a transport ; 0x41a854-0x41a869
                        queued_warships = trunc16(queued_warships + 1) ; 0x41a86b
                    end
                    place = place + 1                            ; 0x41a86f
                end
                WarMinisterTaskForceLaunchOceanSet 0x41d6f8(player, territory, building)     # command 26 for the first task force waiting for a ship; called again for every continent of the pass ; 0x41a875-0x41a87a
                i16[0x4b59f4 + continent * 22] = trunc16(i16[0x4b59f4 + continent * 22] - queued_transports)     # need of class 4 (Sea Transport) ; 0x41a87f-0x41a886
                if i16[0x4b59f4 + continent * 22] > 0 (signed)  ; 0x41a88e-0x41a89a
                    if ComputerTaskForceOfKindFind 0x41d0f1(player, 13) == 0     # no OwnSeas task force ; 0x41a89c-0x41a8a8
                        ComputerTaskForceCreate 0x41cec4(player, -1, -1, 0, 13, 100)     # OwnSeas, no region, enemy or destination, weight 100 ; 0x41a8aa-0x41a8b7
                    end
                    PriceOfUnitType 0x429547(u32[0x4b5f98], 12, price)     # type 12 Sea Transport ; 0x41a8bc-0x41a8c8
                    refusal = ComputerPlayerBudgetCoversCostCheck 0x41242e(u32[0x4b5f98], slot, territory, price, 0) ; 0x41a8cd-0x41a8dd
                    if refusal == 0     # any refusal goes on to the warships ; 0x41a8e2-0x41a8e4
                        ComputerPlayerBudgetSpendOnCost 0x4124cc(slot, price) ; 0x41a8e6-0x41a8ed
                        SendQueueUnit 0x445b6b(territory, u32[0x4b5f98], building, 12)     # result not looked at ; 0x41a8f2-0x41a8fc
                        i16[0x4b59f4 + continent * 22] = trunc16(i16[0x4b59f4 + continent * 22] - 1) ; 0x41a901-0x41a904
                        go to next_building     # leaves this Shipyard's continent loop: no further continent of this pass ; 0x41a90c
                    end
                end
                i16[0x4b59f6 + continent * 22] = trunc16(i16[0x4b59f6 + continent * 22] - queued_warships)     # need of class 5 (warship) ; 0x41a911-0x41a918
                if i16[0x4b59f6 + continent * 22] > 0 (signed)  ; 0x41a920-0x41a92c
                    i32 warship_rank = 1     # local_0x14: types 14, 13 ; 0x41a92e
                    while warship_rank >= 0 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41a999-0x41a99d
                        PriceOfUnitType 0x429547(u32[0x4b5f98], warship_rank + 13, price) ; 0x41a935-0x41a946
                        refusal = ComputerPlayerBudgetCoversCostCheck 0x41242e(u32[0x4b5f98], slot, territory, price, 0) ; 0x41a94b-0x41a95b
                        if (refusal & 0xf000) == 0     # not a technology refusal ; 0x41a960-0x41a963
                            if refusal != 0, go to shipyard_next_continent ; 0x41a965-0x41a967
                            ComputerPlayerBudgetSpendOnCost 0x4124cc(slot, price) ; 0x41a969-0x41a970
                            SendQueueUnit 0x445b6b(territory, u32[0x4b5f98], building, warship_rank + 13)     # result not looked at ; 0x41a975-0x41a984
                            i16[0x4b59f6 + continent * 22] = trunc16(i16[0x4b59f6 + continent * 22] - 1) ; 0x41a989-0x41a98c
                            go to shipyard_next_continent        ; 0x41a994
                        end
                        warship_rank = warship_rank - 1          ; 0x41a996
                    end
                end
            end
            shipyard_next_continent: continent = continent + 1   ; 0x41a99f
        end
        go to next_building                                      ; 0x41a9a9

        airport: continent = 0                                   ; 0x41a9ae
        while continent <= 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41aa7e-0x41aa81
            # the same continent test as at the City Center
            if (pass == 0 and (continent == sx8(i8[territory + 0x22]) or continent == 32)) or (pass == 1 and continent != sx8(i8[territory + 0x22]) and continent != 32 and ((1 << continent) & u32[0x4b8f84 + sx8(i8[territory + 0x22]) * 0x14e]) != 0) ; 0x41a9b0-0x41a9fc
                if i16[0x4b59f2 + continent * 22] != 0     # need of class 3 (aircraft) ; 0x41a9fe-0x41aa0a
                    i32 aircraft_rank = 2     # local_0x18: types 11, 10, 9 ; 0x41aa0c
                    while aircraft_rank >= 0 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41aa77-0x41aa7b
                        PriceOfUnitType 0x429547(u32[0x4b5f98], aircraft_rank + 9, price) ; 0x41aa13-0x41aa24
                        refusal = ComputerPlayerBudgetCoversCostCheck 0x41242e(u32[0x4b5f98], slot, territory, price, 0) ; 0x41aa29-0x41aa39
                        if (refusal & 0xf000) == 0     # not a technology refusal ; 0x41aa3e-0x41aa41
                            if refusal != 0, go to airport_next_continent ; 0x41aa43-0x41aa45
                            ComputerPlayerBudgetSpendOnCost 0x4124cc(slot, price) ; 0x41aa47-0x41aa4e
                            SendQueueUnit 0x445b6b(territory, u32[0x4b5f98], building, aircraft_rank + 9)     # result not looked at ; 0x41aa53-0x41aa62
                            i16[0x4b59f2 + continent * 22] = trunc16(i16[0x4b59f2 + continent * 22] - 1) ; 0x41aa67-0x41aa6a
                            go to airport_next_continent         ; 0x41aa72
                        end
                        aircraft_rank = aircraft_rank - 1        ; 0x41aa74
                    end
                end
            end
            airport_next_continent: continent = continent + 1    ; 0x41aa7d
        end
        go to next_building                                      ; 0x41aa87

        missile_base: if pass != 0, go to next_building     # first pass only ; 0x41aa8c-0x41aa90
        if i16[0x4b5cbe] == 0, go to next_building     # War's warhead need for the whole colony (row 32, class 9); tested != 0, not above 0 ; 0x41aa96-0x41aa9e
        u32[0x4b68e8 + player * 4] = 0x4b6904 + player * 0x420     # the player's task-force cursor goes back to record 0; product signed, lower 32 bits kept ; 0x41aaa4-0x41aab4
        if i16[0x4b5cbe] == 0, go to next_building     # the same test again ; 0x41aabb-0x41aac3
        i32 matching_task_forces = 0     # local_0x1c           ; 0x41aac9-0x41aacb
        while (ptr destination = WarMinisterWarheadTaskForceDestinationNext 0x419fb8(player)) != 0     # esi; the first test is reached by the jump at 0x41aace ; 0x41aace, 0x41ab41-0x41ab4d
            if WarMinisterWarheadLaunchSiteFind 0x41a076(player, destination) == territory     # this Missile Base's territory is the launch site ; 0x41aad0-0x41aadb
                matching_task_forces = matching_task_forces + 1     # counted whether or not a warhead is queued ; 0x41aadd
                i32 warhead_rank = 2     # esi again: types 18, 17, 16 ; 0x41aae0
                while warhead_rank >= 0 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41ab3d-0x41ab3f
                    PriceOfUnitType 0x429547(u32[0x4b5f98], warhead_rank + 16, price) ; 0x41aae5-0x41aaf3
                    refusal = ComputerPlayerBudgetCoversCostCheck 0x41242e(u32[0x4b5f98], slot, territory, price, 0) ; 0x41aaf8-0x41ab08
                    if (refusal & 0xf000) == 0     # not a technology refusal ; 0x41ab0d-0x41ab10
                        if refusal != 0, break     # leaves the rank loop: on to the next task force (the loop test at 0x41ab41) ; 0x41ab12-0x41ab14
                        ComputerPlayerBudgetSpendOnCost 0x4124cc(slot, price) ; 0x41ab16-0x41ab1d
                        SendQueueUnit 0x445b6b(territory, u32[0x4b5f98], building, warhead_rank + 16)     # result not looked at ; 0x41ab22-0x41ab2e
                        i16[0x4b5cbe] = trunc16(i16[0x4b5cbe] - 1)     # the need is not tested again in this loop and can go below 0 ; 0x41ab33
                        break     # leaves the rank loop: on to the next task force ; 0x41ab3a
                    end
                    warhead_rank = warhead_rank - 1              ; 0x41ab3c
                end
            end
        end
        if matching_task_forces != 0, go to next_building       ; 0x41ab4f-0x41ab53
        # no warhead task force launches from here: one warhead anyway
        i32 spare_rank = 2     # esi: types 18, 17, 16           ; 0x41ab55
        while spare_rank >= 0 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41abb2-0x41abb4
            PriceOfUnitType 0x429547(u32[0x4b5f98], spare_rank + 16, price) ; 0x41ab5a-0x41ab68
            refusal = ComputerPlayerBudgetCoversCostCheck 0x41242e(u32[0x4b5f98], slot, territory, price, 0) ; 0x41ab6d-0x41ab7d
            if (refusal & 0xf000) == 0     # not a technology refusal ; 0x41ab82-0x41ab85
                if refusal != 0, go to next_building             ; 0x41ab87-0x41ab89
                ComputerPlayerBudgetSpendOnCost 0x4124cc(slot, price) ; 0x41ab8b-0x41ab92
                SendQueueUnit 0x445b6b(territory, u32[0x4b5f98], building, spare_rank + 16)     # result not looked at ; 0x41ab97-0x41aba3
                i16[0x4b5cbe] = trunc16(i16[0x4b5cbe] - 1)       ; 0x41aba8
                go to next_building                              ; 0x41abaf
            end
            spare_rank = spare_rank - 1                          ; 0x41abb1
        end

        next_building: building = building + 0x114              ; 0x41abb6
    end
    pass = pass + 1                                              ; 0x41abc8
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8     # returns no value (eax as left) ; 0x41abd5-0x41abdb
```
