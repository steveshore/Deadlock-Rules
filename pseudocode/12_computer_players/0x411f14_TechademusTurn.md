# 0x411f14 TechademusTurn
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x411f14 |
| Name | TechademusTurn |
| Range | 0x411f14-0x4120a1 397 sha256:fb14b643339525d69ef62a60b7fffc87aeb1ecf9be0632f8d83575bd0c2553bd |
| System | 12 |
| File | 12_computer_players/0x411f14_TechademusTurn.md |
| Status | written |
| Build order | 31 |
| Tracker | 470 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number, slot 0 to 6; a computer player of type 6, Techademus) |
| Returns | none |
| Reads | 0x470aa0:Techademus's peace build-up list (the address is used as a number, passed to the script runner); 0x470acc:Techademus's war build-up list (the address is used as a number, passed to the script runner); 0x470ae0:Techademus's minister weight list (the address is passed, not read); 0x47fb58:i32 computer skill level (extra defenses and razing only at 2 or more, signed); 0x498fcc:i16 Disruptor Beams known-by-player bits (technology 25); 0x49906c:i16 Assault Armor known-by-player bits (technology 29); 0x4b4d60:the colony's territory list ring, first entry (the address is passed as a number); 0x4b51c4:i32 shared budget pool, 11 amounts (entry 0, credits, read for the upkeep); 0x4b5218:u32 research list address by player number (0 none), saved at the start and again before the override; 0x4ed714:player records + 0x208, minister slot 5 (Labor) of player 0 (0x4ed50c + 0x25e x player + 0x208; the address is used as a number) |
| Writes | 0x4b51c4:i32 shared budget pool, 11 amounts (entry 0, credits, less the unit upkeep); 0x4b5218:u32 research list address by player number (the override 0x415084 when it is not 0, then the saved list again at the end of the turn) |
| Random | first generator x1 @0x411ff6 |
| Calls | 0x41452b ComputerPlayerEnemyDropDeparted; 0x412de5 ComputerPlayerMinisterSlotsSet; 0x416c0d ComputerPlayerAllWorkersHomeInColony; 0x413bae ComputerPlayerExtraDefensesPlace; 0x417800 ComputerPlayerOpeningScriptRun; 0x414a20 ComputerPlayerEmptyTerritoriesRaze; 0x41483c ComputerPlayerBuildUpOneStepScriptChoose; 0x411459 ComputerPlayerWarTargetChoose; 0x41447d ComputerPlayerWarDeclare; 0x415084 ComputerPlayerSeaTransportResearchListOverride; 0x413b08 ComputerPlayerBuildingsWithoutMinisterAssign; 0x412eef ComputerPlayerMinistersPhaseRun; 0x440696 FirstGeneratorNext; 0x415cb8 ComputerPlayerBlackMarketTrade; 0x412aa2 ComputerPlayerBudgetAllocate; 0x43f9c8 UnitUpkeepOfPlayer; 0x4170ea ComputerPlayerMinisterWorkersPlace; 0x4163b4 ComputerPlayerBuildUpScriptRun; 0x416fcd LaborMinisterFreeWorkersShareOut; 0x416b34 ComputerPlayerLastStaffingRun; 0x419d6a ComputerPlayerResearchBuildingsShutDown; 0x412ea9 ComputerPlayerGrantsCutToRequests; 0x414949 ComputerPlayerColonistsToSmallTerritoriesMove; 0x413ee2 ComputerPlayerUnitMissionsAssign; 0x41cd5f ComputerPlayerEnemyAttackTaskForcesUpdate; 0x4155b6 ComputerPlayerDiplomaticTauntsSend |
| Called by | ptr@0x470b60 |
| Data | computer_players.json#tables.build_up_lists; computer_players.json#tables.minister_weight_lists |
| Tests | T3-0x411f14-01 |

## What it does

Techademus's turn (spec F33.16 .363763): drops departed enemies, sets the minister slots from his weight list 0x470ae0, sends all workers home, places extra defenses (skill level 2 or more) and runs the opening script; when the opening script returns 0 it also razes empty territories (skill level 2 or more), picks the build-up list (the one-step list, else 0x470aa0, or, when he knows Disruptor Beams or Assault Armor, a war declaration on the pick of 0x411459 and the list 0x470acc), applies the research-list override for this turn, runs building ownership, the minister scores, black-market trading on a 1 in 10 roll, the allocator at 100%, the unit upkeep out of the pool's credits, Labor's staffing of culture, art and food bars (plus his extra research mask), the build-up script, the minister orders, Labor's worker sharing, the follow-up, the last staffing and the labs shut-down. Every turn then ends with the grants cut to requests, colonists to small territories, unit missions, one attack per enemy, diplomatic taunts at 40 and the research list put back.

## How it is used

Reached through the per-turn pointer of the personality table's fourth record (0x470b60; records 0x470b10 + 0x18 x (type - 3), type 6 Techademus; the setup pointer beside it, 0x470b5c, is TechademusSetup 0x411ea8). Draw order within a turn, in call order: the opening script ComputerPlayerOpeningScriptRun 0x417800 (its Skirineen deals' map redraws, then, while the script goes on, the task-force actions of 0x41d000, as its file says); the razing 0x414a20 (one first-generator draw per empty territory that its strength test does not settle); the war declaration 0x41447d (one draw, only when the declaration is accepted); the minister scores, phase 0 (only WarMinisterScore 0x41b97b draws, through 0x41b6aa and then 0x41b376; the other ministers' score steps draw nothing); this routine's own draw at 0x411ff6 (mod 10); the allocator 0x412aa2 (no draw, its callees included); the build-up script runner 0x4163b4 (no draw); the orders and follow-up phases 1 and 2 (only the War follow-up 0x41bbb3 in phase 2 draws, through the task-force actions of 0x41d000, in the order the files of 0x41d000 and 0x41ef29 give; the other ministers' steps draw nothing); the unit missions 0x413ee2 (draws per unit); the diplomatic taunts 0x4155b6 (one draw, then more in its loops). The other callees draw none.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x411f14-0x411f19
i32 player = argument 1     # player number, slot 0 to 6 ; 0x411f1a
u32 saved_research_list = u32[0x4b5218 + player * 4] research_list     # kept for the opening-script path ; 0x411f1d
ComputerPlayerEnemyDropDeparted 0x41452b(player)             ; 0x411f24-0x411f25
ComputerPlayerMinisterSlotsSet 0x412de5(player, 0x470ae0, 0)     # Techademus's minister weight list: Defense 15, War 15, Government 10, Commerce 15, Technology 25, Labor 20 ; 0x411f2a-0x411f32
ComputerPlayerAllWorkersHomeInColony 0x416c0d(player, 0x4b4d60)     # the colony's territory list ring ; 0x411f37-0x411f3d
if i32[0x47fb58] computer_skill_level >= 2 (signed)          ; 0x411f42-0x411f49
    ComputerPlayerExtraDefensesPlace 0x413bae(player)        ; 0x411f4b-0x411f4c
end
u32 opening_script_running = ComputerPlayerOpeningScriptRun 0x417800(player) ; 0x411f51-0x411f52
if opening_script_running == 0     # else the turn goes straight to the grants cut below ; 0x411f57-0x411f59
    if i32[0x47fb58] computer_skill_level >= 2 (signed)      ; 0x411f5f-0x411f66
        ComputerPlayerEmptyTerritoriesRaze 0x414a20(player, 0x4b4d60) ; 0x411f68-0x411f6e
    end
    ptr build_up_list = ComputerPlayerBuildUpOneStepScriptChoose 0x41483c(player)     # 0x470cdc or 0 ; 0x411f73-0x411f79
    if build_up_list == 0                                    ; 0x411f7b-0x411f7d
        build_up_list = 0x470aa0     # Techademus's peace list ; 0x411f7f
        u32 player_bit = 1 << player     # player is 0 to 6 ; 0x411f84-0x411f8b
        i32 disruptor_beams_known_by = sx16(i16[0x498fcc])     # technology 25 Disruptor Beams, known-by-player bits ; 0x411f8d
        i32 assault_armor_known_by = sx16(i16[0x49906c])     # technology 29 Assault Armor, known-by-player bits; read only when the first test fails ; 0x411f98-0x411fa1
        if (player_bit & disruptor_beams_known_by) != 0 or (player_bit & assault_armor_known_by) != 0 ; 0x411f94-0x411f96, 0x411fa8-0x411faa
            i32 target = ComputerPlayerWarTargetChoose 0x411459(player, 0x4b4d60)     # 0 when no neighbor qualifies ; 0x411fac-0x411fb2
            ComputerPlayerWarDeclare 0x41447d(player, target)     # result not used ; 0x411fb7-0x411fb9
            build_up_list = 0x470acc     # Techademus's war list (no end entry of its own) ; 0x411fbe
        end
    end
    saved_research_list = u32[0x4b5218 + player * 4] research_list ; 0x411fc3
    u32[0x4b5218 + player * 4] research_list = ComputerPlayerSeaTransportResearchListOverride 0x415084(player) ; 0x411fca-0x411fd0
    if u32[0x4b5218 + player * 4] research_list == 0         ; 0x411fd7-0x411fdf
        u32[0x4b5218 + player * 4] research_list = saved_research_list     # no override: the personality's list ; 0x411fe1
    end
    ComputerPlayerBuildingsWithoutMinisterAssign 0x413b08(player) ; 0x411fe8-0x411fe9
    ComputerPlayerMinistersPhaseRun 0x412eef(player, 0)     # scores ; 0x411fee-0x411ff1
    u32 roll = FirstGeneratorNext 0x440696()                 ; 0x411ff6
    if roll % 10 == 0     # unsigned remainder; a 1 in 10 roll ; 0x411ffb-0x412006
        ComputerPlayerBlackMarketTrade 0x415cb8(player)      ; 0x412008-0x412009
    end
    ComputerPlayerBudgetAllocate 0x412aa2(player, 100)       ; 0x41200e-0x412011
    i32 upkeep = UnitUpkeepOfPlayer 0x43f9c8(player)         ; 0x412016-0x412017
    i32[0x4b51c4] pool_credits = i32[0x4b51c4] pool_credits - upkeep     # shared budget pool, entry 0 credits ; 0x41201c
    ptr labor_slot = 0x4ed714 + player * 0x25e     # player record 0x4ed50c + 0x25e x player, + 0x208: minister slot 5 (Labor) ; 0x41202e-0x412034
    ComputerPlayerMinisterWorkersPlace 0x4170ea(player, labor_slot, 0x4b4d60, 0x1180, 0)     # culture, art and food bars; no credits ; 0x412022-0x412029, 0x41203a-0x41203c
    ComputerPlayerBuildUpScriptRun 0x4163b4(player, build_up_list) ; 0x412041-0x412043
    ComputerPlayerMinistersPhaseRun 0x412eef(player, 1)     # orders ; 0x412048-0x41204b
    LaborMinisterFreeWorkersShareOut 0x416fcd(player, 0x4b4d60) ; 0x412050-0x412056
    ComputerPlayerMinistersPhaseRun 0x412eef(player, 2)     # follow-up ; 0x41205b-0x41205e
    ComputerPlayerLastStaffingRun 0x416b34(player)           ; 0x412063-0x412064
    ComputerPlayerResearchBuildingsShutDown 0x419d6a(player) ; 0x412069-0x41206a
end
ComputerPlayerGrantsCutToRequests 0x412ea9(player)           ; 0x41206f-0x412070
ComputerPlayerColonistsToSmallTerritoriesMove 0x414949(0x4b4d60) ; 0x412075-0x41207a
ComputerPlayerUnitMissionsAssign 0x413ee2(player)            ; 0x41207f-0x412080
ComputerPlayerEnemyAttackTaskForcesUpdate 0x41cd5f(player)   ; 0x412085-0x412086
ComputerPlayerDiplomaticTauntsSend 0x4155b6(player, 40)      ; 0x41208b-0x41208e
u32[0x4b5218 + player * 4] research_list = saved_research_list     # the override lasts this turn only ; 0x412093
frame pop edi; pop esi; pop ebx; pop ebp; ret 4              ; 0x41209a-0x41209e
```
