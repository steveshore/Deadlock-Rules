# 0x440678 RandomBelowLimit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x440678 |
| Name | RandomBelowLimit |
| Range | 0x440678-0x440696 30 sha256:990b281db7b7a89e71b1fcf29f06a321e4b22f36a5876ab94bdc6eb2a48f50a4 |
| System | 2 |
| File | 02_turn_flow/0x440678_RandomBelowLimit.md |
| Status | written |
| Build order | 1 |
| Tracker | 1372 |
| Rules | Formulas 30 |
| Arguments | stdcall ret 8; limit:i32@[ebp+8]; unused:u32@[ebp+0xc] (never read) |
| Returns | i32@eax random number from 0 up to, but not including, the limit; 0 when the limit is 0 (a negative limit, which no caller passes, gives the draw modulo the limit's absolute value; idiv after cdq never faults here) |
| Reads | none |
| Writes | none |
| Random | second generator x1 @0x440683 |
| Calls | 0x4636fc SecondGeneratorNext |
| Called by | 0x42a312 TerritoryProductionBarsApply; 0x43c420 ArtifactsAndNativeShrinesPlacement; 0x43c4a4 ResourceBonusSquareAdd; 0x43c515 ResourceBonusSquareRemove; 0x43c563 TerritorySquareKindsAndBonusesRoll; 0x440045 RiotEffectsOnTerritory; 0x4401ae RiotsAndDefectionsInTerritory; 0x441680 NewGamePlayersAndWorldSetup; 0x441aea ArtifactFind; 0x447f22 EventHandlerPlague; 0x44800e EventHandlerHappyColonists; 0x4480bf EventHandlerNewBonus; 0x44813d EventHandlerNoBonus; 0x4481bb EventHandlerNativeJoin; 0x448271 EventHandlerEarthquake; 0x448417 EventHandlerCropPlague; 0x448560 SkirineenScandalRoll; 0x448774 RandomEventTurnStep; 0x450fc8 TechnologyToStealPick; 0x451025; 0x451067 UnitExperienceGain; 0x4510df UncloakEnemyCovertUnitsInTerritory; 0x4511dc SpyCaughtRollAndRemove; 0x451365 MissionPassResultsApply; 0x45b76c FreeRaceRandomPick; 0x45ba81 RaceDialogInitialize; 0x45c91e LandingDialogInitialize |
| Data | none |
| Tests | T3-0x440678-01 |

## What it does

Returns a random whole number from 0 up to, but not including, the limit given (spec F30 .428165). For example, a limit of 6 gives 0 to 5. It takes one draw from SecondGeneratorNext (0 to 2,147,483,647) and returns the remainder after dividing that draw by the limit. A limit of 0 returns 0 and draws nothing, so the generator does not move.

The division is signed (`idiv`). The draw is never negative, so the remainder is never negative either, even for a negative limit. The routine takes two arguments and removes both (`ret 8`), but it never reads the second one.

## How it is used

Most game rules get their random numbers here (46 call sites, one of them (0x45103b) in code that never runs): riots and defections, random events, Skirineen scandals, artifacts and free technologies, uncloaking, experience, covert missions, production-bar effects and new-game placements.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                          ; 0x440678-0x44067b
i32 limit = i32[ebp + 8]          # second argument [ebp + 12] is never read ; 0x44067c
if limit == 0                                                   ; 0x44067f-0x440681
    i32 result = 0                # no draw                     ; 0x44068f
else
    i32 draw = SecondGeneratorNext()        # 0x4636fc, 0..2147483647 ; 0x440683
    result = draw remainder limit # idiv: signed, rounds toward zero; keep the remainder; then jump to the end ; 0x440688-0x44068d
end
return result                                                    ; 0x440693
frame pop ebx; pop ebp; ret 8 (removes both arguments), returns result ; 0x440691-0x440693
```
