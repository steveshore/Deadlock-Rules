# 0x4280c8 WorkerLimitOfBuilding
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4280c8 |
| Name | WorkerLimitOfBuilding |
| Range | 0x4280c8-0x428168 160 sha256:203a1e022dfbcffb7c593481cb500e1c7ac1ef305e424df43639acb73131c631 |
| System | 6 |
| File | 06_buildings/0x4280c8_WorkerLimitOfBuilding.md |
| Status | written |
| Build order | 0 |
| Tracker | 898 |
| Rules | B11; P4 |
| Arguments | stdcall ret 4; building:ptr@[ebp+8] (building record, may be 0) |
| Returns | i32@eax the building's worker limit: 0 for no building, a building switched off (housing counts as on) or one whose materials are not in; 4 for a construction site (labor left); else the building table value, for housing in an owned territory x the owner's race table row 18 % / 100 |
| Reads | 0x4979ac:i8 building table worker limit (table 0x4979a4 + 8, 40-byte records; housing: room in icons); 0x4f241e:territory records (0x6ce bytes each; + 0x20 i8 owner); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b86fc:i16 race table row 18 housing % (working table 0x4b8600 + 14 x 18, 16-bit value per race); building + 2 (u8 flags, bit 0x4 switched on, bit 0x2 materials in), + 4 (i8 type), + 5 (i8 family), + 8 (i16 territory number), + 0x14 (u16 labor left) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x4129a9 ComputerPlayerBuildingWithLargestWorkerGain; 0x412f75 ComputerPlayerBuildingSiteScore; 0x41609e ComputerPlayerBuildUpUnitQueue; 0x416249 ComputerPlayerBuildUpQueuedUnitBuildingsStaff; 0x416c7c ComputerPlayerPowerPlantsStaff; 0x416edc ComputerPlayerMinisterWorkersWantedCount; 0x417361; 0x417493; 0x418e08 LaborMinisterWorkerRoomOfFamily; 0x428168 AllWorkersHomeApply; 0x4281d3 TerritoryWorkersAssignAutomatically; 0x42836a TerritoryWorkersRestaffAfterComputerMove; 0x4284af MoveOneWorkerBetweenBuildingsApply; 0x4286cd MoveIdleWorkerToBuilding; 0x428741 ComputerPlayerBuildingIdleWorkerFromHousingAdd; 0x42879b IdleColonistsPutToWork; 0x429d62 BarOutputsOfBuilding; 0x429f55 LaborMinisterBarOutputWithWorkers; 0x433b44 ColonistDropOnSettlementSquare; 0x44ab43 SettlementViewBuildingColonistFiguresPlace; 0x45719c BuildingProductionDialogLaborAndEnergyTextShow |
| Data | buildings.csv; races.csv |
| Tests | T3-0x4280c8-01 |

## What it does

Gives how many workers a building can take (spec B11, P4): 0 when there is no building, when it is switched off and is not housing (family 13), or when its materials are not in; 4 while it has labor left (a construction site); else the building table's worker limit for its type. For housing in a territory with an owner, that value is multiplied by the owner's race table row 18 % (200 for ChCh-t, 100 for the others) and divided by 100, signed with the lower 32 bits of the product kept and the division rounding toward zero.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x4280c8-0x4280cb
ptr building = argument 1                                        ; 0x4280cc
if building == 0 or u8[building + 4] == 0     # no building, or type 0 (No Building) ; 0x4280cf-0x4280db
    return 0     # the exit at 0x428161                          ; 0x428161
end
if ((u8[building + 2] & 4) == 0 and sx8(i8[building + 5]) != 13) or (u8[building + 2] & 2) == 0     # switched off and not housing (family 13), or materials not in ; 0x4280e1-0x4280f4
    return 0                                                     ; 0x4280f6-0x4280f8
end
if u16[building + 0x14] != 0     # labor left: a construction site ; 0x4280fa-0x4280ff
    return 4                                                     ; 0x428101-0x428106
end
i32 limit = sx8(i8[0x4979ac + sx8(i8[building + 4]) * 40])     # building table worker limit, by type ; 0x428108-0x42810f
if sx8(i8[building + 5]) == 13     # housing                     ; 0x428117-0x42811e
    ptr territory = 0x4f241e + sx16(i16[building + 8]) * 0x6ce     # territory record of the building's territory number ; 0x428120-0x42812a
    if sx8(i8[territory + 0x20]) != -1     # the territory has an owner ; 0x428130-0x428135
        i32 race = sx8(i8[0x4ed50e + sx8(i8[territory + 0x20]) * 0x25e])     # the owner's race (player record + 2) ; 0x428137-0x428141
        limit = lower32(sx16(i16[0x4b86fc + race * 2]) * limit) / 100     # race table row 18 housing %; product signed, lower 32 bits kept; division signed, rounds toward zero, quotient kept ; 0x428149-0x42815b
    end
end
return limit                                                     ; 0x42815d-0x42815f
frame pop ebx; pop ebp; ret 4     # returns the value in eax     ; 0x428163-0x428165
```
