# 0x43fb03 FoodNeedOfTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43fb03 |
| Name | FoodNeedOfTerritory |
| Range | 0x43fb03-0x43fb19 22 sha256:7c4a2d9491925e20dcf9696784ed04f693359adce6d40628affc39361fbfafa0 |
| System | 12 |
| File | 12_computer_players/0x43fb03_FoodNeedOfTerritory.md |
| Status | written |
| Build order | 0 |
| Tracker | 1355 |
| Rules | Formulas 5; F23.5 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | i32@eax the territory's colonists / 100 (food need) |
| Reads | territory+0x30:i16 population (colonists) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x418a68 LaborMinisterFoodNeedOfColony; 0x43f3b8 ColonySummaryAddTerritory; 0x43fb19 FoodAndEnergyNeedsRecord; 0x43fb62 EatFoodInAllTerritories |
| Data | none |
| Tests | T3-0x43fb03-01 |

## What it does

Gives a territory's population (+ 0x30) divided by 100, signed, rounding toward zero (populations are not negative in play): its food need per turn (Formulas 5).

## How it is used

Read as the food need by L-5 FoodAndEnergyNeedsRecord 0x43fb19, L-7 EatFoodInAllTerritories 0x43fb62 and the Labor minister's need 0x418a68 (F33.13), and taken off the net change of food (+0x50) by the colony summary 0x43f3b8 (.344005); the pair of EnergyNeedOfTerritory 0x43fa9a.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43fb03-0x43fb04
ptr territory = argument 1     # territory record                ; 0x43fb06
i32 population = sx16(i16[territory + 0x30])     # colonists     ; 0x43fb09
return population / 100     # signed division, rounds toward zero, the quotient is kept ; 0x43fb0d-0x43fb13
frame pop ebp; ret 4                                             ; 0x43fb15-0x43fb16
```
