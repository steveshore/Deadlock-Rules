# 0x444316 MissingMaterialsShippingFeeEstimate
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x444316 |
| Name | MissingMaterialsShippingFeeEstimate |
| Range | 0x444316-0x444373 93 sha256:a7bed700ccc9e3f2c1d2fe8f79fa0ead61e47f215a13c03780f8c183298668f8 |
| System | 13 |
| File | 13_interface/0x444316_MissingMaterialsShippingFeeEstimate.md |
| Status | written |
| Build order | 9 |
| Tracker | 1460 |
| Rules | UI U6.3 + F22.1; F23.5 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (the territory that would receive the materials: Build Unit's 0x574998, Select Building's settlement-view territory 0x577f7c); needed:ptr@[ebp+0xc] (11 32-bit amounts, resource k at + 4 x k; the price array + 4 filled by PriceOfUnitType 0x429547 or PriceOfBuildingType 0x4295cd; amount 0, the credits, is not read) |
| Returns | i32@eax the summed shipping fee of the shortfalls of resources 1 to 10 (32-bit, wraps; 0 when nothing is short), or -1 when a material cannot be gathered |
| Reads | territory + 0x3a + 4 x resource (i32 stock, resources 1 to 10); needed + 4 x resource (i32 amount needed, resources 1 to 10) |
| Writes | none directly (through WantedLevelsOfAllTerritoriesClear 0x4435c5: every territory's wanted levels + 0x670 cleared; through MaterialCollectByShipping 0x4440a0 with move 0: the suppliers' wanted levels + 0x670 + 4 x resource raised by what would be shipped, territory + 0x6cc (i16 price per unit) left as the last search set it, territory + 0x6c8 (current supplier) put back; the search 0x443f96 also rewrites territory flag bits through 0x4350f5 and route costs through 0x422f15) |
| Random | none |
| Calls | 0x4435c5 WantedLevelsOfAllTerritoriesClear; 0x4440a0 MaterialCollectByShipping |
| Called by | 0x4477f8 BuildUnitDialogDetailsShow; 0x45bd3c SelectBuildingDialogDetailsShow |
| Data | none |
| Tests |  |

## What it does

Estimates the shipping fee of the materials a territory lacks for a price: it clears every territory's wanted levels, then for each resource 1 to 10 whose stock is below the needed amount (signed compare) asks Collect Material 0x4440a0 in check mode (move 0) for the shortfall, need less stock, and adds up the fees. The first material that cannot be gathered ends the walk with -1; later materials are not tried.

## How it is used

Build Unit's details 0x4477f8 and Select Building's details 0x45bd3c show the bare price plus this estimate (a -1 shows the bare price). It changes game state: the wanted levels it raises are cleared by every later reader, but the price per unit the search leaves at territory + 0x6cc stays with the territory's old supplier (spec .841188).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x444316-0x44431e
ptr needed = argument 2     # 11 32-bit amounts, resource k at + 4 x k (k 0, the credits, is not read) ; 0x44431f
ptr territory = argument 1     # the territory that would receive the materials ; 0x444322
i32 total_fee = 0                                                ; 0x444325-0x444327
WantedLevelsOfAllTerritoriesClear 0x4435c5()                     ; 0x44432a
i32 resource = 1                                                 ; 0x44432f
while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x444362-0x444365
    if i32[territory + 0x3a + resource * 4] < i32[needed + resource * 4] (signed)     # the stock is below the need ; 0x444334-0x44433b
        i32 fee = MaterialCollectByShipping 0x4440a0(territory, resource, i32[needed + resource * 4] - i32[territory + 0x3a + resource * 4], 0)     # the shortfall (wraps); move 0: work out the fee only ; 0x44433d-0x44434e
        if fee == -1     # inc gives 0: the material cannot be gathered ; 0x444351-0x444352
            return -1     # or eax, -1; no later material is tried ; 0x44435c-0x44435f
        end
        total_fee = total_fee + fee     # wraps ; 0x444354-0x44435a
    end
    resource = resource + 1                                      ; 0x444361
end
return total_fee                                                 ; 0x444367
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 8 ; 0x44436a-0x444370
```
