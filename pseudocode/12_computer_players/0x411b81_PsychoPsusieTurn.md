# 0x411b81 PsychoPsusieTurn
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x411b81 |
| Name | PsychoPsusieTurn |
| Range | 0x411b81-0x411c9d 284 sha256:64a1598d2c8bcdf8e2b058791dffd92be2c19dd8cd27004d7df5f16ef332539b |
| System | 12 |
| File | 12_computer_players/0x411b81_PsychoPsusieTurn.md |
| Status | written |
| Build order | 31 |
| Tracker | 465 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (Psycho Psusie's player number, 0 to 6) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x4b5218:u32 research list address by player number (0x4b5218 + 4 x player; saved at the start, read again at 0x411bd7); 0x4b5330:u32 enemy masks, one per player (0x4b5330 + 4 x player; read after the war step); 0x4b51c4:i32 shared budget pool, 11 amounts (entry 0, credits); 0x4b4d60:address colony's territory list ring, first entry (the address is used as a number, passed to 0x416c0d, 0x414a20, 0x4170ea, 0x416fcd and 0x414949); 0x4ed714:address player records + 0x208, the Labor minister slot (0x4ed50c + 0x25e x player + 0x208; the address is used as a number, passed to 0x4170ea); 0x470970:address Psusie's build-up script at peace (4-byte steps; the address is used as a number, passed to 0x4163b4); 0x470994:address Psusie's build-up script at war (4-byte steps; the address is used as a number, passed to 0x4163b4) |
| Writes | 0x4b5218:u32 research list address by player number (0x4b5218 + 4 x player; the result of 0x415084 when not 0, put back to the saved list at the end); 0x4b51c4:i32 shared budget pool entry 0, credits (the unit upkeep 0x43f9c8 taken off; wraps) |
| Random | none |
| Calls | 0x416c0d ComputerPlayerAllWorkersHomeInColony; 0x413bae ComputerPlayerExtraDefensesPlace; 0x417800 ComputerPlayerOpeningScriptRun; 0x414a20 ComputerPlayerEmptyTerritoriesRaze; 0x411ab0 PsychoPsusieWarStep; 0x415084 ComputerPlayerSeaTransportResearchListOverride; 0x413b08 ComputerPlayerBuildingsWithoutMinisterAssign; 0x412eef ComputerPlayerMinistersPhaseRun; 0x412aa2 ComputerPlayerBudgetAllocate; 0x43f9c8 UnitUpkeepOfPlayer; 0x4170ea ComputerPlayerMinisterWorkersPlace; 0x4163b4 ComputerPlayerBuildUpScriptRun; 0x416fcd LaborMinisterFreeWorkersShareOut; 0x416b34 ComputerPlayerLastStaffingRun; 0x419d6a ComputerPlayerResearchBuildingsShutDown; 0x412ea9 ComputerPlayerGrantsCutToRequests; 0x414949 ComputerPlayerColonistsToSmallTerritoriesMove; 0x413ee2 ComputerPlayerUnitMissionsAssign; 0x41cd5f ComputerPlayerEnemyAttackTaskForcesUpdate; 0x4155b6 ComputerPlayerDiplomaticTauntsSend |
| Called by | ptr@0x470b48 |
| Data | computer_players.json#tables.build_up_lists; computer_players.json#tables.personalities |
| Tests | T3-0x411b81-01 |

## What it does

Psycho Psusie's turn (spec F33.16 .361463): all workers home, extra defenses every turn, then the opening script 0x417800; when that returns 0: razing 0x414a20, her war step 0x411ab0, the research-list override 0x415084 for this turn, building ownership, minister scores (phase 0), the allocator at 100%, unit upkeep out of the pool's credits, the Labor minister staffing culture, art and food bars (0x4170ea, mask 0x1180, no credits), the build-up script 0x470994 when her enemy mask is not 0 after the war step or else 0x470970, minister orders (phase 1), Labor's worker sharing, follow-up (phase 2), last staffing and labs shut down. Every turn it ends with grants cut to requests, colonists to small territories, unit missions, one attack per enemy and taunts with r = 20, then puts the saved research list back.

## How it is used

Reached through the personality table 0x470b10 (Psycho Psusie's record + 0x8, 0x470b48), called by the orders step 0x4362ca for each computer colony on the host. Draw order: no draws of its own; in call order, the callees' first-generator draws are those of the razing 0x414a20 (0x414a89, one per empty territory that is not threatened), of the war step 0x411ab0 (the enemy choice 0x4140a9 at 0x4140d5 and its loop draws 0x4141c4, 0x414296, then the war declaration 0x41447d at 0x4144d0), of the unit missions 0x413ee2 (0x413f52, 0x41403e, per unit) and of the taunts 0x4155b6 (0x4155bf, then 0x415625, 0x4156a4, 0x4156c3); the opening script runner 0x417800 (before the razing) draws through its Skirineen deals' map redraws and the task-force actions of 0x41d000, as its file says; the build-up runner 0x4163b4 draws nothing. The ministers, called through the slots by 0x412eef, draw only in War's steps: in phase 0 (0x411c05, after the war step) WarMinisterScore 0x41b97b (0x41b72a for each colonizer task force given a random purpose, then 0x41b625), and in phase 2 (0x411c5a, before 0x413ee2) the task-force actions of WarMinisterFollowUp 0x41bbb3 > 0x41d000; each Skirineen resource deal (0x414a20, through 0x446234 > 0x426620) redraws the map at once with MapAreaRedraw 0x425168, with the first-generator draws its file gives. The commands themselves draw nothing, and their messages 52 and 73 have no case in the reaction routines; SendCommand 0x446945 draws nothing itself and returns at once outside a network game (0x44694f); in a network game, while the network library's test (pointer 0x574964) gives 0 for a computer player, it pumps messages and applies received commands (0x44696b, 0x446976), which draw as the file of the command receiver 0x44717a says.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi        ; 0x411b81-0x411b86
i32 player = argument 1     # Psycho Psusie's player number, 0 to 6 ; 0x411b87
ptr saved_research_list = u32[0x4b5218 + player * 4]     # research list address by player number ; 0x411b8a
ComputerPlayerAllWorkersHomeInColony 0x416c0d(player, 0x4b4d60)     # 0x4b4d60 colony's territory list ring, first entry ; 0x411b91-0x411b97
ComputerPlayerExtraDefensesPlace 0x413bae(player)     # every turn ; 0x411b9c-0x411b9d
i32 opening_script_ran = ComputerPlayerOpeningScriptRun 0x417800(player) ; 0x411ba2-0x411ba3
if opening_script_ran == 0     # else jump straight to the grants cut at 0x411c6b ; 0x411ba8-0x411baa
{
    ComputerPlayerEmptyTerritoriesRaze 0x414a20(player, 0x4b4d60) ; 0x411bb0-0x411bb6
    PsychoPsusieWarStep 0x411ab0(player) ; 0x411bbb-0x411bbc
    if u32[0x4b5330 + player * 4] != 0     # enemy mask, read after the war step: at war with anyone (bit 31 counts too) ; 0x411bc1-0x411bc9
    {
        ptr build_up_script = 0x470994     # Psusie's build-up script at war ; 0x411bcb-0x411bd0
    }
    else
    {
        build_up_script = 0x470970     # Psusie's build-up script at peace ; 0x411bd2
    }
    saved_research_list = u32[0x4b5218 + player * 4]     # read again; the same value as at 0x411b8a ; 0x411bd7
    u32[0x4b5218 + player * 4] = ComputerPlayerSeaTransportResearchListOverride 0x415084(player) ; 0x411bde-0x411be4
    if u32[0x4b5218 + player * 4] == 0     # no override: put the own list back ; 0x411beb-0x411bf3
    {
        u32[0x4b5218 + player * 4] = saved_research_list ; 0x411bf5
    }
    ComputerPlayerBuildingsWithoutMinisterAssign 0x413b08(player) ; 0x411bfc-0x411bfd
    ComputerPlayerMinistersPhaseRun 0x412eef(player, 0)     # phase 0: minister scores ; 0x411c02-0x411c05
    ComputerPlayerBudgetAllocate 0x412aa2(player, 100)     # the allocator at 100% ; 0x411c0a-0x411c0d
    u32[0x4b51c4] = u32[0x4b51c4] - UnitUpkeepOfPlayer 0x43f9c8(player)     # shared budget pool entry 0, credits; wraps ; 0x411c12-0x411c18
    ptr labor_slot = 0x4ed714 + player * 0x25e     # player record + 0x208, the Labor minister slot (slot 5); signed product, lower 32 bits kept ; 0x411c2a-0x411c30
    ComputerPlayerMinisterWorkersPlace 0x4170ea(player, labor_slot, 0x4b4d60, 0x1180, 0)     # culture, art and food bars, no credits ; 0x411c1e-0x411c25, 0x411c36-0x411c38
    ComputerPlayerBuildUpScriptRun 0x4163b4(player, build_up_script)     # no one-step override ; 0x411c3d-0x411c3f
    ComputerPlayerMinistersPhaseRun 0x412eef(player, 1)     # phase 1: minister orders ; 0x411c44-0x411c47
    LaborMinisterFreeWorkersShareOut 0x416fcd(player, 0x4b4d60) ; 0x411c4c-0x411c52
    ComputerPlayerMinistersPhaseRun 0x412eef(player, 2)     # phase 2: follow-up ; 0x411c57-0x411c5a
    ComputerPlayerLastStaffingRun 0x416b34(player) ; 0x411c5f-0x411c60
    ComputerPlayerResearchBuildingsShutDown 0x419d6a(player) ; 0x411c65-0x411c66
}
# the opening-script path joins here
ComputerPlayerGrantsCutToRequests 0x412ea9(player) ; 0x411c6b-0x411c6c
ComputerPlayerColonistsToSmallTerritoriesMove 0x414949(0x4b4d60) ; 0x411c71-0x411c76
ComputerPlayerUnitMissionsAssign 0x413ee2(player) ; 0x411c7b-0x411c7c
ComputerPlayerEnemyAttackTaskForcesUpdate 0x41cd5f(player) ; 0x411c81-0x411c82
ComputerPlayerDiplomaticTauntsSend 0x4155b6(player, 20) ; 0x411c87-0x411c8a
u32[0x4b5218 + player * 4] = saved_research_list     # the override lasts this turn only ; 0x411c8f
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                     ; 0x411c96-0x411c9a
```
