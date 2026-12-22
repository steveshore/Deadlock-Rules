# 0x411d33 SpyderTheSpoilerTurn
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x411d33 |
| Name | SpyderTheSpoilerTurn |
| Range | 0x411d33-0x411ea6 371 sha256:fce8a1656b56ad8f65367da18e1b8922561d230ff552c20b850b8e80be9557e8 |
| System | 12 |
| File | 12_computer_players/0x411d33_SpyderTheSpoilerTurn.md |
| Status | written |
| Build order | 31 |
| Tracker | 468 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (Spyder the Spoiler's player number, 0 to 6) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x4986cf:i8 unit table byte 0xf of unit 16 Scatterpack Warhead, its technology (0x498540 + 24 x 16 + 0xf; 9 Rocketry); 0x498be4:i16 technology table + 0 known-by-player bits (40-byte records, indexed by that technology); 0x498d4c:i16 Rocketry known-by-player bits (technology 9); 0x4b5330:u32 enemy masks, one per player (0x4b5330 + 4 x player); 0x4b5218:u32 research list address by player number (0x4b5218 + 4 x player; saved at the start, read again at 0x411db5); 0x4b51c4:i32 shared budget pool, 11 amounts (entry 0, credits); 0x4b4d60:address colony's territory list ring, first entry (the address is used as a number, passed to 0x416c0d, 0x416fcd and 0x414949); 0x470a04:address Spyder's minister weight list (6 entries of 8 bytes; the address is used as a number, passed to 0x412de5); 0x4709d4:address Spyder's build-up script (4-byte steps; the address is used as a number, passed to 0x4163b4) |
| Writes | 0x4b5218:u32 research list address by player number (0x4b5218 + 4 x player; the result of 0x415084 when not 0, put back to the saved list at the end); 0x4b51c4:i32 shared budget pool entry 0, credits (the unit upkeep 0x43f9c8 taken off; wraps); 0x4b534c:u32 extra worker mask by player number (0x4b534c + 4 x player; 0x4000 trade bars when Spyder knows Rocketry, else 0x20 research bars); local_0x4 (i32 kind and continent results of 0x4140a9, not read) |
| Random | first generator x1 @0x411de8 |
| Calls | 0x41452b ComputerPlayerEnemyDropDeparted; 0x4140a9 ComputerPlayerEnemyAndTaskForceKindChoose; 0x41447d ComputerPlayerWarDeclare; 0x412de5 ComputerPlayerMinisterSlotsSet; 0x416c0d ComputerPlayerAllWorkersHomeInColony; 0x413bae ComputerPlayerExtraDefensesPlace; 0x417800 ComputerPlayerOpeningScriptRun; 0x415084 ComputerPlayerSeaTransportResearchListOverride; 0x413b08 ComputerPlayerBuildingsWithoutMinisterAssign; 0x412eef ComputerPlayerMinistersPhaseRun; 0x440696 FirstGeneratorNext; 0x415cb8 ComputerPlayerBlackMarketTrade; 0x412aa2 ComputerPlayerBudgetAllocate; 0x43f9c8 UnitUpkeepOfPlayer; 0x41483c ComputerPlayerBuildUpOneStepScriptChoose; 0x4163b4 ComputerPlayerBuildUpScriptRun; 0x416fcd LaborMinisterFreeWorkersShareOut; 0x416b34 ComputerPlayerLastStaffingRun; 0x419d6a ComputerPlayerResearchBuildingsShutDown; 0x412ea9 ComputerPlayerGrantsCutToRequests; 0x414949 ComputerPlayerColonistsToSmallTerritoriesMove; 0x413ee2 ComputerPlayerUnitMissionsAssign; 0x41cd5f ComputerPlayerEnemyAttackTaskForcesUpdate; 0x4155b6 ComputerPlayerDiplomaticTauntsSend |
| Called by | ptr@0x470b78 |
| Data | units.csv; computer_players.json#tables.minister_weight_lists; computer_players.json#tables.build_up_lists; computer_players.json#tables.personalities |
| Tests | T3-0x411d33-01 |

## What it does

Spyder the Spoiler's turn (spec F33.16 .362799): drop departed enemies; when Spyder knows the technology of the Scatterpack Warhead (Rocketry) and its enemy mask is 0, pick an enemy (0x4140a9) and declare war on it (0x41447d, the pick not checked for -1); weights from 0x470a04; all workers home; extra defenses; then the opening script 0x417800. When that returns 0: the research-list override 0x415084 for this turn, building ownership, minister scores (phase 0), black-market trading 0x415cb8 when a raw draw & 7 is 0 (1 in 8), the allocator at 100%, unit upkeep out of the pool's credits, the build-up script from the one-step choice 0x41483c or else 0x4709d4, the extra worker mask (0x4000 trade bars once Rocketry is known, else 0x20 research bars), minister orders (phase 1), Labor's worker sharing, follow-up (phase 2), last staffing and labs shut down. Every turn it ends with grants cut to requests, colonists to small territories, unit missions, one attack per enemy and taunts with r = 70, then puts the saved research list back.

## How it is used

Reached through the personality table 0x470b10 (Spyder the Spoiler's record + 0x8, 0x470b78), called by the orders step 0x4362ca for each computer colony on the host. Draw order: the callees' first-generator draws of the enemy choice 0x4140a9 (0x4140d5, then its loop draws 0x4141c4, 0x414296) and of the war declaration 0x41447d (0x4144d0) when the war test passes, also on turns while an opening script runs; then, when no opening script ran, its own draw at 0x411de8 every such turn; then those of the unit missions 0x413ee2 (0x413f52, 0x41403e, per unit) and of the taunts 0x4155b6 (0x4155bf, then 0x415625, 0x4156a4, 0x4156c3); 0x41452b, 0x415cb8 and 0x41483c call no draw routine themselves; the opening script runner 0x417800 (after the war test) draws through its Skirineen deals' map redraws and the task-force actions of 0x41d000, as its file says; the build-up runner 0x4163b4 draws nothing. The ministers, called through the slots by 0x412eef, draw only in War's steps: in phase 0 (0x411de3, before this routine's own draw) WarMinisterScore 0x41b97b (0x41b72a for each colonizer task force given a random purpose, then 0x41b625), and in phase 2 (0x411e63, before 0x413ee2) the task-force actions of WarMinisterFollowUp 0x41bbb3 > 0x41d000; each Skirineen resource deal (0x415cb8, through 0x446234 > 0x426620) redraws the map at once with MapAreaRedraw 0x425168, with the first-generator draws its file gives. The commands themselves draw nothing, and their messages 52 and 73 have no case in the reaction routines; SendCommand 0x446945 draws nothing itself and returns at once outside a network game (0x44694f); in a network game, while the network library's test (pointer 0x574964) gives 0 for a computer player, it pumps messages and applies received commands (0x44696b, 0x446976), which draw as the file of the command receiver 0x44717a says.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi        ; 0x411d33-0x411d38
i32 player = argument 1     # Spyder the Spoiler's player number, 0 to 6 ; 0x411d39
ptr saved_research_list = u32[0x4b5218 + player * 4]     # research list address by player number ; 0x411d3c
ComputerPlayerEnemyDropDeparted 0x41452b(player) ; 0x411d43-0x411d44
u32 player_bit = 1 << player ; 0x411d49-0x411d50
i32 warhead_technology = sx8(i8[0x4986cf])     # unit table byte 0xf of unit 16 Scatterpack Warhead: its technology, 9 Rocketry ; 0x411d52
i32 known_bits = sx16(i16[0x498be4 + warhead_technology * 40])     # technology table + 0 known-by-player bits ; 0x411d59-0x411d5c
if (player_bit & known_bits) != 0 and u32[0x4b5330 + player * 4] == 0     # knows Rocketry and the enemy mask is 0: at war with nobody ; 0x411d64-0x411d70
{
    i32 enemy = ComputerPlayerEnemyAndTaskForceKindChoose 0x4140a9(player, 0, address of local_0x4, address of local_0x4)     # kind and continent both go to the one local, which is not read afterwards ; 0x411d72-0x411d7d
    ComputerPlayerWarDeclare 0x41447d(player, enemy)     # the pick is not checked for -1 (none) ; 0x411d82-0x411d84
}
ComputerPlayerMinisterSlotsSet 0x412de5(player, 0x470a04, 0)     # Spyder's weight list, every turn ; 0x411d89-0x411d91
ComputerPlayerAllWorkersHomeInColony 0x416c0d(player, 0x4b4d60)     # 0x4b4d60 colony's territory list ring, first entry ; 0x411d96-0x411d9c
ComputerPlayerExtraDefensesPlace 0x413bae(player) ; 0x411da1-0x411da2
i32 opening_script_ran = ComputerPlayerOpeningScriptRun 0x417800(player) ; 0x411da7-0x411da8
if opening_script_ran == 0     # else jump straight to the grants cut at 0x411e74 ; 0x411dad-0x411daf
{
    saved_research_list = u32[0x4b5218 + player * 4]     # read again; the same value as at 0x411d3c ; 0x411db5
    u32[0x4b5218 + player * 4] = ComputerPlayerSeaTransportResearchListOverride 0x415084(player) ; 0x411dbc-0x411dc2
    if u32[0x4b5218 + player * 4] == 0     # no override: put the own list back ; 0x411dc9-0x411dd1
    {
        u32[0x4b5218 + player * 4] = saved_research_list ; 0x411dd3
    }
    ComputerPlayerBuildingsWithoutMinisterAssign 0x413b08(player) ; 0x411dda-0x411ddb
    ComputerPlayerMinistersPhaseRun 0x412eef(player, 0)     # phase 0: minister scores ; 0x411de0-0x411de3
    u32 roll = FirstGeneratorNext 0x440696() ; 0x411de8
    if (roll & 7) == 0     # 1 in 8: the lowest 3 bits of the raw number ; 0x411ded-0x411def
    {
        ComputerPlayerBlackMarketTrade 0x415cb8(player) ; 0x411df1-0x411df2
    }
    ComputerPlayerBudgetAllocate 0x412aa2(player, 100)     # the allocator at 100% ; 0x411df7-0x411dfa
    u32[0x4b51c4] = u32[0x4b51c4] - UnitUpkeepOfPlayer 0x43f9c8(player)     # shared budget pool entry 0, credits; wraps ; 0x411dff-0x411e05
    ptr build_up_script = ComputerPlayerBuildUpOneStepScriptChoose 0x41483c(player) ; 0x411e0b-0x411e0c
    if build_up_script == 0 ; 0x411e11-0x411e13
    {
        build_up_script = 0x4709d4     # Spyder's build-up script, at peace and at war ; 0x411e15
    }
    ComputerPlayerBuildUpScriptRun 0x4163b4(player, build_up_script) ; 0x411e1a-0x411e1c
    player_bit = 1 << player ; 0x411e21-0x411e28
    if (player_bit & sx16(i16[0x498d4c])) == 0     # Rocketry known-by-player bits ; 0x411e2a-0x411e33
    {
        u32[0x4b534c + player * 4] = 0x20     # extra worker mask: research bars ; 0x411e35-0x411e40
    }
    else
    {
        u32[0x4b534c + player * 4] = 0x4000     # extra worker mask: trade bars ; 0x411e42
    }
    ComputerPlayerMinistersPhaseRun 0x412eef(player, 1)     # phase 1: minister orders ; 0x411e4d-0x411e50
    LaborMinisterFreeWorkersShareOut 0x416fcd(player, 0x4b4d60) ; 0x411e55-0x411e5b
    ComputerPlayerMinistersPhaseRun 0x412eef(player, 2)     # phase 2: follow-up ; 0x411e60-0x411e63
    ComputerPlayerLastStaffingRun 0x416b34(player) ; 0x411e68-0x411e69
    ComputerPlayerResearchBuildingsShutDown 0x419d6a(player) ; 0x411e6e-0x411e6f
}
# the opening-script path joins here
ComputerPlayerGrantsCutToRequests 0x412ea9(player) ; 0x411e74-0x411e75
ComputerPlayerColonistsToSmallTerritoriesMove 0x414949(0x4b4d60) ; 0x411e7a-0x411e7f
ComputerPlayerUnitMissionsAssign 0x413ee2(player) ; 0x411e84-0x411e85
ComputerPlayerEnemyAttackTaskForcesUpdate 0x41cd5f(player) ; 0x411e8a-0x411e8b
ComputerPlayerDiplomaticTauntsSend 0x4155b6(player, 70) ; 0x411e90-0x411e93
u32[0x4b5218 + player * 4] = saved_research_list     # the override lasts this turn only ; 0x411e98
frame pop esi; pop ebx; pop ecx; pop ebp; ret 4                     ; 0x411e9f-0x411ea3
```
