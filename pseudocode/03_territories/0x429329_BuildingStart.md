# 0x429329 BuildingStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x429329 |
| Name | BuildingStart |
| Range | 0x429329-0x429495 364 sha256:6a7d472510861f413681bcb91bde4e3349e284b0ca7ae67eae1e885573e55ad7 |
| System | 3 |
| File | 03_territories/0x429329_BuildingStart.md |
| Status | written |
| Build order | 12 |
| Tracker | 928 |
| Rules | G12; F23.5 + W4 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record); type:i32@[ebp+0xc] (building type); square:i32@[ebp+0x10] (anchor square 0 to 35) |
| Returns | ptr@eax the new building record, or 0 when the placement check failed, no record was free or the payment was refused |
| Reads | 0x4ed50c:player records of 0x25e bytes (the address is used as a number: the owner's record); 0x4ed50d:i8 player records + 1 player type (0x4ed50c + 0x25e x owner); 0x571da6:u16 counter of building and unit numbers per colony (0x571da6 + 2 x owner); 0x4979a4:ptr building table name text (40-byte records, + 0); 0x4979ad:i8 building table byte 9 size (0x4979a4 + 40 x type); 0x4dd920:u32 local player; territory + 0x20 (i8 owner), + 0x21 (i8 terrain); building + 4 (i8 type), + 5 (i8 family) |
| Writes | 0x571da6:u16 counter of building and unit numbers of the owner (+ 1, only when the payment succeeds); building + 0 (u16 building number), + 2 (u16 flags, \| 2 when all materials were paid at once), + 0x10 (u16 default launch ocean, family 7 only); (0x4290eb, 0x443aec, 0x429057, 0x42879b, 0x448edc and 0x428b39 write the rest) |
| Random | none |
| Calls | 0x428f5b BuildingPlacementCheck; 0x428ad8 BuildingRecordTake; 0x4295cd PriceOfBuildingType; 0x4290eb NewBuildingRecordFill; 0x443aec BuildingOrUnitPay; 0x437021 EventMessagePost; 0x429057 BuildingFootprintMark; 0x42879b IdleColonistsPutToWork; 0x448edc SettlementRoadsRebuild; 0x42922b DefaultLaunchOceanOfTerritory; 0x430287 DebugLogMessageWrite; 0x428b39 BuildingRecordFree; 0x4436ef NotEnoughStuffBoxShow |
| Called by | 0x445782 ReceiveBuildingStart; 0x4457ff SendBuildingStart |
| Data | buildings.csv |
| Tests |  |

## What it does

Starts a building of a type on a square of a territory (spec G12): the placement check 0x428f5b must give 0, a building record must be free (else 'No Free Buildings!' goes to the debug log), then the price for the owner is filled (0x4295cd), the record filled (0x4290eb) and paid (0x443aec). When the payment fails on technology or credits (bits 0xf001) the record is freed and, for the local player, the Not Enough box is shown. Otherwise the building takes the next number of the owner's counter (0x571da6), gets flag 2 and message 52 when all materials were paid at once, is put on the grid (0x429057), gets all idle colonists when the owner's player type is below 3 (human, empty or unclaimed slot), the roads are rebuilt (0x448edc), and a Shipyard or Hydroport (family 7) gets its default launch ocean (0x42922b; 0 writes an error line to the debug log).

## How it is used

Called only by the command 21 sender 0x4457ff (on the starting machine) and receiver 0x445782 (on the others).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x3c; push ebx; push esi; push edi ; 0x429329-0x429331
# i32 price[13] at local_0x3c (ebp - 0x3c): + 0 labor, + 4 credits, + 4 + 4 x resource, + 0x30 technology needed
i32 type = argument 2     # building type                      ; 0x429332
ptr territory = argument 1     # territory record              ; 0x429335
ptr owner = 0x4ed50c + sx8(i8[territory + 0x20]) * 0x25e     # player record of the territory's owner; product signed, lower 32 bits kept; local_0x4 ; 0x429338-0x429348
i32 placement = BuildingPlacementCheck 0x428f5b(territory, type, argument 3)     # 0 may be placed, else an error code 1 to 5 ; 0x42934b-0x429350
if placement != 0, go to refused                                 ; 0x429355-0x429357
ptr building = BuildingRecordTake 0x428ad8()     # 0 when no record is free ; 0x42935d-0x429362
if building == 0                                                 ; 0x429364-0x429366
    DebugLogMessageWrite 0x430287(0x4784ff "No Free Buildings!")     # writes the line to the debug log (DEBUG.TXT) ; 0x42947c-0x429481
else
    PriceOfBuildingType 0x4295cd(owner, type, sx8(i8[territory + 0x21]), address of price)     # territory + 0x21 terrain ; 0x42936c-0x429379
    NewBuildingRecordFill 0x4290eb(territory, building, type, argument 3, i32[ebp - 0x3c])     # labor left = the price's labor ; 0x42937e-0x429387
    u32 shortfall = BuildingOrUnitPay 0x443aec(owner, territory, address of price, building + 0x30)     # result bits, 0 when all is paid; local_0x8 ; 0x42938c-0x42939d
    if (shortfall & 0xf001) == 0     # technology known and the credits paid ; 0x4293a0-0x4293a5
        i32 owner_number = sx8(i8[territory + 0x20])            ; 0x4293ab
        u16[0x571da6 + owner_number * 2] = trunc16(u16[0x571da6 + owner_number * 2] + 1)     # the colony's counter of building and unit numbers ; 0x4293af
        u16[building + 0] = u16[0x571da6 + owner_number * 2]     # the building's number ; 0x4293b7-0x4293bf
        if shortfall == 0     # all materials were already there   ; 0x4293c2-0x4293c6
            u16[building + 2] = u16[building + 2] | 2     # all materials paid: the site can take workers ; 0x4293c8
            EventMessagePost 0x437021(sx8(i8[territory + 0x20]), 0x34, u32[0x4979a4 + sx8(i8[building + 4]) * 40], territory, 0, 0)     # posts message 52 to the owner with the building table name of the type ; 0x4293cd-0x4293e7
        end
        call 0x429057(territory, building, argument 3, sx8(i8[0x4979ad + type * 40]))     # puts the building on the square: anchor pointer and occupied marks; building table byte 9 size ; 0x4293ec-0x4293fd
        if sx8(i8[0x4ed50d + sx8(i8[territory + 0x20]) * 0x25e]) < 3 (signed)     # player record + 1 player type: 0 none, 1 or 2 human, -1 unclaimed; not 3 to 7 computer ; 0x429402-0x429417
            IdleColonistsPutToWork 0x42879b(territory, -1, building, 0, 0)     # all idle colonists, onto the new site ; 0x429419-0x429421
        end
        SettlementRoadsRebuild 0x448edc(territory)               ; 0x429426-0x429427
        if sx8(i8[building + 5]) == 7     # family 7: Shipyard or Hydroport ; 0x42942c-0x429433
            u16 ocean = trunc16(DefaultLaunchOceanOfTerritory 0x42922b(territory))     # territory number of the default launch ocean, 0 for none ; 0x429435-0x429436
            u16[building + 0x10] = ocean                         ; 0x42943b
            if ocean == 0                                        ; 0x42943f-0x429442
                DebugLogMessageWrite 0x430287(0x4784d5 "Error assigning default ship launch site.")     # writes the line to the debug log ; 0x429444-0x42944e
            end
        end
    else
        BuildingRecordFree 0x428b39(building)     # the record goes back on the free list ; 0x429450-0x429451
        building = 0                                             ; 0x429456
        if sx8(i8[territory + 0x20]) == u32[0x4dd920]     # the owner is the local player ; 0x429458-0x429462
            NotEnoughStuffBoxShow 0x4436ef(u32[0x4979a4 + type * 40], shortfall, address of price)     # building table name of the type ; 0x429464-0x42947a
        end
    end
end
return building     # the new building record, or 0         ; 0x429486-0x429488
refused: return 0     # the placement check failed; nothing is told ; 0x42948a
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x42948c-0x429492
```
