# 0x440696 FirstGeneratorNext
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x440696 |
| Name | FirstGeneratorNext |
| Range | 0x440696-0x4406b8 34 sha256:ee55f080d2ede587702b57a5696b744805037789461a2ba2f99d9fc4e58a3983 |
| System | 2 |
| File | 02_turn_flow/0x440696_FirstGeneratorNext.md |
| Status | written |
| Build order | 0 |
| Tracker | 1373 |
| Rules | Formulas 30 |
| Arguments | none |
| Returns | u32@eax random number 0 to 32,767 |
| Reads | 0x4dd924:u32 first generator seed |
| Writes | 0x4dd924:u32 first generator seed |
| Random | none |
| Calls | none |
| Called by | 0x4115ba SenatorBobSetup; 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411ea8 TechademusSetup; 0x411f14 TechademusTurn; 0x413ee2 ComputerPlayerUnitMissionsAssign; 0x4140a9 ComputerPlayerEnemyAndTaskForceKindChoose; 0x41447d ComputerPlayerWarDeclare; 0x414a20 ComputerPlayerEmptyTerritoriesRaze; 0x414f00 ComputerPlayerPersonalityChange; 0x415138 PsychoPsusieMessageReaction; 0x4153dd ComputerPlayerEventMessageReaction; 0x4155b6 ComputerPlayerDiplomaticTauntsSend; 0x415727 ComputerPlayerReplyMessageTypeFirstGeneratorRoll; 0x415775 ComputerPlayerDiplomacyMessageReaction; 0x41684e ComputerTaskForceSpyAction; 0x417774 ComputerPlayerRaceOpeningScriptChoose; 0x41b376 WarMinisterWantedBuildingChoose; 0x41b6aa WarMinisterColonizerExpandTaskForcesForm; 0x41e103 ComputerTaskForceExploreAction; 0x41e4e3 ComputerTaskForceReserveAndDefendAction; 0x41e6cf ComputerTaskForcePummelAction; 0x41e9c2 ComputerTaskForceOwnSeasEnemyTransportTargetPick; 0x41eaf4 ComputerTaskForceOwnSeasAction; 0x421ac3 SpriteScriptsAndMovesStep; 0x427181 MercenaryLandingDialogInitialize; 0x427211 MercenaryLandingDialogCommand; 0x4273be SkirineenTechnologyOffersChooseForTurn; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x42aa11 VideoDiplomacyClipPickLeastPlayed; 0x42aaa3 AdvisorClipPickIdleName; 0x42aff0 DiplomaticNoticeTextBuildAndShow; 0x42b445 SkirineenVisitCheckAndSchedule; 0x42fc40; 0x42fe65 CopyProtectionCheck; 0x43561d ResearchReportCommand; 0x4359ac SkirineenMarketOpenByPlayer; 0x435a8b HelpButtonCommand; 0x4364c0 EventMessageDialogEntryShow; 0x436b07 EventMessageHandlerTechnologyResults; 0x43817a SaveFileComputerPlayersBlockRead; 0x43d7fc SetupPlanetTypeDialogRun; 0x448f63 SettlementPictureGroundNoiseTableFill; 0x4496e9 SettlementPictureGroundShadesSmooth; 0x44e95a SoundEffectLoadIntoChannel; 0x44edba SoundEffectPlayAtRandomPitch; 0x44ede2 SoundEffectPlayAtVolumeAndRandomPitch; 0x44f098 AmbienceSlotsRun; 0x44f5a3 MusicNextTrackPickAndStart; 0x450634 ComputerTaskForceAttackCommittedBattleOrdersSet; 0x450b7e ComputerTaskForceAttackSplitIntoSuicide; 0x450ccc ComputerTaskForceSuicideAction; 0x450d1b ComputerTaskForceAttackAndGhostsAction; 0x451d7e SettlementRoadTrafficDirectionChoose; 0x451eb0 SettlementRoadTrafficMoverStart; 0x45254c BattleExplosionMake; 0x452815 SoundEffectBattleCries; 0x45287b SoundEffectJuggernautLoopStart; 0x452b50 SoundEffectBattleUnitDeath; 0x45af0f ResearchDialogCommand |
| Data | none |
| Tests | T3-0x440696-01 |

## What it does

Draws the next number from the first random-number generator and returns it, from 0 to 32,767 (spec F30 .78494). Its seed is one 32-bit number at 0x4dd924. One draw sets seed = seed × 1,103,515,245 (0x41C64E6D) + 12,345 (0x3039), keeping the lower 32 bits. The result is bits 16 to 30 of the new seed.

## How it is used

102 call sites, two of them in code that never runs (0x42fc8f, and 0x436b7f, which is for the limited version only), draw from it: mainly the computer players, the Skirineen and mercenary dialogs, advisor clips, sounds and music, and battle playback. FirstGeneratorSetSeed (0x4406b8) sets its seed at startup from the Windows clock. The Juggernaut engine sound (0x45287b) also sets the seed for a moment and then puts a drawn number back, which changes the rest of the stream (see FirstGeneratorSetSeed). From turn 20 the copy check 0x42fe65 also draws from it each time it runs: on every 66-millisecond tick of the main window's timer (0x444445, call at 0x444496), during play on every tick of the map-area window's timer too (0x4257c9 calls 0x444445), and once in the orders step (0x4362da) (spec Formulas 30 .496108).

## Pseudocode

```
u32 seed = u32[0x4dd924] first_generator_seed * 1103515245 + 12345   # keep the lower 32 bits (wraps) ; 0x440696-0x4406a0
u32[0x4dd924] first_generator_seed = seed                       ; 0x4406a5
u32 result = (u32[0x4dd924] >> 16) & 0x7fff    # re-read; bits 16 to 30: 0..32767 ; 0x4406aa-0x4406b2
return result                                                    ; 0x4406b7
frame ret, returns result                                       ; 0x4406b7
```
