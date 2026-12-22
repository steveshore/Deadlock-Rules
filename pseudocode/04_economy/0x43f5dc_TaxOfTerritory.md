# 0x43f5dc TaxOfTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43f5dc |
| Name | TaxOfTerritory |
| Range | 0x43f5dc-0x43f65c 128 sha256:bba66c9af2065deac5d493ef17795c36d4f7d69d6565b469fdaf2f22f3532823 |
| System | 4 |
| File | 04_economy/0x43f5dc_TaxOfTerritory.md |
| Status | written |
| Build order | 1 |
| Tracker | 1348 |
| Rules | F7.1 |
| Arguments | stdcall ret 8; player:ptr@[ebp+8] (player record, may be 0); territory:ptr@[ebp+0xc] (territory record, may be 0) |
| Returns | i32@eax the tax the territory pays its owner this turn (0 when either argument is 0 or the territory is not the player's) |
| Reads | 0x47f974:i32 tax rate % by tax level (6 32-bit values: 0, 40, 75, 100, 125, 150); 0x4b8718:i16 race table row 20 tax income % (working table 0x4b8600 + 14 x 20, 16-bit value per race); 0x47fb54:u32 Fast Production option; player + 0 (u8 player number), + 2 (i8 race); territory + 0x20 (i8 owner), + 0x30 (i16 population) |
| Writes | none |
| Random | none |
| Calls | 0x43f579 TaxLevelOfTerritory; 0x43f2bc WholeSquareRoot; 0x428d9a FinishedBuildingOfFamilyFind |
| Called by | 0x43f3b8 ColonySummaryAddTerritory; 0x440405 AllTerritoriesTaxesCollect; 0x45e209 SetTaxRatesDialogReadoutsUpdate |
| Data | formula_tables.json; races.csv |
| Tests | T3-0x43f5dc-01 |

## What it does

Gives the tax of one territory (spec F7.1). When the player record and the territory are both given and the territory's owner (+ 0x20) is the player's number: tax = whole square root of the population (0x43f2bc of + 0x30) x the rate % of the territory's tax level (0x43f579; table 0x47f974), divided by 100; then x the race's tax income % (race table row 20 by the player's race, player + 2), divided by 100; then doubled when the territory has a finished City Center (0x428d9a(territory, family 9, 0) not -1). Each product is 32-bit signed with the low 32 bits kept and each division is signed and rounds toward zero (the values are not negative in play). Otherwise the tax is 0. Last, Fast Production (0x47fb54) doubles the result.

## How it is used

Called by the colony tax step L-3, 0x440405 (F7.1, F23.5), by the computer players' territory summary 0x43f3b8 (F33.15) and by the territory readouts 0x45e209 (Local Revenue).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi, edi                 ; 0x43f5dc-0x43f5e1
ptr territory = argument 2                                       ; 0x43f5e2
ptr player = argument 1                                          ; 0x43f5e5
i32 tax = 0                                                      ; 0x43f5e8
if player == 0, go to fast                                       ; 0x43f5ea-0x43f5ec
if territory == 0, go to fast                                    ; 0x43f5ee-0x43f5f0
if u8[territory + 0x20] != u8[player + 0], go to fast     # not the owner ; 0x43f5f2-0x43f5f7
i32 level = call 0x43f579(player, territory)     # TaxLevelOfTerritory, 0 to 5 ; 0x43f5f9-0x43f600
i32 root = call 0x43f2bc(sx16(i16[territory + 0x30]))     # WholeSquareRoot of the population ; 0x43f602-0x43f607
tax = (root * i32[0x47f974 + level * 4]) / 100     # tax rate %; signed, low 32 bits, rounds toward zero ; 0x43f60c-0x43f61b
tax = (sx16(i16[0x4b8718 + sx8(i8[player + 2]) * 2]) * tax) / 100     # race table row 20 tax income % ; 0x43f61d-0x43f633
if call 0x428d9a(territory, 9, 0) != -1, tax = tax + tax     # FinishedBuildingOfFamilyFind: a finished City Center ; 0x43f635-0x43f642
fast: if u32[0x47fb54] != 0, tax = tax * 2     # Fast Production ; 0x43f644-0x43f651
return tax                                                       ; 0x43f653
frame pop edi, esi, ebx; pop ebp; ret 8                          ; 0x43f655-0x43f659
```
