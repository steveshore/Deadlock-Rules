# 0x43f847 PopulationGrowthOfAllTerritories
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43f847 |
| Name | PopulationGrowthOfAllTerritories |
| Range | 0x43f847-0x43f9c8 385 sha256:bdad6635ba0f183b6135bc3b47077152956076426548b564b837b7c345bed9ce |
| System | 5 |
| File | 05_colonists/0x43f847_PopulationGrowthOfAllTerritories.md |
| Status | written |
| Build order | 8 |
| Tracker | 1351;233 |
| Rules | Formulas 4; F23.5 |
| Arguments | stdcall ret 4; apply:u32@[ebp+8] (not 0 = store the new population, re-staff and message; 0 = only set the change %; the one caller passes 1) |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f2aec territory record 1 (records of 0x6ce bytes from 0x4f241e; the address is used as a number, the loop start); 0x47f94c:i32 growth % by terrain (5 values); 0x4b870a:i16 race table row 19 growth % (working table 0x4b8600 + 14 x 19, 16-bit value per race); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x47fb54:u32 Fast Production option; territory + 0x1a (i16 territory number), + 0x20 (i8 owner), + 0x21 (i8 terrain, 0 ocean), + 0x30 (i16 population) |
| Writes | territory + 0x30 (u16 population) when apply is not 0; territory + 0x32 (u16 population change % of the turn) |
| Random | none |
| Calls | 0x43f788 HousingRoomOfTerritory; 0x4281d3 TerritoryWorkersAssignAutomatically; 0x42879b IdleColonistsPutToWork; 0x437118 EventMessagePostWithLogValues |
| Called by | 0x4404a9 EconomyStepOfTurn |
| Data | formula_tables.json#tables.growth_by_terrain; races.csv |
| Tests |  |

## What it does

Economy step L-12 (Formulas 4): for each owned territory with colonists, the new population is the housing room when the population is above it; else growth % = terrain growth x (100 - (population x 100 / room) / 2) x race row 19 % / 10,000 (doubled by Fast Production), new = population + population x growth / 100, + 20 when growth > 0 and new is under 100, + 25 when new equals the old population, and at most the room. With apply it stores the population, re-staffs the territory (0x4281d3), puts new_population / 100 - (old - 100) colonists to work when that is above 0 (0x42879b), and sends message 45 when the population changed and is at or above the room; it always sets territory + 0x32 to (new - old) x 100 / old. Every product keeps its low 32 bits and every division is signed and rounds toward zero.

## How it is used

Called once a turn by the economy step at 0x4405d1, with apply 1.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x43f847-0x43f84f
i32 number = 1     # territory number                        ; 0x43f850
ptr territory = 0x4f2aec     # territory record 1 (records of 0x6ce bytes from 0x4f241e) ; 0x43f855
while number <= sx16(i16[0x47fb68]) (signed)     # territory count; the jump goes to the test at the bottom first ; 0x43f85a, 0x43f9b0-0x43f9b9
    if sx8(i8[territory + 0x20]) != -1 and u16[territory + 0x30] != 0     # an owner and colonists ; 0x43f85f-0x43f86f
        i32 room = HousingRoomOfTerritory 0x43f788(territory)   ; 0x43f875-0x43f87b
        i32 old_population = sx16(i16[territory + 0x30])     ; 0x43f87e
        if old_population > room (signed)                    ; 0x43f882-0x43f885
            i32 new_population = room     # colonists above the room leave ; 0x43f887-0x43f88d
        else
            i32 terrain_growth = i32[0x47f94c + sx8(i8[territory + 0x21]) * 4]     # growth % by terrain ; 0x43f892-0x43f89d
            i32 room_again = HousingRoomOfTerritory 0x43f788(territory)     # worked out a second time, same value ; 0x43f8a0-0x43f8a1
            i32 fill = (old_population * 100) / room_again     # signed, rounds toward zero ; 0x43f8a6-0x43f8b2
            fill = fill / 2     # sar, then the shifted-out bit added back when negative: rounds toward zero ; 0x43f8b4-0x43f8b8
            i32 spare = 100 - fill                           ; 0x43f8bb-0x43f8c0
            i32 race = sx8(i8[0x4ed50e + sx8(i8[territory + 0x20]) * 0x25e])     # owner's race, player records + 2 ; 0x43f8c7-0x43f8d1
            i32 growth = (terrain_growth * spare * sx16(i16[0x4b870a + race * 2])) / 10000     # race table row 19 growth %; each product keeps its low 32 bits; signed, rounds toward zero ; 0x43f8c2-0x43f8c5, 0x43f8d9-0x43f8eb
            if u32[0x47fb54] != 0, growth = growth + growth     # Fast Production ; 0x43f8ed-0x43f8fa
            new_population = (old_population * growth) / 100 + old_population     # signed, low 32 bits of the product, rounds toward zero ; 0x43f8fc-0x43f90c
            if growth > 0 (signed) and new_population < 100 (signed), new_population = new_population + 20 ; 0x43f90f-0x43f919
            if old_population == new_population, new_population = new_population + 25 ; 0x43f91d-0x43f922
            if new_population >= room (signed), new_population = room     # the lesser of the two ; 0x43f926-0x43f938
        end
        if argument 1 != 0     # 1 = apply; 0 = only set the change % ; 0x43f93b-0x43f93f
            u16[territory + 0x30] = trunc16(new_population)     # population ; 0x43f941-0x43f945
            call 0x4281d3(territory)     # automatic worker assignment (B13) ; 0x43f949-0x43f94a
            i32 workers = new_population / 100 - (old_population - 100)     # signed, rounds toward zero ; 0x43f94f-0x43f95d
            if workers > 0 (signed), call 0x42879b(territory, workers, 0, 0, 0)     # put colonists to work (B13) ; 0x43f95f-0x43f96b
            if old_population != new_population              ; 0x43f970-0x43f973
                if HousingRoomOfTerritory 0x43f788(territory) <= new_population (signed)     # at or above the room ; 0x43f975-0x43f97e
                    EventMessagePostWithLogValues 0x437118(sx8(i8[territory + 0x20]), 45, territory, 0, 0, 0, sx16(i16[territory + 0x1a]), 0)     # message 45 to the owner; territory + 0x1a territory number ; 0x43f980-0x43f995
                end
            end
        end
        u16[territory + 0x32] = trunc16((new_population - old_population) * 100 / old_population)     # population change %; signed, rounds toward zero ; 0x43f99a-0x43f9a5
    end
    number = number + 1                                      ; 0x43f9a9
    territory = territory + 0x6ce                            ; 0x43f9aa
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x43f9bf-0x43f9c5
```
