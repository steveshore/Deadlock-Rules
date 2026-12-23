# 0x413bae ComputerPlayerExtraDefensesPlace
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x413bae |
| Name | ComputerPlayerExtraDefensesPlace |
| Range | 0x413bae-0x413ee2 820 sha256:0c1b1b99d6ecb27688c8e509cdb51aafed1e6847de743514ef9167d5b3a153da |
| System | 12 |
| File | 12_computer_players/0x413bae_ComputerPlayerExtraDefensesPlace.md |
| Status | written |
| Build order | 26 |
| Tracker | 501 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number of the computer player, 0 to 6) |
| Returns | i32@eax the number of defenses placed in this call, 0 or more |
| Reads | 0x4b4d08:i32 the colony's stock per resource (11 32-bit numbers, 0 credits to 10 art, by resource); 0x4b4d60:the colony's territory list ring, first entry (entry + 0 territory, + 4 next entry; the address is used as a number, the loop start and end; also passed to 0x413583); 0x4ed50c:player records, 0x25e bytes each (the address is used as a number: player record = 0x4ed50c + player x 0x25e; + 0x5a the Defense minister's slot); 0x4b5234:i32 defense level by player number (-1, 0 or 1); 0x4b56fc:i32 opening script running flag per player, 7; territory + 0x154 + 32 x square (ptr building of square 0 to 35), + 0x5da (address only: the building counts by family, tested against 0), + 0x5f6 (i16 defense count, family 14), + 0x60e (i32 own defense and colonist strength), + 0x616 (i32 own units' strength), + 0x650 (i32 all enemy strength that can reach it), + 0x656 (i16 worth); building + 0x4 (i8 type), + 0x5 (i8 family), + 0x14 (i16 labor left) |
| Writes | 0x4b51c4:i32 shared budget pool, 11 amounts (set to the colony's stock 0x4b4d08); territory + 0x5f6 (u16 defense count, + 1 per defense placed), + 0x616 (i32 own units' strength, + the new defense's strength); building + 0xe (u8 minister: 0, the Defense minister, on each new defense) |
| Random | none |
| Calls | 0x440114 HappyAndUnhappyColonistIcons; 0x413a98 ComputerPlayerConstructionSiteWorkersAdd; 0x443828 BuildingTypeInTerritoryPaymentCheck; 0x413583 ComputerPlayerMinisterBuildingSiteFind; 0x4457ff SendBuildingStart; 0x423a76 StrengthOfNewUnitOfType |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411b81 PsychoPsusieTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn |
| Data | buildings.csv |
| Tests |  |

## What it does

Resets the shared budget pool to the colony's stock, then takes the colony's territories in falling order of worth (worth above 0, equal worths only once) and, in each one that holds a building other than housing, culture or defense, places Anti-Matter, Energy or Laser Defenses one after another while the personality's test (defense level 0x4b5234: the defense count, enemy strength against own strength, defenses placed here against the happy colonist icons divided by 4, 3 or 2) allows it and the site finder gives a good site (spec F33.15 .345165, .346601). It stops at once and returns the count when a build command fails.

## How it is used

Run once in each computer player's turn, after the weights and the all-workers-home step: every turn by Senator Bob, Psycho Psusie and Spyder the Spoiler, by William the Cool only while the turn number is below 10, and by Techademus only at computer skill 0x47fb58 of 2 or more; the callers do not use the result.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x6c; push ebx; push esi; push edi ; 0x413bae-0x413bb6
ptr list_entry = 0x4b4d60     # 0x4b4d60 the colony's territory list ring, first entry ; 0x413bb7
ptr list_start = 0x4b4d60     # the loop end of each walk round the ring ; 0x413bbe
ptr best_territory = 0                                       ; 0x413bc5
ptr player_record = 0x4ed50c + argument 1 * 0x25e     # 0x4ed50c player records, 0x25e bytes each; signed multiply, lower 32 bits kept ; 0x413bc7-0x413bd4
ptr defense_slot = player_record + 0x5a     # minister slot 0, the Defense minister's ; 0x413bd7-0x413bdd
i32 best_worth = 0                                           ; 0x413be0-0x413be2
i32 worth_ceiling = 0x7fffffff                               ; 0x413be5
i32 placed_total = 0                                         ; 0x413bea-0x413bec
i32 resource = 0                                             ; 0x413bef
while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x413c00-0x413c03
    i32[0x4b51c4 + resource * 4] = i32[0x4b4d08 + resource * 4]     # pool 0x4b51c4 := the colony's stock 0x4b4d08 ; 0x413bf1-0x413bf8
    resource = resource + 1                                  ; 0x413bff
end
while true     # one round per territory, in falling order of worth; the jump back is at 0x413ed4 ; 0x413ed4
    while list_entry != list_start     # tested at the end of each pass; the first pass always runs ; 0x413c36-0x413c3c
        ptr territory = u32[list_entry + 0x0]     # entry + 0 territory; no check for an empty list ; 0x413c05-0x413c08
        if sx16(i16[territory + 0x656]) > best_worth (signed)     # territory + 0x656 worth ; 0x413c0a-0x413c14
            if worth_ceiling > sx16(i16[territory + 0x656]) (signed)     # strictly below the last round's worth ; 0x413c16-0x413c1f
                best_territory = territory                   ; 0x413c21
                best_worth = sx16(i16[territory + 0x656])    ; 0x413c23-0x413c2a
            end
        end
        list_entry = u32[list_entry + 0x4]     # entry + 4 next entry ; 0x413c2d-0x413c33
    end
    if best_territory == 0                                   ; 0x413c3e-0x413c40
        return placed_total     # jumps to the frame exit    ; 0x413c42-0x413c45
    end
    i32 placed_here = 0                                      ; 0x413c4a-0x413c4c
    ptr territory = best_territory                           ; 0x413c4f
    HappyAndUnhappyColonistIcons 0x440114(territory, address of i32 happy_icons, address of i32 unhappy_icons) ; 0x413c51-0x413c5a
    i32 short = 1 if i32[territory + 0x60e] + i32[territory + 0x616] < i32[territory + 0x650] (signed), else 0     # own defense strength + own unit strength < all enemy strength that can reach it ; 0x413c5f-0x413c77
    i32 start_flag = 1                                       ; 0x413c7a
    if territory + 0x5da != 0     # the address of the territory's building counts by family: never 0, so the flag starts at 0 ; 0x413c7f-0x413c87
        start_flag = start_flag - 1                          ; 0x413c89
    end
    i32 has_other_building = start_flag                      ; 0x413c8a
    i32 square = 0                                           ; 0x413c8d
    while has_other_building == 0 and square < 36 (signed)     # tested before each pass; the jump at 0x413c8f enters at the test ; 0x413c8f, 0x413cc4-0x413ccd
        ptr building = u32[territory + 0x154 + square * 32]     # building of the square ; 0x413c91-0x413c96
        if building != 0                                     ; 0x413c9d-0x413c9f
            if sx8(i8[building + 0x5]) != 13 and sx8(i8[building + 0x5]) != 6 and sx8(i8[building + 0x5]) != 14     # family: not housing, culture or defense ; 0x413ca1-0x413cba
                has_other_building = 1                       ; 0x413cbc
            end
        end
        square = square + 1                                  ; 0x413cc3
    end
    if has_other_building == 0, go to next_territory         ; 0x413ccf-0x413cd3
    while has_other_building != 0     # tested at the end of each pass; the first pass always runs; always true here ; 0x413ec0-0x413ec4
        i32 place = 0                                        ; 0x413cd9
        i32 defense_level = i32[0x4b5234 + argument 1 * 4]     # 0x4b5234 defense level by player number ; 0x413cdb-0x413cde
        if defense_level == -1     # Psycho Psusie       ; 0x413ce5-0x413ce8
            if i16[territory + 0x5f6] == 0     # territory + 0x5f6 defense count ; 0x413cf9-0x413d01
                if i32[0x4b56fc + argument 1 * 4] == 0 or i32[territory + 0x650] != 0     # 0x4b56fc opening script running flag per player ; 0x413d07-0x413d1b
                    if short != 0                            ; 0x413d21-0x413d25
                        i32 happy_quarter = happy_icons / 4     # sar with 3 added below 0: rounds toward zero ; 0x413d2b-0x413d35
                        if happy_quarter >= placed_here (signed) ; 0x413d38-0x413d3b
                            place = 1     # then jumps to the test at 0x413de3 ; 0x413d41-0x413d46
                        end
                    end
                end
            end
        else if defense_level == 0     # Senator Bob and William the Cool ; 0x413cea-0x413ceb
            if i16[territory + 0x5f6] < 1 (signed)           ; 0x413d4b-0x413d53
                if i32[0x4b56fc + argument 1 * 4] == 0 or i32[territory + 0x650] != 0 ; 0x413d59-0x413d6d
                    if i32[territory + 0x650] > i32[territory + 0x60e] (signed) ; 0x413d6f-0x413d7b
                        i32 divisor = 3                      ; 0x413d80
                        i32 happy_third = happy_icons / divisor     # signed, rounds toward zero; remainder unused ; 0x413d7d, 0x413d85-0x413d86
                        if happy_third >= placed_here (signed) ; 0x413d88-0x413d8b
                            place = 1     # then jumps to the test at 0x413de3 ; 0x413d8d-0x413d92
                        end
                    end
                end
            end
        else if defense_level == 1     # Spyder the Spoiler and Techademus; any other level would jump straight to the test at 0x413de3, but none occurs (only the setups write -1, 0 or 1 to 0x4b5234 and the reset 0x41214f clears it) ; 0x413ced-0x413cf4
            if i16[territory + 0x5f6] < 2 (signed)           ; 0x413d94-0x413d9c
                if i32[0x4b56fc + argument 1 * 4] == 0 or i32[territory + 0x650] != 0 ; 0x413d9e-0x413db2
                    i32 three_quarters = (i32[territory + 0x60e] * 3) / 4     # 32-bit, wraps; sar with 3 added below 0: rounds toward zero ; 0x413db4-0x413dc4
                    if three_quarters < i32[territory + 0x650] (signed) ; 0x413dc7-0x413dcd
                        i32 happy_half = happy_icons / 2     # sar, then the carry added below 0: rounds toward zero ; 0x413dcf-0x413dd6
                        if happy_half >= placed_here (signed) ; 0x413dd9-0x413ddc
                            place = 1                        ; 0x413dde
                        end
                    end
                end
            end
        end
        if place == 0, go to next_territory                  ; 0x413de3-0x413de5
        if short != 0                                        ; 0x413deb-0x413def
            i32 slot_square = 0                              ; 0x413df1
            while slot_square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x413e1b-0x413e1e
                ptr defense = u32[territory + 0x154 + slot_square * 32] ; 0x413df3-0x413df8
                if defense != 0                              ; 0x413dff-0x413e01
                    if sx8(i8[defense + 0x5]) == 14     # family defense ; 0x413e03-0x413e0a
                        if i16[defense + 0x14] > 10 (signed)     # labor left ; 0x413e0c-0x413e11
                            ComputerPlayerConstructionSiteWorkersAdd 0x413a98(territory, defense) ; 0x413e13-0x413e15
                        end
                    end
                end
                slot_square = slot_square + 1                ; 0x413e1a
            end
        end
        if BuildingTypeInTerritoryPaymentCheck 0x443828(30, territory) == 0     # Anti-Matter Defense can be paid ; 0x413e20-0x413e2a
            i32 building_type = 30                           ; 0x413e2c-0x413e31
        else if BuildingTypeInTerritoryPaymentCheck 0x443828(29, territory) == 0     # Energy Defense can be paid ; 0x413e33-0x413e3d
            building_type = 29                               ; 0x413e3f-0x413e44
        else
            building_type = 28     # Laser Defense, not checked ; 0x413e46
        end
        i32 site_answer = ComputerPlayerMinisterBuildingSiteFind 0x413583(player_record, defense_slot, territory, 28, 1, 0x4b4d60, address of ptr site_territory, address of i32 site_square, address of i32 site_value, address of u32 site_price[13]) ; 0x413e4b-0x413e6b
        if site_answer != 3, go to next_territory     # 3: a good site ; 0x413e70-0x413e73
        ptr new_building = SendBuildingStart 0x4457ff(territory, building_type, site_square) ; 0x413e75-0x413e7f
        if new_building == 0                                 ; 0x413e81-0x413e83
            return placed_total     # jumps to the frame exit ; 0x413ebb-0x413ebe
        end
        u8[new_building + 0xe] = 0     # building + 0xe minister: the Defense minister ; 0x413e85
        placed_total = placed_total + 1                      ; 0x413e89
        i32 unit_type = sx8(i8[new_building + 0x4]) - 9     # building type 28 to 30 as fortification unit type 19 to 21 ; 0x413e8c-0x413e90
        i32[territory + 0x616] = i32[territory + 0x616] + StrengthOfNewUnitOfType 0x423a76(argument 1, unit_type) ; 0x413e93-0x413e9c
        u16[territory + 0x5f6] = trunc16(u16[territory + 0x5f6] + 1) ; 0x413ea2
        placed_here = placed_here + 1                        ; 0x413ea9
        if short != 0                                        ; 0x413eac-0x413eb0
            ComputerPlayerConstructionSiteWorkersAdd 0x413a98(territory, new_building)     # then jumps to the loop test ; 0x413eb2-0x413eb9
        end
    end
    next_territory: worth_ceiling = best_worth               ; 0x413eca
    best_territory = 0                                       ; 0x413ecd
    best_worth = 0                                           ; 0x413ecf-0x413ed1
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x413ed9-0x413edf
```
