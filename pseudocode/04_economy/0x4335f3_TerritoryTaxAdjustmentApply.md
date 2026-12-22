# 0x4335f3 TerritoryTaxAdjustmentApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4335f3 |
| Name | TerritoryTaxAdjustmentApply |
| Range | 0x4335f3-0x43362a 55 sha256:c307041d49b9f9c7f06112106d8565bf37362efcece8f961bd6770e4bf56d44a |
| System | 4 |
| File | 04_economy/0x4335f3_TerritoryTaxAdjustmentApply.md |
| Status | written |
| Build order | 0 |
| Tracker | 1090 |
| Rules | P10 |
| Arguments | stdcall ret 12; player:i32@[ebp+8]; territory:i32@[ebp+0xc] (territory number); adjustment:i32@[ebp+0x10] (-1, 0 or +1) |
| Returns | none (eax is left holding the adjustment) |
| Reads | 0x4f243e:i8 territory owner (territory array 0x4f241e + 0x20, records of 0x6ce bytes) |
| Writes | 0x4f2444:u8 territory tax adjustment (territory array 0x4f241e + 0x26) |
| Random | none |
| Calls | none |
| Called by | 0x445eba ReceiveTerritoryTaxAdjustment; 0x445ed8 SendTerritoryTaxAdjustment |
| Data | none |
| Tests |  |

## What it does

Sets a territory's own tax adjustment (spec P10, command 34): when the territory's owner (signed byte at 0x4f241e + 0x6ce x territory + 0x20) is the player, and the adjustment is -1, 0 or +1 (signed compare), its low byte is stored at territory + 0x26. Otherwise nothing changes. The territory's tax level is the colony level plus this adjustment, kept within the six levels (spec .53032).

## How it is used

Called by 0x445eba, the handler of command 34, and by 0x445ed8, which sets the adjustment for a player and also sends it to the other players (0x446945).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4335f3-0x4335f4
i32 adjustment = argument 3                                      ; 0x4335f6
i32 territory = argument 2                                       ; 0x4335f9
if sx8(i8[0x4f241e + territory * 0x6ce + 0x20]) owner == argument 1 player     # 0x4f243e ; 0x4335fc-0x43360d
    and adjustment >= -1 (signed) and adjustment <= 1 (signed)   ; 0x43360f-0x433617
{
    u8[0x4f241e + territory * 0x6ce + 0x26] tax_adjustment = trunc8(adjustment)     # 0x4f2444 ; 0x433619-0x43361f
}
frame pop ebp; ret 12                                            ; 0x433626-0x433627
```
