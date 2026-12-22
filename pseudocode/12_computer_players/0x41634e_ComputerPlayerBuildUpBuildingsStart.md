# 0x41634e ComputerPlayerBuildUpBuildingsStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41634e |
| Name | ComputerPlayerBuildUpBuildingsStart |
| Range | 0x41634e-0x4163b4 102 sha256:6f2fc2c753f70426f578c1a9980f91a956e1cbb8571bf24099c211b123a3bd3e |
| System | 12 |
| File | 12_computer_players/0x41634e_ComputerPlayerBuildUpBuildingsStart.md |
| Status | written |
| Build order | 27 |
| Tracker | 547 |
| Rules | F33.16 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (computer player number 0 to 6); step:ptr@[ebp+0xc] (build-up script step, 4 bytes: + 0 kind 2 building, + 1 building type, + 2 owning minister 0 to 5, + 3 count); count:i32@[ebp+0x10] (buildings to start: 1 from the runner's two special cases at 0x416439 and 0x416500, else the step's count less the buildings finished and under construction, 0x416530-0x416544) |
| Returns | none (eax as the last call left it; the runner 0x4163b4 does not read it) |
| Reads | 0x4ed50c:player records, 0x25e bytes each, slots 0 to 6 (the address is used as a number: the player's record is passed to 0x4295cd); step+1:i8 building type; step+2:i8 owning minister |
| Writes | none (only its own 13-number price buffer on the stack, filled by 0x4295cd) |
| Random | none |
| Calls | 0x4295cd PriceOfBuildingType; 0x416039 ComputerPlayerBuildUpBuildingStart; 0x415de6 ComputerPlayerBudgetPoolReduceByRefusedCost |
| Called by | 0x4163b4 ComputerPlayerBuildUpScriptRun |
| Data | computer_players.json#tables.build_up_lists; computer_players.json#tables.build_up_one_step_list |
| Tests |  |

## What it does

Starts up to count buildings of the step's type for a build-up script step (spec F33.16 .355010): it takes the type's price once (PriceOfBuildingType 0x4295cd), then calls ComputerPlayerBuildUpBuildingStart 0x416039 (site, start, cost out of the pool, step's minister, workers) once per building; at the first start that fails it sets that price aside in the budget pool (0x415de6) and stops.

## How it is used

Draw order: it draws no random number itself; its callee 0x416039 sends commands (building start 0x4457ff, workers through 0x413a98), which draw nothing when applied, nor does message 52 of the building start (no case in the reaction routines). SendCommand 0x446945 draws nothing itself and returns at once outside a network game (0x44694f); in a network game, while the network library's test (pointer 0x574964) gives 0 for a computer player, it pumps messages and applies received commands (0x44696b, 0x446976), which draw as the file of the command receiver 0x44717a says.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x34; push ebx; push esi; push edi ; 0x41634e-0x416356
ptr step = argument 2     # the script step, 4 bytes: kind, type, minister, count ; 0x416357
i32 player = argument 1                                      ; 0x41635a
# price = local_0x34, 13 32-bit numbers: + 0 labor, + 4 + 4 x r amount of resource r, + 0x30 technology needed
PriceOfBuildingType 0x4295cd(0x4ed50c + player * 0x25e, sx8(i8[step + 1]), 1, address of price)     # player record (imul, lower 32 bits); building type; terrain 1 (never read); taken once, before any start ; 0x41635d-0x416375
i32 started = 0                                              ; 0x41637a
while started < argument 3 (signed)     # argument 3 = buildings to start; tested before the first pass and at the end of each ; 0x41637c-0x41637f, 0x4163a6-0x4163a9
    u32 result = ComputerPlayerBuildUpBuildingStart 0x416039(player, sx8(i8[step + 1]), address of price, sx8(i8[step + 2]))     # type; cost; minister ; 0x416381-0x416390
    if result == 0     # no site found, or the start failed ; 0x416395-0x416397
        ComputerPlayerBudgetPoolReduceByRefusedCost 0x415de6(player, address of price)     # set the cost aside ; 0x416399-0x41639e
        go to done     # leaves the loop                     ; 0x4163a3
    end
    started = started + 1                                    ; 0x4163a5
end
done: frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x4163ab-0x4163b1
```
