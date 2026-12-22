# 0x418b83 LaborMinisterMuseumWantedAndTerritoryTaxSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x418b83 |
| Name | LaborMinisterMuseumWantedAndTerritoryTaxSet |
| Range | 0x418b83-0x418d21 414 sha256:cde0672e4bc1ea9adba15ba7a4d3a85cf4413c9ef2ed4f946c315f90198fb555 |
| System | 12 |
| File | 12_computer_players/0x418b83_LaborMinisterMuseumWantedAndTerritoryTaxSet.md |
| Status | written |
| Build order | 24 |
| Tracker | 593 |
| Rules | F33.13 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the Labor minister's slot; slot + 0 minister number); list:ptr@[ebp+0x10] (first entry of the colony's territory list ring, 0x4b4d60 at the call site; the same argument then holds the entry being walked) |
| Returns | none (eax is left as the last instruction left it) |
| Reads | 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4ed50c:player records of 0x25e bytes (the address is used as a number to pass the player's record to BarOutputsOfBuilding); 0x4b8726:u16 race table row 21 riot threshold (working table 0x4b8600 + 14 x 21, 16-bit value per race; 0 for Cyth); 0x4b86fc:i16 race table row 18 housing % (working table 0x4b8600 + 14 x 18, 16-bit value per race); 0x47f960:i32 overpopulation limit by terrain (5 x 32-bit: 0, 2000, 1500, 1000, 1000); 0x4dd898:i32 morale component 0 current morale; 0x4dd8a8:i32 morale component 4 tax T; 0x4dd8b0:i32 morale component 6 culture C; 0x4dd8b8:i32 morale component 8 total of components 0 to 7 before the limits (all as MoraleForecastOfTerritory left them); 0x4b58c4:u32 count of Labor's wanted-building list; list entry + 0x0 (ptr territory), + 0x4 (ptr next entry); territory + 0x1a (i16 territory number), + 0x21 (i8 terrain), + 0x154 + 32 x square (ptr building of each of the 36 squares); building + 0x2 (u8 flags, 0x4 switched on), + 0x4 (i8 type), + 0xe (u8 owning minister); slot + 0x0 (u8 minister number); outputs (local i32 x 5 at [ebp-0x28], filled by BarOutputsOfBuilding) |
| Writes | 0x4b587c:u8 Labor's wanted-building list, building type of an entry (6-byte entries; 21 Museum); 0x4b587e:u32 Labor's wanted-building list, territory of an entry; 0x4b58c4:u32 count of Labor's wanted-building list (+1 per Museum, no limit) |
| Random | none |
| Calls | 0x429d62 BarOutputsOfBuilding; 0x412e7a ComputerPlayerBuildingTypeBarIndexOfKind; 0x43fd2c MoraleForecastOfTerritory; 0x43f788 HousingRoomOfTerritory; 0x4125bb ComputerPlayerMinisterRequestBuildingCostAdd; 0x445ed8 SendTerritoryTaxAdjustment |
| Called by | 0x41956e LaborMinisterScore |
| Data | races.csv; formula_tables.json#tables.overpopulation_limit |
| Tests |  |

## What it does

For a race whose riot threshold is not 0, walks the colony's territory list once: C = the potential culture output (table bars, table worker limit, shares 100) of the minister's switched-on buildings there, D = morale total less current morale, tax and culture from the territory's morale forecast; it lists a Museum there (and adds its price to the minister's request) when D < 0 and -D >= C, or when C = 0 and the housing room is above the overpopulation limit by terrain x race housing % / 100 (signed, product's lower 32 bits, rounds toward zero). Then it sends the territory's tax adjustment (command 34): -1 when morale is under 80, +1 when morale is 100 and C >= 2, else 0.

## How it is used

Called by the Labor minister's score step 0x41956e after it may have listed a Farm, with the colony list 0x4b4d60; when the list is still empty afterwards the caller asks for Housing (0x418d21).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x28; push ebx; push esi; push edi ; 0x418b83-0x418b8b
ptr entry = argument 3; ptr first_entry = entry     # the colony's territory list ring (entry + 0 territory, entry + 4 next entry; 0x4b4d60 at the call site); entry stays in argument 3 ; 0x418b8c-0x418b8f
if u16[0x4b8726 + sx8(i8[0x4ed50e + argument 1 * 0x25e]) * 2] != 0     # race table row 21 riot threshold; 0 (Cyth): nothing is done ; 0x418b92-0x418baa
    i32 full_morale = 100                                          ; 0x418bb0
    while entry != first_entry     # tested at the end of each pass; the first pass always runs ; 0x418d0c-0x418d12
        ptr territory = u32[entry + 0x0]                           ; 0x418bb7-0x418bba
        i32 culture = 0     # culture output of Labor's switched-on buildings in the territory ; 0x418bbc-0x418bbe
        i32 square = 0                                             ; 0x418bc1
        while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x418c1b-0x418c1e
            ptr building = u32[territory + 0x154 + (square << 5)]     # square record + 0x14, 32-byte square records from + 0x140 ; 0x418bc3-0x418bc8
            if building != 0 and u8[building + 0xe] == u8[argument 2 + 0x0] and (u8[building + 0x2] & 4) != 0     # owned by this minister (slot + 0 minister number), switched on ; 0x418bcf-0x418be1
                BarOutputsOfBuilding 0x429d62(0x4ed50c + argument 1 * 0x25e, territory, square, address of outputs, 1)     # i32 outputs[5] at [ebp-0x28]; 1 = potential output: table bars, table worker limit, every share 100 ; 0x418be3-0x418bf9
                i32 bar = ComputerPlayerBuildingTypeBarIndexOfKind 0x412e7a(sx8(i8[building + 0x4]), 7)     # the first default bar of kind 7 (culture), or -1 ; 0x418bfe-0x418c0a
                if bar + 1 != 0     # the type has a culture bar      ; 0x418c0d-0x418c0e
                    culture = culture + outputs[bar]                ; 0x418c10-0x418c17
                end
            end
            square = square + 1                                    ; 0x418c1a
        end
        i32 morale = MoraleForecastOfTerritory 0x43fd2c(territory)     # 0 to 100; also fills the morale components 0x4dd898-0x4dd8bc ; 0x418c20-0x418c26
        i32 other_change = i32[0x4dd8b8] - i32[0x4dd898] - i32[0x4dd8a8] - i32[0x4dd8b0]     # total of components 0 to 7 less current morale, tax and culture: overpopulation + food + patrols + suppression + art (wraps) ; 0x418c28-0x418c3a
        i32 limit = lower32(i32[0x47f960 + sx8(i8[territory + 0x21]) * 4] * sx16(i16[0x4b86fc + sx8(i8[0x4ed50e + argument 1 * 0x25e]) * 2])) / 100     # overpopulation limit by terrain x race table row 18 housing %; signed product, cdq keeps only its lower 32 bits; divided signed, rounds toward zero, quotient kept ; 0x418c40-0x418c6c
        if (other_change < 0 (signed) and 0 - other_change >= culture (signed)) or (culture == 0 and HousingRoomOfTerritory 0x43f788(territory) > limit (signed))     # tested in this order; housing room is asked only when culture is 0 and the first test failed ; 0x418c6f-0x418c89
            u8[0x4b587c + u32[0x4b58c4] * 6] = 21     # Labor's wanted-building list: building type Museum ; 0x418c8b-0x418c93
            u32[0x4b587e + u32[0x4b58c4] * 6] = territory     # the entry's territory ; 0x418c9b-0x418ca3
            u32[0x4b58c4] = u32[0x4b58c4] + 1     # the list count; no limit (12 entries fit before the count) ; 0x418caa
            ComputerPlayerMinisterRequestBuildingCostAdd 0x4125bb(argument 1, argument 2, 21)     # the Museum's price added to the minister's request ; 0x418cb0-0x418cb8
        end
        if morale < full_morale - 20 (signed)     # under 80         ; 0x418cbd-0x418cc5
            SendTerritoryTaxAdjustment 0x445ed8(argument 1, sx16(i16[territory + 0x1a]), -1)     # territory number; one step below the colony's tax level ; 0x418cc7-0x418cd6
        else
            if morale == full_morale and culture >= 2 (signed)     # morale 100 ; 0x418cd8-0x418ce1
                SendTerritoryTaxAdjustment 0x445ed8(argument 1, sx16(i16[territory + 0x1a]), 1)     # one step above ; 0x418ce3-0x418cf2
            else
                SendTerritoryTaxAdjustment 0x445ed8(argument 1, sx16(i16[territory + 0x1a]), 0)     # level with the colony ; 0x418cf4-0x418cfe
            end
        end
        entry = u32[entry + 0x4]     # the next entry, kept in argument 3 ; 0x418d03-0x418d09
    end
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc   ; 0x418d18-0x418d1e
```
