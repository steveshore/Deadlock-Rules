# 0x45a5fc MessageBoxShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45a5fc |
| Name | MessageBoxShow |
| Range | 0x45a5fc-0x45a699 157 sha256:af3e21491506713c35424e9777ba23b735f9bfda58357ac970f3ea7d34325a43 |
| System | 13 |
| File | 13_interface/0x45a5fc_MessageBoxShow.md |
| Status | written |
| Build order | 0 |
| Tracker | 1967 |
| Rules | UI U8.1 |
| Arguments | stdcall ret 0x14; title:ptr@[ebp+8] (text); text:ptr@[ebp+0xc]; buttons:i32@[ebp+0x10] (4 OK, 6 Cancel and OK, 0x18 No and Yes, else bits 1 Advice, 2 Cancel, 4 OK, 8 No, 16 Yes); help_place:i32@[ebp+0x14] (topic in the low 16 bits, entry in the high 16 bits, 0 for none); picture:ptr@[ebp+0x18] (frame record of a 64 x 64 picture, sprite group 014) |
| Returns | i32@eax the result of the box: 1 OK or Yes, 2 Cancel or No for buttons 4, 6 and 0x18, else the result of 0x45a298; 1 at once when a box is already open; what DialogBoxParamA returns when the box cannot be made |
| Reads | 0x4af158:u32 message box open (0 or 1); 0x4af15c:five 32-bit zeros, the empty message box record; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | 0x4af158:u32 message box open (1 while the box is shown, then 0); the 20-byte local message box record (ebp-0x14) |
| Random | none |
| Calls | 0x465ab5 |
| Called by | 0x410565 NetworkLoadSavedGameAndClaimColony; 0x410651 NetworkLoadSavedGamePickSendAndLoad; 0x410aff SetupStateNineteenMplayerLaunch; 0x410d28 ResynchingMachinesDialogMplayerTimerTick; 0x410e99 WaitingForMorePlayersDialogMplayerTimerTick; 0x41104d WaitingForGameDialogMplayerTimerTick; 0x412293 UnitMoveTowardDestination; 0x42670a SkirineenResourceTradeDialogInitialize; 0x42697a SkirineenResourceTradeDialogCommand; 0x427211 MercenaryLandingDialogCommand; 0x42777d SkirineenTechnologyDialogInitialize; 0x427824 SkirineenTechnologyDialogCommand; 0x427c82 SkirineenMercenaryDialogInitialize; 0x427d5b SkirineenMercenaryDialogCommand; 0x42fc40; 0x433690 SelectedUnitDisbandCommand; 0x433884 TerritoryMoraleDialogOpen; 0x4339cd DemolishClickOnSettlementSquare; 0x433abe DemolishPointerPictureAttach; 0x433b44 ColonistDropOnSettlementSquare; 0x433d96 SettlementViewSquareInformationBoxShow; 0x433f8f BuildingOrdersDialogOpen; 0x434387 UnitDropOnWorldMapTerritory; 0x434649 ColonistsDropOnWorldMapTerritory; 0x434904 StockpileDropOnWorldMapTerritory; 0x434f00 ZoomInOrOutCommand; 0x43561d ResearchReportCommand; 0x4356eb EndTurnCommand; 0x4357dc CombatReportCommand; 0x435e0a BuildingSetDownClickOnSettlementSquare; 0x4366e5 EventMessageDialogProcedure; 0x436b07 EventMessageHandlerTechnologyResults; 0x4371e8 EventLogDialogOpen; 0x43846e SavedGameFileWrite; 0x438579 SavedGameFileRead; 0x43883b; 0x43c89c SetupLargeWorldMemoryCheck; 0x43d9b2 SetupStateTwelveHostNetworkGame; 0x43de1c SetupStateMachineRun; 0x43f115 WorldPictureMake; 0x44214a ResynchingMachinesDialogProcedure; 0x44279a MainWindowGameScreenSetUpAtPlayStart; 0x442c84 MemoryAvailableCheckAndSmallSpritesApply; 0x442dd1 MainRoutineAndTurnLoop; 0x4436ef NotEnoughStuffBoxShow; 0x4443b5 MainWindowCloseConfirmAndQuit; 0x444a4a CheatCodeCommand; 0x4460d7 ReceiveSaleOffer; 0x446dd6 NetworkSessionDropPlayer; 0x447aff BuildUnitDialogCommand; 0x44fc4d TransferMaterialsDialogCommand; 0x4551f4 SaleOfferSellerDialogProcedure; 0x45541a SaleOfferBuyerDialogProcedure; 0x455826 SelectShipLaunchSiteDialogCommand; 0x45595f WaitingForGameDialogCommand; 0x455a8f InitializingNetworkDialogCommand; 0x456535 UnitOrdersDialogCommand; 0x457318 BuildingProductionDialogCommand; 0x457ec2 CombatReportPickerCommand; 0x45858f StatisticsDialogCommand; 0x459008 SetupCustomDifficultyDialogProcedure; 0x45957c SetupGameOptionsDialogCommand; 0x459d68 SetupJoinNetworkGameDialogProcedure; 0x45a6cc WaitingForMorePlayersDialogProcedure; 0x45ac91 ResearchDialogInitialize; 0x45b0fc SetupMultiPlayerDialogProcedure; 0x45b3d0 ConstructionSiteDialogCommand; 0x45d51a PersonalSettingsDialogCommand; 0x45dbb8 SkirineenInformationPurchaseApply; 0x45dcb2 SkirineenInformationPurchaseDialogOpen; 0x45eb74 WorldCreationDialogCommand; 0x45f184 WaitEndTurnDialogProcedure |
| Data | dialogs.json#message_box; dialogs.json#dialogs.10400; dialogs.json#dialogs.10401; dialogs.json#dialogs.10402 |
| Tests |  |

## What it does

Shows a game message box with the given title, text, buttons, help place and picture as a modal dialog owned by the main window, and returns its result: template 10402 for buttons 4, 10401 for 6 and 0x18, 10400 for any other value. While one box is open it returns 1 at once and shows nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push esi; push edi     # 20 bytes of locals: box_record at [ebp - 0x14] ; 0x45a5fc-0x45a603
i32 buttons = argument 3                                         ; 0x45a604
if u32[0x4af158] message_box_open != 0     # a box is already open: shows nothing ; 0x45a607-0x45a60e
    return 1                                                     ; 0x45a68c
end
copy 20 bytes from 0x4af15c to address of box_record     # five 32-bit zeros; all five are overwritten below ; 0x45a610-0x45a61d
u32[address of box_record] title = argument 1                    ; 0x45a61f-0x45a622
u32[address of box_record + 0x4] text = argument 2               ; 0x45a625-0x45a628
u32[address of box_record + 0x8] help_place = argument 4         ; 0x45a62b-0x45a62e
u32[address of box_record + 0xc] = buttons                       ; 0x45a631
u32[address of box_record + 0x10] picture = argument 5           ; 0x45a634-0x45a637
u32 template = 10400     # three buttons                         ; 0x45a63a
if buttons == 4                                                  ; 0x45a63f-0x45a642
    template = 10402     # one button, OK                        ; 0x45a644-0x45a649
else if buttons == 6 or buttons == 0x18                          ; 0x45a64b-0x45a653
    template = 10401     # two buttons                           ; 0x45a655
end
u32[0x4af158] message_box_open = 1                               ; 0x45a65a
i32 result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_handle, zx16(template), u32[0x4dd8c4] main_window, 0x45a575 (MessageBoxDialogProcedure), address of box_record)     # modal; returns when the box is closed ; 0x45a664-0x45a67d
u32[0x4af158] message_box_open = 0                               ; 0x45a682-0x45a684
return result     # jumps to the frame exit                      ; 0x45a68a
frame pop edi; pop esi; mov esp, ebp; pop ebp; ret 0x14          ; 0x45a691-0x45a696
```
