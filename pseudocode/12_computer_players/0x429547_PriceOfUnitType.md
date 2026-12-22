# 0x429547 PriceOfUnitType
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x429547 |
| Name | PriceOfUnitType |
| Range | 0x429547-0x42958a 67 sha256:a0015078fa7f655f7691dd48f1f7ce9609b88669f60e0979beb21a616addeecd |
| System | 12 |
| File | 12_computer_players/0x429547_PriceOfUnitType.md |
| Status | written |
| Build order | 0 |
| Tracker | 931 |
| Rules | B8; F33.15 |
| Arguments | stdcall ret 0xc; player:ptr@[ebp+8] (player record; never read); type:i32@[ebp+0xc] (unit type 0 to 24); price:ptr@[ebp+0x10] (13 32-bit numbers to fill) |
| Returns | none (fills price: + 0 labor, + 4 + 4k amount of resource k for k 0 to 10, + 0x30 technology needed) |
| Reads | 0x49854c:i16 unit table bytes 12-13 labor (0x498540 + 24 x type); 0x498798:i32 unit cost table, 11 amounts per type (44-byte records); 0x49854f:i8 unit table byte 15 technology needed (0x498540 + 24 x type) |
| Writes | price+0x0:i32 labor; price+0x4:i32 11 resource amounts (to + 0x2c); price+0x30:i32 technology needed |
| Random | none |
| Calls | none |
| Called by | 0x411849 WilliamTheCoolColonizersQueue; 0x412616 WarMinisterRequestUnitCostAdd; 0x4163b4 ComputerPlayerBuildUpScriptRun; 0x41a430 WarMinisterUnitsQueueInBuildings; 0x41b864 WarMinisterQueuedUnitsMissingMaterialsRequest; 0x429696 UnitQueueAddUnit; 0x4297cc UnitQueueRemoveUnit; 0x42a13c QueuedUnitMaterialsGather; 0x4477f8 BuildUnitDialogDetailsShow; 0x4479df BuildUnitDialogListFill; 0x456cae BuildingProductionDialogDrawItem |
| Data | units.csv |
| Tests | T3-0x429547-01 |

## What it does

Fills the price of a unit type, in the same layout as PriceOfBuildingType 0x4295cd: labor from the unit table, the 11 amounts from the unit cost table 0x498798 and the technology needed. Unlike the building price nothing depends on the player, whose record is passed but never read.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x429547-0x42954a
ptr price = argument 3     # 13 32-bit numbers to fill            ; 0x42954b
i32 type = argument 2     # unit type 0 to 24 (argument 1, the player record, is never read) ; 0x42954e
i32[price + 0] = sx16(i16[0x49854c + type * 24])     # unit table bytes 12-13 labor ; 0x429551-0x42955c
i32 resource = 0                                                 ; 0x42955e
while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x429572-0x429575
{
    i32[price + 4 + resource * 4] = i32[0x498798 + type * 44 + resource * 4]     # unit cost table, 11 amounts per type ; 0x429560-0x42956d
    resource = resource + 1                                      ; 0x429571
}
i32[price + 0x30] = sx8(i8[0x49854f + type * 24])     # unit table byte 15 technology needed ; 0x429577-0x429582
frame pop ebx; pop ebp; ret 0xc                                  ; 0x429585-0x429587
```
