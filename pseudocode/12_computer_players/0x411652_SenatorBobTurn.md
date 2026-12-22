# 0x411652 SenatorBobTurn
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x411652 |
| Name | SenatorBobTurn |
| Range | 0x411652-0x4117b0 350 sha256:ad4bd0a6801b1b1cb3ccc108b236a32f6f4f2fe24f247748c39a49bb93140774 |
| System | 12 |
| File | 12_computer_players/0x411652_SenatorBobTurn.md |
| Status | written |
| Build order | 31 |
| Tracker | 459 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:u32@[ebp+8] (player number of the computer colony) |
| Returns | none |
| Reads | 0x4b5218:u32 research list address by player number (0x4b5218 + 4 x player; kept at the start and after the war decision); 0x4b5330:u32 enemy masks, one per player (0x4b5330 + 4 x player; non-zero: at war with anyone); 0x4b51c4:i32 the colony's budget pool, credits (first of 11 32-bit numbers, 0x4b51c4-0x4b51f0); 0x4b4d60:the colony's territory list ring, first entry (the address is passed as a number to 0x416c0d, 0x414a20, 0x411544, 0x411459, 0x416fcd, 0x414949); 0x470770:the build-up list at peace (the address is passed to 0x4163b4); 0x47079c:the build-up list at war (the address is passed to 0x4163b4) |
| Writes | 0x4b5218:u32 research list address by player number (set to the override of 0x415084 when it is not 0, then put back to the kept list at the end); 0x4b51c4:i32 the colony's budget pool, credits (less the unit upkeep, not kept at 0 or more) |
| Random | first generator x1 @0x4116ff |
| Calls | 0x41452b ComputerPlayerEnemyDropDeparted; 0x411420 SenatorBobMinisterWeightsSet; 0x416c0d ComputerPlayerAllWorkersHomeInColony; 0x413bae ComputerPlayerExtraDefensesPlace; 0x417800 ComputerPlayerOpeningScriptRun; 0x414a20 ComputerPlayerEmptyTerritoriesRaze; 0x414575 ComputerPlayerWarOnNearWinnerDeclare; 0x412f42 ComputerPlayerHasRegionNextToUnownedLand; 0x411544 SenatorBobCityCenterUnaffordableOrRoomFoundCheck; 0x411459 ComputerPlayerWarTargetChoose; 0x41447d ComputerPlayerWarDeclare; 0x415084 ComputerPlayerSeaTransportResearchListOverride; 0x413b08 ComputerPlayerBuildingsWithoutMinisterAssign; 0x412eef ComputerPlayerMinistersPhaseRun; 0x440696 FirstGeneratorNext; 0x415cb8 ComputerPlayerBlackMarketTrade; 0x412aa2 ComputerPlayerBudgetAllocate; 0x43f9c8 UnitUpkeepOfPlayer; 0x41483c ComputerPlayerBuildUpOneStepScriptChoose; 0x4163b4 ComputerPlayerBuildUpScriptRun; 0x416fcd LaborMinisterFreeWorkersShareOut; 0x416b34 ComputerPlayerLastStaffingRun; 0x419d6a ComputerPlayerResearchBuildingsShutDown; 0x4166f5 SenatorBobSpyTaskForcesGather; 0x412ea9 ComputerPlayerGrantsCutToRequests; 0x414949 ComputerPlayerColonistsToSmallTerritoriesMove; 0x413ee2 ComputerPlayerUnitMissionsAssign; 0x41cd5f ComputerPlayerEnemyAttackTaskForcesUpdate; 0x4155b6 ComputerPlayerDiplomaticTauntsSend |
| Called by | ptr@0x470b18 |
| Data | computer_players.json#tables.build_up_lists; computer_players.json#tables.personalities |
| Tests | T3-0x411652-01 |

## What it does

Senator Bob's turn (spec F33.16), reached through the personality table entry 0x470b18 (type 3): drop departed enemies, weights, all workers home, extra defenses, then the opening script; when that returns non-zero it jumps straight to the grants cut. Otherwise razing empty territories, the war decision (war on a near winner, else a region next to unowned land, else the City Center check, else war on the pick of 0x411459), the research-list override (kept for this turn only), building ownership, minister scores, black-market trading on a 1 in 12 roll (raw random number mod 12 = 0), the allocator at 100%, unit upkeep out of the pool's credits, the build-up script (the one-step script of 0x41483c, else list 0x47079c at war or 0x470770 at peace), minister orders, Labor's worker sharing, follow-up, last staffing, labs shut down and Spy gathering; then on both paths grants cut to requests, colonists to small territories, unit missions, one attack per enemy and taunts with r = 30, and last the research list is put back.

## How it is used

Draw order: ComputerPlayerOpeningScriptRun 0x417800's draws (its Skirineen deals' map redraws, then, while the script goes on, the task-force actions of 0x41d000, as its file says); 0x414a20 one draw for each empty territory it does not raze outright (50% roll); in the war decision 0x41447d's 1 in 2 roll for each declaration it makes (reached through 0x414575 or directly at 0x4116c7); this routine's own draw at 0x4116ff (1 in 12); 0x413ee2's draws in its loop (0x413f52, 0x41403e); 0x4155b6's draw at 0x4155bf, then its draws in its loop (0x415625, 0x4156a4, 0x4156c3). The ministers, called through the slots by 0x412eef, draw only in War's steps: in phase 0 (0x4116fa, before this routine's own draw) WarMinisterScore 0x41b97b (0x41b72a for each colonizer task force given a random purpose, then 0x41b625), and in phase 2 (0x411768, before 0x413ee2) the task-force actions of WarMinisterFollowUp 0x41bbb3 > 0x41d000; each Skirineen resource deal (0x414a20 and 0x415cb8, through 0x446234 > 0x426620) redraws the map at once with MapAreaRedraw 0x425168, with the first-generator draws its file gives. The commands themselves draw nothing, and their messages 52 and 73 have no case in the reaction routines; SendCommand 0x446945 draws nothing itself and returns at once outside a network game (0x44694f); in a network game, while the network library's test (pointer 0x574964) gives 0 for a computer player, it pumps messages and applies received commands (0x44696b, 0x446976), which draw as the file of the command receiver 0x44717a says.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi              ; 0x411652-0x411656
u32 player = argument 1                                         ; 0x411657
ptr saved_research_list = u32[0x4b5218 + player * 4]     # research list address by player number ; 0x41165a
ComputerPlayerEnemyDropDeparted 0x41452b(player)                ; 0x411661-0x411662
SenatorBobMinisterWeightsSet 0x411420(player)                   ; 0x411667-0x411668
ComputerPlayerAllWorkersHomeInColony 0x416c0d(player, 0x4b4d60)     # 0x4b4d60 the colony's territory list ring, first entry ; 0x41166d-0x411673
ComputerPlayerExtraDefensesPlace 0x413bae(player)               ; 0x411678-0x411679
if ComputerPlayerOpeningScriptRun 0x417800(player) == 0     # non-zero (an opening script ran) skips to the grants cut below ; 0x41167e-0x411686
    ComputerPlayerEmptyTerritoriesRaze 0x414a20(player, 0x4b4d60)   ; 0x41168c-0x411692
    # war decision: the first step that returns non-zero ends it
    if ComputerPlayerWarOnNearWinnerDeclare 0x414575(player) == 0   ; 0x411697-0x41169f
        if ComputerPlayerHasRegionNextToUnownedLand 0x412f42(player) == 0     ; 0x4116a1-0x4116a9
            if SenatorBobCityCenterUnaffordableOrRoomFoundCheck 0x411544(player, 0x4b4d60) == 0     ; 0x4116ab-0x4116b8
                i32 target = ComputerPlayerWarTargetChoose 0x411459(player, 0x4b4d60)     # player 0 when no neighbor qualifies ; 0x4116ba-0x4116c0
                ComputerPlayerWarDeclare 0x41447d(player, target)     # result not used ; 0x4116c5-0x4116c7
            end
        end
    end
    saved_research_list = u32[0x4b5218 + player * 4]     # read again after the war decision ; 0x4116cc
    u32[0x4b5218 + player * 4] = ComputerPlayerSeaTransportResearchListOverride 0x415084(player)     ; 0x4116d3-0x4116d9
    if u32[0x4b5218 + player * 4] == 0     # no override: the list stays ; 0x4116e0-0x4116e8
        u32[0x4b5218 + player * 4] = saved_research_list        ; 0x4116ea
    end
    ComputerPlayerBuildingsWithoutMinisterAssign 0x413b08(player)   ; 0x4116f1-0x4116f2
    ComputerPlayerMinistersPhaseRun 0x412eef(player, 0)     # phase 0: minister scores ; 0x4116f7-0x4116fa
    u32 roll = FirstGeneratorNext 0x440696()                    ; 0x4116ff
    if roll mod 12 == 0     # unsigned division by 12, the remainder tested: a 1 in 12 roll ; 0x411704-0x41170f
        ComputerPlayerBlackMarketTrade 0x415cb8(player)         ; 0x411711-0x411712
    end
    ComputerPlayerBudgetAllocate 0x412aa2(player, 100)     # the allocator at 100% ; 0x411717-0x41171a
    i32[0x4b51c4] = i32[0x4b51c4] - UnitUpkeepOfPlayer 0x43f9c8(player)     # budget pool credits; wraps, not kept at 0 or more ; 0x41171f-0x411725
    ptr script = ComputerPlayerBuildUpOneStepScriptChoose 0x41483c(player)     ; 0x41172b-0x41172c
    if script == 0                                              ; 0x411731-0x411733
        if u32[0x4b5330 + player * 4] != 0     # enemy masks, one per player: at war with anyone ; 0x411735-0x41173d
            script = 0x47079c     # build-up list at war ; 0x41173f-0x411744
        else
            script = 0x470770     # build-up list at peace ; 0x411746
        end
    end
    ComputerPlayerBuildUpScriptRun 0x4163b4(player, script)     ; 0x41174b-0x41174d
    ComputerPlayerMinistersPhaseRun 0x412eef(player, 1)     # phase 1: minister orders ; 0x411752-0x411755
    LaborMinisterFreeWorkersShareOut 0x416fcd(player, 0x4b4d60)     ; 0x41175a-0x411760
    ComputerPlayerMinistersPhaseRun 0x412eef(player, 2)     # phase 2: follow-up ; 0x411765-0x411768
    ComputerPlayerLastStaffingRun 0x416b34(player)              ; 0x41176d-0x41176e
    ComputerPlayerResearchBuildingsShutDown 0x419d6a(player)    ; 0x411773-0x411774
    SenatorBobSpyTaskForcesGather 0x4166f5(player)              ; 0x411779-0x41177a
end
ComputerPlayerGrantsCutToRequests 0x412ea9(player)              ; 0x41177f-0x411780
ComputerPlayerColonistsToSmallTerritoriesMove 0x414949(0x4b4d60)    ; 0x411785-0x41178a
ComputerPlayerUnitMissionsAssign 0x413ee2(player)               ; 0x41178f-0x411790
ComputerPlayerEnemyAttackTaskForcesUpdate 0x41cd5f(player)      ; 0x411795-0x411796
ComputerPlayerDiplomaticTauntsSend 0x4155b6(player, 30)         ; 0x41179b-0x41179e
u32[0x4b5218 + player * 4] = saved_research_list     # put back: the override lasts this turn only ; 0x4117a3
frame pop esi; pop ebx; pop ebp; ret 4                          ; 0x4117aa-0x4117ad
```
