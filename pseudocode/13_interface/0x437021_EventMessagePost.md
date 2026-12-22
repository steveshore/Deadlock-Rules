# 0x437021 EventMessagePost
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x437021 |
| Name | EventMessagePost |
| Range | 0x437021-0x437118 247 sha256:633018d25dc3dfc0458098e8d2df332fae520480267b4f1a48ad77822ad2c065 |
| System | 13 |
| File | 13_interface/0x437021_EventMessagePost.md |
| Status | written |
| Build order | 6 |
| Tracker | 1170 |
| Rules | Appendix: Event messages |
| Arguments | stdcall ret 0x18; player:i32@[ebp+8] (the colony the message is posted to); message:i32@[ebp+0xc] (event message number); text_1:u32@[ebp+0x10] (first text argument of the message); text_2:u32@[ebp+0x14] (second text argument); text_3:u32@[ebp+0x18] (third text argument); text_4:u32@[ebp+0x1c] (fourth text argument) |
| Returns | i32@eax the index of the new message log entry (from 0x436f73) when the message was logged for the local player; -1 when it was not logged (category switch 0, full log with a logged message of higher priority, or any other player) |
| Reads | 0x4dd920:u32 local player; 0x47fab8:u32 host player; 0x47a8a0:i16 event message table + 0 priority (18-byte records from 0x47a8a0, record i = message i); 0x47a8a8:i16 event message table + 8 category (-1 always logged); 0x47a8ae:ptr event message table + 0xe message text (format); 0x47fafc:u32 Message Viewing Options switches (16, one per category; 0 ignore); 0x5720d8:i32 message log count (50 = full); 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c); 0x470b24:ptr personality table 0x470b10 + 0x14 message reaction routine (24-byte records, by player type - 3) |
| Writes | local text buffer (0x400 bytes on the stack) by sprintf 0x461e8c; through the callees: the message log 0x571db8 (16-byte entries), its count 0x5720d8 and text area 0x4d1ed4 (0x436f73, 0x436e83); a computer colony's state through its message reaction routine |
| Random | none |
| Calls | 0x436440 EventMessageIndexFindByNumber; 0x436e83 EventLogHighestPriorityEntryDiscard; 0x461e8c; 0x45f3e4; 0x436f73 EventLogEntryAdd; indirect@0x43710b |
| Called by | 0x42306f TerritoryShrineAndArtifactCheck; 0x4232da TerritoryCleanUpAfterBattle; 0x42351d TerritoryUnitPlacementCheck; 0x429329 BuildingStart; 0x4298d5 UnitQueueBuildUnits; 0x42a312 TerritoryProductionBarsApply; 0x42c88a BattleTicksRunAndAfterEffectsApply; 0x42f3cd TerritoryMainBattleSetUpAndRun; 0x437118 EventMessagePostWithLogValues; 0x43f65c ColonistMoveCheckAndApply; 0x43fa10 UnitUpkeepPay; 0x440045 RiotEffectsOnTerritory; 0x4401ae RiotsAndDefectionsInTerritory; 0x44269b StartOfTurnMessagesPost; 0x44346c ShipmentLogAdd; 0x447f22 EventHandlerPlague; 0x44800e EventHandlerHappyColonists; 0x4480bf EventHandlerNewBonus; 0x44813d EventHandlerNoBonus; 0x4481bb EventHandlerNativeJoin; 0x448271 EventHandlerEarthquake; 0x4483ab EventHandlerNoSatellite; 0x448417 EventHandlerCropPlague; 0x448560 SkirineenScandalRoll; 0x451067 UnitExperienceGain; 0x4511dc SpyCaughtRollAndRemove; 0x451365 MissionPassResultsApply; 0x4532b2 ColonyEliminationWithMessage; 0x453338 VictoryCityCenterCheck |
| Data | events.json#tables.event_messages; setup.json#tables.message_switches; computer_players.json#tables.personalities; computer_players.json#tables.message_reactions |
| Tests |  |

## What it does

Posts an event message. For the local player: unless the message's category switch is 0 (ignore; category -1 is always logged), and unless the log holds 50 messages and 0x436e83 finds no room by priority, the message text is formatted with the four text arguments and added to the log (0x436f73), whose entry index is returned. For any other player, only on the host and only when that player is a computer (type 3 or more), the computer's message reaction routine (personality table + 0x14) gets the player, the message number, the four text arguments and two zeros; the result is then -1.

## How it is used

The common poster of every event message that needs no log values; EventMessagePostWithLogValues 0x437118 calls it for the local player and adds its two values to the entry it returns. Draw order: the routine draws nothing itself; the reaction of a computer colony, called on the host only (indirect call at 0x43710b through the pointer at 0x470b24 + 0x18 x (type - 3): 0x415138 for Psycho Psusie, 0x4153dd, which ends by calling 0x415138, for the other four), draws from the first generator only for some message numbers: 0x4153dd itself at 0x415457 for 14, 16, 19, 21, 32, 33 and 38, followed by 0x41447d's draw when war is declared, and at 0x41555b for 31 and 34; 0x415138 at 0x415369, then 0x4153a3 when that roll passes, for 3, 8, 12, 14, 16, 19, 21, 22, 31, 32, 33, 37, 43, 44, 53, 54, 61, 63, 64, 84 and 88; the conditions are in those two files. Every other message draws nothing. No call site posts 12, 37 or 88, and 53 and 54 are posted to the local player only.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x400; push ebx; push esi     ; 0x437021-0x43702b
i32 message_number = argument 2     # event message number, 1 to 97 ; 0x43702c
i32 player = argument 1     # the colony the message is posted to ; 0x43702f
if player == u32[0x4dd920]     # 0x4dd920 local player: the message goes into the local message log ; 0x437032-0x437038
    i32 record = EventMessageIndexFindByNumber 0x436440(message_number)     # record index in the event message table 0x47a8a0 (record i holds message i; 0 when not found) ; 0x43703e-0x437044
    i32 category = sx16(i16[0x47a8a8 + record * 18])     # 0x47a8a8 event message table + 8 category (18-byte records from 0x47a8a0); -1 always logged ; 0x437046-0x437049
    if category != -1                                          ; 0x437051-0x437054
        if u32[0x47fafc + category * 4] == 0     # 0x47fafc Message Viewing Options switch of the category: 0 ignore ; 0x437056-0x43705e
            return -1     # not logged (joins the return at 0x43710d) ; 0x437056-0x43705e
        end
    end
    if i32[0x5720d8] >= 50 (signed)     # 0x5720d8 message log count: the log is full ; 0x437064-0x43706b
        if EventLogHighestPriorityEntryDiscard 0x436e83(sx16(i16[0x47a8a0 + record * 18])) == 0     # make room by priority (0x47a8a0 event message table + 0 priority); 0: a logged message has a higher priority ; 0x43706d-0x437080
            return -1     # not logged                         ; 0x437082-0x437085
        end
    end
    ptr text = address of local_0x400     # 1,024-byte text buffer on the stack ; 0x4370a0
    call 0x461e8c(text, u32[0x47a8ae + record * 18], argument 3, argument 4, argument 5, argument 6)     # sprintf (cdecl) with the message's format (0x47a8ae event message table + 0xe text pointer) and the four text arguments; no length limit ; 0x43708a-0x437099, 0x4370a6-0x4370ac
    i32 length = call 0x45f3e4(text)     # strlen (cdecl)      ; 0x4370af-0x4370bb
    return EventLogEntryAdd 0x436f73(text, message_number, length)     # log add: the index of the new log entry ; 0x4370bc-0x4370ca
else
    if u32[0x4dd920] == u32[0x47fab8]     # only the host runs the computer players; 0x47fab8 host player ; 0x4370cc-0x4370d8
        i32 handler_index = sx8(i8[0x4ed50d + player * 0x25e]) - 3     # 0x4ed50d player records + 1 player type (signed multiply by 0x12f, then x 2); computer types are 3 and up ; 0x4370da-0x4370e8
        if handler_index >= 0 (signed)     # a computer colony; no upper bound is checked ; 0x4370eb-0x4370ed
            ptr reaction = u32[0x470b24 + handler_index * 24]     # 0x470b24 personality table 0x470b10 (24-byte entries) + 0x14: the message reaction routine ; 0x437101-0x437104
            call through reaction(player, message_number, argument 3, argument 4, argument 5, argument 6, 0, 0)     # Psycho Psusie 0x415138, the other four 0x4153dd; its result is not used ; 0x4370ef-0x437100, 0x43710b
        end
    end
end
return -1     # not logged                                     ; 0x43710d
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x18        ; 0x437110-0x437115
```
