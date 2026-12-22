# 0x443828 BuildingTypeInTerritoryPaymentCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x443828 |
| Name | BuildingTypeInTerritoryPaymentCheck |
| Range | 0x443828-0x443896 110 sha256:c4849a26b9294890b76bc264bbe736d6ede1cf393531594ecd224b05b4d04a78 |
| System | 12 |
| File | 12_computer_players/0x443828_BuildingTypeInTerritoryPaymentCheck.md |
| Status | written |
| Build order | 2 |
| Tracker | 1443 |
| Rules | F33.15; Formulas 19 (.470621) + Formulas 19 |
| Arguments | stdcall ret 8; building_type:i32@[ebp+8] (building type; 35 or more is refused); territory:ptr@[ebp+0xc] (territory record; its owner pays) |
| Returns | u32@eax 0 when the owner can pay; bit 0x1000 when the technology is not known, the value 1 (bit 0) when the credits are short (both can be set); -1 (0xffffffff) when the building type is 35 or more |
| Reads | 0x47ff98:u32 13 zero 32-bit numbers (the blank price record, copied to the stack); 0x4ed50c:player records, 0x25e bytes each (the address is used as a number; the owner's record); territory + 0x20 (i8 owner), + 0x21 (i8 terrain) |
| Writes | none (the price record is a local) |
| Random | none |
| Calls | 0x4295cd PriceOfBuildingType; 0x4437dc BuildingOrUnitPaymentCheck |
| Called by | 0x413bae ComputerPlayerExtraDefensesPlace; 0x45bfc7 SelectBuildingDialogListFill; 0x45c074 SelectBuildingDialogCommand |
| Data | none |
| Tests | T3-0x443828-01 |

## What it does

Says whether the owner of a territory can pay for a building type there now: it fills a zeroed price record with PriceOfBuildingType 0x4295cd and returns BuildingOrUnitPaymentCheck 0x4437dc for the owner (technology known, credits enough; materials are not checked). A building type of 35 or more gives -1 without a price.

## How it is used

The extra defenses 0x413bae (F33.15 .346601) try Anti-Matter Defense (type 30), then Energy Defense (29), taking the first that returns 0; the Select Building dialog (Formulas 19 .470621) lists only the types for which it returns 0 unless Show All Buildings is ticked, with the selected territory 0x577f7c.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x34; push ebx; push esi; push edi ; 0x443828-0x443830
ptr territory = argument 2                                   ; 0x443831
i32 building_type = argument 1                               ; 0x443834
u32 price[13] = the 13 32-bit numbers at 0x47ff98     # 52 zero bytes: the price record starts at 0 ; 0x443837-0x443844
if building_type >= 35 (signed)                              ; 0x443846-0x443849
    return -1     # no price is worked out                    ; 0x44386d-0x443870
end
PriceOfBuildingType 0x4295cd(0x4ed50c + sx8(i8[territory + 0x20]) * 0x25e, building_type, sx8(i8[territory + 0x21]), address of price)     # owner's player record, terrain ; 0x44384b-0x44386b
return BuildingOrUnitPaymentCheck 0x4437dc(0x4ed50c + sx8(i8[territory + 0x20]) * 0x25e, territory, address of price)     # 0 payable, 0x1000 technology not known, 1 credits short ; 0x443872-0x443888
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8     # returns eax ; 0x44388d-0x443893
```
