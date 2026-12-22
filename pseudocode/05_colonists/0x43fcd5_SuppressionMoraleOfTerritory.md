# 0x43fcd5 SuppressionMoraleOfTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43fcd5 |
| Name | SuppressionMoraleOfTerritory |
| Range | 0x43fcd5-0x43fd06 49 sha256:1948e1ad5d44129f5b9d7c507fb57284fd336bdb61a0e64a1ffbb77a64c266d6 |
| System | 5 |
| File | 05_colonists/0x43fcd5_SuppressionMoraleOfTerritory.md |
| Status | written |
| Build order | 3 |
| Tracker | 1359 |
| Rules | F6.1 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | i32@eax the suppression morale bonus S: the total attack of the units on Suppress Population in the territory's defender list, 0 or more |
| Reads | territory+0x76:ptr first defender; unit+0x25:i8 mission (12 Suppress Population); unit+0x54:ptr next unit |
| Writes | none |
| Random | none |
| Calls | 0x423b25 AttackOfMapUnit |
| Called by | 0x43fd2c MoraleForecastOfTerritory; 0x4401ae RiotsAndDefectionsInTerritory |
| Data | none |
| Tests | T3-0x43fcd5-01 |

## What it does

Walks the territory's defender list (territory + 0x76, linked through unit + 0x54) and adds up the attack (0x423b25) of every unit whose mission (unit + 0x25) is 12, Suppress Population; the owner of the unit is not checked.

## How it is used

Gives component 5 (suppression, S) of the morale forecast 0x43fd2c (F6.1); the defection step 0x4401ae uses the same number as the % chance that colonists defect (F28.3).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x43fcd5-0x43fcd9
i32 suppression = 0                                              ; 0x43fcda
ptr territory = argument 1                                       ; 0x43fcdc
ptr unit = u32[territory + 0x76]     # first defender            ; 0x43fcdf
while unit != 0     # tested before the first unit and again after each one ; 0x43fce2-0x43fce4, 0x43fcfa-0x43fcfc
    if sx8(i8[unit + 0x25]) == 12     # mission 12, Suppress Population ; 0x43fce6-0x43fced
        suppression = suppression + call 0x423b25(unit)     # attack of the map unit as the battle code works it out ; 0x43fcef-0x43fcf5
    end
    unit = u32[unit + 0x54]     # next unit                      ; 0x43fcf7
end
return suppression                                               ; 0x43fcfe
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x43fd00-0x43fd03
```
