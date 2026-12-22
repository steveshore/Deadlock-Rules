# 0x428caa BuildingDemolishWithRefund
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x428caa |
| Name | BuildingDemolishWithRefund |
| Range | 0x428caa-0x428d62 184 sha256:7881613ef66f6e5dd49a553a1396f9c838ba9312d394ceeb2757519df62f502d |
| System | 3 |
| File | 03_territories/0x428caa_BuildingDemolishWithRefund.md |
| Status | written |
| Build order | 4 |
| Tracker | 918 |
| Rules | G9 + W4 |
| Arguments | stdcall ret 0x10; player:ptr@[ebp+8] (player record that gets the credits and whose prices are used; the callers pass the territory's owner); territory:ptr@[ebp+0xc] (territory record); square:i32@[ebp+0x10] (anchor square 0 to 35); unused:u32@[ebp+0x14] (never read; every caller passes 0) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); territory + 0x154 + 32 x square (ptr building anchored: square record + 0x14), + 0x21 (i8 terrain), + 0x3a + 4 x resource (i32 stockpile, resource 1 to 10); building + 2 (u8 flags, bit 0x2 all materials paid), + 4 (i8 type), + 8 (i16 territory number, read after the record was cleared), + 0x30 (i32 credits delivered), + 0x30 + 4 x resource (i32 materials delivered); player + 0xc (i32 treasury) |
| Writes | player + 0xc (i32 treasury, + half the credits); territory + 0x3a + 4 x resource (i32 stockpile, + half of each resource 1 to 10); (0x428c4a, 0x4281d3 and 0x448edc write the rest) |
| Random | none |
| Calls | 0x429641 PriceOfCityCenterByNumber; 0x4295cd PriceOfBuildingType; 0x428c4a BuildingOnSquareRemove; 0x4281d3 TerritoryWorkersAssignAutomatically; 0x448edc SettlementRoadsRebuild |
| Called by | 0x441d98 ColonyLeavesGameApply; 0x445841 ReceiveBuildingDemolish; 0x44587e SendBuildingDemolish; 0x45318c ColonyEliminationRemoveEverything |
| Data | none |
| Tests |  |

## What it does

Demolishes the building on a square with the refund of spec G9: when the building's flag 2 (all materials paid) is set, half its price (a City Center's price from its stored number, 0x429641; other types the type's current price for the given player, 0x4295cd), else half of what was delivered to it (building + 0x30); the credits go to the player's treasury and each resource 1 to 10 to the territory's stockpile. Each half is shifted right (rounding toward minus infinity) and then cut to its low 16 bits, signed, so a half above 32,767 wraps. Then it removes the building (0x428c4a), reassigns the territory's workers (0x4281d3) and rebuilds roads (0x448edc) for the territory whose number is in the building's + 8, which the removal has already set to 0: the roads of territory record 0 are rebuilt, not those of the demolished building's territory. Nothing happens when no building is anchored on the square.

## How it is used

Called by the command 22 sender 0x44587e (the Demolish click 0x4339cd and the computer players) and receiver 0x445841, and by 0x441d98 and 0x45318c for every square with a building (fourth argument 0).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x34; push ebx; push esi; push edi ; 0x428caa-0x428cb2
# i32 amounts[13] at local_0x34 (ebp - 0x34): + 0 labor, + 4 credits, + 4 + 4 x resource for resource 1 to 10 (+ 0x30 technology from the price routines)
i32 square = argument 3     # anchor square 0 to 35            ; 0x428cb3
ptr territory = argument 2     # territory record              ; 0x428cb6
ptr building = u32[territory + 0x154 + square * 32]     # square record + 0x14: building anchored there; the shift wraps ; 0x428cb9-0x428cbe
if building != 0                                                 ; 0x428cc5-0x428cc7
    if (u8[building + 2] & 2) != 0     # flag 2: all materials paid (a finished building, or a site that can take workers) ; 0x428ccd-0x428cd1
        if sx8(i8[building + 4]) == 0x21     # type 33 City Center ; 0x428cd3-0x428cda
            PriceOfCityCenterByNumber 0x429641(building, address of amounts)     # the price paid when it was placed ; 0x428cdc-0x428ce6
        else
            PriceOfBuildingType 0x4295cd(argument 1, sx8(i8[building + 4]), sx8(i8[territory + 0x21]), address of amounts)     # the type's price now, for the player record given; territory + 0x21 terrain ; 0x428ce8-0x428cfe
        end
    else
        i32 index = 0                                            ; 0x428d00
        while index < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x428d0b-0x428d0e
            i32[ebp - 0x30 + index * 4] = i32[building + 0x30 + index * 4]     # what was delivered: building + 0x30 credits, + 0x30 + 4 x resource; into amounts + 4 onward ; 0x428d02-0x428d06
            index = index + 1                                    ; 0x428d0a
        end
    end
    i32 credit_refund = sx16(trunc16(i32[ebp - 0x30] >> 1))     # half the credits (amounts + 4), shifted right rounding toward minus infinity, then only the low 16 bits kept, signed ; 0x428d10-0x428d15
    i32[argument 1 + 0xc] = i32[argument 1 + 0xc] + credit_refund     # the player's treasury ; 0x428d18-0x428d1b
    i32 resource = 1                                             ; 0x428d1e
    while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x428d31-0x428d34
        i32 resource_refund = sx16(trunc16(i32[ebp - 0x30 + resource * 4] >> 1))     # half the amount, rounding toward minus infinity, low 16 bits kept, signed ; 0x428d23-0x428d29
        i32[territory + 0x3a + resource * 4] = i32[territory + 0x3a + resource * 4] + resource_refund     # the territory's stockpile of the resource ; 0x428d2c
        resource = resource + 1                                  ; 0x428d30
    end
    BuildingOnSquareRemove 0x428c4a(territory, square)     # clears the footprint and frees the record (all its bytes become 0) ; 0x428d36-0x428d38
    TerritoryWorkersAssignAutomatically 0x4281d3(territory)     ; 0x428d3d-0x428d3e
    ptr roads_territory = 0x4f241e + sx16(i16[building + 8]) * 0x6ce     # territory record by the building's territory number; product signed, lower 32 bits kept; the record was cleared just above, so the number read is 0 and this is territory record 0 ; 0x428d43-0x428d4d
    SettlementRoadsRebuild 0x448edc(roads_territory)             ; 0x428d53-0x428d54
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x428d59-0x428d5f
```
