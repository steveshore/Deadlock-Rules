# 0x422f48 ReachableTerritoriesSearch
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x422f48 |
| Name | ReachableTerritoriesSearch |
| Range | 0x422f48-0x422f9c 84 sha256:da71b6fcf7421d16d249aa92df72e6d82383c42b9bd05245eed249e283344c48 |
| System | 8 |
| File | 08_units_movement/0x422f48_ReachableTerritoriesSearch.md |
| Status | written |
| Build order | 3 |
| Tracker | 776 |
| Rules | F12.1 |
| Arguments | stdcall ret 0x14; start:ptr@[ebp+8] (start territory record); budget:i32@[ebp+0xc] (move points, the most a route may cost; 0 searches nothing); path_mode:i32@[ebp+0x10] (1 ground with the Fuel Depot discount, 2 sea, 3 air, 4 ground, 5 ground that may also enter its own oceans); player:i32@[ebp+0x14] (player number 0 to 6); flag:u32@[ebp+0x18] (flag bits cleared in every territory, then set in each territory reached) |
| Returns | none |
| Reads | none |
| Writes | 0x4bf66c:ptr start territory; 0x477a28:ptr target territory (0, none); 0x477a2c:i32 best cost to the target (10,000) |
| Random | none |
| Calls | 0x4350f5 FlagBitsOfAllTerritoriesClear; 0x422f15 RouteCostsOfPlayerSetAll; 0x4229fb RouteSearchStep |
| Called by | 0x412293 UnitMoveTowardDestination; 0x41684e ComputerTaskForceSpyAction; 0x41a076 WarMinisterWarheadLaunchSiteFind; 0x41bccf ComputerPlayerAircraftRefuelSiteRequest; 0x41e4e3 ComputerTaskForceReserveAndDefendAction; 0x41e6cf ComputerTaskForcePummelAction; 0x41fac4 WorldContinentsNumber; 0x41ffd9 ComputerPlayerSeenUnitStrengthsCount; 0x423152 RefuelCoverageOfOnePointMark; 0x434bed WorldMapViewPointerLeftButtonDown; 0x43ff99 DefectionTargetTerritory; 0x441680 NewGamePlayersAndWorldSetup; 0x4503bf ComputerTaskForceAttackTransferPartnerChoose; 0x45115a StolenResourcesDestinationTerritory |
| Data | none |
| Tests |  |

## What it does

Finds the territories a player can reach from a start territory within a budget (F12.1): clears the flag bits in every territory (0x4350f5), sets the player's route costs to 1000 (0x422f15), stores the start, no target and a best cost of 10,000, and, when the budget is not 0, runs the step search 0x4229fb from the start with cost 0, which sets the flag and the player's route cost (territory + 0x662 + 2 x player) in each territory reached. Nothing is returned: callers read the flags and the route costs.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi        ; 0x422f48-0x422f4d
i32 player = argument 4     # player number 0 to 6                ; 0x422f4e
i32 budget = argument 2     # move points, the most the route may cost ; 0x422f51
ptr start = argument 1     # the start territory record           ; 0x422f54
call 0x4350f5(argument 5)     # clears the flag bits of argument 5 in every territory ; 0x422f57-0x422f5a
RouteCostsOfPlayerSetAll 0x422f15(1000, player)                  ; 0x422f5f-0x422f65
u32[0x4bf66c] = start     # start territory                       ; 0x422f6a
u32[0x477a28] = 0     # target territory: none                   ; 0x422f70-0x422f72
u32[0x477a2c] = 10000     # best cost to the target               ; 0x422f77
if budget != 0     # a budget of 0 searches nothing, not even the start ; 0x422f81-0x422f83
    RouteSearchStep 0x4229fb(start, 0, budget, argument 3, player, argument 5)     # argument 3 is the path mode ; 0x422f85-0x422f90
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x14     # no value in eax ; 0x422f95-0x422f99
```
