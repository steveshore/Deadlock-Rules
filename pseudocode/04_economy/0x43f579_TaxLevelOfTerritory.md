# 0x43f579 TaxLevelOfTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43f579 |
| Name | TaxLevelOfTerritory |
| Range | 0x43f579-0x43f5dc 99 sha256:28dd0f5ad5bcf5c833c013d78efbe5b20f9fe88e3b25c697c01c57407e71d7e6 |
| System | 4 |
| File | 04_economy/0x43f579_TaxLevelOfTerritory.md |
| Status | written |
| Build order | 0 |
| Tracker | 1347 |
| Rules | F7.1 |
| Arguments | stdcall ret 8; player:ptr@[ebp+8] (not read); territory:ptr@[ebp+0xc] (territory record) |
| Returns | i32@eax the tax level of the territory, 0 to 5 |
| Reads | 0x4ed517:i8 player records + 0xb tax level (0x25e-byte records from 0x4ed50c), indexed by the territory owner; territory + 0x20 (i8 owner), + 0x26 (i8 tax adjustment) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x43f5dc TaxOfTerritory; 0x43fd2c MoraleForecastOfTerritory; 0x45e209 SetTaxRatesDialogReadoutsUpdate |
| Data | none |
| Tests | T3-0x43f579-01 |

## What it does

Gives the tax level of a territory (spec F7.1): the owner colony's tax level (player record + 0xb, a signed byte) plus the territory's own tax adjustment (territory + 0x26, a signed byte, -1, 0 or +1), held to 0 at least and 5 at most. The first argument is not read: the owner is taken from the territory (+ 0x20).

## How it is used

Called by the tax of a territory 0x43f5dc (the rate is the level's entry in the tax rate table), by the morale step 0x43fd2c (index of the tax morale table 0x47f934) and by the territory readouts 0x45e209 (Morale Effect).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -12                       ; 0x43f579-0x43f57c
ptr territory = argument 2                                       ; 0x43f57f
i32 level = sx8(i8[0x4ed517 + sx8(i8[territory + 0x20]) * 0x25e])     # owner's colony tax level ; 0x43f582-0x43f58c
level = level + sx8(i8[territory + 0x26])     # territory tax adjustment ; 0x43f594-0x43f59a
i32 low = 0                                                      ; 0x43f59d-0x43f59f
if low > level (signed), level = low                             ; 0x43f5a2-0x43f5b4
i32 high = 5                                                     ; 0x43f5b7
if high < level (signed), level = high                           ; 0x43f5be-0x43f5d0
return level                                                     ; 0x43f5d3
frame mov esp, ebp; pop ebp; ret 8                               ; 0x43f5d6-0x43f5d9
```
