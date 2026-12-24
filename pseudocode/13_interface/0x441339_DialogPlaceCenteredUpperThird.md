# 0x441339 DialogPlaceCenteredUpperThird
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x441339 |
| Name | DialogPlaceCenteredUpperThird |
| Range | 0x441339-0x441390 87 sha256:e1dea9b1e7dc6aa700b112763626cdf04291b06b62930561e37947908cc3d694 |
| System | 13 |
| File | 13_interface/0x441339_DialogPlaceCenteredUpperThird.md |
| Status | written |
| Build order | 0 |
| Tracker | 1390 |
| Rules |  |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the dialog's window handle) |
| Returns | none (eax is left holding SetWindowPos's result) |
| Reads | 0x4dd8ec:i32 screen width; 0x4dd8f0:i32 screen height |
| Writes | none (the dialog's window position, through SetWindowPos) |
| Random | none |
| Calls | 0x465a91; 0x465a2b |
| Called by | 0x410074 DownloadingSaveGameDialogProcedure; 0x410c5f; 0x414dea MinisterStatsDebugDialogProcedure; 0x41d54e ComputerTaskForcesDebugDialogInitialize; 0x42670a SkirineenResourceTradeDialogInitialize; 0x426cb1 SkirineenResourceTradeAmountDialogInitialize; 0x42777d SkirineenTechnologyDialogInitialize; 0x427c82 SkirineenMercenaryDialogInitialize; 0x42abf6 DiplomacyCustomMessageDialogProcedure; 0x433420 GameOptionsViewDialogProcedure; 0x4336f6 TerritoryMoraleDialogProcedure; 0x4366e5 EventMessageDialogProcedure; 0x43694d AdvisorQuestionDialogProcedure; 0x4372a5 MessageViewingOptionsDialogProcedure; 0x43b795 HelpDialogInitialize; 0x43d0a8; 0x43d323 SetupGameStyleDialogProcedure; 0x43d569 SetupEnterNameDialogProcedure; 0x43d678 SetupPlanetTypeDialogProcedure; 0x440e56 SalesPitchDialogProcedure; 0x44214a ResynchingMachinesDialogProcedure; 0x444894 CommandCodeInputDialogProcedure; 0x447ae4 BuildUnitDialogInitialize; 0x44d2cf TutorialMessageDialogProcedure; 0x44fd5f TransferMaterialsDialogInitialize; 0x4551f4 SaleOfferSellerDialogProcedure; 0x45541a SaleOfferBuyerDialogProcedure; 0x455908 WaitingForGameDialogInitialize; 0x455ace InitializingNetworkDialogInitialize; 0x455bcb AboutDeadlockDialogProcedure; 0x4564a2 UnitOrdersDialogInitialize; 0x4578e6 BuildingProductionDialogInitialize; 0x457b5c WorldBuildingProgressDialogProcedure; 0x45845d StatisticsDialogInitialize; 0x458e5e EventLogDialogInitialize; 0x459008 SetupCustomDifficultyDialogProcedure; 0x459273 SetupGameOptionsDialogInitialize; 0x459a6f SetupModemConfigurationDialogInitialize; 0x459d68 SetupJoinNetworkGameDialogProcedure; 0x45a40c MessageBoxInitialize; 0x45a4ed SaveGamePromptDialogProcedure; 0x45a6cc WaitingForMorePlayersDialogProcedure; 0x45ac91 ResearchDialogInitialize; 0x45b0fc SetupMultiPlayerDialogProcedure; 0x45b4b0 ConstructionSiteDialogInitialize; 0x45b6d8 BudgetAllocationDialogInitialize; 0x45ba81 RaceDialogInitialize; 0x45c497 SelectBuildingDialogProcedure; 0x45cfc0 SendMessageDialogInitialize; 0x45d3e9 PersonalSettingsDialogInitialize; 0x45d955 GlobalProductionDialogInitialize; 0x45dec3 SkirineenMarketDialogInitialize; 0x45e01e SetupStartMenuDialogProcedure; 0x45e476 SetTaxRatesDialogInitialize; 0x45ead6 WorldCreationDialogInitialize; 0x45ed91 TerritoryPickerMapWindowMake; 0x45f184 WaitEndTurnDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Places a dialog centered across and a third of the way down the screen (UI .154073): with w and h the whole window's size from GetWindowRect (frame and caption included), x = (screen width - w) / 2 and y = (screen height - h) / 3, both signed and rounding toward zero; SetWindowPos with insert-after 0 and flags 9 (no size, no redraw) moves it there and puts it at the top of the Z order.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi ; 0x441339-0x441340
ptr dialog = argument 1     # the dialog's window handle ; 0x441341
GetWindowRect 0x465a91(dialog, address of rectangle)     # rectangle: left [ebp-0x10], top [ebp-0xc], right [ebp-0x8], bottom [ebp-0x4], screen coordinates, frame and caption included; the result is not tested ; 0x441344-0x441349
i32 window_width = rectangle.right - rectangle.left            ; 0x44134e-0x441351
i32 window_height = rectangle.bottom - rectangle.top           ; 0x441354-0x441357
i32 x = (i32[0x4dd8ec] - window_width) / 2     # screen width; signed, rounds toward zero: sar 1, then the shifted-out bit added back when the result is negative ; 0x44135a-0x441366
i32 y = (i32[0x4dd8f0] - window_height) / 3     # screen height; cdq, idiv: signed, rounds toward zero, the quotient kept ; 0x441369-0x441376
SetWindowPos 0x465a2b(dialog, 0, x, y, 0, 0, 9)     # insert-after 0, width 0, height 0, flags 9 = SWP_NOSIZE | SWP_NOREDRAW: moves it and puts it at the top of the Z order; eax is left holding its result ; 0x441378-0x441383
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4           ; 0x441388-0x44138d
```
