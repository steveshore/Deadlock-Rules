# 0x43b177 DialogLabelBackgroundBrushChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43b177 |
| Name | DialogLabelBackgroundBrushChoose |
| Range | 0x43b177-0x43b1b7 64 sha256:5739c944523a8156464f78cb446e6f5f3bfedf90c1b8b52fab6d0aaf3ece20c4 |
| System | 13 |
| File | 13_interface/0x43b177_DialogLabelBackgroundBrushChoose.md |
| Status | written |
| Build order | 1 |
| Tracker | 1265 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0xc; device_context:ptr@[ebp+8] (the label's device context, wParam of WM_CTLCOLORSTATIC); label_window:ptr@[ebp+0xc] (the label control, lParam); bitmap:ptr@[ebp+0x10] (background tile bitmap, 128 x 64) |
| Returns | ptr@eax the hollow stock brush (NULL_BRUSH), which the dialog procedure returns to Windows |
| Reads | none |
| Writes | the device context's pixels in the label's client area; its background mode (transparent) |
| Random | none |
| Calls | 0x465989; 0x465b03; 0x43afac BoxFillWithTiledBitmap; 0x465b3f |
| Called by | 0x410074 DownloadingSaveGameDialogProcedure; 0x410c99; 0x414dea MinisterStatsDebugDialogProcedure; 0x41d5d4 ComputerTaskForcesDebugDialogProcedure; 0x426593 SkirineenInformationPurchaseDialogProcedure; 0x426b88 SkirineenResourceTradeDialogProcedure; 0x426f99 SkirineenResourceTradeAmountDialogProcedure; 0x427297 MercenaryLandingDialogProcedure; 0x4279cc SkirineenTechnologyDialogProcedure; 0x427f24 SkirineenMercenaryDialogProcedure; 0x42abf6 DiplomacyCustomMessageDialogProcedure; 0x42b5d8 ShowVideoDialogProcedure; 0x433420 GameOptionsViewDialogProcedure; 0x4336f6 TerritoryMoraleDialogProcedure; 0x4366e5 EventMessageDialogProcedure; 0x43694d AdvisorQuestionDialogProcedure; 0x4372a5 MessageViewingOptionsDialogProcedure; 0x43b971 HelpDialogProcedure; 0x43d0a8; 0x43d323 SetupGameStyleDialogProcedure; 0x43d569 SetupEnterNameDialogProcedure; 0x43d678 SetupPlanetTypeDialogProcedure; 0x440e56 SalesPitchDialogProcedure; 0x44214a ResynchingMachinesDialogProcedure; 0x444894 CommandCodeInputDialogProcedure; 0x447c7c BuildUnitDialogNeedsColorSet; 0x44d2cf TutorialMessageDialogProcedure; 0x44ff1b TransferMaterialsDialogProcedure; 0x4551f4 SaleOfferSellerDialogProcedure; 0x45541a SaleOfferBuyerDialogProcedure; 0x455879 SelectShipLaunchSiteDialogProcedure; 0x4559b6 WaitingForGameDialogProcedure; 0x455b24 InitializingNetworkDialogProcedure; 0x455bcb AboutDeadlockDialogProcedure; 0x4567a7 UnitOrdersDialogProcedure; 0x457aaa BuildingProductionDialogProcedure; 0x457b5c WorldBuildingProgressDialogProcedure; 0x457f11 CombatReportPickerDialogProcedure; 0x458d61 StatisticsDialogProcedure; 0x458f68 EventLogDialogProcedure; 0x459008 SetupCustomDifficultyDialogProcedure; 0x459805 SetupGameOptionsDialogProcedure; 0x459ce7 SetupModemConfigurationDialogProcedure; 0x459d68 SetupJoinNetworkGameDialogProcedure; 0x45a4ed SaveGamePromptDialogProcedure; 0x45a575 MessageBoxDialogProcedure; 0x45a6cc WaitingForMorePlayersDialogProcedure; 0x45b091 ResearchDialogProcedure; 0x45b0fc SetupMultiPlayerDialogProcedure; 0x45b64b ConstructionSiteDialogProcedure; 0x45b705 BudgetAllocationDialogProcedure; 0x45bbe9 RaceDialogProcedure; 0x45c32e SelectBuildingDialogNeedsColorSet; 0x45ca9b LandingDialogProcedure; 0x45d1d0 SendMessageDialogProcedure; 0x45d73c PersonalSettingsDialogProcedure; 0x45db21 GlobalProductionDialogProcedure; 0x45df90 SkirineenMarketDialogProcedure; 0x45e681 SetTaxRatesDialogProcedure; 0x45ec40 WorldCreationDialogProcedure; 0x45f0d7; 0x45f184 WaitEndTurnDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Answers a dialog's WM_CTLCOLORSTATIC: tiles the label's own client area with the 128 x 64 background bitmap (0x43afac), sets transparent text and returns the hollow stock brush, so the label sits on the tiled picture.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx       ; 0x43b177-0x43b17d
ptr device_context = argument 1     # the label's device context (wParam of WM_CTLCOLORSTATIC) ; 0x43b17e
# local_0x10 is the 16-byte client rectangle (left, top, right, bottom)
GetClientRect 0x465989(argument 2, address of local_0x10)     # argument 2 the label's window ; 0x43b181-0x43b188
SetBkMode 0x465b03(device_context, 1)     # 1 TRANSPARENT    ; 0x43b18d-0x43b190
BoxFillWithTiledBitmap 0x43afac(device_context, argument 3, address of local_0x10, 0x80, 0x40)     # argument 3 the background bitmap; tiles of 128 x 64 ; 0x43b195-0x43b1a4
return GetStockObject 0x465b3f(5)     # 5 NULL_BRUSH (hollow): Windows paints nothing over the tiles ; 0x43b1a9-0x43b1ab
frame pop ebx; mov esp, ebp; pop ebp; ret 0xc                ; 0x43b1b0-0x43b1b4
```
