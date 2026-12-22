# 0x429641 PriceOfCityCenterByNumber
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x429641 |
| Name | PriceOfCityCenterByNumber |
| Range | 0x429641-0x429696 85 sha256:b09e50bbc1917b4d8c38731ef0e9439304279402ac85c96e1832c9ada53d01d2 |
| System | 6 |
| File | 06_buildings/0x429641_PriceOfCityCenterByNumber.md |
| Status | written |
| Build order | 0 |
| Tracker | 934 |
| Rules | Formulas 17 |
| Arguments | stdcall ret 8; building:ptr@[ebp+8] (City Center building record); price:ptr@[ebp+0xc] (13 32-bit numbers to fill) |
| Returns | none (fills price: + 0 labor, + 4 + 4k amount of resource k for k 0 to 10, + 0x30 technology needed) |
| Reads | building+0xc:i16 City Center number (the owner's City Center count - 1 when placed); 0x497ed6:i16 building table, City Center (type 33) labor; 0x4984c8:i32 building cost table, City Center row, 11 amounts (to 0x4984f4); 0x497ef1:i8 building table, City Center byte 37 technology needed |
| Writes | price+0x0:i32 labor; price+0x4:i32 11 resource amounts (to + 0x2c); price+0x30:i32 technology needed |
| Random | none |
| Calls | none |
| Called by | 0x428caa BuildingDemolishWithRefund; 0x42a07a ConstructionSiteMaterialsGather; 0x43f2f2 WantedLevelsAddMissingSiteMaterials; 0x45b4b0 ConstructionSiteDialogInitialize |
| Data | buildings.csv |
| Tests | T3-0x429641-01 |

## What it does

Fills the price of an existing City Center from the number stored in it at placement (Formulas 17): the City Center's labor, cost row and technology, with the 11 amounts multiplied by the number when it is above 0 (32-bit signed, lower 32 bits kept), else only the credits halved (shifted right, rounding toward minus infinity).

## How it is used

Used where a City Center building record already exists (wanted amounts 0x43f2f2, the materials box 0x45b4b0, demolition 0x428caa, and 0x42a07a): it gives the price paid at placement, since the stored number is the count PriceOfBuildingType 0x4295cd used then, even if the colony's City Center count has changed since.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x429641-0x429644
ptr price = argument 2     # 13 32-bit numbers: + 0 labor, + 4 + 4k amount of resource k (k 0 to 10), + 0x30 technology ; 0x429645
i32[price + 0] = sx16(i16[0x497ed6])     # building table, City Center (type 33) bytes 10-11: labor ; 0x429648-0x42964f
i32 k = 0                                                        ; 0x429651
while k < 11 (signed)     # test at the loop end              ; 0x42965f-0x429662
    i32[price + 4 + k * 4] = i32[0x4984c8 + k * 4]     # building cost table, City Center row ; 0x429653-0x42965a
    k = k + 1                                                    ; 0x42965e
end
i32[price + 0x30] = sx8(i8[0x497ef1])     # building table, City Center byte 37: technology needed ; 0x429664-0x42966b
ptr building = argument 1                                        ; 0x42966e
i32 number = sx16(i16[building + 0xc])     # the owner's City Center count - 1 when it was placed ; 0x429671
if number > 0 (signed)                                           ; 0x429675-0x429677
    k = 0                                                        ; 0x429679
    while k < 11 (signed)     # test at the loop end; after the loop, jumps to the frame exit ; 0x429687-0x42968c
        i32[price + 4 + k * 4] = number * i32[price + 4 + k * 4]     # signed, lower 32 bits kept ; 0x42967b-0x429682
        k = k + 1                                                ; 0x429686
    end
else
    i32[price + 4] = i32[price + 4] >> 1     # credits halved; signed, rounds toward minus infinity ; 0x42968e
end
frame pop ebx; pop ebp; ret 8                                    ; 0x429691-0x429693
```
