# 0x4163b4 ComputerPlayerBuildUpScriptRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4163b4 |
| Name | ComputerPlayerBuildUpScriptRun |
| Range | 0x4163b4-0x4166b2 766 sha256:cc2d98c616728da79a7a041df6eeffdb6b75bb900f7d4d0cca146e3bfe2fd10b |
| System | 12 |
| File | 12_computer_players/0x4163b4_ComputerPlayerBuildUpScriptRun.md |
| Status | written |
| Build order | 28 |
| Tracker | 548 |
| Rules | F33.16 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number 0 to 6); script:ptr@[ebp+0xc] (the build-up script: 4-byte steps of signed bytes, + 0 kind (2 building, 3 unit, 4 task force, 5 skip, 0 end), + 1 type, + 2 minister, + 3 count; the one-step list 0x470cdc or one of the build-up lists) |
| Returns | ptr@eax the step that ended the script for the turn (an unmet building or unit step), else the end step (kind 0); 0 when a step's kind is not 0, 2, 3, 4 or 5, or when the script argument is 0; no caller reads it |
| Reads | 0x4b54a0-0x4b552c:u32 finished building counts, 35, one per building type; 0x4b5590-0x4b561c:u32 under-construction building counts, 35, one per building type (0x4b55a0 type 4 Farm, 0x4b55e4 type 21 Museum, read directly); 0x4b552c-0x4b5590:u32 owned unit counts, 25, one per unit type; 0x4b561c-0x4b5680:u32 queued unit counts, 25, one per unit type; 0x4b5680-0x4b56bc:u32 task-force counts, 15, one per kind 0 to 14; 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b8726:u16 race table row 21 riot threshold (working table 0x4b8600 + 14 x 21, 16-bit value per race); 0x4ed518:i32 player records + 0xc credits (also taken by address); 0x4b4cec:i32 colony stats + 4 colonists; 0x4b4d0c:i32 the colony's stock of resource 1 Food; 0x4ed50c:player records of 0x25e bytes (the address is used as a number: the player record passed to 0x429547); 0x4b4d60:colony's territory list ring, first entry (the address is passed as a number); script step + 0 (u8 kind), + 1 (i8 type or task-force kind), + 3 (i8 count); local_0x48 cost record of 13 32-bit numbers (filled by 0x429547) |
| Writes | 0x4b549c:u32 build-up script's count of workers placed this turn (set to 0, then raised by the callees) |
| Random | none |
| Calls | 0x415ec8 ComputerPlayerBuildUpUnitCountsByType; 0x415e2a ComputerPlayerBuildUpBuildingCountsByType; 0x4162f0 ComputerTaskForceCountsByKind; 0x41476c ComputerPlayerTerritoryNeedingCultureFind; 0x4161b2 ComputerPlayerBuildUpConstructionSitesOfTypeStaff; 0x41634e ComputerPlayerBuildUpBuildingsStart; 0x41468f ComputerPlayerFarmsStaffUntilFoodNeedCovered; 0x429547 PriceOfUnitType; 0x41609e ComputerPlayerBuildUpUnitQueue; 0x415de6 ComputerPlayerBudgetPoolReduceByRefusedCost; 0x416249 ComputerPlayerBuildUpQueuedUnitBuildingsStaff; 0x41cec4 ComputerTaskForceCreate |
| Called by | 0x411652 SenatorBobTurn; 0x411b81 PsychoPsusieTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn |
| Data | computer_players.json#tables.build_up_lists; computer_players.json#tables.build_up_one_step_list; races.csv |
| Tests | T3-0x4163b4-01 |

## What it does

Runs a computer player's build-up script for the turn (spec F33.16 .355010): after counting its units, buildings and task forces (0x415ec8, 0x415e2a, 0x4162f0) and setting the workers-placed count 0x4b549c to 0, it goes through the steps in order, skipping met steps and kind 5; an unmet building step starts the missing buildings (0x41634e) or, when finished plus under construction meet the count, staffs the sites (0x4161b2, count less the finished ones), an unmet unit step queues the missing units (0x41609e, stopping at the first refusal, whose cost is set aside by 0x415de6) or, when owned plus queued meet the count, staffs the producing buildings (0x416249), and either ends the script for the turn; an unmet task-force step creates the missing task forces (0x41cec4, no region, enemy or destination, weight 100) and goes on. A Farm step (type 4) ignores its count: it is met for a race with riot threshold 0 or when 0x41468f(player, 12, the larger of 0 and colonists / 100 rounded up less the Food stock, the smaller of the credits and 25, 0x4b4d60) covers the food; else it staffs every Farm under construction or, with none, starts one; a Museum step (type 21) ignores its count: it is met when no territory needs culture (0x41476c), else it staffs up to 5 Museum sites when one is under construction, or starts one.

## How it is used

Called by four personality turn routines (0x411652, 0x411b81, 0x411d33, 0x411f14) with the player number and the script (the one-step list from 0x41483c or a default list); none of them reads the result. No random draws, its callees included as far as their cells say (the Random cells of 0x41cec4 and of 0x416039, which 0x41634e calls with 0x4295cd and 0x415de6, are none, and the other callees' cells list no draw).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x48; push ebx; push esi; push edi ; 0x4163b4-0x4163bc
ptr step = argument 2     # the build-up script: 4-byte steps (kind, type, minister, count) ; 0x4163bd
i32 player = argument 1     # player number ; 0x4163c0
ComputerPlayerBuildUpUnitCountsByType 0x415ec8(player)     # owned 0x4b552c and queued 0x4b561c unit counts ; 0x4163c3-0x4163c4
ComputerPlayerBuildUpBuildingCountsByType 0x415e2a(player)     # finished 0x4b54a0 and under-construction 0x4b5590 building counts ; 0x4163c9-0x4163ca
ComputerTaskForceCountsByKind 0x4162f0(player)     # task-force counts 0x4b5680 ; 0x4163cf-0x4163d0
u32[0x4b549c] workers_placed = 0     # build-up script's count of workers placed this turn ; 0x4163d5-0x4163d7
go to next_step_test                                         ; 0x4163dc
step_loop: u8 kind = u8[step + 0]                            ; 0x4163e1
# the kind is tested by 8-bit subtraction: 2 building, 3 unit, 4 task force, 5 skip; any other value but 0 ends the run with 0
if kind == 2, go to building_step                            ; 0x4163e3-0x4163e5
if kind == 3, go to unit_step                                ; 0x4163e7-0x4163e9
if kind == 4, go to task_force_step                          ; 0x4163ef-0x4163f1
if kind == 5, go to step_done     # skip step ; 0x4163f7-0x4163f9
go to unknown_kind                                           ; 0x4163ff
building_step: if sx8(i8[step + 1]) == 21     # Museum step: its count byte is not read ; 0x416404-0x41640b
{
    if ComputerPlayerTerritoryNeedingCultureFind 0x41476c(player, 0x4b4d60) == 0, go to step_done     # 0x4b4d60 colony's territory list ring, first entry; no territory needs culture: the step is met ; 0x41640d-0x41641a
    if u32[0x4b55e4] != 0     # under-construction count of type 21 Museum (0x4b5590 + 4 x 21) ; 0x416420-0x416427
    {
        ComputerPlayerBuildUpConstructionSitesOfTypeStaff 0x4161b2(player, 21, 5) ; 0x416429-0x41642e
    }
    else                                                     ; 0x416433
    {
        ComputerPlayerBuildUpBuildingsStart 0x41634e(player, step, 1)     # ComputerPlayerBuildUpBuildingsStart: start one Museum ; 0x416435-0x416439
    }
    return step     # the script ends for this turn ; 0x41643e-0x416440
}
if sx8(i8[step + 1]) == 4     # Farm step: its count byte is not read ; 0x416445-0x41644c
{
    i32 race = sx8(i8[0x4ed50e + player * 0x25e])     # player records + 2 race ; 0x416452-0x416458
    if u16[0x4b8726 + race * 2] == 0, go to step_done     # race table row 21 riot threshold 0 (a race with no morale): the step is met ; 0x416460-0x416469
    # the arguments of 0x41468f are pushed from the last: the territory list 0x4b4d60, the budget, the need, kind 12, the player
    push 0x4b4d60                                            ; 0x41646f
    i32 credits_cap = 25                                     ; 0x416474
    if i32[0x4ed518 + player * 0x25e] > credits_cap (signed)     # player records + 0xc credits ; 0x41647b-0x41648b
    {
        ptr budget_source = address of credits_cap           ; 0x41648d
    }
    else                                                     ; 0x416490
    {
        budget_source = 0x4ed518 + player * 0x25e     # address of the player's credits ; 0x416492-0x416498
    }
    push i32[budget_source]     # budget: the smaller of the player's credits and 25 ; 0x41649e
    i32 food_need = (i32[0x4b4cec] + 99) / 100     # colony stats + 4 colonists; signed division, rounds toward zero, quotient kept ; 0x4164a0-0x4164ae
    food_need = food_need - i32[0x4b4d0c]     # less the colony's stock of resource 1 Food ; 0x4164b0-0x4164b6
    i32 zero = 0                                             ; 0x4164b9-0x4164bb
    if zero > food_need (signed)                             ; 0x4164be-0x4164c4
    {
        ptr need_source = address of zero                    ; 0x4164c6
    }
    else                                                     ; 0x4164c9
    {
        need_source = address of food_need                   ; 0x4164cb
    }
    push i32[need_source]     # need: the larger of 0 and the food shortfall ; 0x4164ce
    push 12     # bar kind 12, food ; 0x4164d0
    push player                                              ; 0x4164d2
    if ComputerPlayerFarmsStaffUntilFoodNeedCovered 0x41468f(player, 12, need, budget, 0x4b4d60) != 0, go to step_done     # staffing covers the need: the step is met ; 0x4164d3-0x4164da
    if u32[0x4b55a0] != 0     # under-construction count of type 4 Farm (0x4b5590 + 4 x 4) ; 0x4164e0-0x4164e7
    {
        ComputerPlayerBuildUpConstructionSitesOfTypeStaff 0x4161b2(player, sx8(i8[step + 1]), u32[0x4b55a0])     # staff as many Farm sites as are under construction ; 0x4164e9-0x4164f5
    }
    else                                                     ; 0x4164fa
    {
        ComputerPlayerBuildUpBuildingsStart 0x41634e(player, step, 1)     # ComputerPlayerBuildUpBuildingsStart: start one Farm ; 0x4164fc-0x416500
    }
    return step     # the script ends for this turn ; 0x416505-0x416507
}
i32 building_type = sx8(i8[step + 1])                        ; 0x41650c
if u32[0x4b54a0 + building_type * 4] + u32[0x4b5590 + building_type * 4] < sx8(i8[step + 3]) (signed)     # finished plus under construction below the step's count ; 0x416510-0x416528
{
    i32 buildings_missing = sx8(i8[step + 3]) - u32[0x4b54a0 + building_type * 4] - u32[0x4b5590 + building_type * 4] ; 0x41652a-0x41653d
    ComputerPlayerBuildUpBuildingsStart 0x41634e(player, step, buildings_missing)     # ComputerPlayerBuildUpBuildingsStart ; 0x416544-0x416547
    return step     # the script ends for this turn ; 0x41654c-0x41654e
}
if u32[0x4b54a0 + building_type * 4] >= sx8(i8[step + 3]) (signed), go to step_done     # enough finished: the step is met ; 0x416553-0x416564
ComputerPlayerBuildUpConstructionSitesOfTypeStaff 0x4161b2(player, building_type, sx8(i8[step + 3]) - u32[0x4b54a0 + building_type * 4])     # count: the step's count less the finished ones ; 0x41656a-0x416580
return step     # the script ends for this turn ; 0x416585-0x416587
unit_step: i32 unit_type = sx8(i8[step + 1])                 ; 0x41658c
if u32[0x4b552c + unit_type * 4] + u32[0x4b561c + unit_type * 4] < sx8(i8[step + 3]) (signed)     # owned plus queued below the step's count ; 0x416590-0x4165a8
{
    i32 units_missing = sx8(i8[step + 3]) - u32[0x4b552c + unit_type * 4] - u32[0x4b561c + unit_type * 4] ; 0x4165aa-0x4165c4
    PriceOfUnitType 0x429547(0x4ed50c + player * 0x25e, unit_type, address of cost)     # player record (not read); cost: 13 32-bit numbers at local_0x48 ; 0x4165c7-0x4165dd
    i32 queued = 0                                           ; 0x4165e2
    if queued < units_missing (signed)                       ; 0x4165e4-0x4165e7
    {
        while queued < units_missing (signed)     # tested at the end of each pass; the first pass always runs ; 0x41660e-0x416611
        {
            if ComputerPlayerBuildUpUnitQueue 0x41609e(player, unit_type, address of cost) == 0 ; 0x4165e9-0x4165fa
            {
                ComputerPlayerBudgetPoolReduceByRefusedCost 0x415de6(player, address of cost)     # set the cost aside in the pool ; 0x4165fc-0x416601
                return step     # the script ends for this turn ; 0x416606-0x416608
            }
            queued = queued + 1                              ; 0x41660d
        }
    }
    return step     # the script ends for this turn ; 0x416613-0x416615
}
if u32[0x4b552c + unit_type * 4] >= sx8(i8[step + 3]) (signed), go to step_done     # enough owned: the step is met ; 0x41661a-0x41662b
ComputerPlayerBuildUpQueuedUnitBuildingsStaff 0x416249(player, unit_type, sx8(i8[step + 3]) - u32[0x4b552c + unit_type * 4])     # count: the step's count less the units owned ; 0x41662d-0x416643
return step     # the script ends for this turn ; 0x416648-0x41664a
task_force_step: i32 task_force_kind = sx8(i8[step + 1])     ; 0x41664c
if u32[0x4b5680 + task_force_kind * 4] >= sx8(i8[step + 3]) (signed), go to step_done     # task-force count of the kind not below the step's count: met ; 0x416650-0x41665d
i32 task_forces_missing = sx8(i8[step + 3]) - u32[0x4b5680 + task_force_kind * 4] ; 0x41665f-0x41666e
i32 created = 0                                              ; 0x416671
if created < task_forces_missing (signed)                    ; 0x416673-0x416676
{
    while created < task_forces_missing (signed)     # tested at the end of each pass; the first pass always runs ; 0x41668c-0x41668f
    {
        ComputerTaskForceCreate 0x41cec4(player, -1, -1, 0, task_force_kind, 100)     # no region, no enemy, no destination, weight 100; the result is not read ; 0x416678-0x416686
        created = created + 1                                ; 0x41668b
    }
}
go to step_done     # the script goes on with the next step ; 0x416691
unknown_kind: return 0                                       ; 0x416693-0x416695
step_done: step = step + 4                                   ; 0x416697
next_step_test: if step != 0 and u8[step + 0] != 0, go to step_loop     # kind 0 ends the script ; 0x41669a-0x4166a1
return step     # the end step (kind 0), or 0 when the script argument was 0 ; 0x4166a7
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x4166a9-0x4166af
```
