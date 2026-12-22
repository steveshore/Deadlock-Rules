# 0x42351d TerritoryUnitPlacementCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42351d |
| Name | TerritoryUnitPlacementCheck |
| Range | 0x42351d-0x4239d9 1212 sha256:afe21ab433dab9103857ed95917e4b510f804826de33f5f84cd0b4da73802447 |
| System | 2 |
| File | 02_turn_flow/0x42351d_TerritoryUnitPlacementCheck.md |
| Status | written |
| Build order | 7 |
| Tracker | 785 |
| Rules | F23.4 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | none |
| Reads | 0x477dd5:text DEBUG.TXT line 'An army was left in the invaders list after all was said and done.'; 0x498520:i32 land stack limits, 4 categories; 0x498530:i32 sea stack limits, 4 categories; 0x477a34:i32 16 zero bytes (sea counts start); 0x477a44:i32 16 zero bytes (land counts start); 0x477a54:i32 16 zero bytes (invader counts start); 0x498551:i8 unit table move type (table 0x498540 + 0x11, 24-byte records); 0x4de8e8:i32 unit order list, 560 record numbers; 0x56545e:unit records, 560 of 0x5c bytes; territory + 0x7a (ptr first invader), + 0x76 (ptr first defender), + 0x20 (u8 owner), + 0x21 (u8 land flag, 0 = sea); unit + 0x54 (ptr next), + 6 (i8 type), + 7 (i8 class), + 8 (i8 owner), + 0xb (name), + 0x28 (i16 experience), + 0x3c (ptr territory), + 0x48 (ptr ship); ship + 0x48 (3 x ptr cargo) |
| Writes | territory unit lists through 0x422318 and 0x4227fb |
| Random | none |
| Calls | 0x422ff1 UnitIsOnCovertMission; 0x430287 DebugLogMessageWrite; 0x4227fb UnitRemoveWithCargo; 0x422318 UnitListMoveUnit; 0x430b7a SeaStackCategoryOfUnit; 0x442be2 UnitOrderListBuild; 0x4239d9 UnitRankFromExperience; 0x437021 EventMessagePost; 0x461e8c; 0x430dea LandStackCategoryOfUnit |
| Called by | 0x441fd2 TerritoriesRefreshAtEndOfTurn |
| Data | units.csv |
| Tests |  |

## What it does

Checks the units left in one territory after the after-battle clean-up and enforces the stack limits (spec F23.4 .201624). In order:

1. Each invader (territory + 0x7a) that is neither an aircraft (class, unit + 7, equal to 3) nor on a covert mission (0x422ff1) gets the DEBUG.TXT line "An army was left in the invaders list after all was said and done." and is removed (0x4227fb).
2. Each defender (territory + 0x76) whose owner (unit + 8) is not the territory's owner (+ 0x20) moves to the invaders when it is on a covert mission (0x422318); otherwise it gets the DEBUG.TXT line "A defender was present who didn't own the territory!" and is removed.
3. The owner's stack limits. On a sea territory (territory + 0x21 equal to 0) the defenders are counted by the sea categories (0x430b7a) against the limits at 0x498530 (3, 9, 3, 4); on land by the land categories (0x430dea) against 0x498520 (4, 2, 3, 4). For each category from 0 to 3, while its count is over its limit, one unit is disbanded: the candidates are all unit records in use (type, unit + 6, not 0) of that category whose territory (+ 0x3c) is this one and whose owner is the territory's owner, taken in the order of the unit order list 0x4de8e8, which 0x442be2 rebuilds before each search (record numbers sorted by serial number, F27.1). The one chosen has the lowest rank (0x4239d9 of the experience, signed 16-bit + 0x28), then the lowest unit type (signed byte), then the least experience; on a full tie the first in that order stays chosen. Its owner gets message 29 with its name and the territory (0x437021), the count goes down by 1, and the unit is removed. If no candidate is found, the DEBUG.TXT line "Couldn't fix overstacking in %s" is written (0x461e8c, sprintf, with the territory record's address as the text) and the same count is tested again, so the loop never ends. This can happen at sea: the units are counted once, and the cargo that 0x4227fb removes with a disbanded ship is not taken off the count of category 1. Squads on the ships that stay are therefore disbanded too (4 ships with 3 squads each leave 3 ships and 6 squads, 5 leave 3 and 3, 6 leave 3 and 0), and when more than 9 units of category 1 go down with the ships the loop does not end. Run in the exe's own code on 2026-12-22: 7 ships with 2 squads each return (3 ships and 1 squad left); 7 with 3 squads and 8 with 2 squads never return and write the line again and again.
4. At sea only, after the stack limits: each defender whose type moves on the ground (move type, unit table byte 17, equal to 1) and points to a ship (unit + 0x48 not 0) that does not list it in its three cargo slots (ship + 0x48, + 0x4c, + 0x50) gets the DEBUG.TXT line "Stowaway Unit on Ship!" and is removed. One with no ship gets the line "Ground Unit in water without transport!" and stays.
5. For each colony slot from 0 to 6: its units in the invaders list are counted by the land categories (0x430dea, at sea as well) and held to the land limits 0x498520 in the same way, with the same choice among that colony's units in the territory, message 29, and the DEBUG.TXT line "Couldn't fix invader overstacking in %s" when none is found.

No random number is drawn.

## How it is used

Called only by TerritoriesRefreshAtEndOfTurn 0x441fd2 (at 0x4420a5), for each territory from 1 up, right after TerritoryCleanUpAfterBattle 0x4232da, when its argument is 0 (not when a save is loaded).

## Pseudocode

```
frame push ebp; mov ebp, esp; reserve 0x350 bytes; push ebx, esi, edi ; 0x42351d-0x423528
# local i32 arrays of 4: sea_counts at ebp - 0x30, land_counts at ebp - 0x140, invader_counts at ebp - 0x250; text buffers at ebp - 0x130, ebp - 0x240, ebp - 0x350
# step 1: stray invaders
ptr territory = argument 1; ptr unit = u32[territory + 0x7a]     # first invader ; 0x423529-0x42352c
if unit == 0, go to defenders                                   ; 0x42352f-0x423531
invader_loop: ptr next = u32[unit + 0x54]                       ; 0x423533
if sx8(i8[unit + 7]) class == 3, go to invader_next     # aircraft ; 0x423536-0x42353d
if call 0x422ff1(unit) != 0, go to invader_next     # on a covert mission ; 0x42353f-0x423547
DebugLogMessageWrite 0x430287(0x477dd5 "An army was left in the invaders list after all was said and done.")     # DEBUG.TXT line ; 0x423549-0x42354e
call 0x4227fb(unit)     # remove the unit and its cargo         ; 0x423553-0x423554
invader_next: unit = next                                       ; 0x423559
if unit != 0, go to invader_loop                                ; 0x42355b-0x42355d
# step 2: defenders of another colony
defenders: unit = u32[territory + 0x76]                         ; 0x42355f-0x423562
if unit == 0, go to stack_limits                                ; 0x423565-0x423567
defender_loop: next = u32[unit + 0x54]                          ; 0x423569
if u8[unit + 8] owner == u8[territory + 0x20] owner, go to defender_next ; 0x42356c-0x423575
if call 0x422ff1(unit) != 0     # on a covert mission           ; 0x423577-0x42357f
    call 0x422318(unit, territory, territory + 0x76, territory + 0x7a)     # move to invaders ; 0x423581-0x423593
    go to defender_next                                         ; 0x423598
end
DebugLogMessageWrite 0x430287(0x477e18 "A defender was present who didn't own the territory!")     # DEBUG.TXT line ; 0x42359a-0x42359f
call 0x4227fb(unit)                                             ; 0x4235a4-0x4235a5
defender_next: unit = next                                      ; 0x4235aa
if unit != 0, go to defender_loop                               ; 0x4235ac-0x4235ae
# step 3: the owner's stack limits
stack_limits: if u8[territory + 0x21] != 0, go to land     # 0 = sea territory ; 0x4235b0-0x4235b7
sea_counts[0..3] = 0     # copied from the 16 zero bytes at 0x477a34 ; 0x4235bd-0x4235ca
unit = u32[territory + 0x76]                                    ; 0x4235cc-0x4235cf
if unit == 0, go to sea_category_start                          ; 0x4235d2-0x4235d4
sea_count_loop: sea_counts[call 0x430b7a(unit)] += 1     # sea category of the unit ; 0x4235d6-0x4235dc
unit = u32[unit + 0x54]                                         ; 0x4235e0
if unit != 0, go to sea_count_loop                              ; 0x4235e3-0x4235e5
sea_category_start: i32 category = 0; go to sea_limit_test      ; 0x4235e7-0x4235ec
sea_search: ptr chosen = 0; i32 chosen_rank = 0                 ; 0x4235f1-0x4235f5
call 0x442be2()     # unit order list 0x4de8e8: record numbers 0 to 559 sorted by serial number ; 0x4235f8
i32 position = 0                                                ; 0x4235fd
sea_candidate: unit = 0x56545e + i32[0x4de8e8 + position * 4] * 0x5c ; 0x4235ff-0x423607
if u8[unit + 6] type == 0, go to sea_candidate_next             ; 0x42360d-0x423611
if call 0x430b7a(unit) != category, go to sea_candidate_next    ; 0x423613-0x42361c
if u32[unit + 0x3c] territory != territory, go to sea_candidate_next ; 0x42361e-0x423624
if u8[unit + 8] owner != u8[territory + 0x20] owner, go to sea_candidate_next ; 0x423626-0x42362f
i32 rank = call 0x4239d9(sx16(i16[unit + 0x28]) experience)     # 0, 1 or 2 ; 0x423631-0x423636
if chosen == 0, go to sea_take                                  ; 0x42363b-0x42363d
if rank < chosen_rank (signed), go to sea_take                  ; 0x42363f-0x423642
if rank == chosen_rank and i8[unit + 6] type < i8[chosen + 6] type (signed), go to sea_take ; 0x423644-0x42364f
if rank != chosen_rank, go to sea_candidate_next                ; 0x423651-0x423654
if u8[unit + 6] type != u8[chosen + 6] type, go to sea_candidate_next ; 0x423656-0x42365c
if i16[unit + 0x28] experience >= i16[chosen + 0x28] experience (signed), go to sea_candidate_next ; 0x42365e-0x423666
sea_take: chosen = unit; chosen_rank = rank                     ; 0x423668-0x42366a
sea_candidate_next: position = position + 1                     ; 0x42366d
if position < 560 (signed), go to sea_candidate                 ; 0x42366e-0x423674
if chosen == 0, go to sea_not_fixed                             ; 0x423676-0x423678
sea_counts[category] -= 1                                       ; 0x42367a-0x42367d
EventMessagePost 0x437021(sx8(i8[chosen + 8]) owner, 29, chosen + 0xb name, territory, 0, 0)     # post message 29, unit disbanded ; 0x423681-0x423693
call 0x4227fb(chosen)                                           ; 0x423698-0x423699
go to sea_limit_test                                            ; 0x42369e
sea_not_fixed: call 0x461e8c(text at ebp - 0x130, 0x477e4d "Couldn't fix overstacking in %s", territory)     # sprintf ; 0x4236a0-0x4236b4
DebugLogMessageWrite 0x430287(text at ebp - 0x130)     # DEBUG.TXT line ; 0x4236b7-0x4236be
sea_limit_test: if sea_counts[category] > i32[0x498530 + category * 4] sea_limit (signed), go to sea_search ; 0x4236c3-0x4236d4
category = category + 1                                         ; 0x4236da
if category < 4 (signed), go to sea_limit_test                  ; 0x4236dd-0x4236e1
# step 4: stowaways (sea only)
unit = u32[territory + 0x76]                                    ; 0x4236e3-0x4236e6
if unit == 0, go to invader_limits                              ; 0x4236e9-0x4236eb
stowaway_loop: next = u32[unit + 0x54]     # kept at ebp - 4   ; 0x4236f1-0x4236f4
if sx8(i8[0x498540 + sx8(i8[unit + 6]) type * 24 + 0x11]) move_type - 1 != 0, go to stowaway_next     # not a ground unit ; 0x4236f7-0x423707
ptr ship = u32[unit + 0x48]                                     ; 0x423709
if ship == 0, go to no_transport                                ; 0x42370c-0x42370e
i32 carried = 0; i32 slot = 0                                   ; 0x423710-0x423712
cargo_loop: if unit == u32[ship + 0x48 + slot * 4]              ; 0x423714-0x423718
    carried = 1; go to cargo_done                               ; 0x42371a-0x42371f
end
slot = slot + 1                                                 ; 0x423721
if slot < 3 (signed), go to cargo_loop                          ; 0x423722-0x423725
cargo_done: if carried != 0, go to stowaway_next                ; 0x423727-0x423729
DebugLogMessageWrite 0x430287(0x477e6d "Stowaway Unit on Ship!")     # DEBUG.TXT line ; 0x42372b-0x423730
call 0x4227fb(unit)                                             ; 0x423735-0x423736
go to stowaway_next                                             ; 0x42373b
no_transport: DebugLogMessageWrite 0x430287(0x477e84 "Ground Unit in water without transport!")     # DEBUG.TXT line only; the unit stays ; 0x42373d-0x423742
stowaway_next: unit = next                                      ; 0x423747
if unit != 0, go to stowaway_loop                               ; 0x42374a-0x42374c
go to invader_limits                                            ; 0x42374e
land: land_counts[0..3] = 0     # copied from the 16 zero bytes at 0x477a44 ; 0x423753-0x423763
unit = u32[territory + 0x76]                                    ; 0x423765-0x423768
if unit == 0, go to land_category_start                         ; 0x42376b-0x42376d
land_count_loop: land_counts[call 0x430dea(unit)] += 1     # land category of the unit ; 0x42376f-0x423775
unit = u32[unit + 0x54]                                         ; 0x42377c
if unit != 0, go to land_count_loop                             ; 0x42377f-0x423781
land_category_start: category = 0; go to land_limit_test        ; 0x423783-0x423788
land_search: chosen = 0; chosen_rank = 0                        ; 0x42378d-0x423791
call 0x442be2()                                                 ; 0x423794
position = 0                                                    ; 0x423799
land_candidate: unit = 0x56545e + i32[0x4de8e8 + position * 4] * 0x5c ; 0x42379b-0x4237a3
if u8[unit + 6] type == 0, go to land_candidate_next            ; 0x4237a9-0x4237ad
if call 0x430dea(unit) != category, go to land_candidate_next   ; 0x4237af-0x4237b8
if u32[unit + 0x3c] territory != territory, go to land_candidate_next ; 0x4237ba-0x4237c0
if u8[unit + 8] owner != u8[territory + 0x20] owner, go to land_candidate_next ; 0x4237c2-0x4237cb
rank = call 0x4239d9(sx16(i16[unit + 0x28]) experience)         ; 0x4237cd-0x4237d2
if chosen == 0, go to land_take                                 ; 0x4237d7-0x4237d9
if rank < chosen_rank (signed), go to land_take                 ; 0x4237db-0x4237de
if rank == chosen_rank and i8[unit + 6] type < i8[chosen + 6] type (signed), go to land_take ; 0x4237e0-0x4237eb
if rank != chosen_rank, go to land_candidate_next               ; 0x4237ed-0x4237f0
if u8[unit + 6] type != u8[chosen + 6] type, go to land_candidate_next ; 0x4237f2-0x4237f8
if i16[unit + 0x28] experience >= i16[chosen + 0x28] experience (signed), go to land_candidate_next ; 0x4237fa-0x423802
land_take: chosen = unit; chosen_rank = rank                    ; 0x423804-0x423806
land_candidate_next: position = position + 1                    ; 0x423809
if position < 560 (signed), go to land_candidate                ; 0x42380a-0x423810
if chosen == 0, go to land_not_fixed                            ; 0x423812-0x423814
land_counts[category] -= 1                                      ; 0x423816-0x423819
EventMessagePost 0x437021(sx8(i8[chosen + 8]) owner, 29, chosen + 0xb name, territory, 0, 0)     # post message 29 ; 0x423820-0x423832
call 0x4227fb(chosen)                                           ; 0x423837-0x423838
go to land_limit_test                                           ; 0x42383d
land_not_fixed: call 0x461e8c(text at ebp - 0x240, 0x477e4d "Couldn't fix overstacking in %s", territory)     # sprintf ; 0x42383f-0x423853
DebugLogMessageWrite 0x430287(text at ebp - 0x240)     # DEBUG.TXT line ; 0x423856-0x42385d
land_limit_test: if land_counts[category] > i32[0x498520 + category * 4] land_limit (signed), go to land_search ; 0x423862-0x423876
category = category + 1                                         ; 0x42387c
if category < 4 (signed), go to land_limit_test                 ; 0x42387f-0x423883
# step 5: each colony's invaders, land limits
invader_limits: i32 colony = 0                                  ; 0x423885-0x423887
colony_loop: invader_counts[0..3] = 0     # copied from the 16 zero bytes at 0x477a54 ; 0x42388a-0x42389a
unit = u32[territory + 0x7a]                                    ; 0x42389c-0x42389f
if unit == 0, go to invader_category_start                      ; 0x4238a2-0x4238a4
invader_count_loop: if sx8(i8[unit + 8]) owner == colony, invader_counts[call 0x430dea(unit)] += 1 ; 0x4238a6-0x4238b5
unit = u32[unit + 0x54]                                         ; 0x4238bc
if unit != 0, go to invader_count_loop                          ; 0x4238bf-0x4238c1
invader_category_start: category = 0; go to invader_limit_test  ; 0x4238c3-0x4238c8
invader_search: chosen = 0; chosen_rank = 0                     ; 0x4238cd-0x4238d1
call 0x442be2()                                                 ; 0x4238d4
position = 0                                                    ; 0x4238d9
invader_candidate: unit = 0x56545e + i32[0x4de8e8 + position * 4] * 0x5c ; 0x4238db-0x4238e3
if u8[unit + 6] type == 0, go to invader_candidate_next         ; 0x4238e9-0x4238ed
if sx8(i8[unit + 8]) owner != colony, go to invader_candidate_next ; 0x4238ef-0x4238f6
if call 0x430dea(unit) != category, go to invader_candidate_next ; 0x4238f8-0x423901
if u32[unit + 0x3c] territory != territory, go to invader_candidate_next ; 0x423903-0x423909
rank = call 0x4239d9(sx16(i16[unit + 0x28]) experience)         ; 0x42390b-0x423910
if chosen == 0, go to invader_take                              ; 0x423915-0x423917
if rank < chosen_rank (signed), go to invader_take              ; 0x423919-0x42391c
if rank == chosen_rank and i8[unit + 6] type < i8[chosen + 6] type (signed), go to invader_take ; 0x42391e-0x423929
if rank != chosen_rank, go to invader_candidate_next            ; 0x42392b-0x42392e
if u8[unit + 6] type != u8[chosen + 6] type, go to invader_candidate_next ; 0x423930-0x423936
if i16[unit + 0x28] experience >= i16[chosen + 0x28] experience (signed), go to invader_candidate_next ; 0x423938-0x423940
invader_take: chosen = unit; chosen_rank = rank                 ; 0x423942-0x423944
invader_candidate_next: position = position + 1                 ; 0x423947
if position < 560 (signed), go to invader_candidate             ; 0x423948-0x42394e
if chosen == 0, go to invader_not_fixed                         ; 0x423950-0x423952
invader_counts[category] -= 1                                   ; 0x423954-0x423957
EventMessagePost 0x437021(sx8(i8[chosen + 8]) owner, 29, chosen + 0xb name, territory, 0, 0)     # post message 29 ; 0x42395e-0x423970
call 0x4227fb(chosen)                                           ; 0x423975-0x423976
go to invader_limit_test                                        ; 0x42397b
invader_not_fixed: call 0x461e8c(text at ebp - 0x350, 0x477eac "Couldn't fix invader overstacking in %s", territory)     # sprintf ; 0x42397d-0x423991
DebugLogMessageWrite 0x430287(text at ebp - 0x350)     # DEBUG.TXT line ; 0x423994-0x42399b
invader_limit_test: if invader_counts[category] > i32[0x498520 + category * 4] land_limit (signed), go to invader_search ; 0x4239a0-0x4239b4
category = category + 1                                         ; 0x4239ba
if category < 4 (signed), go to invader_limit_test              ; 0x4239bd-0x4239c1
colony = colony + 1                                             ; 0x4239c3
if colony < 7 (signed), go to colony_loop                       ; 0x4239c6-0x4239ca
frame pop edi, esi, ebx; mov esp, ebp; pop ebp; ret 4           ; 0x4239d0-0x4239d6
```
