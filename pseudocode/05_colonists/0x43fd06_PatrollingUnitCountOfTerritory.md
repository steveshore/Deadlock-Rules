# 0x43fd06 PatrollingUnitCountOfTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43fd06 |
| Name | PatrollingUnitCountOfTerritory |
| Range | 0x43fd06-0x43fd2c 38 sha256:b78aa9afbefd69aaf92cd630ecfd285b4048d6fbee7f1ef6af02a3993cd22f63 |
| System | 5 |
| File | 05_colonists/0x43fd06_PatrollingUnitCountOfTerritory.md |
| Status | written |
| Build order | 0 |
| Tracker | 1360 |
| Rules | Formulas 6 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | i32@eax the number of units on Patrol (mission 9) in the territory's defender list, 0 or more |
| Reads | territory + 0x76 (ptr first defender); unit + 0x25 (i8 mission, 9 = Patrol), + 0x54 (ptr next unit) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x43fd2c MoraleForecastOfTerritory |
| Data | none |
| Tests | T3-0x43fd06-01 |

## What it does

Counts the units on Patrol (mission 9) in the territory's defender list (territory + 0x76, linked by unit + 0x54).

## How it is used

The morale forecast 0x43fd2c negates the count as morale component 3, P (Formulas 6 .52394).

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x43fd06-0x43fd07
i32 count = 0                                                ; 0x43fd09
ptr territory = argument 1                                   ; 0x43fd0b
ptr unit = u32[territory + 0x76]     # first unit of the defender list ; 0x43fd0e
if unit != 0                                                 ; 0x43fd11-0x43fd13
    while unit != 0     # loop test at the bottom            ; 0x43fd22-0x43fd24
        if sx8(i8[unit + 0x25]) == 9, count = count + 1     # mission 9, Patrol ; 0x43fd15-0x43fd1e
        unit = u32[unit + 0x54]     # next unit              ; 0x43fd1f
    end
end
return count                                                 ; 0x43fd26
frame pop ebp; ret 4                                         ; 0x43fd28-0x43fd29
```
