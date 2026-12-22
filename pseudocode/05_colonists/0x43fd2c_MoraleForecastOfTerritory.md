# 0x43fd2c MoraleForecastOfTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43fd2c |
| Name | MoraleForecastOfTerritory |
| Range | 0x43fd2c-0x43fef6 458 sha256:fd0e5193fe35bafe7efe58084abd5b1ca6229fce86917caaa43ec29cb682b8b2 |
| System | 5 |
| File | 05_colonists/0x43fd2c_MoraleForecastOfTerritory.md |
| Status | written |
| Build order | 4 |
| Tracker | 1361 |
| Rules | Formulas 6; F6.1; F28.2 + F37.9 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | i32@eax the territory's morale for next turn, 0 to 100 (100 for a territory with no owner, 80 for an owner whose race table row 21 is 0: Cyth in the standard table) |
| Reads | 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4ed50c:player records of 0x25e bytes (the address is used as a number to pass the owner's record); 0x4b8726:u16 race table row 21 riot threshold (working table 0x4b8600 + 14 x 21, 16-bit value per race; 0 for Cyth); 0x4b86fc:i16 race table row 18 housing % (working table 0x4b8600 + 14 x 18, 16-bit value per race); 0x47f934:i32 morale by tax level (6 x 32-bit: 10, 5, 0, -2, -5, -10); 0x47f960:i32 overpopulation limit by terrain (5 x 32-bit: 0, 2000, 1500, 1000, 1000); 0x47f98c:i32 morale by starvation counter (8 x 32-bit); 0x4dd898-0x4dd8bc:i32 morale components 0 to 8 (read back to add them up); territory + 0x20 (i8 owner, -1 none), + 0x21 (i8 terrain), + 0x27 (i8 current morale), + 0x29 (i8 starvation counter), + 0x2c (i16 culture output), + 0x30 (i16 population), + 0x62 (i32 art objects) |
| Writes | 0x4dd898-0x4dd8bc:i32 morale components, 9 x 32-bit: 0x4dd898 current morale (80 when row 21 of the owner's race is 0, 100 with no owner), 0x4dd89c overpopulation O, 0x4dd8a0 food F, 0x4dd8a4 minus the patrol count P, 0x4dd8a8 tax T, 0x4dd8ac suppression S, 0x4dd8b0 culture C, 0x4dd8b4 art A, 0x4dd8b8 total of components 0 to 7 before the limits |
| Random | none |
| Calls | 0x45f34c; 0x43f579 TaxLevelOfTerritory; 0x43fd06 PatrollingUnitCountOfTerritory; 0x43fcd5 SuppressionMoraleOfTerritory |
| Called by | 0x413ee2 ComputerPlayerUnitMissionsAssign; 0x418b83 LaborMinisterMuseumWantedAndTerritoryTaxSet; 0x418f43 LaborMinisterBuildingsStaff; 0x4336f6 TerritoryMoraleDialogProcedure; 0x43fef6 AllTerritoriesMoraleUpdate; 0x4401ae RiotsAndDefectionsInTerritory |
| Data | formula_tables.json#tables.tax_morale; formula_tables.json#tables.overpopulation_limit; formula_tables.json#tables.starvation_morale; races.csv |
| Tests | T3-0x43fd2c-01 |

## What it does

Works out a territory's morale for next turn (Formulas 6): it clears the nine components at 0x4dd898, fills current morale, overpopulation (limit = terrain limit x race row 18 / 100; when the population is above it, (limit - population) x 25 / population, no worse than -20), food, minus the patrol count, tax, suppression, culture (at most 25) and art (2 per object, at most 10), and stores their sum at 0x4dd8b8. The result is the low 16 bits of that sum, held within 0 to 100 and at most the current morale + 10; a Cyth owner (race row 21 is 0) gives current morale 80 with every other component 0, and a territory with no owner gives 100.

## How it is used

The components it leaves at 0x4dd898 are read by its callers: the riot checks 0x4401ae compare the total 0x4dd8b8 with the current morale (F28.2), the Territory Morale dialog 0x4336f6 shows them (F37.9), and the Labor minister 0x418b83 and 0x418f43 use the forecast to plan culture and taxes (F33.13). The turn's morale update 0x43fef6 stores the result.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x28; push ebx; push esi; push edi ; 0x43fd2c-0x43fd34
ptr territory = argument 1                                       ; 0x43fd35
ptr components = 0x4dd898     # morale components, 9 x i32 (0x4dd898 to 0x4dd8bb) ; 0x43fd38
call 0x45f34c(components, 0, 0x24)     # memset: all 9 components to 0 (cdecl) ; 0x43fd3d-0x43fd47
if sx8(i8[territory + 0x20]) != -1     # the territory has an owner ; 0x43fd4a-0x43fd4f
    i32 race = sx8(i8[0x4ed50e + sx8(i8[territory + 0x20]) * 0x25e])     # owner's race, player record + 2 (imul 0x12f, then x 2 in the address) ; 0x43fd55-0x43fd5f
    if u16[0x4b8726 + race * 2] == 0     # race table row 21 riot threshold 0 (Cyth) ; 0x43fd67-0x43fd70
        i32[components + 0] = 80     # current morale taken as 80; components 1 to 7 stay 0 ; 0x43fd72-0x43fd78
    else
        i32[components + 0] = sx8(i8[territory + 0x27])     # 0x4dd898 current morale ; 0x43fd7d-0x43fd81
        i32 tax_level = TaxLevelOfTerritory 0x43f579(0x4ed50c + sx8(i8[territory + 0x20]) * 0x25e, territory)     # owner's player record; 0 to 5 ; 0x43fd83-0x43fd95
        i32[components + 0x10] = i32[0x47f934 + tax_level * 4]     # 0x4dd8a8 tax (T) ; 0x43fd9a-0x43fda1
        i32 limit = lower32(i32[0x47f960 + sx8(i8[territory + 0x21]) * 4] * sx16(i16[0x4b86fc + race * 2])) / 100     # overpopulation limit by terrain x race table row 18 housing %; the lower 32 bits of the signed product (cdq drops the upper half), signed division rounding toward zero, quotient kept ; 0x43fda4-0x43fdc1
        i32 population = sx16(i16[territory + 0x30])               ; 0x43fdc3
        if limit < population (signed)                           ; 0x43fdc7-0x43fdc9
            i32 overpopulation = ((limit - population) * 25) / population     # signed division, rounds toward zero, quotient kept ; 0x43fdcb-0x43fde0
            overpopulation = max(overpopulation, -20)     # signed; Borland max through locals [ebp-8] and [ebp-0xc] ; 0x43fde3-0x43fdfc
        else
            i32 overpopulation = 0                                   ; 0x43fdfe
        end
        i32[components + 4] = overpopulation     # 0x4dd89c overpopulation (O) ; 0x43fe00
        i32[components + 8] = i32[0x47f98c + sx8(i8[territory + 0x29]) * 4]     # 0x4dd8a0 food (F) by starvation counter ; 0x43fe03-0x43fe0e
        i32[components + 0xc] = 0 - call 0x43fd06(territory)     # 0x4dd8a4 minus the units on Patrol (P) ; 0x43fe11-0x43fe19
        i32[components + 0x14] = SuppressionMoraleOfTerritory 0x43fcd5(territory)     # 0x4dd8ac suppression (S) ; 0x43fe1c-0x43fe22
        i32[components + 0x18] = min(sx16(i16[territory + 0x2c]), 25)     # 0x4dd8b0 culture output (C); signed, through locals [ebp-0x10] and [ebp-0x14] ; 0x43fe25-0x43fe45
        i32[components + 0x1c] = min(i32[territory + 0x62] * 2, 10)     # 0x4dd8b4 art objects (A); signed, through locals [ebp-0x18] and [ebp-0x1c] ; 0x43fe48-0x43fe69
    end
    i32 index = 0                                                ; 0x43fe6c
    while index < 8 (signed)     # tested after each pass; the first pass always runs ; 0x43fe75-0x43fe78
        i32[components + 0x20] = i32[components + 0x20] + i32[components + index * 4]     # 0x4dd8b8 total of components 0 to 7 ; 0x43fe6e-0x43fe71
        index = index + 1                                        ; 0x43fe74
    end
    i32 morale = sx16(trunc16(i32[components + 0x20]))     # only the low 16 bits of the total, signed ; 0x43fe7a-0x43fe7e
    morale = max(morale, 0)     # signed, through locals [ebp-4] and [ebp-0x20] ; 0x43fe81-0x43fe98
    morale = min(morale, 100)     # signed, through local [ebp-0x24] ; 0x43fe9b-0x43feb4
    morale = min(morale, i32[components + 0] + 10)     # rises at most 10 a turn; signed, through local [ebp-0x28]; then jumps to the return ; 0x43feb7-0x43fed4
else
    i32[components + 0] = 100     # no owner                     ; 0x43fed6
    i32[components + 0x20] = 100                                 ; 0x43fedc
    i32 morale = 100                                                 ; 0x43fee3
end
return morale                                                    ; 0x43feea
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x43feed-0x43fef3
```
