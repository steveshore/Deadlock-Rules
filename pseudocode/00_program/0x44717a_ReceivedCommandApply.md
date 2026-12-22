# 0x44717a ReceivedCommandApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44717a |
| Name | ReceivedCommandApply |
| Range | 0x44717a-0x447548 974 sha256:ed087b1b8de960d6697426fbe266a1c8ed749f41b2a3ddd49df978752294a09e |
| System | 0 |
| File | 00_program/0x44717a_ReceivedCommandApply.md |
| Status | written |
| Build order | 22 |
| Tracker | 1579 |
| Rules | Appendix + T8 |
| Arguments | stdcall ret 4; capsule:ptr@[ebp+8] (one received 0x52-byte capsule from the incoming ring: + 0 session, + 1 network number, + 2 address byte, + 3 command type, + 8 size, + 0x10 the command's player 16-bit value, the command's own fields from + 0x12) |
| Returns | none (eax is left as the last call left it; the caller 0x446b9e does not read it) |
| Reads | capsule + 3 (u8 command type), + 0x10 (u16 player, zero-extended), the whole 0x52 bytes (copied for the resend); 0x47fabc:u32 TEN mode; 0x4dd928:u32 network game flag; 0x47fab0:u32 connection kind (-1 no network); 0x47fab8:u32 host player; 0x4dd920:u32 local player; 0x47fab4:u8 session of this game; 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c, slots 0 to 6); 0x4ed510:u8 player records + 4 network number of the slot (low byte) |
| Writes | none itself (the resend copy is a local buffer); what the receiver of the command type changes |
| Random | none |
| Calls | 0x430287 DebugLogMessageWrite; 0x45f2dc; 0x445300 NetworkCapsuleSend; 0x4464f7 ReceivePlayerJoin; 0x44653c ReceiveGameSetup; 0x445511 ReceiveColonyLeavesGame; 0x44554e ReceiveSessionDisconnected; 0x4455ad ReceiveDiplomacyClipMessage; 0x4455f2 ReceiveCustomChatText; 0x4468ef ReceiveDiplomaticNotice; 0x446356 ReceiveUnitOrderField; 0x4463b1 ReceiveUnitName; 0x44562e ReceiveUnitMove; 0x44572c ReceiveUnitDisband; 0x445782 ReceiveBuildingStart; 0x445841 ReceiveBuildingDemolish; 0x445af8 ReceiveQueueUnit; 0x445bb1 ReceiveRemoveUnitFromQueue; 0x445c3f ReceiveBuildingBarShares; 0x445cf5 ReceiveBuildingSettings; 0x4459c0 ReceiveAllWorkersHome; 0x4458c0 ReceiveMoveOneWorkerBetweenBuildings; 0x445d69 ReceiveMoveColonistsBetweenTerritories; 0x445a07 ReceivePutIdleColonistsToWork; 0x445e2f ReceiveResearchChoice; 0x445e6d ReceiveColonyTaxLevel; 0x445eba ReceiveTerritoryTaxAdjustment; 0x445f02 ReceiveMoveResourcesByHand; 0x4460d7 ReceiveSaleOffer; 0x4460a1 ReceiveSaleOfferAnswer; 0x445fd6 ReceiveResourceSale; 0x446203 ReceiveSkirineenResourceTrade; 0x446265 ReceiveSkirineenMercenaryPurchase; 0x4462bc ReceiveSkirineenTechnologyPurchase; 0x446309 ReceiveSkirineenInformationPurchase; 0x446843 ReceiveLandingHomeTerritory; 0x4468d6 ReceiveRaceChoice; 0x446463 ReceiveEndTurn; 0x44664d ReceiveSynchronizationAcknowledgment; 0x446667 ReceiveSynchronizationRandomNumberCheck; 0x446cf4 ReceiveNewGameMasterAnnouncement; 0x446d1d ReceiveNewGameMasterAnswer; 0x446ccb ReceiveNewGameMasterReady; 0x44533e ReceiveEndTurnOfAllPlayers; 0x4453c9 ReceiveTakeBackEndTurn; 0x410886 ReceiveNetworkSaveTransferStart; 0x410938 ReceiveNetworkSaveBlock; 0x410a20 ReceiveNetworkSaveTransferEnd; 0x41099f ReceiveNetworkSaveChunkEnd; 0x410a70 ReceiveNetworkLoadPlayerSlotClaim |
| Called by | 0x446b9e NetworkCapsuleQueueApplyNext |
| Data | strings.json#tables.code_literals |
| Tests |  |

## What it does

Applies one received command. First, on the host of a network game without TEN (0x47fabc 0, 0x4dd928 set, 0x47fab0 not -1, host 0x47fab8 = local player 0x4dd920), every command but types 9 and 12 is passed on to every machine: a command whose player 16-bit value (+ 0x10) is 7 or more only writes 'Illegal capsule in DispatchNetMessage' to DEBUG.TXT (0x430287) and is not applied; any other is copied, given this game's session (0x47fab4) in byte 0, the network number of its player's slot (player + 4) in byte 1, 0xfe in byte 2 and size 0x52 at + 8, and sent with 0x445300 ('Resend'). Then types 9 (ReceivePlayerJoin 0x4464f7) and 12 (ReceiveGameSetup 0x44653c) are applied whatever the player 16-bit value; every other type is ignored when its player 16-bit value is not 0 to 6, is the local player, or, on the host, is a colony of player type 3 or more (a computer colony), and else goes through the jump table 0x447296 to its receiver: 2, 3, 13 to 27, 29 to 34, 37 to 44 and 46 to 59 each have one (14, 15 and 16 go to 0x4455ad, 0x4455f2 and 0x4468ef); types 0, 1, 4 to 8, 10, 11, 28, 35, 36, 45 and every type above 59 (the byte is compared unsigned) do nothing.

## How it is used

Its only caller is NetworkCapsuleQueueApplyNext 0x446b9e, which sets the guard 0x480120 while this routine runs, so a call of 0x446b9e from inside a receiver (the wait loops of the senders 0x446945 and SendCommandWithText 0x4469f6, the timer step 0x444445 run by a message loop) applies nothing more. Draw order: the routine draws nothing itself, and the resend 0x445300 draws nothing; each call reaches at most the draws of the one receiver its command type picks: 50 ReceiveSynchronizationRandomNumberCheck 0x446667 draws one RandomShort (second generator, 0x4466a6) on a machine other than the host only; 47 ReceiveRaceChoice 0x4468d6 only the draw RaceChoiceApply 0x45bc7c makes through RaceDialogPickerAdvance 0x45b8cb (FreeRaceRandomPick 0x45b76c, RandomBelowLimit) for a human player when the round is not over; 57 ReceiveNetworkSaveTransferEnd 0x410a20 the draws of the network load 0x410565 (on the host each network synchronization 0x4423ce draws one RandomShort; the file of 0x410565 orders them with the draws of the saved-game read 0x438579, 0x410510 and 0x446dd6). Of the others, 13 and 2 (through ColonyLeavesGameApply 0x441d98) draw what the map relayout 0x4253ce draws (first generator, 0x441f80), and 41 and 42 what the map redraw MapAreaRedraw 0x425168 draws (first generator; 42 only in the world view, 0x4280a5), each as its file says by view; 33 and 40 (through the stats bar redraw 0x44c27b) reach 0x42a312 only as a forecast, which skips its draw (0x42a47c), and 19 and 42 (through UnitBoardSeaTransport 0x42243d) reach a draw only through a send, which applies nothing more from inside a receiver (guard 0x480120, 0x446bd4), so these paths draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x54 (room for a copy of the capsule at local_0x54); push ebx; push esi ; 0x44717a-0x447181
ptr capsule = argument 1     # one received 0x52-byte capsule, taken from the incoming ring by 0x446b9e ; 0x447182
u32 player = zx16(u16[capsule + 0x10])     # the player the command is about: 0 to 65,535, never negative ; 0x447185
# the host of a network game without TEN passes every command but 9 and 12 on to every machine first
if u32[0x47fabc] TEN mode == 0 and u32[0x4dd928] network game flag != 0 and u32[0x47fab0] connection kind != -1 and u32[0x47fab8] host player == u32[0x4dd920] local player and u8[capsule + 3] command type != 9 and u8[capsule + 3] != 0xc ; 0x447189-0x4471bf
{
    if player < 0 (signed) or player >= 7 (signed)     # not a player slot (the < 0 test never holds: the 16-bit value is zero-extended) ; 0x4471c1-0x4471c8
    {
        DebugLogMessageWrite 0x430287(0x480623)     # DEBUG.TXT line 'Illegal capsule in DispatchNetMessage' ; 0x4471ca-0x4471cf
        return     # nothing is applied (to 0x447540) ; 0x4471d4
    }
    # u8 resend[0x54] is the local copy at local_0x54
    memcpy 0x45f2dc(address of resend, capsule, 0x52)     # copies the whole capsule; cdecl ; 0x4471d9-0x4471e5
    u8 resend[1] = u8[0x4ed510 + player * 0x25e]     # player records + 4: the network number of the command player's slot (low byte) ; 0x4471e8-0x4471f5
    u8 resend[2] = 0xfe                                               ; 0x4471f8
    u8 resend[0] = u8[0x47fab4] session of this game                  ; 0x4471fc-0x447201
    u32 resend[8] = 0x52     # capsule size in bytes                  ; 0x447204
    NetworkCapsuleSend 0x445300(0x480649, address of resend)     # sends the copy to every machine; 0x480649 is the text 'Resend' ; 0x44720b-0x447214
    u8 resend[2] = 0xff     # the copy is not read again: no effect   ; 0x447219
}
u8 command_type = u8[capsule + 3]                                     ; 0x44721d
if command_type == 9     # a player joins the session: applied whatever the player 16-bit value ; 0x447220-0x447222
{
    ReceivePlayerJoin 0x4464f7(capsule)                               ; 0x44722a-0x44722b
    return                                                            ; 0x447230
}
if command_type == 0xc     # the game setup: applied whatever the player 16-bit value; any other type goes on below (jump at 0x447228) ; 0x447224-0x447228
{
    ReceiveGameSetup 0x44653c(capsule)                                ; 0x447235-0x447236
    return                                                            ; 0x44723b
}
if player < 0 (signed) or player >= 7 (signed), return     # not a player slot: ignored without a message (the < 0 test never holds) ; 0x447240-0x44724b
if player == u32[0x4dd920] local player, return     # this machine applied its own command when it gave it ; 0x447251-0x447257
if u32[0x4dd920] local player == u32[0x47fab8] host player and sx8(i8[0x4ed50d + player * 0x25e]) >= 3 (signed), return     # player records + 1 player type: on the host a computer colony's command is the host's own ; 0x44725d-0x44727b
u32 type = zx8(u8[capsule + 3])                                       ; 0x447281-0x447283
if type > 0x3b (unsigned), return     # types 60 to 255 do nothing    ; 0x447286-0x447289
switch type     # jump table 0x447296, 60 entries of 4 bytes (types 0 to 59) ; 0x44728f
{
    case 0, 1, 4 to 12, 28, 35, 36, 45: return     # nothing is done (9 and 12 were applied above) ; 0x44728f
    case 2: ReceiveSessionDisconnected 0x44554e(capsule); return      ; 0x447391-0x447397
    case 3: ReceiveNewGameMasterReady 0x446ccb(capsule); return       ; 0x447502-0x447508
    case 13: ReceiveColonyLeavesGame 0x445511(capsule); return        ; 0x447386-0x44738c
    case 14: ReceiveDiplomacyClipMessage 0x4455ad(capsule); return     # diplomacy message   ; 0x44739c-0x4473a2
    case 15: ReceiveCustomChatText 0x4455f2(capsule); return     # custom chat message ; 0x4473a7-0x4473ad
    case 16: ReceiveDiplomaticNotice 0x4468ef(capsule); return     # diplomacy message, second form ; 0x4473b2-0x4473b8
    case 17: ReceiveUnitOrderField 0x446356(capsule); return          ; 0x4473bd-0x4473c3
    case 18: ReceiveUnitName 0x4463b1(capsule); return                ; 0x4473c8-0x4473ce
    case 19: ReceiveUnitMove 0x44562e(capsule); return                ; 0x4473d3-0x4473d9
    case 20: ReceiveUnitDisband 0x44572c(capsule); return             ; 0x4473de-0x4473e4
    case 21: ReceiveBuildingStart 0x445782(capsule); return           ; 0x4473e9-0x4473ef
    case 22: ReceiveBuildingDemolish 0x445841(capsule); return        ; 0x4473f4-0x4473fa
    case 23: ReceiveQueueUnit 0x445af8(capsule); return               ; 0x4473ff-0x447405
    case 24: ReceiveRemoveUnitFromQueue 0x445bb1(capsule); return     ; 0x44740a-0x447410
    case 25: ReceiveBuildingBarShares 0x445c3f(capsule); return       ; 0x447415-0x44741b
    case 26: ReceiveBuildingSettings 0x445cf5(capsule); return        ; 0x447420-0x447426
    case 27: ReceiveAllWorkersHome 0x4459c0(capsule); return          ; 0x44742b-0x447431
    case 29: ReceiveMoveOneWorkerBetweenBuildings 0x4458c0(capsule); return ; 0x447436-0x44743c
    case 30: ReceiveMoveColonistsBetweenTerritories 0x445d69(capsule); return ; 0x447441-0x447447
    case 31: ReceivePutIdleColonistsToWork 0x445a07(capsule); return  ; 0x44744c-0x447452
    case 32: ReceiveResearchChoice 0x445e2f(capsule); return          ; 0x447457-0x44745d
    case 33: ReceiveColonyTaxLevel 0x445e6d(capsule); return          ; 0x447462-0x447468
    case 34: ReceiveTerritoryTaxAdjustment 0x445eba(capsule); return  ; 0x44746d-0x447473
    case 37: ReceiveMoveResourcesByHand 0x445f02(capsule); return     ; 0x447478-0x44747e
    case 38: ReceiveSaleOffer 0x4460d7(capsule); return               ; 0x447483-0x447489
    case 39: ReceiveSaleOfferAnswer 0x4460a1(capsule); return         ; 0x44748e-0x447494
    case 40: ReceiveResourceSale 0x445fd6(capsule); return            ; 0x447499-0x44749f
    case 41: ReceiveSkirineenResourceTrade 0x446203(capsule); return  ; 0x4474a4-0x4474aa
    case 42: ReceiveSkirineenMercenaryPurchase 0x446265(capsule); return ; 0x4474af-0x4474b5
    case 43: ReceiveSkirineenTechnologyPurchase 0x4462bc(capsule); return ; 0x4474ba-0x4474c0
    case 44: ReceiveSkirineenInformationPurchase 0x446309(capsule); return ; 0x4474c2-0x4474c8
    case 46: ReceiveLandingHomeTerritory 0x446843(capsule); return    ; 0x4474ca-0x4474d0
    case 47: ReceiveRaceChoice 0x4468d6(capsule); return              ; 0x4474d2-0x4474d8
    case 48: ReceiveEndTurn 0x446463(capsule); return                 ; 0x4474da-0x4474e0
    case 49: ReceiveSynchronizationAcknowledgment 0x44664d(capsule); return     ; 0x4474e2-0x4474e8
    case 50: ReceiveSynchronizationRandomNumberCheck 0x446667(capsule); return   ; 0x4474ea-0x4474f0
    case 51: ReceiveNewGameMasterAnnouncement 0x446cf4(capsule); return ; 0x4474f2-0x4474f8
    case 52: ReceiveNewGameMasterAnswer 0x446d1d(capsule); return     ; 0x4474fa-0x447500
    case 53: ReceiveEndTurnOfAllPlayers 0x44533e(capsule); return     ; 0x44750a-0x447510
    case 54: ReceiveTakeBackEndTurn 0x4453c9(capsule); return         ; 0x447512-0x447518
    case 55: ReceiveNetworkSaveTransferStart 0x410886(capsule); return ; 0x44751a-0x447520
    case 56: ReceiveNetworkSaveBlock 0x410938(capsule); return        ; 0x447522-0x447528
    case 57: ReceiveNetworkSaveTransferEnd 0x410a20(capsule); return  ; 0x44752a-0x447530
    case 58: ReceiveNetworkSaveChunkEnd 0x41099f(capsule); return     ; 0x447532-0x447538
    case 59: ReceiveNetworkLoadPlayerSlotClaim 0x410a70(capsule)     # falls through to the return ; 0x44753a-0x44753b
}
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4     # eax is left as the last call left it; the caller does not read it ; 0x447540-0x447545
```
