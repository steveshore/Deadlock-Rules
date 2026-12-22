# 0x42a07a ConstructionSiteMaterialsGather
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42a07a |
| Name | ConstructionSiteMaterialsGather |
| Range | 0x42a07a-0x42a13c 194 sha256:e667fe7e41a5bfc7e55070cd989c980372102d7f73a2a4a62e6dcf066d60f399 |
| System | 2 |
| File | 02_turn_flow/0x42a07a_ConstructionSiteMaterialsGather.md |
| Status | written |
| Build order | 11 |
| Tracker | 943;231 |
| Rules | F23.5; B2; F27.1 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x4dd948:i32 building order list, 1,000 record numbers (indexed); 0x521e3e:building records, 0x114 bytes each (the address is used as a number); building + 2 (u16 flags: 2 all materials received, 4 switched on), + 4 (i8 type, 0 record free, 33 City Center), + 8 (i16 territory number); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); territory + 0x20 (i8 owner, -1 for none), + 0x21 (i8 terrain); 0x4ed50c:player records, 0x25e bytes each (the address is used as a number) |
| Writes | building + 2 (u16 flags: bit 2, all materials received, set when the payment leaves nothing short); building + 0x30 (11 i32 materials received, cleared to 0 through memset 0x45f34c at the same time); price: local [ebp-0x34], 13 i32 (filled by 0x429641 or 0x4295cd) |
| Random | none |
| Calls | 0x442c3c BuildingOrderListBuild; 0x429641 PriceOfCityCenterByNumber; 0x4295cd PriceOfBuildingType; 0x443935 RequiredMaterialsCollectAndPay; 0x45f34c |
| Called by | 0x4404a9 EconomyStepOfTurn |
| Data | buildings.csv |
| Tests |  |

## What it does

Gathering materials for construction sites, L-10 (F23.5 .209066, B2): rebuilds the building order list (BuildingOrderListBuild 0x442c3c) and, for each record in that order that is in use, not yet paid (flag 2 clear) and switched on (flag 4) in a territory that has an owner, works out its price (PriceOfCityCenterByNumber 0x429641 for a City Center, else PriceOfBuildingType 0x4295cd for the territory's owner) and pays resources 1 to 10 from the territory through 0x443935 into materials received (+0x30). When 0x443935 returns 0 (nothing short) it sets flag 2 and clears materials received to 0.

## How it is used

Called by the end-of-turn routine 0x4404a9 at 0x4405b3 (economy call 11, L-10); no random draws, here or in its callees.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x34; push ebx, esi, edi  ; 0x42a07a-0x42a082
BuildingOrderListBuild 0x442c3c()     # sort the 1,000 building records by building number ; 0x42a083
i32 place = 0                                                    ; 0x42a088
while place < 1000 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42a129-0x42a12f
    ptr building = 0x521e3e + i32[0x4dd948 + place * 4] * 0x114     # building order list: record number; signed multiply, lower 32 bits kept ; 0x42a08a-0x42a095
    if u8[building + 4] != 0 and (u8[building + 2] & 2) == 0 and (u8[building + 2] & 4) != 0     # a record in use, materials not all received, switched on ; 0x42a09b-0x42a0af
        ptr territory = 0x4f241e + sx16(i16[building + 8]) * 0x6ce     # the building's territory record ; 0x42a0b1-0x42a0bb
        if sx8(i8[territory + 0x20]) != -1     # the territory has an owner (inc gives 0 for owner -1) ; 0x42a0c1-0x42a0c6
            # price: local [ebp-0x34], 13 32-bit numbers: + 0 labor, + 4 + 4k amount of resource k for k 0 to 10, + 0x30 technology needed
            if sx8(i8[building + 4]) == 33     # City Center         ; 0x42a0c8-0x42a0cf
                PriceOfCityCenterByNumber 0x429641(building, address of price)     # then jumps past the else ; 0x42a0d1-0x42a0db
            else
                PriceOfBuildingType 0x4295cd(0x4ed50c + sx8(i8[territory + 0x20]) * 0x25e, sx8(i8[building + 4]), sx8(i8[territory + 0x21]), address of price)     # the territory owner's player record, building type, terrain ; 0x42a0dd-0x42a0fc
            end
            u32 short = RequiredMaterialsCollectAndPay 0x443935(territory, address of price, building + 0x30)     # pays resources 1 to 10 into materials received (+0x30); returns a bit per resource still short, 0 when all are paid ; 0x42a101-0x42a10a
            if short == 0                                            ; 0x42a10f-0x42a111
                u16[building + 2] = u16[building + 2] | 2     # all materials received ; 0x42a113
                memset 0x45f34c(building + 0x30, 0, 0x2c)     # materials received cleared (11 32-bit numbers); the caller removes the 12 bytes ; 0x42a118-0x42a125
            end
        end
    end
    place = place + 1                                            ; 0x42a128
end
frame pop edi, esi, ebx; mov esp, ebp; pop ebp; ret              ; 0x42a135-0x42a13b
```
