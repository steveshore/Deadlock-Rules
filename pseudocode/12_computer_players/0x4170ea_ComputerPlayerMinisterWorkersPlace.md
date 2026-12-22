# 0x4170ea ComputerPlayerMinisterWorkersPlace
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4170ea |
| Name | ComputerPlayerMinisterWorkersPlace |
| Range | 0x4170ea-0x41731a 560 sha256:ca23fa14831d91b27186da36ea5805945448d617c9ee9f2d8ab02a7c2e70b250 |
| System | 12 |
| File | 12_computer_players/0x4170ea_ComputerPlayerMinisterWorkersPlace.md |
| Status | written |
| Build order | 25 |
| Tracker | 560 |
| Rules | F33.7 + F33.6 |
| Arguments | stdcall ret 0x14; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the minister's slot record, player record + 0x5a + 0x56 x minister; the personalities pass the Labor slot, player record + 0x208); list:ptr@[ebp+0x10] (first entry of the colony's territory list ring; every call site passes 0x4b4d60; overwritten as the walk pointer); bar_mask:u32@[ebp+0x14] (bar kinds handled, bit 1 << kind: 4 construction for Defense, 0x1180 for the personalities, -1 every kind in the last staffing 0x416b34; the player's extra mask is added); credits:i32@[ebp+0x18] (credits allowed for moving colonists: 25 in the follow-up steps of War, Government, Commerce and Technology, 0 elsewhere; lowered by 25 per charged move) |
| Returns | none (eax holds what the last instruction left) |
| Reads | 0x4b534c:u32 extra worker mask by player number (0x20 research, 0x4000 trade, or 0); 0x4b51fc:i16 workers handed to each minister slot 0 to 5 and not yet placed (indexed by the slot's minister number); 0x4b51c4:i32 shared budget pool, 11 amounts (entry 0, credits, read); slot + 0x0 (i8 minister number), + 0xe (i16 granted credits), + 0x42 (u16 workers given); list entry + 0x0 (ptr territory), + 0x4 (ptr next entry); territory + 0x154 + 32 x square (ptr building of square 0 to 35, 0 when empty); building + 0x4 (u8 type, 0 none), + 0x5 (i8 family, 13 housing), + 0xe (u8 owning minister), + 0x19 + bar (u8 bar share, bars 0 to 4), + 0x1e + bar (u8 bar kind), + 0x23 (u8 unit type in queue place 0) |
| Writes | 0x4b51fc:i16 workers handed to each minister slot 0 to 5 and not yet placed (1 off per worker placed; 0 when the leftover is handed back); 0x4b51f0:u16 unplaced-workers mark by minister slot 0 to 5 (set to 1 when workers are handed back); slot + 0xe (u16 granted credits, 25 off per charged colonist move, not below 0); slot + 0x42 (u16 workers given, the leftover taken off, 16-bit, wraps); through callees: workers moved (0x428741), colonists moved (0x445dd5) |
| Random | none |
| Calls | 0x428741 ComputerPlayerBuildingIdleWorkerFromHousingAdd; 0x416bb5 ComputerPlayerColonistMoveSourceFind; 0x445dd5 SendMoveColonistsBetweenTerritories |
| Called by | 0x411b81 PsychoPsusieTurn; 0x411f14 TechademusTurn; 0x416b34 ComputerPlayerLastStaffingRun; 0x41800c DefenseMinisterOrders; 0x41875c CommerceMinisterOrders; 0x41881c CommerceMinisterFollowUp; 0x418a06 GovernmentMinisterOrders; 0x418a41 GovernmentMinisterFollowUp; 0x419eb9 TechnologyMinisterOrders; 0x419f75 TechnologyMinisterFollowUp; 0x41ba63 WarMinisterOrders; 0x41bbb3 WarMinisterFollowUp |
| Data | none |
| Tests |  |

## What it does

A minister staffs its own non-housing buildings that have a bar with a share of a kind in its mask (the player's extra worker mask added; a units bar only while a unit is queued): pass after pass over the colony's territories and their 36 squares, up to 4 idle workers per building per pass (0x428741), each one taken off the minister's handed-out count 0x4b51fc, until that count is 0 or a pass places nobody. When a worker cannot be added and the call allows credits, the grant plus the pool hold 25 credits or more and a source territory is found (searched from this territory's own entry), 100 colonists are moved in (command 30) and the add is tried again; a successful retry costs 25 of the grant (not below 0) and of the allowance; otherwise the rest of that territory is skipped for this pass. At the end, when workers are left and the call allowed credits, the minister is marked (0x4b51f0 = 1), its workers given (+0x42) lose the leftover and the leftover count becomes 0.

## How it is used

Called in the ministers' orders and follow-up steps after they set their bars (Defense orders 0x41800c with construction only and no credits), by the last staffing 0x416b34 for each minister with every kind and no credits, and by Psycho Psusie's and Techademus's turns for the Labor slot with mask 0x1180.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x28; push ebx; push esi; push edi ; 0x4170ea-0x4170f2
ptr slot = argument 2     # the minister's slot record; + 0 its minister number 0 to 5 ; 0x4170f3
ptr first_entry = argument 3; ptr entry = argument 3     # first entry of the colony's territory list ring; entry is argument 3 itself, overwritten as the walk goes on; each pass stops when the walk is back at first_entry ; 0x4170f6-0x4170f9
i32 credits_allowed_at_start = argument 5 ; 0x4170fc-0x4170ff
i32 workers_per_building_per_pass = 4 ; 0x417102
u32 bar_mask = argument 4 | u32[0x4b534c + argument 1 * 4]     # the player's extra worker mask (0x20 research, 0x4000 trade, or 0) is added; argument 4 keeps the result ; 0x417109-0x417113
while i16[0x4b51fc + sx8(i8[slot + 0]) * 2] > 0 (signed)     # workers handed to this minister and not yet placed; tested before the first pass ; 0x417116, 0x4172c2-0x4172ce
    i32 placed_this_pass = 0 ; 0x41711b-0x41711d
    while entry != first_entry     # tested at the end of each pass; the first pass always runs ; 0x4172b0-0x4172b6
        ptr territory = u32[entry + 0] ; 0x417120-0x417123
        i32 square = 0 ; 0x417125-0x417127
        while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41729d-0x4172a1
            ptr building = u32[territory + 0x154 + square * 32]     # 0 when the square is empty ; 0x41712a-0x417130
            if building != 0 and u8[building + 0x4] != 0 and sx8(i8[building + 0x5]) != 13 and u8[building + 0xe] == u8[slot + 0]     # a building, with a type, not housing (family 13), owned by this minister ; 0x417137-0x41715b
                i32 handled = 0 ; 0x417161-0x417163
                i32 bar = 0 ; 0x417166
                while bar < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x417199-0x41719c
                    if u8[building + 0x19 + bar] != 0 and (1 << (u8[building + 0x1e + bar] & 31)) & bar_mask != 0     # the bar has a share and its kind is one the minister handles ; 0x417168-0x41717d
                        if sx8(i8[building + 0x1e + bar]) != 11 or u8[building + 0x23] != 0     # a units bar (kind 11) counts only while a unit is in queue place 0 ; 0x41717f-0x41718d
                            handled = 1 ; 0x41718f
                            leave the bar loop ; 0x417196
                        end
                    end
                    bar = bar + 1 ; 0x417198
                end
                if handled != 0 ; 0x41719e-0x4171a2
                    i32 placed_here = 0 ; 0x4171a8-0x4171aa
                    if placed_here < workers_per_building_per_pass (signed)     # always true: 0 < 4 ; 0x4171ad-0x4171b3
                        while placed_here < workers_per_building_per_pass (signed)     # tested at the end of each pass; the first pass always runs ; 0x41728e-0x417294
                            if ComputerPlayerBuildingIdleWorkerFromHousingAdd 0x428741(territory, building) != 0     # one idle worker moved from a housing square of the territory ; 0x4171b9-0x4171c2
                                placed_this_pass = 1 ; 0x4171c4
                                u16[0x4b51fc + sx8(i8[slot + 0]) * 2] = trunc16(u16[0x4b51fc + sx8(i8[slot + 0]) * 2] - 1) ; 0x4171cb-0x4171ce
                                if u16[0x4b51fc + sx8(i8[slot + 0]) * 2] == 0, return     # every handed worker placed; jumps to the frame exit ; 0x4171d6-0x4171e7
                            else
                                # no worker could be added (no idle worker at home, or the building at its worker limit): move 100 colonists in and try again
                                while ComputerPlayerBuildingIdleWorkerFromHousingAdd 0x428741(territory, building) == 0     # tested at the end of each pass; the first pass always runs; a failed retry moves colonists again, uncharged ; 0x417233-0x41723c
                                    if sx16(i16[slot + 0xe]) + i32[0x4b51c4] < 25 (signed), go to next_territory     # the minister's credits grant plus the pool's credits ; 0x4171ec-0x4171f9
                                    if argument 5 <= 0 (signed), go to next_territory     # credits left for moves ; 0x4171ff-0x417203
                                    ptr source = ComputerPlayerColonistMoveSourceFind 0x416bb5(argument 1, territory, entry)     # the search starts at this territory's own entry ; 0x417209-0x417215
                                    if source == 0, go to next_territory ; 0x417218-0x41721c
                                    if SendMoveColonistsBetweenTerritories 0x445dd5(source, territory, 100, 0) == 0, go to next_territory     # command 30 ; 0x417222-0x417231
                                end
                                i32 grant_less_move_cost = sx16(i16[slot + 0xe]) - 25 ; 0x41723e-0x417245
                                i32 zero = 0 ; 0x417248-0x41724a
                                if zero > grant_less_move_cost (signed), u16[slot + 0xe] = trunc16(zero), else u16[slot + 0xe] = trunc16(grant_less_move_cost)     # the grant goes down by 25, not below 0; the pool is not charged ; 0x41724d-0x417260
                                argument 5 = argument 5 - 25 ; 0x417264
                                placed_this_pass = 1 ; 0x417268
                                u16[0x4b51fc + sx8(i8[slot + 0]) * 2] = trunc16(u16[0x4b51fc + sx8(i8[slot + 0]) * 2] - 1) ; 0x41726f-0x417272
                                if u16[0x4b51fc + sx8(i8[slot + 0]) * 2] == 0, return     # every handed worker placed; jumps to the frame exit ; 0x41727a-0x417285
                            end
                            placed_here = placed_here + 1 ; 0x41728b
                        end
                    end
                end
            end
            square = square + 1 ; 0x41729a
        end
        next_territory: entry = u32[entry + 0x4]     # the next entry of the ring ; 0x4172a7-0x4172ad
    end
    if placed_this_pass == 0, leave the pass loop     # nobody placed in this pass ; 0x4172bc-0x4172c0
end
if i16[0x4b51fc + sx8(i8[slot + 0]) * 2] > 0 (signed) and credits_allowed_at_start != 0     # workers left over, in a call that could move colonists ; 0x4172d4-0x4172e6
    u16[0x4b51f0 + sx8(i8[slot + 0]) * 2] = 1     # unplaced-workers mark: next time the minister asks for no workers ; 0x4172e8-0x4172eb
    u16[slot + 0x42] = trunc16(u16[slot + 0x42] - u16[0x4b51fc + sx8(i8[slot + 0]) * 2])     # the leftover workers are taken off its workers given ; 0x4172f5-0x417300
    u16[0x4b51fc + sx8(i8[slot + 0]) * 2] = 0 ; 0x417304-0x417307
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14 ; 0x417311-0x417317
```
