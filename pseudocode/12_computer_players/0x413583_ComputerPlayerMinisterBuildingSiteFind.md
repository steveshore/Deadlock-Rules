# 0x413583 ComputerPlayerMinisterBuildingSiteFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x413583 |
| Name | ComputerPlayerMinisterBuildingSiteFind |
| Range | 0x413583-0x41372f 428 sha256:0281660b673d6502bdc05dc1e8bd484a9c96b845c73ffcf5d1b85934f900453b |
| System | 12 |
| File | 12_computer_players/0x413583_ComputerPlayerMinisterBuildingSiteFind.md |
| Status | written |
| Build order | 3 |
| Tracker | 495 |
| Rules | F33.8 |
| Arguments | stdcall ret 0x28; player:ptr@[ebp+8] (player record); slot:ptr@[ebp+0xc] (the minister's slot); only_territory:ptr@[ebp+0x10] (territory record to try alone, or 0 for every listed territory); type:i32@[ebp+0x14] (building type); purpose:i32@[ebp+0x18] (passed to ComputerPlayerBuildingSiteScore 0x412f75); list:ptr@[ebp+0x1c] (first entry of the territory list ring; both callers pass 0x4b4d60); territory_out:ptr@[ebp+0x20]; square_out:ptr@[ebp+0x24]; value_out:ptr@[ebp+0x28]; price:ptr@[ebp+0x2c] (13 32-bit numbers, filled by PriceOfBuildingType 0x4295cd for each territory tried) |
| Returns | i32@eax 3 a good site; 2 a poor site (the free-room territory with no scored square, or a farm, mine or power plant site worth under 20); 0 affordable somewhere but no free-room mark; 1 not affordable in any listed territory |
| Reads | 0x4979ab:i8 building table byte 7 family (40-byte records from 0x4979a4); 0x4979b0:i8 building table + 0xc energy upkeep, low byte (40-byte records from 0x4979a4); list entries: + 0 (ptr territory), + 4 (ptr next entry); territory+0x21:i8 terrain (0 ocean) |
| Writes | territory_out (argument 7):u32 the site's territory, 0 when none; square_out (argument 8):u32 the site's square, -1 when none; value_out (argument 9):u32 the site value, 0 when none; price (argument 10) through PriceOfBuildingType 0x4295cd |
| Random | none |
| Calls | 0x428d62 BuildingOfFamilyFind; 0x4295cd PriceOfBuildingType; 0x41242e ComputerPlayerBudgetCoversCostCheck; 0x428ddf TerritoryBordersTerritoryOfTerrain; 0x412f75 ComputerPlayerBuildingSiteScore; 0x428eba AutomaticBuildingSiteFind |
| Called by | 0x41372f ComputerPlayerMinisterBuildingPlace; 0x413bae ComputerPlayerExtraDefensesPlace |
| Data | buildings.csv |
| Tests |  |

## What it does

Picks the territory and square for a minister's wanted building (spec F33.8): over the listed territories that hold Housing (or only the one asked for), that the minister can pay for (0x41242e), that are land, that border ocean for a Shipyard or Hydroport and hold no City Center for a City Center, the highest square score from 0x412f75 wins (the first on a tie). The first such territory for which the automatic placement 0x428eba answers anything but square 0 sets the free-room mark and is kept as the site until a score above -10,000 beats it; the result code then says good site, poor site, no free room, or cannot pay.

## How it is used

The building placer 0x41372f builds on 3, waits up to 3 turns on 2 and forms an Expand task force on 0; the extra-defense step 0x413bae passes one territory at a time with type 28 (Laser Defense) and builds only on 3.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x28; push ebx; push esi; push edi ; 0x413583-0x41358b
ptr entry = argument 6     # first entry of the territory list ring (+ 0 territory, + 4 next entry) (esi) ; 0x41358c
u32 affordable = 0     # 1 once a territory passed the cost check (local_0x4) ; 0x41358f-0x413591
u32 scored = 0     # 1 once a territory's score beat the best (local_0x8) ; 0x413594-0x413596
u32 free_room = 0     # the "free room" mark (local_0xc)        ; 0x413599-0x41359b
ptr site_territory = 0     # local_0x10                          ; 0x41359e-0x4135a0
i32 site_square = -1     # local_0x14                            ; 0x4135a3
i32 best_score = -10000     # local_0x1c                         ; 0x4135aa
i32 family = sx8(i8[0x4979ab + argument 4 * 40])     # building table byte 7 family of the type (edi) ; 0x4135b1-0x4135b7
i32 site_value = 0     # local_0x28                              ; 0x4135bf-0x4135c1
while entry != argument 6     # tested at the end of each pass; the first pass always runs ; 0x4136c0-0x4136c3
    ptr territory = u32[entry + 0]     # ebx                     ; 0x4135c4
    if BuildingOfFamilyFind 0x428d62(territory, 13, 0) == -1, go to next     # no Housing (family 13), finished or not ; 0x4135c6-0x4135d1
    if argument 3 != 0 and territory != argument 3, go to next     # only the territory asked for, when one is given ; 0x4135d7-0x4135e0
    PriceOfBuildingType 0x4295cd(argument 1, argument 4, sx8(i8[territory + 0x21]), argument 10)     # fills the price record argument 10; the terrain is not read ; 0x4135e6-0x4135f4
    if ComputerPlayerBudgetCoversCostCheck 0x41242e(argument 1, argument 2, territory, argument 10, sx8(i8[0x4979b0 + argument 4 * 40])) != 0, go to next     # cannot pay, technology unknown, or the power share is below the energy upkeep (building table + 0xc, low byte) ; 0x4135f9-0x413619
    affordable = 1                                               ; 0x41361f
    if u8[territory + 0x21] == 0, go to next     # terrain 0 ocean ; 0x413626-0x41362a
    if family == 7 and TerritoryBordersTerritoryOfTerrain 0x428ddf(territory, 0) == 0, go to next     # a Shipyard or Hydroport needs a neighbor of ocean ; 0x413630-0x41363f
    if family == 9 and BuildingOfFamilyFind 0x428d62(territory, 9, 0) != -1, go to next     # a City Center only where none is, finished or not ; 0x413641-0x413651
    i32 score = ComputerPlayerBuildingSiteScore 0x412f75(territory, argument 4, argument 5, address of local_0x20, address of local_0x24)     # type, purpose; local_0x20 receives the best square (-1 when none is free), local_0x24 the site value (local_0x18) ; 0x413653-0x413667
    if free_room == 0 and AutomaticBuildingSiteFind 0x428eba(territory, argument 4) != 0     # -1 (no spot) sets the mark too; only square 0 does not ; 0x41366a-0x41367b
        free_room = 1                                            ; 0x41367d
        if site_territory == 0     # the first territory to set the mark is kept until a score beats it ; 0x413684-0x413688
            site_territory = territory                           ; 0x41368a
            site_square = i32 local_0x20                         ; 0x41368d-0x413690
            site_value = i32 local_0x24                          ; 0x413693-0x413696
        end
    end
    if score > best_score (signed)     # a tie keeps the earlier territory ; 0x413699-0x41369f
        site_value = i32 local_0x24                              ; 0x4136a1-0x4136a4
        best_score = score                                       ; 0x4136a7-0x4136aa
        site_territory = territory                               ; 0x4136ad
        site_square = i32 local_0x20                             ; 0x4136b0-0x4136b3
        scored = 1                                               ; 0x4136b6
    end
    next: entry = u32[entry + 4]     # next entry                ; 0x4136bd
end
u32[argument 7] = site_territory     # territory_out             ; 0x4136c9-0x4136cf
u32[argument 8] = site_square     # square_out                   ; 0x4136d1-0x4136d7
u32[argument 9] = site_value     # value_out                     ; 0x4136d9-0x4136df
if free_room != 0                                                ; 0x4136e1-0x4136e5
    if scored == 0, return 2     # poor site: the marked territory, no square scored ; 0x4136e7-0x4136eb, 0x413710-0x413715
    if (family == 1 or family == 2 or family == 3) and site_value < 20 (signed), return 2     # poor site: a farm, mine or power plant worth under 20 ; 0x4136ed-0x413707
    return 3     # good site                                     ; 0x413709-0x41370e
else
    if affordable != 0, return 0     # affordable but no free-room mark ; 0x413717-0x41371f
    return 1     # cannot pay anywhere                           ; 0x413721
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x28 ; 0x413726-0x41372c
```
