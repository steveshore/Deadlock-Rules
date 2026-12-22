# 0x4295cd PriceOfBuildingType
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4295cd |
| Name | PriceOfBuildingType |
| Range | 0x4295cd-0x429641 116 sha256:93e93ce63b1820c4e919ff747c32bd691c74f9c4ee680af09c43f162d2a9e5a2 |
| System | 6 |
| File | 06_buildings/0x4295cd_PriceOfBuildingType.md |
| Status | written |
| Build order | 1 |
| Tracker | 933 |
| Rules | Formulas 17 |
| Arguments | stdcall ret 0x10; player:ptr@[ebp+8] (player record); type:i32@[ebp+0xc] (building type); terrain:i32@[ebp+0x10] (terrain of the territory, territory + 0x21; never read); price:ptr@[ebp+0x14] (13 32-bit numbers to fill) |
| Returns | none (fills price: + 0 labor, + 4 + 4k amount of resource k for k 0 to 10, + 0x30 technology needed) |
| Reads | player+0x0:i8 player number; 0x4979ae:i16 building table bytes 10-11 labor (0x4979a4 + 40 x type); 0x497f1c:i32 building cost table, 11 amounts (44-byte records); 0x4979c9:i8 building table byte 37 technology needed (0x4979a4 + 40 x type) |
| Writes | price+0x0:i32 labor; price+0x4:i32 11 resource amounts (to + 0x2c); price+0x30:i32 technology needed |
| Random | none |
| Calls | 0x42958a CityCenterCountOfPlayer |
| Called by | 0x411544 SenatorBobCityCenterUnaffordableOrRoomFoundCheck; 0x4125bb ComputerPlayerMinisterRequestBuildingCostAdd; 0x413583 ComputerPlayerMinisterBuildingSiteFind; 0x41634e ComputerPlayerBuildUpBuildingsStart; 0x41893e GovernmentMinisterScore; 0x428caa BuildingDemolishWithRefund; 0x429329 BuildingStart; 0x42a07a ConstructionSiteMaterialsGather; 0x42c024 BattleBuildingOrFortificationAddFromBuilding; 0x42c88a BattleTicksRunAndAfterEffectsApply; 0x43f2f2 WantedLevelsAddMissingSiteMaterials; 0x440045 RiotEffectsOnTerritory; 0x443828 BuildingTypeInTerritoryPaymentCheck; 0x448271 EventHandlerEarthquake; 0x449ed5 ConstructionSitePictureGroup; 0x451365 MissionPassResultsApply; 0x45b4b0 ConstructionSiteDialogInitialize; 0x45bd3c SelectBuildingDialogDetailsShow; 0x45c074 SelectBuildingDialogCommand |
| Data | buildings.csv |
| Tests | T3-0x4295cd-01 |

## What it does

Fills the price of a building type for a player (Formulas 17): labor from the building table, the 11 amounts from the building cost table and the technology needed. For a City Center the 11 amounts are multiplied by the player's City Center count (CityCenterCountOfPlayer 0x42958a; 32-bit signed, lower 32 bits kept), or with a count of 0 only the credits are halved (shifted right, rounding toward minus infinity); labor is never multiplied.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x4295cd-0x4295d1
ptr price = argument 4     # 13 32-bit numbers: + 0 labor, + 4 + 4k amount of resource k (k 0 to 10), + 0x30 technology ; 0x4295d2
i32 type = argument 2                                            ; 0x4295d5
// argument 3 (the terrain) is never read
i32[price + 0] = sx16(i16[0x4979ae + type * 40])     # building table bytes 10-11: labor ; 0x4295d8-0x4295e3
i32 k = 0                                                        ; 0x4295e5
while k < 11 (signed)     # test at the loop end              ; 0x4295f9-0x4295fc
    i32[price + 4 + k * 4] = i32[0x497f1c + type * 44 + k * 4]     # building cost table, 11 amounts ; 0x4295e7-0x4295f4
    k = k + 1                                                    ; 0x4295f8
end
if type == 33     # City Center                               ; 0x4295fe-0x429601
    ptr player = argument 1                                      ; 0x429603
    i32 count = CityCenterCountOfPlayer 0x42958a(sx8(i8[player + 0]))     # player number ; 0x429606-0x42960f
    if count != 0                                                ; 0x429611-0x429613
        k = 0                                                    ; 0x429615
        while k < 11 (signed)     # test at the loop end; after the loop, jumps past the halving ; 0x429623-0x429628
            i32[price + 4 + k * 4] = count * i32[price + 4 + k * 4]     # signed, lower 32 bits kept ; 0x429617-0x42961e
            k = k + 1                                            ; 0x429622
        end
    else
        i32[price + 4] = i32[price + 4] >> 1     # credits halved; signed, rounds toward minus infinity ; 0x42962a
    end
end
i32[price + 0x30] = sx8(i8[0x4979c9 + type * 40])     # building table byte 37: technology needed ; 0x42962d-0x429638
frame pop esi; pop ebx; pop ebp; ret 0x10                        ; 0x42963b-0x42963e
```
