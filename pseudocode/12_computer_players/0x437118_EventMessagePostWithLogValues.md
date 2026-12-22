# 0x437118 EventMessagePostWithLogValues
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x437118 |
| Name | EventMessagePostWithLogValues |
| Range | 0x437118-0x4371aa 146 sha256:0400ae3b177db3699aa7f3efda7bb9f92745b8756afd97c93a001aac2cb09379 |
| System | 12 |
| File | 12_computer_players/0x437118_EventMessagePostWithLogValues.md |
| Status | written |
| Build order | 7 |
| Tracker | 1171 |
| Rules | F33.16 |
| Arguments | stdcall ret 0x20; player:i32@[ebp+8] (the colony the message is posted to); message:i32@[ebp+0xc] (event message number); text_1:u32@[ebp+0x10] (first text argument of the message); text_2:u32@[ebp+0x14] (second text argument); text_3:u32@[ebp+0x18] (third text argument); text_4:u32@[ebp+0x1c] (fourth text argument); value_1:u32@[ebp+0x20] (log entry + 8; for most messages the other colony involved, s); value_2:u32@[ebp+0x24] (log entry + 0xc; for most messages the territory number, t) |
| Returns | none |
| Reads | 0x4dd920:u32 local player; 0x47fab8:u32 host player; 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c); 0x470b24:ptr personality table 0x470b10 + 0x14 message reaction routine (24-byte records, by player type - 3) |
| Writes | 0x571dc0:u32 message log entry + 8 value 1 (16-byte entries from 0x571db8, entry given by 0x437021); 0x571dc4:u32 message log entry + 0xc value 2; the message log through 0x437021 |
| Random | none |
| Calls | 0x437021 EventMessagePost; indirect@0x4371a2 |
| Called by | 0x42c88a BattleTicksRunAndAfterEffectsApply; 0x43f847 PopulationGrowthOfAllTerritories; 0x43fb62 EatFoodInAllTerritories; 0x43fc2b UseEnergyInAllTerritories; 0x4401ae RiotsAndDefectionsInTerritory; 0x441aea ArtifactFind; 0x443536 ShipmentLogMessagesPost; 0x447f22 EventHandlerPlague; 0x44df27 ResearchProgressOfPlayerAdvance; 0x451365 MissionPassResultsApply; 0x4532b2 ColonyEliminationWithMessage; 0x453338 VictoryCityCenterCheck |
| Data | computer_players.json#tables.personalities; computer_players.json#tables.message_reactions |
| Tests |  |

## What it does

Posts an event message with two extra values. For the local player it posts the message through 0x437021 and, when it was logged, stores the two values in the new log entry (+ 8 and + 0xc). For any other player, only on the host and only when that player is a computer (type 3 or more), it calls the computer's message reaction routine (personality table + 0x14: Psycho Psusie 0x415138, the other four 0x4153dd) with the player, the message number, its four text arguments and the two values; otherwise nothing happens.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi              ; 0x437118-0x43711c
i32 player_number = argument 1     # the colony the message is posted to ; 0x43711d
if player_number == u32[0x4dd920]     # 0x4dd920 local player: the message goes into the local message log ; 0x437120-0x437126
    i32 log_index = EventMessagePost 0x437021(player_number, argument 2, argument 3, argument 4, argument 5, argument 6)     # post message number argument 2 with its four text arguments; -1 when it was not logged ; 0x437128-0x437138, 0x43713d
    if log_index != -1                                           ; 0x43713f-0x437142
        u32[0x571dc0 + log_index * 16] = argument 7     # 0x571dc0 message log entry + 8 value 1 (entries of 16 bytes from 0x571db8); shift left 4 ; 0x437144-0x43714c
        u32[0x571dc4 + log_index * 16] = argument 8     # 0x571dc4 message log entry + 0xc value 2; then on to the return ; 0x437152-0x43715e
    end
else
    if u32[0x4dd920] == u32[0x47fab8]     # only the host runs the computer players; 0x47fab8 host player ; 0x437160-0x43716b
        i32 handler_index = sx8(i8[0x4ed50d + player_number * 0x25e]) - 3     # 0x4ed50d player records + 1 player type (signed multiply by 0x12f, then x 2); computer types are 3 and up ; 0x43716d-0x43717b
        if handler_index >= 0 (signed)     # a computer colony; no upper bound is checked ; 0x43717e-0x437180
            ptr reaction = u32[0x470b24 + handler_index * 24]     # 0x470b24 personality table 0x470b10 (24-byte entries) + 0x14: the message reaction routine ; 0x437198-0x43719b
            call through reaction(player_number, argument 2, argument 3, argument 4, argument 5, argument 6, argument 7, argument 8)     # Psycho Psusie 0x415138, the other four 0x4153dd; its result is not used ; 0x437182-0x437197, 0x4371a2
        end
    end
end
frame pop esi; pop ebx; pop ebp; ret 0x20                       ; 0x4371a4-0x4371a7
```
