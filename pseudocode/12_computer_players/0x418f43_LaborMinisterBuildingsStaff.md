# 0x418f43 LaborMinisterBuildingsStaff
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x418f43 |
| Name | LaborMinisterBuildingsStaff |
| Range | 0x418f43-0x4192ff 956 sha256:fe252a44c4932912080968fe9391e0088cc07294b782b932522ad98ad7b85107 |
| System | 12 |
| File | 12_computer_players/0x418f43_LaborMinisterBuildingsStaff.md |
| Status | written |
| Build order | 25 |
| Tracker | 597 |
| Rules | F33.13 + F33.7 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number 0 to 6, passed on to the callees); slot:ptr@[ebp+0xc] (the Labor minister's slot in the player record); list:ptr@[ebp+0x10] (an entry of the colony's territory list ring, both callers pass 0x4b4d60; walked once round per stage, and the argument itself is the walking pointer) |
| Returns | none |
| Reads | 0x4b51fc:i16 workers handed to each minister slot 0 to 5 and not yet placed (6 entries, indexed by slot + 0); 0x4b5878:i32 the Labor minister's food need (colonists / 100 summed per territory, 0 for a race with riot threshold 0); 0x4b51c4:i32 the colony's budget pool, credits (first of 11 32-bit numbers); 0x4dd898:i32 morale component 0, the territory's current morale; 0x4dd8b8:i32 morale component 8, the total of components 0 to 7 before the limits; 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number: territory record by number); slot + 0x0 (i8 minister position), + 0xe (i16 credits grant), + 0x42 (u16 workers given); list entry + 0x0 (ptr territory), + 0x4 (ptr next entry); territory + 0x154 + 32 x square (ptr building of each of the 36 squares, 0 for none); building + 0x4 (u8 type, 0 = record not in use), + 0x5 (i8 family: 1 farm, 13 housing), + 0x8 (i16 territory number), + 0xe (u8 owning minister position), + 0x14 (u16 labor left, 0 when finished) |
| Writes | building + 0x12 (u16 tried mark: set to 0 on every farm of this minister at the start, set to 1 on a farm to which no worker could be added); slot + 0xe (i16 credits grant, lowered by 25 but not below 0 for each colonist move that ends with a worker added); 0x4b51f0:u16 unplaced-workers mark by minister position (this minister's set to 1 when workers are left); slot + 0x42 (u16 workers given, lowered by the workers left) |
| Random | none |
| Calls | 0x418a96 LaborMinisterFoodOutputOfFarms; 0x4129a9 ComputerPlayerBuildingWithLargestWorkerGain; 0x428741 ComputerPlayerBuildingIdleWorkerFromHousingAdd; 0x416bb5 ComputerPlayerColonistMoveSourceFind; 0x445dd5 SendMoveColonistsBetweenTerritories; 0x42a312 TerritoryProductionBarsApply; 0x43fd2c MoraleForecastOfTerritory; 0x412e57 ComputerPlayerBuildingBarIndexOfKind |
| Called by | 0x419696 LaborMinisterOrders; 0x41970e LaborMinisterFollowUp |
| Data | none |
| Tests |  |

## What it does

The Labor minister places the workers it was handed (spec F33.13): first one at a time on the farm where one more worker adds the most food, while its farms' actual food output is below the food need (moving 100 colonists in for 25 credits of its grant when the farm's territory has no idle worker, and marking a farm to which no worker could be added); then in each territory on its buildings with a culture bar while the territory's morale total is under 100, a worker added while morale is falling not counted; then in passes on its non-housing buildings that are unfinished or have an upgrade bar. Workers still left set the minister's unplaced-workers mark and are taken off its workers given.

## How it is used

Called by the Labor minister's orders 0x419696 and follow-up 0x41970e, each with list 0x4b4d60 after the food need 0x4b5878 is set. The morale forecasts TerritoryProductionBarsApply 0x42a312(territory, 0, 1), production pass 1 with apply flag 0, which first re-runs the territory's automatic worker assignment 0x4281d3; its art roll (RandomBelowLimit 0x440678 at 0x42a497) needs the apply flag, so this routine and its callees draw no random number.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x30; push ebx; push esi; push edi ; 0x418f43-0x418f4b
ptr slot = argument 2     # the Labor minister's slot in the player record ; 0x418f4c
ptr list_start = argument 3; ptr node = argument 3     # node is argument 3 itself, the walking list entry; list_start is kept in [ebp-4] ; 0x418f4f-0x418f52
i32 workers_left = sx16(i16[0x4b51fc + sx8(i8[slot + 0]) * 2])     # workers handed to this minister and not yet placed; a local copy, 0x4b51fc is not changed ; 0x418f55-0x418f60
i32 food = LaborMinisterFoodOutputOfFarms 0x418a96(argument 1, slot, node, 0, 0)     # argument 1 the player number; actual food output of its farms; kept in eax through the clearing loop ; 0x418f63-0x418f6e
// clear the tried marks of the minister's farms in every territory of the list
while node != list_start     # tested at the end of each pass; the first pass always runs ; 0x418fba-0x418fc0
    ptr territory = u32[node + 0]                                    ; 0x418f73-0x418f76
    i32 square = 0                                                   ; 0x418f78-0x418f7a
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x418fab-0x418faf
        ptr building = u32[territory + 0x154 + square * 32]     # building on the square, 0 for none ; 0x418f7d-0x418f83
        if building != 0 and u8[building + 4] != 0 and sx8(i8[building + 5]) == 1 and u8[building + 0xe] == u8[slot + 0]     # in use, family 1 farm, owned by this minister ; 0x418f8a-0x418fa0
            u16[building + 0x12] = 0     # clear the tried mark ; 0x418fa2
        end
        square = square + 1                                          ; 0x418fa8
    end
    node = u32[node + 4]     # next entry; node is back at list_start after the last pass ; 0x418fb1-0x418fb7
end
// farms: one worker at a time to the farm that gains the most food, while food is below the need
while food < i32[0x4b5878] (signed) and workers_left > 0 (signed)     # 0x4b5878 the food need; the code jumps to this test first ; 0x418fc2, 0x4190a7-0x4190b3
    i32 added = 0                                                    ; 0x418fc7-0x418fc9
    ptr farm = ComputerPlayerBuildingWithLargestWorkerGain 0x4129a9(argument 1, 0xc, slot, node)     # food bar; skips farms with the tried mark ; 0x418fcc-0x418fd5
    if farm == 0, go to culture                                      ; 0x418fda-0x418fde
    ptr farm_territory = 0x4f241e + sx16(i16[farm + 8]) * 0x6ce     # territory record by the building's territory number; product signed, low 32 bits ; 0x418fe4-0x418fee
    if ComputerPlayerBuildingIdleWorkerFromHousingAdd 0x428741(farm_territory, farm) != 0     ; 0x418ff4-0x418ffd
        added = 1                                                    ; 0x418fff
        workers_left = workers_left - 1; if workers_left == 0, go to culture     # skips the food check ; 0x419006-0x419009
        go to farm_recheck                                           ; 0x41900f
    end
    farm_move: if sx16(i16[slot + 0xe]) + i32[0x4b51c4] < 25 (signed), go to farm_recheck     # credits grant plus the pool's credits ; 0x419011-0x41901e
    ptr source = ComputerPlayerColonistMoveSourceFind 0x416bb5(argument 1, farm_territory, node) ; 0x419020-0x41902c
    if source == 0, go to farm_recheck                               ; 0x41902f-0x419033
    if SendMoveColonistsBetweenTerritories 0x445dd5(source, farm_territory, 100, 0) == 0, go to farm_recheck     # command 30 ; 0x419035-0x419044
    if ComputerPlayerBuildingIdleWorkerFromHousingAdd 0x428741(farm_territory, farm) == 0, go to farm_move     # moves again, nothing charged yet ; 0x419046-0x41904f
    i32 grant_less_25 = sx16(i16[slot + 0xe]) - 25                   ; 0x419051-0x419058
    i32 zero = 0                                                     ; 0x41905b-0x41905d
    if zero > grant_less_25 (signed), u16[slot + 0xe] = trunc16(zero) else u16[slot + 0xe] = trunc16(grant_less_25)     # credits grant lowered by 25, not below 0; the pool is not charged ; 0x419060-0x419073
    added = 1                                                        ; 0x419077
    workers_left = workers_left - 1; if workers_left == 0, go to culture     # skips the food check ; 0x41907e-0x419081
    farm_recheck: food = LaborMinisterFoodOutputOfFarms 0x418a96(argument 1, slot, node, 0, 0) ; 0x419083-0x41908e
    if food > i32[0x4b5878] (signed), go to culture                 ; 0x419093-0x419099
    if added == 0, u16[farm + 0x12] = 1     # tried mark: no worker could be added ; 0x41909b-0x4190a1
end
// culture: per territory, workers to its culture buildings while the morale total is under 100
culture: node = list_start                                           ; 0x4190b9-0x4190bc
while node != list_start     # tested at the end of each pass; the first pass always runs ; 0x419186-0x41918c
    territory = u32[node + 0]                                        ; 0x4190bf-0x4190c2
    TerritoryProductionBarsApply 0x42a312(territory, 0, 1)     # production of the territory, apply flag 0 (forecast only), pass 1 ; 0x4190c4-0x4190c9
    MoraleForecastOfTerritory 0x43fd2c(territory)     # result unused; fills the morale components 0x4dd898-0x4dd8bc ; 0x4190ce-0x4190cf
    square = 0                                                       ; 0x4190d4-0x4190d6
    # 0x4dd8b8 the morale total before the limits, 0x4dd898 the current morale; total < current means morale is falling
    while square < 36 (signed) and (workers_left > 0 (signed) or i32[0x4dd8b8] < i32[0x4dd898] (signed)) and i32[0x4dd8b8] < 100 (signed)     # the code jumps to this test first ; 0x4190d9, 0x419157-0x419177
        building = u32[territory + 0x154 + square * 32]             ; 0x4190db-0x4190e1
        if building != 0 and u8[building + 4] != 0                   ; 0x4190e8-0x4190f0
            if ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 7) != -1 and u8[building + 0xe] == u8[slot + 0]     # has a culture bar, owned by this minister ; 0x4190f2-0x419102
                while (workers_left >= 0 (signed) or i32[0x4dd8b8] < i32[0x4dd898] (signed)) and i32[0x4dd8b8] < 100 (signed)     # the code jumps to this test first; >= 0 here, > 0 in the square loop ; 0x419104, 0x419138-0x419152
                    if ComputerPlayerBuildingIdleWorkerFromHousingAdd 0x428741(territory, building) == 0, break     # to the next square ; 0x419106-0x41910f
                    if i32[0x4dd8b8] >= i32[0x4dd898] (signed)     # not falling, judged on the forecast made before this worker ; 0x419111-0x41911c
                        workers_left = workers_left - 1              ; 0x41911e
                        if workers_left <= 0 (signed), break     # to the next square ; 0x419121-0x419126
                    end
                    TerritoryProductionBarsApply 0x42a312(territory, 0, 1)     # forecast again ; 0x419128-0x41912d
                    MoraleForecastOfTerritory 0x43fd2c(territory)    ; 0x419132-0x419133
                end
            end
        end
        square = square + 1                                          ; 0x419154
    end
    node = u32[node + 4]                                             ; 0x41917d-0x419183
end
// construction and upgrade: passes over the minister's non-housing buildings that are unfinished or have an upgrade bar
node = list_start                                                    ; 0x419192-0x419195
i32 colonists_moved = 0     # set by the first successful move; no move is tried after it in this stage ; 0x419198-0x41919a
if workers_left > 0 (signed)                                         ; 0x41919d-0x4191a1
    while placed_any != 0 and workers_left > 0 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4192cb-0x4192d5
        i32 placed_any = 0                                           ; 0x4191a7-0x4191a9
        while node != list_start     # tested at the end of each pass; the first pass always runs ; 0x4192bf-0x4192c5
            territory = u32[node + 0]                                ; 0x4191ac-0x4191af
            square = 0                                               ; 0x4191b1-0x4191b3
            while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4192ac-0x4192b0
                building = u32[territory + 0x154 + square * 32]     ; 0x4191b6-0x4191bc
                if building != 0 and u8[building + 4] != 0 and sx8(i8[building + 5]) != 13 and u8[building + 0xe] == u8[slot + 0]     # in use, not housing (family 13), owned by this minister ; 0x4191c3-0x4191e7
                    if u16[building + 0x14] != 0 or ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 0x11) != -1     # labor left (unfinished), or an upgrade bar ; 0x4191ed-0x4191fd
                        if ComputerPlayerBuildingIdleWorkerFromHousingAdd 0x428741(territory, building) != 0 ; 0x419203-0x41920c
                            placed_any = 1                           ; 0x41920e
                            workers_left = workers_left - 1; if workers_left == 0, go to next_territory     # else on to the next square ; 0x419215-0x41921e
                        else
                            if u16[building + 0x14] != 0 and colonists_moved == 0     # unfinished buildings only ; 0x419223-0x41922e
                                construction_move: if sx16(i16[slot + 0xe]) + i32[0x4b51c4] < 25 (signed), go to next_territory ; 0x419230-0x41923d
                                source = ComputerPlayerColonistMoveSourceFind 0x416bb5(argument 1, territory, node)     # the search starts at the current entry ; 0x41923f-0x41924b
                                if source == 0, go to next_territory ; 0x41924e-0x419252
                                if SendMoveColonistsBetweenTerritories 0x445dd5(source, territory, 100, 0) == 0, go to next_territory     # command 30 ; 0x419254-0x419263
                                colonists_moved = 1                  ; 0x419265
                                if ComputerPlayerBuildingIdleWorkerFromHousingAdd 0x428741(territory, building) == 0, go to construction_move     # moves again, nothing charged yet ; 0x41926c-0x419275
                                grant_less_25 = sx16(i16[slot + 0xe]) - 25 ; 0x419277-0x41927e
                                zero = 0                             ; 0x419281-0x419283
                                if zero > grant_less_25 (signed), u16[slot + 0xe] = trunc16(zero) else u16[slot + 0xe] = trunc16(grant_less_25)     # grant lowered by 25, not below 0 ; 0x419286-0x419299
                                placed_any = 1                       ; 0x41929d
                                workers_left = workers_left - 1; if workers_left == 0, go to next_territory ; 0x4192a4-0x4192a7
                            end
                        end
                    end
                end
                square = square + 1                                  ; 0x4192a9
            end
            next_territory: node = u32[node + 4]     # the walk goes on to the later territories even when workers_left reached 0 ; 0x4192b6-0x4192bc
        end
    end
end
// leftovers handed back
if workers_left > 0 (signed)                                         ; 0x4192db-0x4192df
    u16[0x4b51f0 + sx8(i8[slot + 0]) * 2] = 1     # this minister's unplaced-workers mark ; 0x4192e1-0x4192e4
    u16[slot + 0x42] = trunc16(u16[slot + 0x42] - trunc16(workers_left))     # workers given, less those not placed ; 0x4192ee-0x4192f2
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x4192f6-0x4192fc
```
