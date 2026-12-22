# 0x445ed8 SendTerritoryTaxAdjustment
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445ed8 |
| Name | SendTerritoryTaxAdjustment |
| Range | 0x445ed8-0x445f02 42 sha256:2d35c4ed5ed5fa564685335d742070f3891dbb0c9c603fae877a477a410b8047 |
| System | 4 |
| File | 04_economy/0x445ed8_SendTerritoryTaxAdjustment.md |
| Status | written |
| Build order | 23 |
| Tracker | 1528 |
| Rules | P10 + F37.9 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number); territory:i32@[ebp+0xc] (territory number); adjustment:i32@[ebp+0x10] (-1, 0 or +1) |
| Returns | none (eax is left as 0x4335f3 left it) |
| Reads | none |
| Writes | none (0x4335f3 writes) |
| Random | none |
| Calls | 0x446945 SendCommand; 0x4335f3 TerritoryTaxAdjustmentApply |
| Called by | 0x418b83 LaborMinisterMuseumWantedAndTerritoryTaxSet; 0x45e517 SetTaxRatesDialogCommand |
| Data | none |
| Tests |  |

## What it does

Sets a territory's tax adjustment (spec P10, F37.9): sends command 34 with the player, territory and adjustment (0x446945), then applies it on this machine with 0x4335f3.

## How it is used

Called by the Set Tax Rates dialog's OK (0x45e517) for each local territory whose adjustment changed, and by the computer players' tax step (0x418b83) with -1, +1 or 0 by morale.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x445ed8-0x445edd
i32 adjustment = argument 3     # -1, 0 or +1 ; 0x445ede
i32 territory = argument 2     # territory number ; 0x445ee1
i32 player = argument 1     # player number ; 0x445ee4
SendCommand 0x446945(player, 0x22, territory, adjustment, 0)     # sends command 34 ; 0x445ee7-0x445eee
TerritoryTaxAdjustmentApply 0x4335f3(player, territory, adjustment)     # and applies it on this machine ; 0x445ef3-0x445ef6
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x445efb-0x445eff
```
