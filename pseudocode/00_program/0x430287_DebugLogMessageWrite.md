# 0x430287 DebugLogMessageWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430287 |
| Name | DebugLogMessageWrite |
| Range | 0x430287-0x430296 15 sha256:30da6d16ef7283930f0890992fec7ece3ffd105ec5db632666294baa7f99f5f5 |
| System | 0 |
| File | 00_program/0x430287_DebugLogMessageWrite.md |
| Status | written |
| Build order | 1 |
| Tracker | 1025 |
| Rules |  |
| Arguments | stdcall ret 4; text:ptr@[ebp+8] (the text to write, ended by a 0) |
| Returns | none (eax is left as 0x430140 left it) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x430140 DebugLogLineWrite |
| Called by | 0x41099f ReceiveNetworkSaveChunkEnd; 0x41684e ComputerTaskForceSpyAction; 0x419b33 TechnologyMinisterBarSharesSet; 0x41c00e ComputerTaskForceMemberRemove; 0x41c2f8 ComputerTaskForceFill; 0x41f1a0 MemoryAllocationTableAllocate; 0x41f260 MemoryAllocationTableFree; 0x41f6e7 ComputerPlayerLandGroupsNumber; 0x41fac4 WorldContinentsNumber; 0x4207d9; 0x420914; 0x420af4; 0x420c81; 0x421363 SpriteSlotUnlinkAndFree; 0x421569 SpritePlaceAndDraw; 0x421e69 UnitListErrorDebugLogWrite; 0x422204 UnitListAddRecordFromFreeList; 0x42228d UnitListRemoveRecordToFreeList; 0x422318 UnitListMoveUnit; 0x42240c SeaTransportFreeCargoSlotFind; 0x42243d UnitBoardSeaTransport; 0x4224a2 UnitLeaveShip; 0x4227fb UnitRemoveWithCargo; 0x4232da TerritoryCleanUpAfterBattle; 0x42351d TerritoryUnitPlacementCheck; 0x426256 BalloonHelpOpen; 0x426620 SkirineenResourceTradeApply; 0x4275ed SkirineenTechnologyPurchaseApply; 0x427fc0 SkirineenMercenaryPurchaseApply; 0x428b39 BuildingRecordFree; 0x429329 BuildingStart; 0x4298d5 UnitQueueBuildUnits; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x43044d; 0x431074 WorldMapViewSeaUnitIconsDraw; 0x431159 WorldMapViewLandUnitIconsDraw; 0x43159b WorldMapViewTopDownCellRoadsDraw; 0x4336e7; 0x43391d; 0x434649 ColonistsDropOnWorldMapTerritory; 0x43599d; 0x436f73 EventLogEntryAdd; 0x437a58 SaveFileBuildingsBlockWrite; 0x437be7 SaveFileUnitsBlockWrite; 0x4395c0 WorldUnassignedBlocksToTerritoryZero; 0x439be5 ScreenSurfaceBitmapAndDeviceContextMake; 0x43a60f ScreenPictureCopyInClipped; 0x43ba6c SpriteSetSettlementPhaseLoad; 0x43bb8c SpriteSetControlPhaseLoad; 0x43bc64 SpriteSetCombatPhaseLoad; 0x43be88 SpriteSetGlobalAndFontsLoad; 0x43d4d3 SetupStateFiveEmailNotImplemented; 0x441680 NewGamePlayersAndWorldSetup; 0x44253e; 0x443935 RequiredMaterialsCollectAndPay; 0x443aec BuildingOrUnitPay; 0x443c1e ResourceSaleBetweenColonies; 0x444afa CommandNotImplementedYetDebugLineWrite; 0x445380 TakeBackEndTurnApply; 0x44540c CommandFailureDebugLineWrite; 0x445487 BuildingFindByNumber; 0x4454cd UnitFindByNumber; 0x44562e ReceiveUnitMove; 0x445782 ReceiveBuildingStart; 0x4458c0 ReceiveMoveOneWorkerBetweenBuildings; 0x446463 ReceiveEndTurn; 0x446667 ReceiveSynchronizationRandomNumberCheck; 0x4469f6 SendCommandWithText; 0x446b25 NetworkCapsuleQueueAdd; 0x446c4f; 0x446dd6 NetworkSessionDropPlayer; 0x44717a ReceivedCommandApply; 0x448491 SkirineenDealLogAdd; 0x44a0a7 SettlementViewBuildingDraw; 0x44faf7 TextDraw; 0x4522fa; 0x4525df SoundEffectBattleUnitHit; 0x452ab9 BattleViewBuildingHitEffectShow; 0x452b50 SoundEffectBattleUnitDeath; 0x454013 MoviePopUpWindowOpenAndPlay; 0x4542ec AdvisorClipWindowOpenAndPlay; 0x4551f4 SaleOfferSellerDialogProcedure; 0x45541a SaleOfferBuyerDialogProcedure; 0x459d68 SetupJoinNetworkGameDialogProcedure; 0x45ba81 RaceDialogInitialize; 0x45bc7c RaceChoiceApply; 0x45c91e LandingDialogInitialize; 0x45ccc4 LandingHomeTerritoryApply; 0x45dbb8 SkirineenInformationPurchaseApply |
| Data | none |
| Tests |  |

## What it does

Passes a text to 0x430140 DebugLogLineWrite, which adds 'Turn n: text' to the end of DEBUG.TXT.

## How it is used

The debug message routine of the whole program: error and trace texts (failed loads, missing records, network errors) go only to DEBUG.TXT this way, with no box on the screen.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x430287-0x430288
DebugLogLineWrite 0x430140(argument 1)                       ; 0x43028a-0x43028d
frame pop ebp; ret 4                                         ; 0x430292-0x430293
```
