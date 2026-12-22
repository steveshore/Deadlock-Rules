# 0x443684 MetalValueOfResourceAmounts
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x443684 |
| Name | MetalValueOfResourceAmounts |
| Range | 0x443684-0x4436ab 39 sha256:a82a0d4d6897186ad8315a85c7c8db2093bfd732f883d1943e7967c8f12b3727 |
| System | 2 |
| File | 02_turn_flow/0x443684_MetalValueOfResourceAmounts.md |
| Status | written |
| Build order | 0 |
| Tracker | 1439 |
| Rules | F23.5; R1 |
| Arguments | stdcall ret 4; amounts:ptr@[ebp+8] (32-bit amounts by resource, resource k at + 4 x k: materials already paid, delivered or held) |
| Returns | i32@eax the metal value of the amounts: iron x 1 + steel x 5 + endurium x 5 + triidium x 10 (32-bit, wraps) |
| Reads | amounts+0x10:i32 iron (resource 4); amounts+0x14:i32 steel (resource 5); amounts+0x18:i32 endurium (resource 6); amounts+0x1c:i32 triidium (resource 7) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x43f2f2 WantedLevelsAddMissingSiteMaterials; 0x4436ab ColonyStockTotalsCoverAmount; 0x443935 RequiredMaterialsCollectAndPay; 0x447c7c BuildUnitDialogNeedsColorSet; 0x456cae BuildingProductionDialogDrawItem; 0x45b4b0 ConstructionSiteDialogInitialize; 0x45c32e SelectBuildingDialogNeedsColorSet |
| Data | none |
| Tests | T3-0x443684-01 |

## What it does

Gives the metal value of a list of resource amounts (R1): +0x10 x 1 + +0x14 x 5 + +0x18 x 5 + +0x1c x 10, the values written in the code as constants (not read from the table 0x47ff88, formula_tables.json metal_value, which holds the same values).

## How it is used

The metal branch of a payment (0x443935) subtracts it from the metal cost to get what is still owed; the territory summary 0x43f2f2 does the same for building sites, and 0x4436ab and the screens 0x447c7c, 0x456cae, 0x45b4b0, 0x45c32e use it for metal held or still needed.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x443684-0x443685
ptr paid = argument 1     # 32-bit amounts by resource, resource k at + 4 x k ; 0x443687
i32 value = i32[paid + 0x1c] * 10     # triidium (resource 7) x 10, as (x + x) x 5 ; 0x44368a-0x44368f
value = value + i32[paid + 0x14] * 5     # steel (resource 5) x 5 ; 0x443692-0x443698
value = value + i32[paid + 0x18] * 5     # endurium (resource 6) x 5 ; 0x44369a-0x4436a0
value = value + i32[paid + 0x10]     # iron (resource 4) x 1     ; 0x4436a2
return value     # 32-bit, wraps                                 ; 0x4436a5
frame pop ebp; ret 4                                             ; 0x4436a7-0x4436a8
```
