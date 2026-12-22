# 0x4510df UncloakEnemyCovertUnitsInTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4510df |
| Name | UncloakEnemyCovertUnitsInTerritory |
| Range | 0x4510df-0x45115a 123 sha256:a8abb8f47fc3a309b1b3ff31cf919a3679609867c5d3860e2c890bd7985b6851 |
| System | 10 |
| File | 10_missions_events/0x4510df_UncloakEnemyCovertUnitsInTerritory.md |
| Status | written |
| Build order | 2 |
| Tracker | 1799 |
| Rules | F27.3 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (colony of the unit on the Uncloak mission); territory:ptr@[ebp+0xc] (territory record where it stands) |
| Returns | none |
| Reads | territory + 0x7a (ptr invaders list), + 0x76 (ptr defenders list); unit + 0x8 (i8 owner), + 0x54 (ptr next unit in the list) |
| Writes | unit + 0x25 (u8 mission, set to 0 none) |
| Random | second generator xN @0x45110b,0x45113f loop |
| Calls | 0x422ff1 UnitIsOnCovertMission; 0x440678 RandomBelowLimit |
| Called by | 0x451365 MissionPassResultsApply |
| Data | none |
| Tests | T3-0x4510df-01 |

## What it does

Walks the territory's invaders list and then its defenders list; each unit of another colony that is on a covert mission (UnitIsOnCovertMission 0x422ff1, missions 1 to 6) loses its mission (set to 0) when RandomBelowLimit(2) gives 0.

## How it is used

Draw order: one RandomBelowLimit(2, 'Uncloak') per qualifying unit (another colony's, on a covert mission), invaders in list order first (0x45110b), then defenders in list order (0x45113f); other units draw nothing, and UnitIsOnCovertMission 0x422ff1 draws nothing. Called by the first mission pass 0x451365 for a unit on Uncloak (0x451427), with the unit's colony and its territory.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x4510df-0x4510e4
ptr territory = argument 2                                       ; 0x4510e5
i32 player = argument 1     # the colony of the unit on Uncloak  ; 0x4510e8
ptr unit = u32[territory + 0x7a]     # head of the invaders list ; 0x4510eb
while unit != 0     # tested before the first pass at 0x4510ee and at the end of each pass ; 0x4510ee-0x4510f0, 0x45111b-0x45111d
{
    if player != sx8(i8[unit + 0x8])     # a unit of another colony ; 0x4510f2-0x4510f8
        if UnitIsOnCovertMission 0x422ff1(unit) != 0     # mission 1 to 6 ; 0x4510fa-0x451102
            if RandomBelowLimit 0x440678(2, "Uncloak") == 0, u8[unit + 0x25] = 0     # 1 in 2: the mission becomes none ; 0x451104-0x451114
        end
    end
    unit = u32[unit + 0x54]     # next unit in the list          ; 0x451118
}
unit = u32[territory + 0x76]     # head of the defenders list    ; 0x45111f
while unit != 0     # tested before the first pass at 0x451122 and at the end of each pass ; 0x451122-0x451124, 0x45114f-0x451151
{
    if player != sx8(i8[unit + 0x8])     # a unit of another colony ; 0x451126-0x45112c
        if UnitIsOnCovertMission 0x422ff1(unit) != 0     # mission 1 to 6 ; 0x45112e-0x451136
            if RandomBelowLimit 0x440678(2, "Uncloak") == 0, u8[unit + 0x25] = 0     # 1 in 2: the mission becomes none ; 0x451138-0x451148
        end
    end
    unit = u32[unit + 0x54]     # next unit in the list          ; 0x45114c
}
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x451153-0x451157
```
