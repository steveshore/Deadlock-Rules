# 0x41609e ComputerPlayerBuildUpUnitQueue
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41609e |
| Name | ComputerPlayerBuildUpUnitQueue |
| Range | 0x41609e-0x4161b2 276 sha256:8ef0d923ad5452c304d46132b92be36d0b20afb177edf169d9083a16ed26e327 |
| System | 12 |
| File | 12_computer_players/0x41609e_ComputerPlayerBuildUpUnitQueue.md |
| Status | written |
| Build order | 25 |
| Tracker | 543 |
| Rules | F33.16 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number); unit_type:i32@[ebp+0xc] (unit type of the script step); cost:ptr@[ebp+0x10] (the unit's cost record from 0x429547: + 4 + 4 x r amount of resource r) |
| Returns | i32@eax 1 when SendQueueUnit 0x445b6b returned 0 (queued and everything paid), else 0 (no finished building of the family, or any other result, a unit queued with materials short included) |
| Reads | 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540); 0x4b4d60:the colony's territory list ring (the address is used as a number, passed to the search); 0x4ed50c:player records of 0x25e bytes (the address is used as a number, passed as the player record); 0x4b549c:u32 build-up script's count of workers placed this turn (set to 0 by 0x4163b4); local_0x8 family (left unset for class 0, class 10 and any class above 9) |
| Writes | 0x4b549c:u32 build-up script's count of workers placed this turn, raised by 1 for each worker added; local_0x4 territory of the building (by 0x415d98); the colony's budget pool through ComputerPlayerBudgetPoolReduceByCost 0x415fa4 |
| Random | none |
| Calls | 0x415d98 ComputerPlayerFinishedBuildingOfFamilyFind; 0x445b6b SendQueueUnit; 0x415fa4 ComputerPlayerBudgetPoolReduceByCost; 0x428741 ComputerPlayerBuildingIdleWorkerFromHousingAdd; 0x4280c8 WorkerLimitOfBuilding |
| Called by | 0x4163b4 ComputerPlayerBuildUpScriptRun |
| Data | units.csv |
| Tests |  |

## What it does

Queues one unit for the build-up script: it picks the building family for the unit's class (1, 2 factory 4; 3 airport 8; 4, 5 shipyard 7; 6, 7, 8 City Center 9; 9 missile base 10), finds the colony's first finished building of that family (0x415d98) and queues the unit there with command 23 (SendQueueUnit 0x445b6b). Only when that returns exactly 0 does it take the cost from the budget pool (0x415fa4) and fill the building with idle workers from housing up to its worker limit, counting each in 0x4b549c, and return 1.

## How it is used

The build-up script runner 0x4163b4 calls it once for each missing unit of an unmet unit step (spec .355010); a return of 0 makes the runner set the cost aside (0x415de6) and stop the script for the turn.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x41609e-0x4160a6
i32 player = argument 1     # player number                     ; 0x4160a7
i32 queued = 0                                                   ; 0x4160aa
i32 unit_class = sx8(i8[0x49854b + argument 2 * 24])     # unit table byte 11 class of the unit type ; 0x4160ac-0x4160b2
# i32 family, local_0x8: not set for class 0 (No Unit), class 10 (fortification) or any class above 9, so it keeps what the stack held
if unit_class <= 9 (unsigned)     # above 9 skips the switch     ; 0x4160ba-0x4160bd
    switch unit_class through jump table 0x4160c6 (40 bytes)     # cases from d.sh func ; 0x4160bf
        case 1, 2: family = 4     # infantry, artillery: factory ; 0x4160ee-0x4160fe
        case 3: family = 8     # aircraft: airport               ; 0x416100-0x416107
        case 4, 5: family = 7     # Sea Transport, warship: shipyard ; 0x416109-0x416119
        case 6, 7, 8: family = 9     # Command Corps, Scout, Colonizer: City Center ; 0x41611b-0x416134
        case 9: family = 10     # warhead: missile base          ; 0x416136
        # case 0 goes straight on with family not set
    end
end
# ptr territory, local_0x4: written by the search
ptr building = ComputerPlayerFinishedBuildingOfFamilyFind 0x415d98(family, 0x4b4d60, address of territory)     # the colony's territory list ; 0x41613d-0x41614e
if building != 0                                                 ; 0x416150-0x416152
    i32 queue_result = SendQueueUnit 0x445b6b(territory, 0x4ed50c + player * 0x25e, building, argument 2)     # player record, signed product, lower 32 bits kept ; 0x416154-0x416168
    queued = 1 when queue_result == 0, else 0     # only a result of exactly 0 (all paid) counts ; 0x41616d-0x416175
    if queued == 1                                               ; 0x416177-0x41617a
        ComputerPlayerBudgetPoolReduceByCost 0x415fa4(player, argument 3) ; 0x41617c-0x416180
        i32 workers_added = 0                                    ; 0x416185-0x416187
        while workers_added < WorkerLimitOfBuilding 0x4280c8(building) (signed)     # tested at the top ; 0x41619d-0x4161a5
            if ComputerPlayerBuildingIdleWorkerFromHousingAdd 0x428741(territory, building) == 0, leave the loop ; 0x416189-0x416194
            u32[0x4b549c] = u32[0x4b549c] + 1     # workers placed by the build-up script this turn ; 0x416196
            workers_added = workers_added + 1                    ; 0x41619c
        end
    end
end
return queued                                                    ; 0x4161a7
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0xc ; 0x4161a9-0x4161af
```
