# 0x422f9c RouteSearchToTarget
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x422f9c |
| Name | RouteSearchToTarget |
| Range | 0x422f9c-0x422ff1 85 sha256:3f4273f04c057031e773de3dfad65923c334531d82ffc999b81eff20ffe2c207 |
| System | 8 |
| File | 08_units_movement/0x422f9c_RouteSearchToTarget.md |
| Status | written |
| Build order | 3 |
| Tracker | 777 |
| Rules | F12.1 |
| Arguments | stdcall ret 0x18; start:ptr@[ebp+8] (start territory record); target:ptr@[ebp+0xc] (destination territory record); budget:i32@[ebp+0x10] (move points, the most the route may cost; 0 searches nothing); path_mode:i32@[ebp+0x14] (1 ground with the Fuel Depot discount, 2 sea, 3 air, 4 ground, 5 ground that may also enter its own oceans); player:i32@[ebp+0x18] (player number 0 to 6); flag:u32@[ebp+0x1c] (flag bits cleared in every territory, then set in each territory reached) |
| Returns | none |
| Reads | none |
| Writes | 0x4bf66c:ptr start territory; 0x477a28:ptr target territory; 0x477a2c:i32 best cost to the target (10,000 before the search) |
| Random | none |
| Calls | 0x4350f5 FlagBitsOfAllTerritoriesClear; 0x422f15 RouteCostsOfPlayerSetAll; 0x4229fb RouteSearchStep |
| Called by | 0x41e1c4 UnitCanMoveToTerritory; 0x422886 UnitMoveToTerritory |
| Data | none |
| Tests |  |

## What it does

Searches the cheapest route from a start territory to a target within a budget (F12.1): the same set-up as 0x422f48 (flag cleared, the player's route costs set to 1000, best cost 10,000) but with the target stored in 0x477a28, then, when the budget is not 0, the step search 0x4229fb from the start with cost 0, which stops at the target and keeps the cheapest cost there. Nothing is returned: callers read the player's route cost at the target (target + 0x662 + 2 x player, 1000 when not reached).

## How it is used

The move order 0x422886 and the can-move check 0x41e1c4 call it with the unit's start territory of the turn (+0x38), the unit type's move points, the move type as path mode (ground 1 becomes 5) and the flag 0x1000 << owner, then compare the owner's route cost at the destination with the move points.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi        ; 0x422f9c-0x422fa1
i32 player = argument 5     # player number 0 to 6                ; 0x422fa2
i32 budget = argument 3     # move points, the most the route may cost ; 0x422fa5
ptr start = argument 1     # the start territory record           ; 0x422fa8
call 0x4350f5(argument 6)     # clears the flag bits of argument 6 in every territory ; 0x422fab-0x422fae
RouteCostsOfPlayerSetAll 0x422f15(1000, player)                  ; 0x422fb3-0x422fb9
u32[0x4bf66c] = start     # start territory                       ; 0x422fbe
u32[0x477a28] = argument 2     # target territory                 ; 0x422fc4-0x422fc7
u32[0x477a2c] = 10000     # best cost to the target               ; 0x422fcc
if budget != 0     # a budget of 0 searches nothing, not even the start ; 0x422fd6-0x422fd8
    RouteSearchStep 0x4229fb(start, 0, budget, argument 4, player, argument 6)     # argument 4 is the path mode ; 0x422fda-0x422fe5
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x18     # no value in eax ; 0x422fea-0x422fee
```
