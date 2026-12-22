# 0x428d9a FinishedBuildingOfFamilyFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x428d9a |
| Name | FinishedBuildingOfFamilyFind |
| Range | 0x428d9a-0x428ddf 69 sha256:c37b3bedda358a6bdbbee5a6c7b1345a9705311e86956fb54568ff10e28fbbc5 |
| System | 4 |
| File | 04_economy/0x428d9a_FinishedBuildingOfFamilyFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 920 |
| Rules | F7.1 |
| Arguments | stdcall ret 12; territory:ptr@[ebp+8] (territory record); family:i32@[ebp+0xc] (building family, building record + 5); first_square:i32@[ebp+0x10] (0 to 35) |
| Returns | i32@eax the first square from first_square to 35 that holds a finished building of the family, else -1 |
| Reads | territory + 0x154 + 32 x square (ptr building record of the square); building + 5 (i8 family), + 0x14 (u16 labor left) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x414949 ComputerPlayerColonistsToSmallTerritoriesMove; 0x418d21 LaborMinisterHousingWanted; 0x41a076 WarMinisterWarheadLaunchSiteFind; 0x41ba63 WarMinisterOrders; 0x422521 TerritoryHasRoomForUnitType; 0x4229fb RouteSearchStep; 0x43161d WorldMapViewTopDownSettlementMarkerDraw; 0x4318af WorldMapViewBuildingIconsDraw; 0x432b3a WorldMapViewIsometricSettlementMarkerDraw; 0x43f5dc TaxOfTerritory; 0x441c11 SeenLevelOfTerritoryForPlayer; 0x453109 VictoryTerritoryAndCityCenterCount |
| Data | none |
| Tests | T3-0x428d9a-01 |

## What it does

Finds a finished building of a family in a territory: it looks at the squares from first_square up to 35 in turn and returns the first square whose building pointer (territory + 0x154 + 32 x square) is set, whose building's family (signed byte building + 5) is the one asked for, and whose labor left (16-bit value building + 0x14) is 0, that is, built. It returns -1 when there is none, also when first_square is 36 or more. The family compare is signed and the square compare is signed.

## How it is used

Called from twelve places, among them the tax of a territory 0x43f5dc (family 9, from square 0; spec F7.1), victory checks (F25.2), computer players (F33.15) and displays (0x431... routines, 0x453109).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi                      ; 0x428d9a-0x428d9e
i32 family = argument 2                                          ; 0x428d9f
ptr territory = argument 1                                       ; 0x428da2
i32 square = argument 3                                          ; 0x428da5
if square >= 36 (signed), go to none                             ; 0x428da8-0x428dab
look: ptr building = u32[territory + square * 32 + 0x154]        ; 0x428dad-0x428db2
if building != 0 and sx8(i8[building + 5]) family == family and u16[building + 0x14] labor_left == 0 ; 0x428db9-0x428dca
{
    return square                                                ; 0x428dcc-0x428dce
}
square = square + 1                                              ; 0x428dd0
if square < 36 (signed), go to look                              ; 0x428dd1-0x428dd4
none: return -1                                                  ; 0x428dd6
frame pop esi, ebx; pop ebp; ret 12                              ; 0x428dd9-0x428ddc
```
