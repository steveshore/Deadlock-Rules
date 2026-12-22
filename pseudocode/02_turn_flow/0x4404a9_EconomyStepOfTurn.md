# 0x4404a9 EconomyStepOfTurn
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4404a9 |
| Name | EconomyStepOfTurn |
| Range | 0x4404a9-0x44066c 451 sha256:61774a0a5f974e0a2ad728515e5df44465fe6dcb319f87c596040e9c70ecf10a |
| System | 2 |
| File | 02_turn_flow/0x4404a9_EconomyStepOfTurn.md |
| Status | written |
| Build order | 16 |
| Tracker | 1370;211 |
| Rules | Formulas 23 step 3; F23.5 |
| Arguments | cdecl, no arguments |
| Returns | none (eax is left from the last call) |
| Reads | 0x47f9ac:text block whose labels L-1 to L-17 lie at + 0x1e to + 0x65 (the address is used as a number and passed on only); 0x4ed50c:player records of 0x25e bytes (the address is used as a number): record + 0x3c (i16 research points of the turn); 0x47fb48:i32 player count; 0x47fb68:i16 territory count; 0x4f2aec:territory record 1, the loop start (the address is used as a number); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number for the loop end) |
| Writes | 0x4ed50c+0x3c:u16 player records + 0x3c research points of the turn, set to 0 for players 0 to the player count - 1; territory+0x69c:11 x u32 forecast values, set to 0; territory+0x670:11 x u32 wanted levels, set to 0 (both through memset 0x45f34c, territories 1 to the territory count) |
| Random | none |
| Calls | 0x422029 UnitListValidateAll; 0x430296 StepLabelDoNothing; 0x443516 ShipmentLogClear; 0x4435c5 WantedLevelsOfAllTerritoriesClear; 0x45f34c; 0x440405 AllTerritoriesTaxesCollect; 0x42a92f ProductionPassOfAllTerritories; 0x43fb19 FoodAndEnergyNeedsRecord; 0x44427c AllTerritoriesMaterialCollect; 0x43fb62 EatFoodInAllTerritories; 0x43fc2b UseEnergyInAllTerritories; 0x42a07a ConstructionSiteMaterialsGather; 0x42a13c QueuedUnitMaterialsGather; 0x43f847 PopulationGrowthOfAllTerritories; 0x43fef6 AllTerritoriesMoraleUpdate; 0x44df27 ResearchProgressOfPlayerAdvance; 0x4401ae RiotsAndDefectionsInTerritory; 0x440456 AllTerritoriesBarsRefresh |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

Runs the economy passes L-1 to L-17 of the end-of-turn order, each over all territories or all players before the next starts: clear the shipment log and wanted levels, clear research points, forecasts and wanted levels, taxes, production pass 1, food and energy needs, automatic shipping, food, energy, production pass 2, materials for sites and queued units, population, morale, research per player, riots and defections per territory, and the bar refresh. A debug check of the army lists (0x422029 with 8, then 9) runs before L-1 and after L-17.

## How it is used

The routine draws no random number itself; the draws of its callees come pass by pass in the order above, and this note covers the order of the passes only, not the draws inside each callee.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi        ; 0x4404a9-0x4404ae
ptr labels = 0x47f9ac     # text block ("DoRiot"); the pass labels "L-1" to "L-17" lie at + 0x1e to + 0x65 ; 0x4404af
ptr players = 0x4ed50c     # player records of 0x25e bytes        ; 0x4404b4
UnitListValidateAll 0x422029(8)     # debug check of the army lists; shows error boxes only ; 0x4404b9-0x4404bb
StepLabelDoNothing 0x430296("L-1" labels + 0x1e)                   ; 0x4404c0-0x4404c4
ShipmentLogClear 0x443516()                                        ; 0x4404c9
StepLabelDoNothing 0x430296("L-2" labels + 0x22)                   ; 0x4404ce-0x4404d2
WantedLevelsOfAllTerritoriesClear 0x4435c5()                       ; 0x4404d7
i32 player = 0                                                     ; 0x4404dc
while player < i32[0x47fb48] (signed)     # player count; tested before the first pass (jmp 0x4404de) ; 0x4404de, 0x4404ee-0x4404f4
    u16[players + player * 0x25e + 0x3c] = 0     # research points of the turn ; 0x4404e0-0x4404e6
    player = player + 1                                            ; 0x4404ed
end
ptr territory = 0x4f2aec     # territory record 1                  ; 0x4404f6
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # through the record numbered by the territory count; tested before the first pass (jmp 0x4404fb) ; 0x4404fb, 0x440529-0x44053e
    call 0x45f34c(territory + 0x69c, 0, 0x2c)     # C runtime memset (cdecl): 11 forecast values of 32 bits to 0 ; 0x4404fd-0x44050d
    call 0x45f34c(territory + 0x670, 0, 0x2c)     # C runtime memset (cdecl): the 11 wanted levels to 0 ; 0x440510-0x440520
    territory = territory + 0x6ce                                  ; 0x440523
end
StepLabelDoNothing 0x430296("L-3" labels + 0x26)                   ; 0x440540-0x440544
AllTerritoriesTaxesCollect 0x440405()                            ; 0x440549
StepLabelDoNothing 0x430296("L-4" labels + 0x2a)                   ; 0x44054e-0x440552
ProductionPassOfAllTerritories 0x42a92f(1, 1)     # pass 1, apply 1 ; 0x440557-0x44055b
StepLabelDoNothing 0x430296("L-5" labels + 0x2e)                   ; 0x440560-0x440564
FoodAndEnergyNeedsRecord 0x43fb19()                                ; 0x440569
StepLabelDoNothing 0x430296("L-6" labels + 0x32)                   ; 0x44056e-0x440572
AllTerritoriesMaterialCollect 0x44427c()                        ; 0x440577
StepLabelDoNothing 0x430296("L-7" labels + 0x36)                   ; 0x44057c-0x440580
EatFoodInAllTerritories 0x43fb62()                                 ; 0x440585
StepLabelDoNothing 0x430296("L-8" labels + 0x3a)                   ; 0x44058a-0x44058e
UseEnergyInAllTerritories 0x43fc2b()                               ; 0x440593
StepLabelDoNothing 0x430296("L-9" labels + 0x3e)                   ; 0x440598-0x44059c
ProductionPassOfAllTerritories 0x42a92f(2, 1)     # pass 2, apply 1 ; 0x4405a1-0x4405a5
StepLabelDoNothing 0x430296("L-10" labels + 0x42)                  ; 0x4405aa-0x4405ae
ConstructionSiteMaterialsGather 0x42a07a()                         ; 0x4405b3
StepLabelDoNothing 0x430296("L-11" labels + 0x47)                  ; 0x4405b8-0x4405bc
QueuedUnitMaterialsGather 0x42a13c()                               ; 0x4405c1
StepLabelDoNothing 0x430296("L-12" labels + 0x4c)                  ; 0x4405c6-0x4405ca
PopulationGrowthOfAllTerritories 0x43f847(1)                       ; 0x4405cf-0x4405d1
StepLabelDoNothing 0x430296("L-13" labels + 0x51)                  ; 0x4405d6-0x4405da
AllTerritoriesMoraleUpdate 0x43fef6(1)                           ; 0x4405df-0x4405e1
StepLabelDoNothing 0x430296("L-14" labels + 0x56)                  ; 0x4405e6-0x4405ea
player = 0                                                         ; 0x4405ef
while player < i32[0x47fb48] (signed)     # player count; tested before the first pass (jmp 0x4405f1) ; 0x4405f1, 0x44060e-0x440614
    ResearchProgressOfPlayerAdvance 0x44df27(players + player * 0x25e, sx16(i16[players + player * 0x25e + 0x3c]))     # player record, research points ; 0x4405f3-0x440608
    player = player + 1                                            ; 0x44060d
end
StepLabelDoNothing 0x430296("L-15" labels + 0x5b)                  ; 0x440616-0x44061a
territory = 0x4f2aec     # territory record 1                      ; 0x44061f
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # tested before the first pass (jmp 0x440624) ; 0x440624, 0x440632-0x440647
    RiotsAndDefectionsInTerritory 0x4401ae(territory)              ; 0x440626-0x440627
    territory = territory + 0x6ce                                  ; 0x44062c
end
StepLabelDoNothing 0x430296("L-16" labels + 0x60)                  ; 0x440649-0x44064d
AllTerritoriesBarsRefresh 0x440456()                             ; 0x440652
StepLabelDoNothing 0x430296("L-17" labels + 0x65)                  ; 0x440657-0x44065b
UnitListValidateAll 0x422029(9)     # debug check of the army lists ; 0x440660-0x440662
frame pop edi; pop esi; pop ebx; pop ebp; ret                      ; 0x440667-0x44066b
```
