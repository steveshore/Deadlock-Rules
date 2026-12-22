# 0x41468f ComputerPlayerFarmsStaffUntilFoodNeedCovered
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41468f |
| Name | ComputerPlayerFarmsStaffUntilFoodNeedCovered |
| Range | 0x41468f-0x41476c 221 sha256:4c899167374a388a246dfd31a2a46075be93a8f557a12d6bc8ada1a925635f2c |
| System | 12 |
| File | 12_computer_players/0x41468f_ComputerPlayerFarmsStaffUntilFoodNeedCovered.md |
| Status | written |
| Build order | 25 |
| Tracker | 510 |
| Rules | F33.16 |
| Arguments | stdcall ret 0x14; player:i32@[ebp+8] (player number 0 to 6); kind:i32@[ebp+0xc] (bar kind code; both callers pass 12, food); need:i32@[ebp+0x10] (the output wanted: the food shortfall, colonists / 100 rounded up less the food stock); credits:i32@[ebp+0x14] (budget for colonist moves; both callers pass the smaller of the player's credits and 25); list:ptr@[ebp+0x18] (first entry of the colony's territory list ring; the callers pass 0x4b4d60) |
| Returns | u32@eax 1 when the colony's output of the bar kind is at least the need at the end, else 0 |
| Reads | 0x521e3e-0x56545e building records, 1,000 of 0x114 bytes (the addresses are used as numbers: the first record and the end of the walk); 0x56545e:end of the building records (used as a number); 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number); building + 0x8 (i16 territory number) |
| Writes | building + 0x12 (u16 tried mark: 0 on all 1,000 building records at the start, 1 on a building that could not be given a worker) |
| Random | none |
| Calls | 0x414602 ComputerPlayerColonyOutputOfBarKind; 0x4129a9 ComputerPlayerBuildingWithLargestWorkerGain; 0x428741 ComputerPlayerBuildingIdleWorkerFromHousingAdd; 0x416bb5 ComputerPlayerColonistMoveSourceFind; 0x445dd5 SendMoveColonistsBetweenTerritories |
| Called by | 0x41483c ComputerPlayerBuildUpOneStepScriptChoose; 0x4163b4 ComputerPlayerBuildUpScriptRun |
| Data | none |
| Tests |  |

## What it does

Staffs the colony's buildings of a bar kind (food from both callers) until their output covers the need (spec F33.16 .355010): clears the tried mark on every building record, then while the output (0x414602) is below the need, gives one idle worker (0x428741) to the building where one more worker adds the most (0x4129a9, any minister); when no worker is idle there and the budget is at least 25, moves 100 colonists in from a territory that can spare them (0x416bb5, command 30 via 0x445dd5), adds the worker and takes 25 from the budget; a building that got neither is marked and passed over. Returns whether the output now covers the need.

## How it is used

Called by the build-up script choice 0x41483c and the script runner 0x4163b4 with kind 12 and a budget of at most 25, so at most one colonist move happens.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x41468f-0x414697
i32 player = argument 1     # player number 0 to 6 ; 0x414698
# argument 2 kind: bar kind code (both callers pass 12, food); argument 3 need: the output wanted; argument 4 credits: money for colonist moves (callers pass the smaller of the credits and 25); argument 5 list: first entry of the colony's territory list ring
i32 output = ComputerPlayerColonyOutputOfBarKind 0x414602(player, argument 2)     # the colony's output of that bar kind now ; 0x41469b-0x41469f, 0x4146a4
ptr building = 0x521e3e     # building records, 1,000 of 0x114 bytes ; 0x4146a6
while building < 0x56545e (unsigned)     # tested before each pass (jumps to the test first); 0x56545e the end of the building records ; 0x4146ab, 0x4146b9-0x4146bf
{
    u16[building + 0x12] = 0     # the tried mark cleared on every building record, of every player ; 0x4146ad
    building = building + 0x114                              ; 0x4146b3
}
if output >= argument 3 (signed), go to done                 ; 0x4146c1-0x4146c4
while output < argument 3 (signed)     # tested at the end of each pass; the first pass always runs (the test above stands for the first) ; 0x414751-0x414754
{
    building = ComputerPlayerBuildingWithLargestWorkerGain 0x4129a9(player, argument 2, 0, argument 5)     # slot 0: a building of any minister; skips marked buildings ; 0x4146ca-0x4146d3, 0x4146d8
    if building == 0, go to done     # no building left that qualifies ; 0x4146da-0x4146dc
    ptr territory = 0x4f241e + sx16(i16[building + 0x8]) * 0x6ce     # territory records, 0x6ce bytes each; product signed, lower 32 bits kept ; 0x4146de-0x4146e8
    if ComputerPlayerBuildingIdleWorkerFromHousingAdd 0x428741(territory, building) == 0     # no idle worker at home in that territory, or the add refused ; 0x4146ee-0x4146f7
    {
        i32 helped = 0                                       ; 0x4146f9-0x4146fb
        if argument 4 >= 25 (signed)                         ; 0x4146fe-0x414702
        {
            ptr source = ComputerPlayerColonistMoveSourceFind 0x416bb5(player, territory, argument 5)     # a territory of the list that can give 100 colonists ; 0x414704-0x414709, 0x41470e
            if source != 0                                   ; 0x414711-0x414715
            {
                if SendMoveColonistsBetweenTerritories 0x445dd5(source, territory, 100, 0) != 0     # command 30 ; 0x414717-0x41471f, 0x414724-0x414726
                {
                    ComputerPlayerBuildingIdleWorkerFromHousingAdd 0x428741(territory, building)     # result not checked ; 0x414728-0x41472a
                    argument 4 = argument 4 - 25     # the move's price taken from the budget argument only ; 0x41472f
                    helped = 1                               ; 0x414733
                }
            }
        }
        if helped == 0                                       ; 0x41473a-0x41473e
        {
            u16[building + 0x12] = 1     # tried mark: passed over by 0x4129a9 from now on ; 0x414740
        }
    }
    output = ComputerPlayerColonyOutputOfBarKind 0x414602(player, argument 2)     # measured again ; 0x414746-0x41474a, 0x41474f
}
done: u32 result = (output >= argument 3 (signed)) ? 1 : 0     # setge, then and 1 ; 0x41475a-0x414760
return result                                                    ; 0x414769
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0x14     # returns result in eax ; 0x414763-0x414769
```
