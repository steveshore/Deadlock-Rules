# 0x43b1e0 DialogBackgroundErase
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43b1e0 |
| Name | DialogBackgroundErase |
| Range | 0x43b1e0-0x43b267 135 sha256:731dd93532e0b09dd48f713d19bb2301aaa3564e2a39b3967258771ed8c75b3b |
| System | 13 |
| File | 13_interface/0x43b1e0_DialogBackgroundErase.md |
| Status | written |
| Build order | 2 |
| Tracker | 1267 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the dialog's window) |
| Returns | none (eax holds what ReleaseDC returned); the dialog procedures return 1 themselves |
| Reads | 0x4dd8e0:ptr background tile bitmap (128 x 64) |
| Writes | the dialog's pixels; its update area (made to need painting again, without erasing) |
| Random | none |
| Calls | 0x46597d; 0x46593b; 0x465989; 0x465929; 0x43afac BoxFillWithTiledBitmap; 0x43ac05 PanelBevelDrawOnDeviceContext; 0x465a7f |
| Called by | 0x410074 DownloadingSaveGameDialogProcedure; 0x410c99; 0x414dea MinisterStatsDebugDialogProcedure; 0x41d5d4 ComputerTaskForcesDebugDialogProcedure; 0x426593 SkirineenInformationPurchaseDialogProcedure; 0x426b88 SkirineenResourceTradeDialogProcedure; 0x426f99 SkirineenResourceTradeAmountDialogProcedure; 0x427297 MercenaryLandingDialogProcedure; 0x4279cc SkirineenTechnologyDialogProcedure; 0x427f24 SkirineenMercenaryDialogProcedure; 0x42abf6 DiplomacyCustomMessageDialogProcedure; 0x42b5d8 ShowVideoDialogProcedure; 0x433420 GameOptionsViewDialogProcedure; 0x4336f6 TerritoryMoraleDialogProcedure; 0x4366e5 EventMessageDialogProcedure; 0x43694d AdvisorQuestionDialogProcedure; 0x4372a5 MessageViewingOptionsDialogProcedure; 0x43b971 HelpDialogProcedure; 0x43d0a8; 0x43d323 SetupGameStyleDialogProcedure; 0x43d569 SetupEnterNameDialogProcedure; 0x43d678 SetupPlanetTypeDialogProcedure; 0x440e56 SalesPitchDialogProcedure; 0x44214a ResynchingMachinesDialogProcedure; 0x444894 CommandCodeInputDialogProcedure; 0x447db0 BuildUnitDialogProcedure; 0x44d2cf TutorialMessageDialogProcedure; 0x44ff1b TransferMaterialsDialogProcedure; 0x4551f4 SaleOfferSellerDialogProcedure; 0x45541a SaleOfferBuyerDialogProcedure; 0x455879 SelectShipLaunchSiteDialogProcedure; 0x4559b6 WaitingForGameDialogProcedure; 0x455b24 InitializingNetworkDialogProcedure; 0x455bcb AboutDeadlockDialogProcedure; 0x4567a7 UnitOrdersDialogProcedure; 0x457aaa BuildingProductionDialogProcedure; 0x457b5c WorldBuildingProgressDialogProcedure; 0x457f11 CombatReportPickerDialogProcedure; 0x458d61 StatisticsDialogProcedure; 0x458f68 EventLogDialogProcedure; 0x459008 SetupCustomDifficultyDialogProcedure; 0x459805 SetupGameOptionsDialogProcedure; 0x459ce7 SetupModemConfigurationDialogProcedure; 0x459d68 SetupJoinNetworkGameDialogProcedure; 0x45a4ed SaveGamePromptDialogProcedure; 0x45a575 MessageBoxDialogProcedure; 0x45a6cc WaitingForMorePlayersDialogProcedure; 0x45b091 ResearchDialogProcedure; 0x45b0fc SetupMultiPlayerDialogProcedure; 0x45b64b ConstructionSiteDialogProcedure; 0x45b705 BudgetAllocationDialogProcedure; 0x45bbe9 RaceDialogProcedure; 0x45c497 SelectBuildingDialogProcedure; 0x45ca9b LandingDialogProcedure; 0x45d1d0 SendMessageDialogProcedure; 0x45d73c PersonalSettingsDialogProcedure; 0x45db21 GlobalProductionDialogProcedure; 0x45df90 SkirineenMarketDialogProcedure; 0x45e01e SetupStartMenuDialogProcedure; 0x45e681 SetTaxRatesDialogProcedure; 0x45ec40 WorldCreationDialogProcedure; 0x45f0d7; 0x45f184 WaitEndTurnDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Paints a dialog's background on WM_ERASEBKGND through a device context of its own: tiles the area to repaint (the whole client area, also marked for repainting, when that area is empty), marks the area for repainting again without erasing, and draws a one-pixel sunken bevel round the client area.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi ; 0x43b1e0-0x43b1e7
ptr dialog = argument 1                                      ; 0x43b1e8
ptr device_context = GetDC 0x46597d(dialog)     # its own, not the one WM_ERASEBKGND brings ; 0x43b1eb-0x43b1f1
# local_0x10 is a 16-byte rectangle: left [ebp-0x10], top [ebp-0xc], right [ebp-8], bottom [ebp-4]
GetUpdateRect 0x46593b(dialog, address of local_0x10, 0)     # the area to repaint; 0 no erase ; 0x43b1f3-0x43b1fa
if i32[ebp - 8] == 0 or i32[ebp - 4] == 0     # right or bottom is 0: the area is empty ; 0x43b1ff-0x43b209
    GetClientRect 0x465989(dialog, address of local_0x10)     # the whole client area ; 0x43b20b-0x43b210
    InvalidateRect 0x465929(dialog, 0, 0)     # all of it, no erase ; 0x43b215-0x43b21a
end
BoxFillWithTiledBitmap 0x43afac(device_context, u32[0x4dd8e0], address of local_0x10, 0x80, 0x40)     # 0x4dd8e0 background tile bitmap, tiles of 128 x 64 ; 0x43b21f-0x43b231
InvalidateRect 0x465929(dialog, address of local_0x10, 0)     # the same area again, no erase, so WM_PAINT follows ; 0x43b236-0x43b23d
GetClientRect 0x465989(dialog, address of local_0x10)        ; 0x43b242-0x43b247
PanelBevelDrawOnDeviceContext 0x43ac05(device_context, address of local_0x10, 1)     # 1 sunken, round the client area ; 0x43b24c-0x43b253
ReleaseDC 0x465a7f(dialog, device_context)                   ; 0x43b258-0x43b25a
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4         ; 0x43b25f-0x43b264
```
