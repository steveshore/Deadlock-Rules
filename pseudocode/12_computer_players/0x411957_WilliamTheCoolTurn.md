# 0x411957 WilliamTheCoolTurn
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x411957 |
| Name | WilliamTheCoolTurn |
| Range | 0x411957-0x411aad 342 sha256:37dab80f8e0e65c0bd484fdc7f4e42b3b137765420235a5ddbda510fb3b284a4 |
| System | 12 |
| File | 12_computer_players/0x411957_WilliamTheCoolTurn.md |
| Status | written |
| Build order | 31 |
| Tracker | 463 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:u32@[ebp+8] (player number of the computer colony) |
| Returns | none |
| Reads | 0x4b5218:u32 research list address by player number (0x4b5218 + 4 x player; kept at the start and after the razing); 0x4b5330:u32 enemy masks, one per player (0x4b5330 + 4 x player; read after the war on a near winner; 0: at war with nobody); 0x4ed500:i32 turn number (compared signed with 10); 0x4b4d60:the colony's territory list ring, first entry (the address is passed as a number to 0x416c0d, 0x414a20, 0x416fcd, 0x414949) |
| Writes | 0x4b5218:u32 research list address by player number (set to the override of 0x415084 when it is not 0, then put back to the kept list at the end) |
| Random | first generator x3 @0x4119e1,0x411a26,0x411a3d |
| Calls | 0x41452b ComputerPlayerEnemyDropDeparted; 0x4117f7 WilliamTheCoolMinisterWeightsSet; 0x416c0d ComputerPlayerAllWorkersHomeInColony; 0x413bae ComputerPlayerExtraDefensesPlace; 0x417800 ComputerPlayerOpeningScriptRun; 0x414a20 ComputerPlayerEmptyTerritoriesRaze; 0x415084 ComputerPlayerSeaTransportResearchListOverride; 0x413b08 ComputerPlayerBuildingsWithoutMinisterAssign; 0x414575 ComputerPlayerWarOnNearWinnerDeclare; 0x440696 FirstGeneratorNext; 0x4140a9 ComputerPlayerEnemyAndTaskForceKindChoose; 0x41447d ComputerPlayerWarDeclare; 0x41d0f1 ComputerTaskForceOfKindFind; 0x41cec4 ComputerTaskForceCreate; 0x411849 WilliamTheCoolColonizersQueue; 0x412eef ComputerPlayerMinistersPhaseRun; 0x415cb8 ComputerPlayerBlackMarketTrade; 0x412aa2 ComputerPlayerBudgetAllocate; 0x416fcd LaborMinisterFreeWorkersShareOut; 0x416b34 ComputerPlayerLastStaffingRun; 0x419d6a ComputerPlayerResearchBuildingsShutDown; 0x412ea9 ComputerPlayerGrantsCutToRequests; 0x414949 ComputerPlayerColonistsToSmallTerritoriesMove; 0x413ee2 ComputerPlayerUnitMissionsAssign; 0x41cd5f ComputerPlayerEnemyAttackTaskForcesUpdate; 0x4155b6 ComputerPlayerDiplomaticTauntsSend |
| Called by | ptr@0x470b30 |
| Data | computer_players.json#tables.personalities |
| Tests | T3-0x411957-01 |

## What it does

William the Cool's turn (spec F33.16, William's turn), reached through the personality table entry 0x470b30 (type 4): Senator Bob's order with these differences: his own weights 0x4117f7; extra defenses only while the turn number is below 10; after razing, the research-list override and building ownership come before the war step; the war step is war on a near winner (result unused), then, when at war with nobody, on a 1 in 10 roll (raw random number mod 10 = 0) an enemy pick 0x4140a9 that is declared on unchecked and a Spy task force (kind 6, weight 100, no target) when he has none; colonizers on a 1 in 8 roll (low 3 bits 0) before minister scores; black-market trading on a 1 in 8 roll; no unit upkeep, no build-up script, no Spy gathering; taunts with r = 50. An opening script that returns non-zero jumps straight to the grants cut, as for Bob.

## How it is used

Draw order: ComputerPlayerOpeningScriptRun 0x417800's draws (its Skirineen deals' map redraws, then, while the script goes on, the task-force actions of 0x41d000, as its file says); 0x414a20 one draw for each empty territory it does not raze outright (50% roll); 0x414575's 1 in 2 roll through 0x41447d when it declares; when at war with nobody the own draw at 0x4119e1 (1 in 10), and on that roll 0x4140a9's draws (0x4140d5, then 0x4141c4 and 0x414296 in its loops) and 0x41447d's 1 in 2 roll when it declares; the own draw at 0x411a26 (1 in 8, colonizers); the own draw at 0x411a3d (1 in 8, black market); 0x413ee2's draws in its loop (0x413f52, 0x41403e); 0x4155b6's draw at 0x4155bf, then its draws in its loop (0x415625, 0x4156a4, 0x4156c3). The ministers, called through the slots by 0x412eef, draw only in War's steps: in phase 0 (0x411a38, between the own draws at 0x411a26 and 0x411a3d) WarMinisterScore 0x41b97b (0x41b72a for each colonizer task force given a random purpose, then 0x41b625), and in phase 2 (0x411a6a, before 0x413ee2) the task-force actions of WarMinisterFollowUp 0x41bbb3 > 0x41d000; each Skirineen resource deal (0x414a20 and 0x415cb8, through 0x446234 > 0x426620) redraws the map at once with MapAreaRedraw 0x425168, with the first-generator draws its file gives. The commands themselves draw nothing, and their messages 52 and 73 have no case in the reaction routines; SendCommand 0x446945 draws nothing itself and returns at once outside a network game (0x44694f); in a network game, while the network library's test (pointer 0x574964) gives 0 for a computer player, it pumps messages and applies received commands (0x44696b, 0x446976), which draw as the file of the command receiver 0x44717a says. WilliamTheCoolColonizersQueue 0x411849 draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi    # push ecx makes the local at [ebp-4] ; 0x411957-0x41195c
u32 player = argument 1                                         ; 0x41195d
ptr saved_research_list = u32[0x4b5218 + player * 4]     # research list address by player number ; 0x411960
ComputerPlayerEnemyDropDeparted 0x41452b(player)                ; 0x411967-0x411968
WilliamTheCoolMinisterWeightsSet 0x4117f7(player)               ; 0x41196d-0x41196e
ComputerPlayerAllWorkersHomeInColony 0x416c0d(player, 0x4b4d60)     # 0x4b4d60 the colony's territory list ring, first entry ; 0x411973-0x411979
if i32[0x4ed500] < 10 (signed)     # turn number ; 0x41197e-0x411985
    ComputerPlayerExtraDefensesPlace 0x413bae(player)           ; 0x411987-0x411988
end
if ComputerPlayerOpeningScriptRun 0x417800(player) == 0     # non-zero (an opening script ran) skips to the grants cut below ; 0x41198d-0x411995
    ComputerPlayerEmptyTerritoriesRaze 0x414a20(player, 0x4b4d60)   ; 0x41199b-0x4119a1
    saved_research_list = u32[0x4b5218 + player * 4]     # read again after the razing ; 0x4119a6
    u32[0x4b5218 + player * 4] = ComputerPlayerSeaTransportResearchListOverride 0x415084(player)     ; 0x4119ad-0x4119b3
    if u32[0x4b5218 + player * 4] == 0     # no override: the list stays ; 0x4119ba-0x4119c2
        u32[0x4b5218 + player * 4] = saved_research_list        ; 0x4119c4
    end
    ComputerPlayerBuildingsWithoutMinisterAssign 0x413b08(player)   ; 0x4119cb-0x4119cc
    ComputerPlayerWarOnNearWinnerDeclare 0x414575(player)     # result not used ; 0x4119d1-0x4119d2
    if u32[0x4b5330 + player * 4] == 0     # enemy masks, one per player: at war with nobody (read after the call above) ; 0x4119d7-0x4119df
        u32 war_roll = FirstGeneratorNext 0x440696()            ; 0x4119e1
        if war_roll mod 10 == 0     # unsigned division by 10, the remainder tested: a 1 in 10 roll ; 0x4119e6-0x4119f1
            i32 enemy = ComputerPlayerEnemyAndTaskForceKindChoose 0x4140a9(player, 0, address of local_0x4, address of local_0x4)     # both out values go to the same local, which nothing reads; -1 when none is found ; 0x4119f3-0x4119fe
            ComputerPlayerWarDeclare 0x41447d(player, enemy)     # the pick is not checked for -1; result not used ; 0x411a03-0x411a05
            if ComputerTaskForceOfKindFind 0x41d0f1(player, 6) == 0     # no Spy task force ; 0x411a0a-0x411a14
                ComputerTaskForceCreate 0x41cec4(player, -1, -1, 0, 6, 100)     # a Spy task force, weight 100, no target ; 0x411a16-0x411a21
            end
        end
    end
    u32 roll = FirstGeneratorNext 0x440696()                    ; 0x411a26
    if (roll & 7) == 0     # low 3 bits: a 1 in 8 roll ; 0x411a2b-0x411a2d
        WilliamTheCoolColonizersQueue 0x411849(player)          ; 0x411a2f-0x411a30
    end
    ComputerPlayerMinistersPhaseRun 0x412eef(player, 0)     # phase 0: minister scores ; 0x411a35-0x411a38
    roll = FirstGeneratorNext 0x440696()                        ; 0x411a3d
    if (roll & 7) == 0     # low 3 bits: a 1 in 8 roll ; 0x411a42-0x411a44
        ComputerPlayerBlackMarketTrade 0x415cb8(player)         ; 0x411a46-0x411a47
    end
    ComputerPlayerBudgetAllocate 0x412aa2(player, 100)     # the allocator at 100% ; 0x411a4c-0x411a4f
    ComputerPlayerMinistersPhaseRun 0x412eef(player, 1)     # phase 1: minister orders ; 0x411a54-0x411a57
    LaborMinisterFreeWorkersShareOut 0x416fcd(player, 0x4b4d60)     ; 0x411a5c-0x411a62
    ComputerPlayerMinistersPhaseRun 0x412eef(player, 2)     # phase 2: follow-up ; 0x411a67-0x411a6a
    ComputerPlayerLastStaffingRun 0x416b34(player)              ; 0x411a6f-0x411a70
    ComputerPlayerResearchBuildingsShutDown 0x419d6a(player)    ; 0x411a75-0x411a76
end
ComputerPlayerGrantsCutToRequests 0x412ea9(player)              ; 0x411a7b-0x411a7c
ComputerPlayerColonistsToSmallTerritoriesMove 0x414949(0x4b4d60)    ; 0x411a81-0x411a86
ComputerPlayerUnitMissionsAssign 0x413ee2(player)               ; 0x411a8b-0x411a8c
ComputerPlayerEnemyAttackTaskForcesUpdate 0x41cd5f(player)      ; 0x411a91-0x411a92
ComputerPlayerDiplomaticTauntsSend 0x4155b6(player, 50)         ; 0x411a97-0x411a9a
u32[0x4b5218 + player * 4] = saved_research_list     # put back: the override lasts this turn only ; 0x411a9f
frame pop esi; pop ebx; pop ecx; pop ebp; ret 4                 ; 0x411aa6-0x411aaa
```
