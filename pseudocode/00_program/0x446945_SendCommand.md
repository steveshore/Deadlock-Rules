# 0x446945 SendCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446945 |
| Name | SendCommand |
| Range | 0x446945-0x4469f6 177 sha256:99a5c99e468d8fcc5cf74528e98e6bcba19919cab8586b25ccd2fef96d0eabd5 |
| System | 0 |
| File | 00_program/0x446945_SendCommand.md |
| Status | written |
| Build order | 22 |
| Tracker | 1561 |
| Rules | Appendix |
| Arguments | stdcall ret 0x14; player:u32@[ebp+8] (the player the command is about: capsule + 0x10 as its lower 16 bits; its player type decides the wait); command_type:u8@[ebp+0xc] (the command number, capsule + 3); first_word:u16@[ebp+0x10]; second_word:u16@[ebp+0x14]; third_word:u16@[ebp+0x18] (the command's three values, capsule + 0x12, + 0x14, + 0x16; only their low 16 bits are sent) |
| Returns | none (eax is left as 0x445300 or the last callee left it; no caller reads it) |
| Reads | 0x4dd928:u32 network game flag; 0x4dd918:u32 quit flag; 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c, by the player argument); 0x574964:ptr network library IsNetQueueEmpty; 0x574930:ptr network library ComService; 0x4dd920:u32 local player; 0x4ed510:u8 player records + 4 network number of the slot (low byte, the local player's record); 0x47fab4:u8 session of this game; 0x48054d:text 'Broadcast' (passed to 0x445300, not read) |
| Writes | a 0x54-byte capsule on the stack: + 0 (u8 session), + 1 (u8 network number of the local player's slot), + 2 (u8 0xfe, every machine), + 3 (u8 command type), + 8 (u32 size 0x52), + 0x10 (u16 player), + 0x12, + 0x14, + 0x16 (u16 the three values); the other bytes up to + 0x51 are sent as the stack holds them; the capsule is sent through 0x445300; what the message pump 0x4411b8, ComService and 0x446b9e change while it waits |
| Random | none |
| Calls | 0x4411b8 WaitLoopMessagePump; indirect@0x446970; 0x446b9e NetworkCapsuleQueueApplyNext; indirect@0x44698e; 0x445300 NetworkCapsuleSend |
| Called by | 0x410651 NetworkLoadSavedGamePickSendAndLoad; 0x410a84 SendNetworkLoadPlayerSlotClaim; 0x4423ce NetworkSynchronizationWaitLoop; 0x44535b; 0x4453e2 SendTakeBackEndTurn; 0x44552e SendColonyLeavesGame; 0x4455d8 SendDiplomacyClipMessage; 0x4456e2 SendUnitMove; 0x44575c SendUnitDisband; 0x4457ff SendBuildingStart; 0x44587e SendBuildingDemolish; 0x44597f SendMoveOneWorkerBetweenBuildings; 0x4459e0 SendAllWorkersHome; 0x445a88 SendPutIdleColonistsToWork; 0x445b6b SendQueueUnit; 0x445c07 SendRemoveUnitFromQueue; 0x445cb7 SendBuildingBarShares; 0x445d30 SendBuildingSettings; 0x445dd5 SendMoveColonistsBetweenTerritories; 0x445e48 SendResearchChoice; 0x445e95 SendColonyTaxLevel; 0x445ed8 SendTerritoryTaxAdjustment; 0x445f7b SendMoveResourcesByHand; 0x44604e SendResourceSale; 0x4460ba SendSaleOfferAnswer; 0x4461a4 SendSaleOffer; 0x446234 SendSkirineenResourceTrade; 0x44628f SendSkirineenMercenaryPurchase; 0x4462e1 SendSkirineenTechnologyPurchase; 0x44632e SendSkirineenInformationPurchase; 0x4463e1 SendUnitOrdersAndName; 0x4464b1 SendEndTurn; 0x44681e SendLandingHomeTerritory; 0x44685c SendRaceChoice; 0x446924 SendDiplomaticNotice; 0x446cdc SendNewGameMasterReady; 0x446d05 SendNewGameMasterAnnouncement; 0x446dd6 NetworkSessionDropPlayer |
| Data | none |
| Tests |  |

## What it does

In a network game only (0x4dd928), sends a command of up to three 16-bit values to every machine: while the player the command is about is a computer player (type 3 or more) it waits for the network library's send queue to empty, running the message pump 0x4411b8, ComService and one received capsule 0x446b9e each pass and giving up without sending if the program is closing (0x4dd918); then it builds a 0x52-byte capsule with the session, the local slot's network number, the command type, the player and the three 16-bit values and sends it with 0x445300.

## How it is used

The sender of every command without a text (the locked Send... routines, the diplomacy senders 0x4455d8 and 0x446924, the network routines); SendCommandWithText 0x4469f6 is its pair for commands with a text. The calling sender applies the command on its own machine itself, before or after this call (spec .117639). Draw order: it draws nothing itself; the only way it reaches a random draw is NetworkCapsuleQueueApplyNext 0x446b9e in the wait loop of the command sender, which applies one received capsule per pass through the command receiver 0x44717a, so the draws are those of whatever received command is applied there (see the Random and How it is used cells of the Receive... routines), in the order the capsules arrived.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x54 (room for one 0x54-byte capsule at local_0x54); push ebx ; 0x446945-0x44694b
u32 player = argument 1     # the player the command is about (capsule + 0x10; its type decides the wait) ; 0x44694c
if u32[0x4dd928] network_game_flag == 0     # nothing is sent outside a network game ; 0x44694f-0x446956
    return     # to 0x4469ef                                     ; 0x446956
# the loop is tested first: the jump at 0x44695c goes straight to the test
while sx8(i8[0x4ed50d + player * 0x25e]) >= 3 (signed) and (i32 queue_empty = call through u32[0x574964] IsNetQueueEmpty()) == 0     # player records + 1 player type: for a computer player (type 3 or more) it waits until the network library's send queue is empty; a human (or unclaimed or empty) player's command is sent at once (jl 0x446998 at 0x44698c) ; 0x44695c, 0x44697b-0x446996
{
    if u32[0x4dd918] quit_flag != 0     # the program is closing: nothing is sent ; 0x44695e-0x446965
        return     # to 0x4469ef                                 ; 0x446965
    WaitLoopMessagePump 0x4411b8()     # the message pump: handles the window messages waiting ; 0x44696b
    call through u32[0x574930] ComService()     # network library service routine ; 0x446970
    NetworkCapsuleQueueApplyNext 0x446b9e()     # applies one received capsule, if any ; 0x446976
}
# build the capsule: u8 capsule[0x54] at local_0x54 (bytes + 4 to + 7, + 0xc to + 0xf and + 0x18 to + 0x51 are left as the stack holds them and are sent so)
u8 capsule[1] = u8[0x4ed510 + u32[0x4dd920] local_player * 0x25e]     # player records + 4: the network number of the local player's slot (low byte) ; 0x446998-0x4469a9
u8 capsule[2] = 0xfe     # to every machine                       ; 0x4469ac
u8 capsule[0] = u8[0x47fab4] session_of_this_game                 ; 0x4469b0-0x4469b5
u32 capsule[8] = 0x52     # capsule size in bytes                 ; 0x4469b8
u8 capsule[3] = u8 argument 2 command_type                        ; 0x4469bf-0x4469c2
u16 capsule[0x10] = trunc16(player)                               ; 0x4469c5
u16 capsule[0x12] = u16 argument 3 first_word                     ; 0x4469c9-0x4469cd
u16 capsule[0x14] = u16 argument 4 second_word                    ; 0x4469d1-0x4469d5
u16 capsule[0x16] = u16 argument 5 third_word                     ; 0x4469d9-0x4469dd
NetworkCapsuleSend 0x445300(0x48054d 'Broadcast', address of capsule)     # sends the capsule to every machine; the label is not read ; 0x4469e1-0x4469ea
frame pop ebx; mov esp, ebp; pop ebp; ret 0x14     # eax is left as 0x445300 or the last callee left it; no caller reads it ; 0x4469ef-0x4469f3
```
