# 0x44269b StartOfTurnMessagesPost
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44269b |
| Name | StartOfTurnMessagesPost |
| Range | 0x44269b-0x44275c 193 sha256:6a7cc9356d5ca3dc2f1fa430078d580b21cf40d29ffc43383a4f0a86e15e5885 |
| System | 2 |
| File | 02_turn_flow/0x44269b_StartOfTurnMessagesPost.md |
| Status | written |
| Build order | 7 |
| Tracker | 1417;191 |
| Rules | F23.2 |
| Arguments | none |
| Returns | none |
| Reads | 0x4a16c4:u32 pointer to the battle reports text; 0x47fa78:u32 local player record; 0x4f241e+0x0:text territory name, territory records of 0x6ce bytes; 0x47fb68:i16 territory count; 0x47fe53:text empty (end of USER32); 0x4dd920:u32 local player; 0x47fb78:u32 Auto End timer on; 0x4f2aec:territory 1 record, held in a register and never read |
| Writes | 0x4e11a8:text message buffer |
| Random | none |
| Calls | 0x461e8c; 0x42f6c7 BattleRecordOfTerritoryWatchableByPlayer; 0x45f37c; 0x437021 EventMessagePost; 0x43722d EventMessageLogHasMessageToShow |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

Posts the local player's two start-of-turn messages (spec F23.2 .197021).

1. **Battle reports (message 30).** It copies the text "We have urgent reports for you from the following battles:" followed by three line breaks (string slot 0x4a16c4) into the message buffer at 0x4e11a8. Then, for every territory from 1 to the territory count (u16 0x47fb68), it asks 0x42f6c7 whether one of this turn's battle records (F23.3, F37.9) is in that territory with the local player as attacker, defender or one of the players marked in the record's player bits. For each one it appends the territory's name (territory record + 0). After each name it appends the text at 0x47fe53. That text is empty: it is the closing zero byte of "USER32" (0x47fe4d), so nothing is added and the names follow each other with no space, comma or line break between them. When at least one territory was added, message 30 is posted to the local player with the buffer as its text.
2. **New orders (message 69).** When the Auto End timer is off (u32 0x47fb78 = 0) and no logged message will be shown (0x43722d returns 0), message 69 ("Please give us your new orders") is posted to the local player.

Territory records start at 0x4f241e and are 0x6ce (1,742) bytes long. Territory 0 is never looked at.

## How it is used

The turn loop calls it at step "0.2" (0x4431c0) when the turn number is above 1, after the random events. Both messages go through the event-message poster 0x437021, which logs only the local player's messages (when their category is not switched off); the turn's message dialog shows them later.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi, edi                ; 0x44269b-0x4426a0
call 0x461e8c(0x4e11a8, u32[0x4a16c4])      # sprintf(message_buffer, "We have urgent reports for you from the following battles:" + 3 line breaks) (cdecl) ; 0x4426a1-0x4426b1
i32 battles = 0                                                 ; 0x4426b4
i32 territory = 1                                               ; 0x4426b6
ptr territory_record = 0x4f2aec   # territory 1; kept in step with territory but never read ; 0x4426bb
go to loop_test                                                 ; 0x4426c0
loop: i32 local_number = sx8(i8[u32[0x47fa78]])   # u32[0x47fa78] local_player_record; byte + 0 is the player's slot number ; 0x4426c2-0x4426c7
if 0x42f6c7(territory, local_number) != 0   # this turn's first battle record in the territory with the player as attacker, defender or joiner; 0 = none (stdcall) ; 0x4426ca-0x4426d3
    call 0x45f37c(0x4e11a8, 0x4f241e + territory * 0x6ce)   # strcat(message_buffer, territory name) (cdecl) ; 0x4426d5-0x4426ec
    call 0x45f37c(0x4e11a8, 0x47fe53)       # strcat(message_buffer, ""): the empty text at the end of "USER32", so no separator ; 0x4426ef-0x4426fe
    battles = battles + 1                                       ; 0x442701
end
territory = territory + 1                                       ; 0x442702
territory_record = territory_record + 0x6ce                     ; 0x442703
loop_test: if territory <= sx16(i16[0x47fb68]) territory_count (signed), go to loop ; 0x442709-0x442712
if battles != 0                                                 ; 0x442714-0x442716
    EventMessagePost 0x437021(u32[0x4dd920] local_player, 0x1e, 0x4e11a8, 0, 0, 0)  # post message 30 with the buffer as its text ; 0x442718-0x44272b
end
if u32[0x47fb78] auto_end_timer_on == 0                         ; 0x442730-0x442737
    if 0x43722d() == 0            # no logged message will be shown ; 0x442739-0x442740
        EventMessagePost 0x437021(u32[0x4dd920] local_player, 0x45, 0, 0, 0, 0)     # post message 69 ; 0x442742-0x442752
    end
end
frame pop edi, esi, ebx; pop ebp; ret                           ; 0x442757-0x44275b
```
