# 0x4281d3 TerritoryWorkersAssignAutomatically
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4281d3 |
| Name | TerritoryWorkersAssignAutomatically |
| Range | 0x4281d3-0x42836a 407 sha256:7cf4b9496b95d5e49bb18fb5ed2378bb33beb49c9b894badc61818e1dc5e68fd |
| System | 6 |
| File | 06_buildings/0x4281d3_TerritoryWorkersAssignAutomatically.md |
| Status | written |
| Build order | 1 |
| Tracker | 900 |
| Rules | B13 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | none |
| Reads | territory + 0x30 (u16 population), + 0x154 + 32 x square (ptr building of each of the 36 squares); building + 5 (i8 family), + 0x18 (i8 workers) |
| Writes | territory + 0x27 (u8 morale, set to 100 when the population is 0); building + 0x18 (u8 workers) |
| Random | none |
| Calls | 0x440114 HappyAndUnhappyColonistIcons; 0x4280c8 WorkerLimitOfBuilding |
| Called by | 0x4227a4 UnitDisband; 0x4284af MoveOneWorkerBetweenBuildingsApply; 0x428525 BuildingSettingsApply; 0x42879b IdleColonistsPutToWork; 0x428caa BuildingDemolishWithRefund; 0x429696 UnitQueueAddUnit; 0x4297cc UnitQueueRemoveUnit; 0x42a312 TerritoryProductionBarsApply; 0x43f65c ColonistMoveCheckAndApply; 0x43f847 PopulationGrowthOfAllTerritories; 0x440456 AllTerritoriesBarsRefresh; 0x4414c8 HomeSettlementSetup; 0x444805 HousingFillCheat; 0x447f22 EventHandlerPlague; 0x44800e EventHandlerHappyColonists; 0x4481bb EventHandlerNativeJoin; 0x448271 EventHandlerEarthquake; 0x448417 EventHandlerCropPlague; 0x448560 SkirineenScandalRoll; 0x457318 BuildingProductionDialogCommand |
| Data | none |
| Tests |  |

## What it does

The territory's automatic worker assignment (spec B13): a territory with no population first gets morale 100; then, from its happy colonist icons H (0x440114), pass 1 lets every non-housing building, in grid order, keep the least of its workers, H and its limit (0x4280c8), and takes that from H; pass 2 does the same for every housing; pass 3 gives what is left of H to non-housing buildings up to their limits, in grid order, and pass 4 gives the rest to any building with room, each stopping when H reaches 0. Each smaller-of-two is a signed compare of 32-bit numbers whose low byte is stored as the worker count.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x28; push ebx; push esi; push edi ; 0x4281d3-0x4281db
ptr territory = argument 1                                       ; 0x4281dc
if u16[territory + 0x30] == 0, u8[territory + 0x27] = 100     # no population: morale 100 ; 0x4281df-0x4281e6
// happy is the local [ebp - 4] (happy colonist icons, then what is left of them); unhappy is [ebp - 8], not used afterwards
HappyAndUnhappyColonistIcons 0x440114(territory, address of i32 happy, address of i32 unhappy) ; 0x4281ea-0x4281f3

// Pass 1: every building that is not housing keeps the least of its workers, what is left of happy, and its limit
i32 square = 0                                                   ; 0x4281f8
while square < 36 (signed)     # tested after each square; 0 passes it ; 0x42825c-0x42825f
    ptr building = u32[territory + 0x154 + square * 32]     # building of the square, 0 when empty ; 0x4281fa-0x4281ff
    if building != 0 and sx8(i8[building + 5]) != 13     # a building, not housing ; 0x428206-0x428211
        i32 workers = sx8(i8[building + 0x18])     # local [ebp - 0xc] ; 0x428213-0x428217
        u8[building + 0x18] = trunc8(workers if happy >= workers (signed), else happy)     # the smaller, low byte ; 0x42821a-0x42822c
        i32 kept = sx8(i8[building + 0x18])     # local [ebp - 0x10] ; 0x42822f-0x428233
        i32 limit = WorkerLimitOfBuilding 0x4280c8(building)     # local [ebp - 0x14] ; 0x428236-0x42823c
        u8[building + 0x18] = trunc8(kept if limit >= kept (signed), else limit)     # the smaller, low byte ; 0x42823f-0x428251
        happy = happy - sx8(i8[building + 0x18])                 ; 0x428254-0x428258
    end
    square = square + 1                                          ; 0x42825b
end

// Pass 2: every housing the same way
square = 0                                                       ; 0x428261
while square < 36 (signed)     # tested after each square; 0 passes it ; 0x4282c5-0x4282c8
    ptr building = u32[territory + 0x154 + square * 32]          ; 0x428263-0x428268
    if building != 0 and sx8(i8[building + 5]) == 13     # housing ; 0x42826f-0x42827a
        i32 workers = sx8(i8[building + 0x18])     # local [ebp - 0x18] ; 0x42827c-0x428280
        u8[building + 0x18] = trunc8(workers if happy >= workers (signed), else happy)     # the smaller, low byte ; 0x428283-0x428295
        i32 kept = sx8(i8[building + 0x18])     # local [ebp - 0x1c] ; 0x428298-0x42829c
        i32 limit = WorkerLimitOfBuilding 0x4280c8(building)     # local [ebp - 0x20] ; 0x42829f-0x4282a5
        u8[building + 0x18] = trunc8(kept if limit >= kept (signed), else limit)     # the smaller, low byte ; 0x4282a8-0x4282ba
        happy = happy - sx8(i8[building + 0x18])                 ; 0x4282bd-0x4282c1
    end
    square = square + 1                                          ; 0x4282c4
end

// Pass 3: what is left of happy fills buildings that are not housing up to their limits, in grid order
square = 0     # the loop test comes first                       ; 0x4282ca-0x4282cc
while happy != 0 and square < 36 (signed)                        ; 0x42830f-0x428318
    ptr building = u32[territory + 0x154 + square * 32]          ; 0x4282ce-0x4282d3
    if building != 0 and sx8(i8[building + 5]) != 13     # a building, not housing ; 0x4282da-0x4282e5
        i32 room = WorkerLimitOfBuilding 0x4280c8(building) - sx8(i8[building + 0x18])     # local [ebp - 0x24] ; 0x4282e7-0x4282f3
        i32 added = room if room < happy (signed), else happy     # the smaller ; 0x4282f6-0x428306
        u8[building + 0x18] = trunc8(u8[building + 0x18] + trunc8(added))     # 8-bit, wraps ; 0x428308
        happy = happy - added                                    ; 0x42830b
    end
    square = square + 1                                          ; 0x42830e
end

// Pass 4: the rest goes to any building with room, housing included, in grid order
square = 0     # the loop test comes first                       ; 0x42831a-0x42831c
while happy != 0 and square < 36 (signed)                        ; 0x428356-0x42835f
    ptr building = u32[territory + 0x154 + square * 32]          ; 0x42831e-0x428323
    if building != 0                                             ; 0x42832a-0x42832c
        i32 room = WorkerLimitOfBuilding 0x4280c8(building) - sx8(i8[building + 0x18])     # local [ebp - 0x28] ; 0x42832e-0x42833a
        i32 added = room if room < happy (signed), else happy     # the smaller ; 0x42833d-0x42834d
        u8[building + 0x18] = trunc8(u8[building + 0x18] + trunc8(added))     # 8-bit, wraps ; 0x42834f
        happy = happy - added                                    ; 0x428352
    end
    square = square + 1                                          ; 0x428355
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x428361-0x428367
```
