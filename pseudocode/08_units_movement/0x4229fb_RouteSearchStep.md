# 0x4229fb RouteSearchStep
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4229fb |
| Name | RouteSearchStep |
| Range | 0x4229fb-0x422c72 631 sha256:30275ecc5c00e89c231fb2015b1aacea8234d221734c2be723cf99a26923136f |
| System | 8 |
| File | 08_units_movement/0x4229fb_RouteSearchStep.md |
| Status | written |
| Build order | 2 |
| Tracker | 773 |
| Rules | F12.1; Formulas 12 |
| Arguments | stdcall ret 0x18; territory:ptr@[ebp+8] (territory record reached); cost:i32@[ebp+0xc] (route cost from the start to it); budget:i32@[ebp+0x10] (move points); path_mode:i32@[ebp+0x14] (1 ground with the Fuel Depot discount, 2 sea, 3 air, 4 ground, 5 ground that may also enter its own oceans); player:i32@[ebp+0x18] (player number 0 to 6); flag:u32@[ebp+0x1c] (bits set in territory + 0x1c of each territory reached) |
| Returns | none |
| Reads | 0x477a30:i32 recursion depth now; 0x4bf670:i32 deepest recursion depth so far; 0x477a28:ptr target territory (0 for none); 0x477a2c:i32 best cost to the target; 0x4bf66c:ptr start territory; 0x4f241e:ptr territory records, 0x6ce bytes each (the address is used as a number); territory + 0x1c (u32 flags), + 0x1d (u8, bit 0 = flag 0x100), + 0x20 (i8 owner, -1 none), + 0x21 (u8 terrain, 0 ocean), + 0x5c0 (7 i16 values of neighbor bits), + 0x662 + 2 x player (i16 route cost of the player) |
| Writes | 0x477a30:i32 recursion depth now (up by 1 on entry, down by 1 on exit); 0x4bf670:i32 deepest recursion depth so far; 0x477a2c:i32 best cost to the target; territory + 0x1c (u32 flags, the flag argument OR-ed in); territory + 0x662 + 2 x player (i16 route cost of the player) |
| Random | none |
| Calls | 0x422521 TerritoryHasRoomForUnitType; 0x428d9a FinishedBuildingOfFamilyFind; 0x4229fb RouteSearchStep |
| Called by | 0x4229fb RouteSearchStep; 0x422f48 ReachableTerritoriesSearch; 0x422f9c RouteSearchToTarget |
| Data | none |
| Tests |  |

## What it does

One step of the route search (F12.1, Formulas 12): when the cost is within the budget it marks the territory with the flag and stores the cost as the player's route cost there; at the target it keeps the smaller of the best cost and this cost and stops; otherwise, while the cost is below both the best cost and the budget, it tries every neighbor in territory-number order (rows of 16 from + 0x5c0), skipping territories with flag 0x100 and those the path mode may not enter, adds the step cost (1 for air or between two of the player's territories, both land unless sea mode; else 2 from a territory of the player's or the start; else 5 into a neutral territory and 25 into an owned one; less 1, not below 0, into the player's own territory with a finished Fuel Depot in path mode 1), and calls itself for the neighbor when the new cost is within the budget and below both the best cost and the neighbor's stored route cost. The recursion ends because a call is made only with a cost strictly below the neighbor's stored cost and the cost never falls along a chain, so no territory appears twice on one chain: at most 112 nested calls (one per territory record); there is no other depth limit, the depth is only counted (0x477a30, deepest 0x4bf670).

## How it is used

Started from the start territory with cost 0 by the reachable-set search 0x422f48 (no target) and the route search 0x422f9c (with a target), each after clearing the flag (0x4350f5), setting the player's route costs to 1000 (0x422f15), storing the start in 0x4bf66c and setting the best cost to 10,000.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi; push edi ; 0x4229fb-0x422a03
i32 path_mode = argument 4     # 1 ground with the Fuel Depot discount (computer planner), 2 sea, 3 air, 4 ground, 5 ground that may also enter its own oceans ; 0x422a04
u32[0x477a30] = u32[0x477a30] + 1     # recursion depth now      ; 0x422a07
if u32[0x477a30] > u32[0x4bf670] (signed)     # deepest recursion depth so far ; 0x422a0d-0x422a18
    u32[0x4bf670] = u32[0x477a30]                                ; 0x422a1a-0x422a1f
end
i32 cost = argument 2     # route cost from the start to this territory ; 0x422a24
i32 budget = argument 3     # the move points                    ; 0x422a27
ptr territory = argument 1     # read from the stack at each use ; 0x422a2c, 0x422a35, 0x422a47
i32 player = argument 5     # read from the stack at each use    ; 0x422a38
if cost <= budget (signed)                                       ; 0x422a2a
    u32[territory + 0x1c] = u32[territory + 0x1c] | argument 6     # flags: the reached mark the caller asked for ; 0x422a2f-0x422a32
    u16[territory + 0x662 + player * 2] = trunc16(cost)     # the player's route cost to this territory ; 0x422a3b-0x422a3f
end
if territory == u32[0x477a28]     # the target territory (0 when there is none) ; 0x422a4a-0x422a50
    u32[0x477a2c] = the smaller (signed) of u32[0x477a2c] and cost     # best cost to the target ; 0x422a52-0x422a68
    u32[0x477a30] = u32[0x477a30] - 1                            ; 0x422a6d
    return     # jumps to the frame exit; no search goes on from the target ; 0x422a73
end
if cost < u32[0x477a2c] (signed) and cost < budget (signed)     # else no search goes on from here ; 0x422a78-0x422a8d
    i32 row = 0                                                  ; 0x422a93-0x422a95
    while row < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x422c56-0x422c5d
        i16 neighbor_bits = i16[territory + 0x5c0 + row * 2]     # neighbors: bit c = territory 16 x row + c ; 0x422a98-0x422aa6
        i32 column = 0                                           ; 0x422aaa-0x422aac
        while neighbor_bits != 0 and column < 16 (signed)     # tested before the first pass ; 0x422aaf, 0x422c45-0x422c50
            if (neighbor_bits & 1) != 0                         ; 0x422ab4-0x422ab8
                ptr neighbor = (row * 16 + column) * 0x6ce + 0x4f241e     # territory record 16 x row + column; signed, lower 32 bits kept ; 0x422abe-0x422acd
                i32 allowed = 0                                  ; 0x422ad3
                if (u8[neighbor + 0x1d] & 1) == 0     # flags bit 0x100 (+0x1d bit 0, "not counted for victory") clear ; 0x422ad5-0x422ad9
                    if u8[neighbor + 0x21] == 0     # terrain: the neighbor is an ocean ; 0x422adf-0x422ae3
                        if path_mode == 2 or path_mode == 3      ; 0x422ae5-0x422aed
                            allowed = 1                          ; 0x422aef-0x422af4
                        else if path_mode == 5 and u8[territory + 0x21] != 0 and sx8(i8[neighbor + 0x20]) == player     # from land into an ocean the player owns ; 0x422af6-0x422b0b
                            if TerritoryHasRoomForUnitType 0x422521(neighbor, 22) != 0     # room in that ocean for unit type 22, Militia ; 0x422b0d-0x422b17
                                allowed = 1                      ; 0x422b19-0x422b1e
                            end
                        end
                    else if u8[territory + 0x21] == 0     # from an ocean into land ; 0x422b20-0x422b27
                        # path modes 1, 3, 4 and 5 are allowed; mode 2 and any other mode are not (the neighbor tests at 0x422b33, 0x422b3e, 0x422b49, 0x422b54 always find land here)
                        if path_mode == 3 or path_mode == 1 or path_mode == 4 or path_mode == 5 ; 0x422b29-0x422b58
                            allowed = 1                          ; 0x422b5a-0x422b5f
                        end
                    else
                        # from land into land
                        if path_mode != 2, allowed = 1           ; 0x422b61-0x422b66
                    end
                    if allowed != 0                              ; 0x422b6b-0x422b6d
                        i32 owner = sx8(i8[neighbor + 0x20])     # the neighbor's owner, -1 none ; 0x422b78
                        if path_mode == 3 or (owner == player and sx8(i8[territory + 0x20]) == player and (path_mode == 2 or (u8[neighbor + 0x21] != 0 and u8[territory + 0x21] != 0)))     # air, or between two of the player's territories (both land unless sea mode) ; 0x422b73-0x422b76, 0x422b7c-0x422b9f
                            i32 new_cost = cost + 1              ; 0x422ba1-0x422ba5
                        else if sx8(i8[territory + 0x20]) == player or territory == u32[0x4bf66c]     # from the player's own territory, or from the start territory ; 0x422ba7-0x422bbc
                            new_cost = cost + 2                  ; 0x422bbe-0x422bc4
                        else if owner == -1     # from a territory not the player's into a neutral one ; 0x422bc6-0x422bcb
                            new_cost = cost + 5                  ; 0x422bcd-0x422bd3
                        else
                            # from a territory not the player's into an owned one: another player's, or the player's own
                            new_cost = cost + 25                 ; 0x422bd5-0x422bd8
                        end
                        if owner == player and path_mode == 1     # into the player's own territory in the planner mode ; 0x422bdb-0x422be7
                            if FinishedBuildingOfFamilyFind 0x428d9a(neighbor, 12, 0) != -1     # a finished Fuel Depot ; 0x422be9-0x422bf4
                                new_cost = the larger (signed) of new_cost - 1 and 0     # through the locals [ebp-0x10] and [ebp-0x14] ; 0x422bf6-0x422c0f
                            end
                        end
                        if new_cost <= budget (signed) and new_cost < u32[0x477a2c] (signed) and new_cost < sx16(i16[neighbor + 0x662 + player * 2]) (signed)     # within the budget, below the best cost to the target, below the neighbor's route cost so far ; 0x422c11-0x422c2b
                            RouteSearchStep 0x4229fb(neighbor, new_cost, budget, path_mode, player, argument 6)     # recursion ; 0x422c2d-0x422c39
                        end
                    end
                end
            end
            neighbor_bits = neighbor_bits >> 1     # 16-bit, signed: a set bit 15 keeps the value from reaching 0, and the column limit ends the row ; 0x422c3e
            column = column + 1                                  ; 0x422c42
        end
        row = row + 1                                            ; 0x422c56
    end
end
u32[0x477a30] = u32[0x477a30] - 1                                ; 0x422c63
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x18 ; 0x422c69-0x422c6f
```
