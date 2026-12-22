# 0x43f788 HousingRoomOfTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43f788 |
| Name | HousingRoomOfTerritory |
| Range | 0x43f788-0x43f847 191 sha256:8123a9dabd138fe12bda269faf7c1255085c511eb23e08beb56cc8b3125d83c5 |
| System | 5 |
| File | 05_colonists/0x43f788_HousingRoomOfTerritory.md |
| Status | written |
| Build order | 0 |
| Tracker | 1350 |
| Rules | Formulas 4; F28.4 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | i32@eax the number of colonists the territory's housing holds, 0 to 5,000 |
| Reads | 0x4b86fc:i16 race table row 18 housing % (working table 0x4b8600 + 14 x 18, 16-bit value per race); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); territory + 0x20 (i8 owner), + 0x154 + 32 x square (ptr building of each of the 36 squares); building + 2 (u8 flags, bit 0x2 materials in), + 4 (u8 type), + 5 (i8 family), + 0x14 (u16 labor left) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x418b83 LaborMinisterMuseumWantedAndTerritoryTaxSet; 0x4227a4 UnitDisband; 0x429d62 BarOutputsOfBuilding; 0x434649 ColonistsDropOnWorldMapTerritory; 0x43f65c ColonistMoveCheckAndApply; 0x43f847 PopulationGrowthOfAllTerritories; 0x444805 HousingFillCheat; 0x4481bb EventHandlerNativeJoin; 0x44a387 SettlementViewCaptionDraw; 0x4586fe StatisticsDialogListRowDraw |
| Data | races.csv |
| Tests | T3-0x43f788-01 |

## What it does

Gives the housing room of a territory (Formulas 4 .50870): over its 36 squares, each finished building (materials in, no labor left) adds 500 for a Housing, 1,000 for an Apartment Complex and 1,500 for a Luxury Housing, and each unfinished or damaged building of family 13 adds 400. When the territory has an owner the finished part only is multiplied by the owner's race table row 18 % and divided by 100 (signed, rounds toward zero); the total is capped at 5,000.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push esi; push edi ; 0x43f788-0x43f78f
ptr territory = argument 1                                   ; 0x43f790
i32 finished_room = 0     # finished Housing, Apartment Complex, Luxury Housing ; 0x43f793
i32 unfinished_room = 0     # unfinished or damaged housing  ; 0x43f795
i32 square = 0                                               ; 0x43f797
while square < 36 (signed)     # loop test at the bottom     ; 0x43f7ef-0x43f7f2
    ptr building = u32[territory + 0x154 + square * 32]     # building of the square ; 0x43f799-0x43f79e
    if building != 0                                         ; 0x43f7a5-0x43f7a7
        if (u8[building + 2] & 2) != 0 and u16[building + 0x14] == 0     # materials in, no labor left ; 0x43f7a9-0x43f7b4
            u8 type = u8[building + 4]                       ; 0x43f7b6
            if type == 1, finished_room = finished_room + 500     # Housing ; 0x43f7b9-0x43f7bb, 0x43f7c7-0x43f7cd
            else if type == 2, finished_room = finished_room + 1000     # Apartment Complex ; 0x43f7bd-0x43f7bf, 0x43f7cf-0x43f7d5
            else if type == 3, finished_room = finished_room + 1500     # Luxury Housing ; 0x43f7c1-0x43f7c3, 0x43f7d7-0x43f7dd
            else nothing is added     # any other finished type  ; 0x43f7c5
        else
            if sx8(i8[building + 5]) == 13, unfinished_room = unfinished_room + 400     # family 13, housing ; 0x43f7df-0x43f7e8
        end
    end
    square = square + 1                                      ; 0x43f7ee
end
if sx8(i8[territory + 0x20]) != -1     # the territory has an owner ; 0x43f7f4-0x43f7f9
    i32 race = sx8(i8[0x4ed50e + sx8(i8[territory + 0x20]) * 0x25e])     # owner's race, player records + 2 ; 0x43f7fb-0x43f805
    i32 factor = sx16(i16[0x4b86fc + race * 2])     # race table row 18 housing % ; 0x43f80d
    finished_room = (factor * finished_room) / 100     # signed, low 32 bits of the product, rounds toward zero ; 0x43f815-0x43f81f
end
i32 room = unfinished_room + finished_room                   ; 0x43f821-0x43f823
i32 limit = 5000                                             ; 0x43f826
i32 result = room if limit >= room (signed), else limit     # the lesser of the two ; 0x43f82d-0x43f83d
return result                                                    ; 0x43f844
frame pop edi; pop esi; pop ecx; pop ecx; pop ebp; ret 4     # returns result in eax ; 0x43f83f-0x43f844
```
