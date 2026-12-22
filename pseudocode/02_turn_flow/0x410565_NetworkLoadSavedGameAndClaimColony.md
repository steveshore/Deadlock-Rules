# 0x410565 NetworkLoadSavedGameAndClaimColony
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410565 |
| Name | NetworkLoadSavedGameAndClaimColony |
| Range | 0x410565-0x410651 236 sha256:3b939a557ec6ec4fb4c06521cfd95ffd256e15c70dc2d3964200bc2ffb749b94 |
| System | 2 |
| File | 02_turn_flow/0x410565_NetworkLoadSavedGameAndClaimColony.md |
| Status | written |
| Build order | 22 |
| Tracker | 425 |
| Rules | T8 |
| Arguments | stdcall ret 4; file_name:ptr@[ebp+8] (the saved game file: NetGame.Sav from 0x410a20, or the file the host picked in 0x410651) |
| Returns | none (eax is left from the last call) |
| Reads | 0x4ed50c:player records of 0x25e bytes, slots 0 to 6 (the address is used as a number): record + 1 (u8 player type, 0 none; read sign-extended for the local slot), + 2 (i8 race); 0x4dd920:u32 local player; 0x4b4250-0x4b426c:i32 session races, one per slot 0 to 6 (-1 empty); 0x470088:text Net Load Error (the address is passed only); 0x470097:text Your race was not found in this game. you will not be able to continue. (the address is passed only); 0x481aec:message box picture (the address is passed only) |
| Writes | 0x4ed50c+0x1:u8 player records + 1 player type, set to 0xff (-1, unclaimed) for every slot 0 to 6 whose type is not 0; 0x480120:u32 command-in-progress guard of the command queue 0x446b9e, set to 0; 0x5728c0:u32 re-entry guard of the message pump 0x444445, set to 0; 0x4dd918:u32 quit flag, set to 1 when the local race is not found |
| Random | none |
| Calls | 0x41027d NetworkLoadNoteSessionRaces; 0x438579 SavedGameFileRead; 0x4102b6 NetworkLoadSwapColoniesIntoRaceSlots; 0x44235d NetworkSynchronizationStartTimeRecord; 0x4423ce NetworkSynchronizationWaitLoop; 0x410a84 SendNetworkLoadPlayerSlotClaim; 0x4423ae ResynchingMachinesDialogClose; 0x446dd6 NetworkSessionDropPlayer; 0x45a5fc MessageBoxShow; 0x4103a4 NetworkLoadRenumberOwners; 0x410510 ComputerPlayerNetworkLoadUnclaimedColoniesTake; 0x441d36 SeenLevelsOfAllTerritoriesRefresh; 0x4253ce MapAreaLayOutAgainAndRedraw |
| Called by | 0x410651 NetworkLoadSavedGamePickSendAndLoad; 0x410a20 ReceiveNetworkSaveTransferEnd |
| Data | none |
| Tests |  |

## What it does

Loads a network saved game: notes each slot's lobby race, loads the file, swaps the colonies into the slots of their races and marks every colony unclaimed (type -1), then waits for all computers. If the local slot holds a colony of the local lobby race it claims it with command 59, renumbers owners, waits again, turns every slot still unclaimed into a computer (0x410510), refreshes the seen levels and draws the world map; otherwise the local player leaves the game, gets the message Your race was not found and the quit flag is set.

## How it is used

The host runs it from 0x410651 after it has sent the chosen file (commands 55 to 57); every other computer runs it from 0x410a20, the receiver of command 57. The routine draws no random number itself; on the host each network synchronization 0x4423ce draws one RandomShort 0x44066c (at 0x44243a), once on the race-not-found path and twice on the claim path; around them come the draws of SavedGameFileRead 0x438579 (0x410578, first of all), then after the first synchronization, on the claim path, the second synchronization (0x410633), the personality setups of ComputerPlayerNetworkLoadUnclaimedColoniesTake 0x410510 (0x410638, first generator) and last the map relayout 0x4253ce (0x410647), each as its file gives, or, on the race-not-found path, those of NetworkSessionDropPlayer 0x446dd6 (0x410605), which draws nothing itself but removes the local colony with 0x44552e (the map relayout 0x4253ce at 0x441f80) and applies received commands while it waits (0x446eac).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                             ; 0x410565-0x410568
ptr players = 0x4ed50c     # player records of 0x25e bytes, slots 0 to 6 ; 0x410569
NetworkLoadNoteSessionRaces 0x41027d()     # each session slot's lobby race to 0x4b4250 ; 0x41056e
call 0x438579(argument 1, 0)     # load the saved game file named by argument 1, flag 0 ; 0x410573-0x410578
NetworkLoadSwapColoniesIntoRaceSlots 0x4102b6()     # each saved colony moves to the slot whose lobby race it has ; 0x41057d
i32 slot = 0                                                       ; 0x410582
while slot < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41059d-0x4105a0
    if u8[players + slot * 0x25e + 1] != 0     # player type: a colony is here ; 0x410584-0x41058f
        u8[players + slot * 0x25e + 1] = 0xff     # type -1, unclaimed ; 0x410591-0x410597
    end
    slot = slot + 1                                                ; 0x41059c
end
u32[0x480120] = 0     # command-in-progress guard of the command queue (0x446b9e); this routine runs inside command 57's handler ; 0x4105a2-0x4105a4
u32[0x5728c0] = 0     # re-entry guard of the message pump 0x444445 ; 0x4105a9-0x4105ab
NetworkSynchronizationStartTimeRecord 0x44235d()     # stamps the synchronization start time for the Re-synching box ; 0x4105b0
NetworkSynchronizationWaitLoop 0x4423ce()     # network synchronization: waits until every computer has loaded ; 0x4105b5
i32 local_type = sx8(i8[players + u32[0x4dd920] * 0x25e + 1])     # local player's slot type ; 0x4105ba-0x4105c4
if local_type + 1 == 0     # the local slot holds a saved colony (type -1) ; 0x4105c9-0x4105ca
    i32 lobby_race = i32[0x4b4250 + u32[0x4dd920] * 4]     # session race of the local slot ; 0x4105cc-0x4105d1
    i32 saved_race = sx8(i8[players + u32[0x4dd920] * 0x25e + 2])     # race of the colony now in that slot ; 0x4105d8-0x4105e2
    if lobby_race == saved_race                                    ; 0x4105e7-0x4105e9
        SendNetworkLoadPlayerSlotClaim 0x410a84(u32[0x4dd920])     # command 59: claims the slot as a human, here and on every computer ; 0x4105eb-0x4105f1
        go to claimed                                              ; 0x4105f6
    end
end
# the local race is not in the save
ResynchingMachinesDialogClose 0x4423ae()     # closes the Re-synching box ; 0x4105f8
NetworkSessionDropPlayer 0x446dd6(u32[0x4dd920], 1)     # the local player leaves the network game ; 0x4105fd-0x410605
MessageBoxShow 0x45a5fc(0x470088 "Net Load Error", 0x470097 "Your race was not found in this game. you will not be able to continue.", 4, 0, 0x481aec)     # message box, style 4 (template 10402) ; 0x41060a-0x41061d
u32[0x4dd918] = 1     # quit flag ; 0x410622
return     # jumps to the frame exit                    ; 0x41062c
claimed: NetworkLoadRenumberOwners 0x4103a4()     # territory owners, units and technologies follow the swapped slots ; 0x41062e
NetworkSynchronizationWaitLoop 0x4423ce()     # network synchronization again ; 0x410633
call 0x410510()     # every slot still type -1 becomes a computer, type 3 + (slot mod 4), and gets its personality record (0x4120a4) ; 0x410638
SeenLevelsOfAllTerritoriesRefresh 0x441d36()                       ; 0x41063d
ResynchingMachinesDialogClose 0x4423ae()     # closes the Re-synching box ; 0x410642
MapAreaLayOutAgainAndRedraw 0x4253ce()     # draws the world map ; 0x410647
frame pop ebx; pop ebp; ret 4                                ; 0x41064c-0x41064e
```
