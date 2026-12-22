# 0x416c7c ComputerPlayerPowerPlantsStaff
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x416c7c |
| Name | ComputerPlayerPowerPlantsStaff |
| Range | 0x416c7c-0x416eb1 565 sha256:896b4436afb535e0cb934caa886ff4e9d6ef8d4c5d3e12125b4ce136389dfe27 |
| System | 12 |
| File | 12_computer_players/0x416c7c_ComputerPlayerPowerPlantsStaff.md |
| Status | written |
| Build order | 25 |
| Tracker | 556 |
| Rules | F33.6 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number 0 to 6); need:i32@[ebp+0xc] (energy output wanted from the power plants, 0 or more: max(0, R - min(R, Energy / 10) - 0x412944)); list:ptr@[ebp+0x10] (first node of the colony's circular territory list; the caller passes 0x4b4d60; used as the walking node and back at the start after each walk) |
| Returns | i32@eax the summed actual energy output (bar kind 15) of the colony's finished, switched-on family-3 buildings at the last measure (also left in 0x4b56bc); an Art Complex adds the caller's ebx instead (spec .315443) |
| Reads | 0x4ed566:player records + 0x5a minister slots (0x56 bytes each, 6 per player, 0x25e-byte records from 0x4ed50c); slot+0x1:u8 weight; 0x4ed50c:player records, 0x25e bytes each (the address is used as a number: the player record passed to 0x429d62); 0x4b56bc:i32 power plant output sum; 0x4b56c0:i32 power plant workers placed; list node + 0x0 (ptr territory record), + 0x4 (ptr next node); territory+0x154 + 32 x square:ptr building on each of the 36 squares (0 for none); building+0x2:u8 flags (bit 0x4 switched on); building+0x5:i8 family (3 power plants and Art Complex); building+0x12:u16 tried mark; building+0x14:u16 labor left (0 finished); building+0x18:i8 workers; [ebp-0x30] the caller's saved ebx when 0x412e57 returns -1 |
| Writes | slot+0xe:i16 x 12 grants and slot+0x26:i16 x 12 requests of every minister slot with weight 0 (set to 0 by 0x45f34c); 0x4b56bc:i32 power plant output sum; 0x4b56c0:i32 power plant workers placed; building+0x12:u16 tried mark (0 on every building of the listed territories, 1 on a plant whose 100-colonist move was refused) |
| Random | none |
| Calls | 0x45f34c; 0x416c2c ComputerPlayerFreeWorkersCount; 0x429d62 BarOutputsOfBuilding; 0x412e57 ComputerPlayerBuildingBarIndexOfKind; 0x4280c8 WorkerLimitOfBuilding; 0x428741 ComputerPlayerBuildingIdleWorkerFromHousingAdd; 0x416bb5 ComputerPlayerColonistMoveSourceFind; 0x445dd5 SendMoveColonistsBetweenTerritories |
| Called by | 0x412aa2 ComputerPlayerBudgetAllocate |
| Data | none |
| Tests | T3-0x416c7c-01 |

## What it does

Clears the 12 requests and 12 grants of each of the player's ministers with weight 0, then staffs power plants (spec F33.6 .315443): it measures the actual energy output of every finished, switched-on family-3 building of the listed territories and picks the one with worker room and no tried mark whose potential (fully staffed) energy output is highest; while that output is above 0, no colonist source has been missing, the workers placed are at most a quarter of the free workers (rounded toward zero) and the measured output is below the need, it fills the chosen plant up to its worker limit with idle workers from housing in its territory (0x428741), moving 100 colonists in (0x416bb5, command 30 0x445dd5) when none is idle, and measures again. It stops filling a plant and measures again after the placement that takes the count past the quarter, when the move is refused (the plant is marked tried) or when no territory can give colonists (then staffing ends); it returns the last measured output.

## How it is used

Called once per allocation by 0x412aa2 at 0x412b47, after 0x416eb1 and after the first 0x412555 sum, with the power need; its result is added to min(R, Energy / 10) to give the colony's power figure.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x2c; push ebx; push esi; push edi ; 0x416c7c-0x416c84
ptr list_start = argument 3     # first node of the colony's circular territory list; argument 3 is then used as the walking node ; 0x416c85-0x416c88
# 1. the ministers with weight 0 lose their requests and grants
i32 minister = 0                                                 ; 0x416c8b
while minister < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x416cc6-0x416cc9
    ptr slot = 0x4ed566 + argument 1 * 0x25e + minister * 0x56     # player records + 0x5a: the minister's slot (signed products, lower 32 bits kept) ; 0x416c8d-0x416c99
    if u8[slot + 0x1] == 0     # weight 0                        ; 0x416c9f-0x416ca3
        call 0x45f34c(slot + 0x26, 0, 0x18)     # memset (C runtime, cdecl): the 12 signed 16-bit requests ; 0x416ca5-0x416cb2
        call 0x45f34c(slot + 0xe, 0, 0x18)     # memset: the 12 signed 16-bit grants ; 0x416cb5-0x416cc2
    end
    minister = minister + 1                                      ; 0x416cc5
end
u32[0x4b56c0] = 0     # power plant workers placed               ; 0x416ccb-0x416ccd
i32 no_colonist_source = 0                                       ; 0x416cd2-0x416cd4
i32 free_workers = ComputerPlayerFreeWorkersCount 0x416c2c(argument 1, argument 3) ; 0x416cd7-0x416ce2
# 2. clear the tried mark of every building of the listed territories
while argument 3 != list_start     # tested at the end of each pass; the first pass always runs ; 0x416d11-0x416d17
    ptr territory = u32[argument 3 + 0x0]     # the node's territory record ; 0x416ce5-0x416ce8
    i32 square = 0                                               ; 0x416cea
    while square < 0x24 (signed)     # tested at the end of each pass; the first pass always runs ; 0x416d03-0x416d06
        ptr building = u32[territory + square * 32 + 0x154]     # 0 for no building ; 0x416cec-0x416cf1
        if building != 0, u16[building + 0x12] = 0     # tried mark ; 0x416cf8-0x416cfc
        square = square + 1                                      ; 0x416d02
    end
    argument 3 = u32[argument 3 + 0x4]     # next node           ; 0x416d08-0x416d0e
end
# 3. measure the power plants and pick the one to staff
rescan: i32 best_potential = 0                                   ; 0x416d19-0x416d1b
u32[0x4b56bc] = 0     # output sum                               ; 0x416d1e-0x416d20
while argument 3 != list_start     # tested at the end of each pass; the first pass always runs (the node is back at the start here) ; 0x416de4-0x416dea
    territory = u32[argument 3 + 0x0]                            ; 0x416d25-0x416d28
    square = 0                                                   ; 0x416d2a
    while square < 0x24 (signed)     # tested at the end of each pass; the first pass always runs ; 0x416dd2-0x416dd5
        building = u32[territory + square * 32 + 0x154]          ; 0x416d2c-0x416d31
        if building != 0 and sx8(i8[building + 0x5]) == 3 and (u8[building + 0x2] & 4) != 0 and u16[building + 0x14] == 0     # family 3 (power plants and Art Complex), switched on, labor left 0 (finished) ; 0x416d38-0x416d58
            # i32 outputs[5] is at [ebp-0x2c]
            BarOutputsOfBuilding 0x429d62(0x4ed50c + argument 1 * 0x25e, territory, square, address of outputs, 0)     # actual outputs ; 0x416d5a-0x416d70
            i32 bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 0xf)     # energy bar, -1 when none ; 0x416d75-0x416d78
            u32[0x4b56bc] = u32[0x4b56bc] + i32[ebp + bar * 4 - 0x2c]     # outputs[bar]; bar -1 reads [ebp-0x30], the caller's ebx saved at 0x416c82 ; 0x416d7d-0x416d81
            if WorkerLimitOfBuilding 0x4280c8(building) > sx8(i8[building + 0x18]) (signed) and u16[building + 0x12] == 0     # worker room, not tried ; 0x416d87-0x416d9a
                BarOutputsOfBuilding 0x429d62(0x4ed50c + argument 1 * 0x25e, territory, square, address of outputs, 1)     # potential outputs ; 0x416d9c-0x416db2
                bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 0xf) ; 0x416db7-0x416dba
                i32 potential = i32[ebp + bar * 4 - 0x2c]                ; 0x416dbf
                if potential > best_potential (signed)                   ; 0x416dc3-0x416dc6
                    best_potential = potential                           ; 0x416dc8
                    ptr best_territory = territory                       ; 0x416dcb
                    ptr best_building = building                         ; 0x416dce
                end
            end
        end
        square = square + 1                                      ; 0x416dd1
    end
    argument 3 = u32[argument 3 + 0x4]     # next node           ; 0x416ddb-0x416de1
end
if best_potential != 0 and no_colonist_source == 0          ; 0x416df0-0x416dfa
    i32 quarter = free_workers / 4     # signed, rounds toward zero (3 added when negative, then shifted) ; 0x416dfc-0x416e06
    if quarter >= u32[0x4b56c0] (signed) and u32[0x4b56bc] < argument 2 (signed), go to place     # room in the quarter and output below the need ; 0x416e09-0x416e19
end
return u32[0x4b56bc]     # jumps to the frame exit           ; 0x416e1b-0x416e20
# 4. fill the chosen plant up to its worker limit
place: while WorkerLimitOfBuilding 0x4280c8(best_building) > sx8(i8[best_building + 0x18]) (signed) ; 0x416e90-0x416ea1
    if ComputerPlayerBuildingIdleWorkerFromHousingAdd 0x428741(best_territory, best_building) == 0 ; 0x416e25-0x416e32
        ptr source = ComputerPlayerColonistMoveSourceFind 0x416bb5(argument 1, territory, argument 3)     # territory is the last one scanned, not best_territory ; 0x416e34-0x416e40
        if source == 0                                           ; 0x416e42-0x416e44
            no_colonist_source = 1                               ; 0x416e65
            go to rescan                                         ; 0x416e6c
        end
        if SendMoveColonistsBetweenTerritories 0x445dd5(source, best_territory, 0x64, 0) == 0     # 100 colonists, command 30 ; 0x416e46-0x416e55
            u16[best_building + 0x12] = 1     # tried            ; 0x416e57-0x416e5a
            go to rescan                                         ; 0x416e60
        end
    else
        u32[0x4b56c0] = u32[0x4b56c0] + 1                        ; 0x416e71
        quarter = free_workers / 4     # signed, rounds toward zero ; 0x416e77-0x416e81
        if quarter < u32[0x4b56c0] (signed), go to rescan        ; 0x416e84-0x416e8a
    end
end
go to rescan                                                     ; 0x416ea3
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x416ea8-0x416eae
```
