# 0x451365 MissionPassResultsApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x451365 |
| Name | MissionPassResultsApply |
| Range | 0x451365-0x451c64 2303 sha256:923f5ee18a1d9803f468c138a61271254d04ddae16594d43f387e76981b9b436 |
| System | 10 |
| File | 10_missions_events/0x451365_MissionPassResultsApply.md |
| Status | written |
| Build order | 10 |
| Tracker | 1805;210;215 |
| Rules | F27.1; F27.2; F27.6; Formulas 23; F27.1-F27.4; F27.5 + F27.7 |
| Arguments | stdcall ret 4; pass:i32@[ebp+8] (1 the first mission pass; any other value the second, the callers pass 2) |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x4de8e8:i32 unit order list, 560 record numbers sorted by serial number (F27.1); 0x56545e:unit records, 560 of 0x5c bytes (the address is used as a number); 0x4ed50c:player records of 0x25e bytes (the address is used as a number, passed to 0x4295cd); 0x4ed50d:u8 player records + 1 (not 0: the colony is in the game); 0x4ed50e:i8 player records + 2 race; 0x498551:i8 unit table byte 17 move type (0x498540 + 24 x type; 1 ground); 0x4979a4:ptr building table name pointer (40-byte records, by building type); 0x498be4:technology table, 40-byte records (the address is used as a number, passed to 0x44de3b); 0x498bf8:ptr technology table + 0x14 name of a technology; 0x4a1068:ptr race name strings (7 pointers); 0x4a10c4:ptr resource name strings by resource code ('credits', 'food', 'energy', 'wood', 'iron', ...); 0x4a111c:ptr resource name strings with units by resource number ('tons of food' ... 'art objects'); 0x4808a0:i32 Shaman Dance bonus codes, 5 numbers (4 iron, 6 endurium, 2 energy, 1 food, 3 wood); 0x4b8868:i16 race table row 44 Steal Technology success % (0x4b8600 + 14 x 44, 16-bit value per race); 0x4b88ca:i16 race table row 51 Shaman Dance success % (0x4b8600 + 14 x 51, 16-bit value per race); 0x4f2458:i32 territory records + 0x3a resource stocks (0x6ce-byte records from 0x4f241e; + 4 x resource); unit + 0x6 (i8 type, 0 free, 12 Sea Transport), + 0x7 (i8 class, 4 Sea Transport), + 0x8 (i8 owner), + 0xb (name text, passed by address), + 0x25 (i8 mission), + 0x2c (u16 damage), + 0x3c (ptr territory), + 0x48 (ptr 3 cargo slots); carried unit + 0x8 (i8 owner), + 0xb (name text); target unit + 0x7 (i8 class), + 0xb (name text); territory + 0x1a (i16 territory number), + 0x20 (i8 owner), + 0x21 (i8 terrain, 0 ocean), + 0x27 (i8 morale), + 0x3a + 4 x resource (i32 stocks 1 food to 10 art), + 0x76 (defenders list head), + 0x7a (invaders list head); building + 0x4 (i8 type), + 0x14 (i16 labor left, 0 when finished); price buffer [ebp-0x6c] first number (i32 full labor, from 0x4295cd) |
| Writes | unit + 0x8 (u8 owner, Transfer), + 0x25 (u8 mission set to 0 by Repair and Transfer), + 0x2c (u16 damage set to 0 by Repair); carried unit + 0x8 (u8 owner), + 0x25 (u8 mission 0); target unit + 0x8 (u8 owner, a captured warhead); building + 0x14 (u16 labor left raised by sabotage); territory + 0x27 (u8 morale, Subvert), + 0x3a + 4 x resource (i32 stock, Steal Resources); 0x4f2458:i32 territory records + 0x3a resource stocks of the destination territory (+ 0x6ce x territory number + 4 x resource, Steal Resources) |
| Random | second generator xN @0x451790,0x4517e9,0x451808,0x4518d3 loop |
| Calls | 0x437021 EventMessagePost; 0x4510df UncloakEnemyCovertUnitsInTerritory; 0x422318 UnitListMoveUnit; 0x4511dc SpyCaughtRollAndRemove; 0x4512c9 SabotageTargetUnitOldest; 0x437118 EventMessagePostWithLogValues; 0x4227fb UnitRemoveWithCargo; 0x45130a SabotageTargetBuildingOldest; 0x4295cd PriceOfBuildingType; 0x440678 RandomBelowLimit; 0x4512c2 MissionResultDebugLabelIgnore; 0x43c4a4 ResourceBonusSquareAdd; 0x451067 UnitExperienceGain; 0x450fc8 TechnologyToStealPick; 0x44de3b TechnologyLearn; 0x447e60 EventRecordCreateInTerritory; 0x45115a StolenResourcesDestinationTerritory; 0x41f3e0 TerritoryBuildingSitesCount; 0x441f8e TerritoryOwnerChange; 0x428d62 BuildingOfFamilyFind; 0x42306f TerritoryShrineAndArtifactCheck; 0x4294c2 AutomaticBuildingPlace; 0x4227a4 UnitDisband |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | units.csv; races.csv; buildings.csv; technologies.csv; events.json#tables.bonus_kinds; events.json#tables.event_messages; strings.json#tables.string_pointers |
| Tests | T3-0x451365-01 |

## What it does

Resolves the units' missions for one pass (spec F27.1), unit by unit in the order of the unit order list 0x4de8e8. Pass 1: Repair (10) clears the damage (message 24) and ends the mission; Uncloak (11) runs 0x4510df; Mechanical Sabotage (6), in another colony's territory and after the caught check with risk 4, takes the oldest artillery, aircraft or warhead among the defenders: a warhead becomes the saboteur's and moves from the territory's defenders (+ 0x76) to its invaders (+ 0x7a), so that it normally strikes there in the battles of the same turn, anything else is destroyed; with none it raises the labor left of the oldest finished building of family 2, 3, 4 or 10 (mines, power plants and Art Complex, factories, Missile Base and Anti-Colony Assault Silo) by 50, again while RandomBelowLimit(100) < 25, up to its full labor (messages 20, 21); Transfer (13-19) gives the unit, and a Sea Transport's cargo, to the colony of race mission - 13 when it stands in an unowned territory or the receiver's and is not a ground unit at sea (messages 25, 27; else 26). Pass 2: Spy (1, risk 1, message 5), Subvert (2, risk 2, messages 13, 14, morale - 20 not below 0), Poison Land (3, risk 4, messages 17, 16, crop plague event) and Steal Technology (4, risk 2, race row 44 roll, 0x450fc8 and 0x44de3b, message 9 or 10) act only in another colony's territory; Steal Resources (5, risk 4) in any territory not the thief's own moves 3/4 of the picked stock (low 16 bits) to the thief's nearest territory (messages 18, 19); Shaman Dance (7) adds a bonus square of a random kind after a race row 51 roll (message 15); Build Settlement (8) claims an unowned territory with a building square, places a Housing when there is none (message 22, else 23) and disbands the Colonizer. Experience (0x451067) follows Spy, Subvert, Poison Land, Steal Technology (even after a failed roll) and Steal Resources when it took something; only Repair and Transfer end a mission.

## How it is used

Called at 0x443373 with 1 (first pass, before the economy step) and at 0x4433ca with 2 (second pass, after unit upkeep and the bar refresh), Formulas 23. Draw order, per unit in list order: Uncloak: 0x4510df's RandomBelowLimit(2) per enemy unit on a covert mission (invaders, then defenders); Mechanical Sabotage: 0x4511dc's caught roll RandomBelowLimit(100) at 0x451202, then for a building target RandomBelowLimit(100, 'Sabotage') at 0x451790 after each raise that leaves the labor left below full; Spy, Subvert and Poison Land: the caught roll, then 0x451067's RandomBelowLimit(70) at 0x45107d (only while experience is below 500); Steal Technology: the caught roll, RandomBelowLimit(100, 'StealTechM') at 0x4518d3, on success 0x450fc8's RandomBelowLimit(36) at 0x450fe9, then the experience draw; Steal Resources: the caught roll, then the experience draw only when something is taken (0x45115a draws none); Shaman Dance: RandomBelowLimit(100, 'Shaman') at 0x4517e9, on success RandomBelowLimit(5) at 0x451808, then 0x43c4a4's RandomBelowLimit(36) at 0x43c4b7; Build Settlement: only 0x441aea's RandomBelowLimit(6) at 0x441b0e when 0x42306f finds the artifact flag (0x441f8e, 0x4294c2 and 0x4227a4 draw none); Repair and Transfer draw none; a caught unit is removed and draws no more. The messages to a computer colony add first-generator draws on the host, at the place where each is posted (reactions called through the table 0x470b24): 14, 16, 19 and 21 first the draws of ComputerPlayerEventMessageReaction 0x4153dd (0x415457, then 0x41447d's when war is declared; not for Psycho Psusie), and then, like 3, 8 and 22, those of PsychoPsusieMessageReaction 0x415138 (0x415369, 0x4153a3), as those files say; every other message posted here has no case there and draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x6c; push ebx; push esi; push edi     # locals include the 13-number price buffer at [ebp-0x6c] ; 0x451365-0x45136d
i32 order_index = 0     # position in the unit order list        ; 0x45136e
while order_index < 560     # signed; tested at the end of each pass; the first pass always runs ; 0x451c4f-0x451c55
{
    ptr unit = 0x56545e + i32[0x4de8e8 + order_index * 4] * 0x5c     # unit order list 0x4de8e8 (record numbers sorted by serial number, F27.1); unit records 0x56545e of 0x5c bytes; product signed, lower 32 bits kept ; 0x451370-0x451378
    if u8[unit + 0x6] == 0, go to next_order     # unit type 0: a free record ; 0x45137e-0x451382
    ptr territory = u32[unit + 0x3c]     # the territory where the unit stands ; 0x451388
    i32 owner_race = sx8(i8[0x4ed50e + sx8(i8[unit + 0x8]) * 0x25e])     # race of the unit's colony (player records + 2; the offset is imul 0x12f, doubled in the address) ; 0x45138b-0x45139d
    if argument 1 == 1     # the first pass; any other value runs the second pass (the callers pass 1 and 2) ; 0x4513a0-0x4513a4
        i32 mission = sx8(i8[unit + 0x25])                       ; 0x4513aa
        if mission > 19 (unsigned), go to next_order     # a negative mission too ; 0x4513ae-0x4513b1
        switch mission     # case byte from the index table 0x4513c4 (20 bytes), target from the jump table 0x4513d8 (6 entries); checked against the tables: 6 Sabotage, 10 Repair, 11 Uncloak, 13-19 Transfer ; 0x4513b7-0x4513bd
        # cases 0 to 5, 7 to 9 and 12: nothing in the first pass (the table sends them to the next unit)
        # case 10, Repair (F27.2), 0x4513f5
        if u16[unit + 0x2c] != 0     # damage                    ; 0x4513f5-0x4513fa
            u16[unit + 0x2c] = 0                                 ; 0x4513fc
            EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 24, unit + 0xb, 0, 0, 0)     # post message 24 to the unit's colony with the unit's name: repair finished ; 0x451402-0x451413
        end
        u8[unit + 0x25] = 0     # mission none, damaged or not   ; 0x451418
        go to next_order                                         ; 0x45141c
        # case 11, Uncloak (F27.3), 0x451421
        UncloakEnemyCovertUnitsInTerritory 0x4510df(sx8(i8[unit + 0x8]), territory)     # the mission stays ; 0x451421-0x451427
        go to next_order                                         ; 0x45142c
        # cases 13 to 19, Transfer to the colony of race mission - 13 (F27.7), 0x451431
        i32 receiver = -1                                        ; 0x451431
        i32 receiver_race = sx8(i8[unit + 0x25]) - 13            ; 0x451438-0x45143f
        i32 player = 0                                           ; 0x451442
        while player < 7     # signed; tested at the end of each pass; the first pass always runs ; 0x45146d-0x451470
        {
            if u8[0x4ed50d + player * 0x25e] != 0 and sx8(i8[0x4ed50e + player * 0x25e]) == receiver_race     # player records + 1 (not 0: the colony is in the game) and + 2 (race); offsets imul 0x12f, doubled in the address ; 0x451444-0x451465
                receiver = player                                ; 0x451467
                break     # the first such colony in slot order  ; 0x45146a
            end
            player = player + 1                                  ; 0x45146c
        }
        if receiver == -1, go to next_order     # no colony of that race: nothing happens, the mission stays ; 0x451472-0x451476
        if (sx8(i8[territory + 0x20]) == -1 or sx8(i8[territory + 0x20]) == receiver) and not (sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24]) == 1 and u8[territory + 0x21] == 0)     # unowned or the receiver's, and not a ground unit (unit table byte 17, move type 1) in an ocean territory (+ 0x21 terrain 0: aboard a ship) ; 0x45147c-0x4514a6
            i32 slot = 0                                         ; 0x4514ac-0x4514ae
            while slot < 3     # signed; tested at the end of each pass; the first pass always runs ; 0x45151c-0x451520
            {
                if u32[unit + 0x48 + slot * 4] != 0 and sx8(i8[unit + 0x7]) == 4     # a carried unit in this cargo slot, and the unit is a Sea Transport (class 4) ; 0x4514b1-0x4514c2
                    u8[u32[unit + 0x48 + slot * 4] + 0x8] = trunc8(receiver)     # the carried unit changes owner first ; 0x4514c4-0x4514ce
                    EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 25, u32[unit + 0x48 + slot * 4] + 0xb, u32[0x4a1068 + receiver_race * 4], 0, 0)     # post message 25 to the giver: the carried unit's name, the receiver's race name ; 0x4514d1-0x4514f1
                    EventMessagePost 0x437021(receiver, 27, u32[0x4a1068 + receiver_race * 4], u32[unit + 0x48 + slot * 4] + 0xb, 0, 0)     # post message 27 to the receiver ; 0x4514f6-0x451514
                end
                slot = slot + 1                                  ; 0x451519
            }
            EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 25, unit + 0xb, u32[0x4a1068 + receiver_race * 4], 0, 0)     # post message 25 to the giver: the unit's name, the receiver's race name ; 0x451522-0x45153b
            EventMessagePost 0x437021(receiver, 27, u32[0x4a1068 + receiver_race * 4], unit + 0xb, 0, 0)     # post message 27 to the receiver ; 0x451540-0x451557
            u8[unit + 0x8] = trunc8(receiver)     # new owner        ; 0x45155c-0x45155f
            u8[unit + 0x25] = 0     # mission none               ; 0x451562
            if sx8(i8[territory + 0x20]) == receiver             ; 0x451566-0x45156d
                UnitListMoveUnit 0x422318(unit, territory, territory + 0x7a, territory + 0x76)     # from the invaders to the defenders ; 0x45156f-0x451579
            end
            if sx8(i8[unit + 0x6]) != 12, go to next_order     # not a Sea Transport (unit type 12) ; 0x45157e-0x451585
            i32 cargo_slot = 0     # esi is reused: the territory is not read again ; 0x45158b
            while cargo_slot < 3     # signed; tested at the end of each pass; the first pass always runs ; 0x4515ed-0x4515f0
            {
                if u32[unit + 0x48 + cargo_slot * 4] != 0        ; 0x45158d-0x451592
                    u8[u32[unit + 0x48 + cargo_slot * 4] + 0x8] = trunc8(receiver)     # owner again ; 0x451594-0x45159b
                    u8[u32[unit + 0x48 + cargo_slot * 4] + 0x25] = 0     # the carried unit's mission none ; 0x45159e-0x4515a2
                    EventMessagePost 0x437021(sx8(i8[u32[unit + 0x48 + cargo_slot * 4] + 0x8]), 25, u32[unit + 0x48 + cargo_slot * 4] + 0xb, u32[0x4a1068 + receiver_race * 4], 0, 0)     # post message 25 to the carried unit's owner, now the receiver ; 0x4515a6-0x4515c7
                    EventMessagePost 0x437021(receiver, 27, u32[0x4a1068 + receiver_race * 4], u32[unit + 0x48 + cargo_slot * 4] + 0xb, 0, 0)     # post message 27 to the receiver ; 0x4515cc-0x4515e7
                end
                cargo_slot = cargo_slot + 1                      ; 0x4515ec
            }
            go to next_order                                     ; 0x4515f2
        else
            EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 26, unit + 0xb, u32[0x4a1068 + receiver_race * 4], u32[0x4a1068 + receiver_race * 4], 0)     # post message 26 to the unit's colony: the transfer is refused; the mission stays ; 0x4515f7-0x451618
            go to next_order                                     ; 0x45161d
        end
        # case 6, Mechanical Sabotage (F27.4), 0x451622
        if u8[territory + 0x20] == u8[unit + 0x8], go to next_order     # the saboteur's own territory ; 0x451622-0x451628
        if sx8(i8[territory + 0x20]) == -1, go to next_order     # unowned  ; 0x45162e-0x451633
        if SpyCaughtRollAndRemove 0x4511dc(territory, unit, 4) != 0, go to next_order     # risk factor 4; a caught unit is removed ; 0x451639-0x451644
        ptr target_unit = SabotageTargetUnitOldest 0x4512c9(territory)     # the oldest artillery, aircraft or warhead among the defenders, or 0 ; 0x45164a-0x451650
        if target_unit != 0                                      ; 0x451653-0x451657
            EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 20, unit + 0xb, target_unit + 0xb, territory, 0)     # post message 20 to the saboteur's colony: its name, the target's name, the territory ; 0x451659-0x45166e
            EventMessagePostWithLogValues 0x437118(sx8(i8[territory + 0x20]), 21, territory, target_unit + 0xb, 0, 0, sx8(i8[unit + 0x8]), sx16(i16[territory + 0x1a]))     # post message 21 to the territory's owner; log fields: the saboteur's colony, the territory number ; 0x451673-0x451690
            if sx8(i8[target_unit + 0x7]) == 9     # a warhead (class 9) is captured ; 0x451695-0x45169f
                u8[target_unit + 0x8] = u8[unit + 0x8]     # the saboteur's colony ; 0x4516a1-0x4516a7
                UnitListMoveUnit 0x422318(target_unit, territory, territory + 0x76, territory + 0x7a)     # from the defenders to the invaders ; 0x4516aa-0x4516bb
            else
                UnitRemoveWithCargo 0x4227fb(target_unit)     # anything else is destroyed ; 0x4516c0-0x4516c8
            end
        else
            ptr building = SabotageTargetBuildingOldest 0x45130a(territory)     # the oldest finished building of family 2, 3, 4 or 10 (Art Complex and Anti-Colony Assault Silo included), or 0 ; 0x4516cd-0x4516d3
            if building != 0                                     ; 0x4516d6-0x4516da
                EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 20, unit + 0xb, u32[0x4979a4 + sx8(i8[building + 0x4]) * 40], territory, 0)     # post message 20 with the building table name of the building's type ; 0x4516e0-0x4516ff
                EventMessagePostWithLogValues 0x437118(sx8(i8[territory + 0x20]), 21, territory, u32[0x4979a4 + sx8(i8[building + 0x4]) * 40], 0, 0, sx8(i8[unit + 0x8]), sx16(i16[territory + 0x1a]))     # post message 21 to the territory's owner; log fields: the saboteur's colony, the territory number ; 0x451704-0x45172b
                PriceOfBuildingType 0x4295cd(0x4ed50c + sx8(i8[territory + 0x20]) * 0x25e, sx8(i8[building + 0x4]), sx8(i8[territory + 0x21]), ebp - 0x6c)     # the territory owner's price of the type into 13 32-bit numbers at [ebp-0x6c]; the first, i32[ebp - 0x6c], is the full labor (never multiplied) ; 0x451730-0x451752
                while RandomBelowLimit 0x440678(100, 0x4a72c6) < 25 (unsigned)     # 'Sabotage': another 50 with a 25% chance; tested at the end of each pass; the first pass always runs ; 0x451789-0x451798
                {
                    i32 raised = sx16(i16[building + 0x14]) + 50     # labor left + 50 ; 0x451757-0x451761
                    u16[building + 0x14] = trunc16(min(i32[ebp - 0x6c], raised))     # signed compare; the smaller of the full labor and the raised labor left ; 0x451764-0x451779
                    if sx16(i16[building + 0x14]) >= i32[ebp - 0x6c] (signed), break     # full labor reached: no roll ; 0x45177d-0x451787
                }
            end
        end
        MissionResultDebugLabelIgnore 0x4512c2(unit, 0x4a72cf)     # 'sabotaged'; also reached with no target; the mission stays and no experience is given ; 0x45179a-0x4517a0
        go to next_order                                         ; 0x4517a5
    else
        i32 mission = sx8(i8[unit + 0x25])                       ; 0x4517aa
        if mission > 8 (unsigned), go to next_order     # a negative mission too ; 0x4517ae-0x4517b1
        switch mission     # jump table 0x4517be (9 entries), checked against the table: 1 Spy, 2 Subvert, 3 Poison Land, 4 Steal Technology, 5 Steal Resources, 7 Shaman Dance, 8 Build Settlement ; 0x4517b7
        # cases 0 and 6: nothing in the second pass (the table sends them to the next unit)
        # case 7, Shaman Dance (F27.6), 0x4517e2: any territory, no caught check, no experience
        if RandomBelowLimit 0x440678(100, 0x4a72d9) >= sx16(i16[0x4b88ca + owner_race * 2]) (unsigned), go to next_order     # 'Shaman'; race table row 51 (Uva Mosk 50, the others 0) ; 0x4517e2-0x4517fb
        i32 kind = RandomBelowLimit 0x440678(5, 0x4a72d9)     # 'Shaman'; 0 to 4 ; 0x451801-0x45180d
        if ResourceBonusSquareAdd 0x43c4a4(territory, i32[0x4808a0 + kind * 4]) == 0, go to next_order     # bonus codes 4 iron, 6 endurium, 2 energy, 1 food, 3 wood; 0: no square fits ; 0x451810-0x451822
        EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 15, unit + 0xb, u32[0x4a10c4 + i32[0x4808a0 + kind * 4] * 4], territory, 0)     # post message 15 with the unit's name and the resource name ('iron', 'endurium', ...) ; 0x451828-0x451847
        go to next_order                                         ; 0x45184c
        # case 1, Spy (F27.6), 0x451851
        if u8[territory + 0x20] == u8[unit + 0x8], go to next_order     # the spy's own territory ; 0x451851-0x451857
        if sx8(i8[territory + 0x20]) == -1, go to next_order     # unowned  ; 0x45185d-0x451862
        if SpyCaughtRollAndRemove 0x4511dc(territory, unit, 1) != 0, go to next_order     # risk factor 1 ; 0x451868-0x451873
        EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 5, unit + 0xb, territory, 0, 0)     # post message 5 to the spy's colony ; 0x451879-0x451889
        UnitExperienceGain 0x451067(unit)                        ; 0x45188e-0x45188f
        MissionResultDebugLabelIgnore 0x4512c2(unit, 0x4a72e0)     # 'spied' ; 0x451894-0x45189a
        go to next_order                                         ; 0x45189f
        # case 4, Steal Technology (F27.6), 0x4518a4
        if u8[territory + 0x20] == u8[unit + 0x8], go to next_order     # the thief's own territory ; 0x4518a4-0x4518aa
        if sx8(i8[territory + 0x20]) == -1, go to next_order     # unowned  ; 0x4518b0-0x4518b5
        if SpyCaughtRollAndRemove 0x4511dc(territory, unit, 2) != 0, go to next_order     # risk factor 2 ; 0x4518bb-0x4518c6
        if RandomBelowLimit 0x440678(100, 0x4a72e6) < sx16(i16[0x4b8868 + owner_race * 2]) (unsigned)     # 'StealTechM'; race table row 44, 20 for every race ; 0x4518cc-0x4518e5
            i32 technology = TechnologyToStealPick 0x450fc8(sx8(i8[unit + 0x8]), sx8(i8[territory + 0x20]))     # thief, victim; 0 when there is none ; 0x4518eb-0x4518fa
            if technology != 0                                   ; 0x4518fd-0x451901
                TechnologyLearn 0x44de3b(sx8(i8[unit + 0x8]), 0x498be4 + technology * 40)     # technology record; technology << 3 then x 5, wraps ; 0x451903-0x451918
                EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 9, unit + 0xb, u32[0x498bf8 + technology * 40], u32[0x4a1068 + sx8(i8[0x4ed50e + sx8(i8[territory + 0x20]) * 0x25e]) * 4], territory)     # post message 9: the unit's name, the technology's name, the victim's race name, the territory ; 0x45191d-0x451954
            else
                EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 10, unit + 0xb, territory, u32[0x4a1068 + sx8(i8[0x4ed50e + sx8(i8[territory + 0x20]) * 0x25e]) * 4], 0)     # post message 10: nothing to steal ; 0x451956-0x45197d
            end
            MissionResultDebugLabelIgnore 0x4512c2(unit, 0x4a72f1)     # 'stole tech' ; 0x451982-0x451988
        end
        UnitExperienceGain 0x451067(unit)     # after a failed roll too ; 0x45198d-0x45198e
        go to next_order                                         ; 0x451993
        # case 2, Subvert (F27.6), 0x451998
        if u8[territory + 0x20] == u8[unit + 0x8], go to next_order     # the subverter's own territory ; 0x451998-0x45199e
        if sx8(i8[territory + 0x20]) == -1, go to next_order     # unowned  ; 0x4519a4-0x4519a9
        if SpyCaughtRollAndRemove 0x4511dc(territory, unit, 2) != 0, go to next_order     # risk factor 2 ; 0x4519af-0x4519ba
        EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 13, unit + 0xb, u32[0x4a1068 + sx8(i8[0x4ed50e + sx8(i8[territory + 0x20]) * 0x25e]) * 4], territory, 0)     # post message 13 to the subverter's colony: its name, the victim's race name, the territory ; 0x4519c0-0x4519e7
        EventMessagePostWithLogValues 0x437118(sx8(i8[territory + 0x20]), 14, u32[0x4a1068 + sx8(i8[0x4ed50e + sx8(i8[unit + 0x8]) * 0x25e]) * 4], territory, 0, 0, sx8(i8[unit + 0x8]), sx16(i16[territory + 0x1a]))     # post message 14 to the territory's owner: the subverter's race name, the territory; log fields: the subverter's colony, the territory number ; 0x4519ec-0x451a1b
        i32 lowered = sx8(i8[territory + 0x27]) - 20     # morale - 20 ; 0x451a20-0x451a27
        u8[territory + 0x27] = trunc8(lowered if lowered >= 0 else 0)     # signed compare with 0 (a local holding 0); not below 0 ; 0x451a2a-0x451a41
        UnitExperienceGain 0x451067(unit)                        ; 0x451a44-0x451a45
        MissionResultDebugLabelIgnore 0x4512c2(unit, 0x4a72fc)     # ' subverted' ; 0x451a4a-0x451a50
        go to next_order                                         ; 0x451a55
        # case 3, Poison Land (F27.5, F27.6), 0x451a5a
        if u8[territory + 0x20] == u8[unit + 0x8], go to next_order     # the poisoner's own territory ; 0x451a5a-0x451a60
        if sx8(i8[territory + 0x20]) == -1, go to next_order     # unowned  ; 0x451a66-0x451a6b
        if SpyCaughtRollAndRemove 0x4511dc(territory, unit, 4) != 0, go to next_order     # risk factor 4 ; 0x451a71-0x451a7c
        EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 17, unit + 0xb, territory, 0, 0)     # post message 17 to the poisoner's colony ; 0x451a82-0x451a92
        EventMessagePostWithLogValues 0x437118(sx8(i8[territory + 0x20]), 16, u32[0x4a1068 + sx8(i8[0x4ed50e + sx8(i8[unit + 0x8]) * 0x25e]) * 4], territory, 0, 0, sx8(i8[unit + 0x8]), sx16(i16[territory + 0x1a]))     # post message 16 to the territory's owner: the poisoner's race name, the territory; log fields: the poisoner's colony, the territory number ; 0x451a97-0x451ac6
        EventRecordCreateInTerritory 0x447e60(3, territory, 2)     # crop plague, length 2; its result (0 when all 50 event slots are taken) is not tested ; 0x451acb-0x451ad0
        UnitExperienceGain 0x451067(unit)                        ; 0x451ad5-0x451ad6
        MissionResultDebugLabelIgnore 0x4512c2(unit, 0x4a7307)     # 'poisoned' ; 0x451adb-0x451ae1
        go to next_order                                         ; 0x451ae6
        # case 5, Steal Resources (F27.6), 0x451aeb
        if u8[territory + 0x20] == u8[unit + 0x8], go to next_order     # the thief's own territory; an unowned one is not refused ; 0x451aeb-0x451af1
        if SpyCaughtRollAndRemove 0x4511dc(territory, unit, 4) != 0, go to next_order     # risk factor 4 ; 0x451af7-0x451b02
        i32 best = 0     # 3/4 of the stock of the resource picked so far ; 0x451b08-0x451b0a
        i32 picked = 0     # the resource picked, 0 for none     ; 0x451b0d-0x451b0f
        i32 destination = StolenResourcesDestinationTerritory 0x45115a(sx8(i8[unit + 0x8]), territory)     # number of the thief's territory nearest by the route search, or -1 ; 0x451b12-0x451b18
        if destination == -1, go to next_order     # nothing is taken, no experience ; 0x451b1d-0x451b24
        i32 resource = 1     # 1 food to 10 art                  ; 0x451b2a
        while resource < 11     # signed; tested at the end of each pass; the first pass always runs ; 0x451b50-0x451b53
        {
            if i32[territory + 0x3a + resource * 4] > best (signed)     # the stock is more than 3/4 of the picked one's ; 0x451b2f-0x451b36
                best = (i32[territory + 0x3a + resource * 4] * 3) / 4     # 3 x stock wraps; signed, rounds toward zero (3 added before the shift when negative) ; 0x451b38-0x451b49
                picked = resource                                ; 0x451b4c
            end
            resource = resource + 1                              ; 0x451b4f
        }
        if picked == 0, go to next_order     # every stock is 0 or less ; 0x451b55-0x451b59
        i32[territory + 0x3a + picked * 4] = i32[territory + 0x3a + picked * 4] - sx16(trunc16(best))     # only the low 16 bits of the amount, sign-extended ; 0x451b5f-0x451b66
        i32[0x4f2458 + destination * 0x6ce + picked * 4] = i32[0x4f2458 + destination * 0x6ce + picked * 4] + sx16(trunc16(best))     # the destination's stock (territory records 0x4f241e of 0x6ce bytes, + 0x3a; offset imul 0x367, doubled in the address) ; 0x451b6a-0x451b7f
        EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 18, unit + 0xb, best, u32[0x4a111c + picked * 4], territory)     # post message 18 to the thief's colony: its name, the full 32-bit amount, the resource name ('tons of food', ...), the territory ; 0x451b82-0x451b9b
        EventMessagePostWithLogValues 0x437118(sx8(i8[territory + 0x20]), 19, best, u32[0x4a111c + picked * 4], territory, 0, sx8(i8[unit + 0x8]), sx16(i16[territory + 0x1a]))     # post message 19 to the territory's owner (-1 for an unowned one); log fields: the thief's colony, the territory number ; 0x451ba0-0x451bc1
        UnitExperienceGain 0x451067(unit)                        ; 0x451bc6-0x451bc7
        MissionResultDebugLabelIgnore 0x4512c2(unit, 0x4a7310)     # 'stole resources' ; 0x451bcc-0x451bd2
        go to next_order                                         ; 0x451bd7
        # case 8, Build Settlement (F27.6), 0x451bd9
        if call 0x41f3e0(territory) == 0, go to next_order     # the count of squares whose type 16-bit value (+ 0x142 + 32 x square) is not 0xfff: no building square, the mission stays ; 0x451bd9-0x451be1
        if u8[territory + 0x20] != u8[unit + 0x8] and sx8(i8[territory + 0x20]) != -1, go to next_order     # another colony's territory: the mission stays ; 0x451be3-0x451bf0
        if u8[territory + 0x20] != u8[unit + 0x8]     # unowned     ; 0x451bf2-0x451bf8
            TerritoryOwnerChange 0x441f8e(territory, sx8(i8[unit + 0x8]))     # the Colonizer's colony ; 0x451bfa-0x451c00
        end
        if BuildingOfFamilyFind 0x428d62(territory, 13, 0) == -1     # no Housing-family building, finished or not ; 0x451c05-0x451c10
            TerritoryShrineAndArtifactCheck 0x42306f(territory)     # native shrine message 59, artifact find ; 0x451c12-0x451c13
            EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 22, territory, 0, 0, 0)     # post message 22: a new settlement ; 0x451c18-0x451c26
            call 0x4294c2(territory, 1)     # places a Housing (building type 1), finished at once ; 0x451c2b-0x451c33
        else
            EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 23, territory, 0, 0, 0)     # post message 23: the Colonizer disbanded, 100 new colonists ; 0x451c35-0x451c43
        end
        UnitDisband 0x4227a4(unit)     # a Colonizer on land adds 100 colonists; the unit is removed ; 0x451c48-0x451c49
    end
    next_order: order_index = order_index + 1                    ; 0x451c4e
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x451c5b-0x451c61
```
