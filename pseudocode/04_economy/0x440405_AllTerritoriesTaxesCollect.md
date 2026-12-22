# 0x440405 AllTerritoriesTaxesCollect
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x440405 |
| Name | AllTerritoriesTaxesCollect |
| Range | 0x440405-0x440456 81 sha256:384a98e17731a1c3271faf5cb3e85615b341cc95357c85f6d5567e45140f75c7 |
| System | 4 |
| File | 04_economy/0x440405_AllTerritoriesTaxesCollect.md |
| Status | written |
| Build order | 2 |
| Tracker | 1368;224 |
| Rules | F7.1; Formulas 7 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); 0x4f2aec:territory 1 record, the loop start (the address is used as a number); 0x47fb68:i16 territory count; 0x4ed50c:player records of 0x25e bytes (the address is used as a number); territory + 0x20 (i8 owner, -1 none); player + 0xc (i32 treasury) |
| Writes | player + 0xc (i32 treasury of each territory's owner) |
| Random | none |
| Calls | 0x43f5dc TaxOfTerritory |
| Called by | 0x4404a9 EconomyStepOfTurn |
| Data | none |
| Tests |  |

## What it does

Economy step L-3 (spec F7.1): for territories 1 to the territory count, each one with an owner adds its tax (0x43f5dc) to its owner's treasury. Only the lower 16 bits of the tax, as a signed number, are added; the treasury wraps.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x440405-0x440409
ptr territory = 0x4f2aec     # territory 1 record, the loop start ; 0x44040a
go to test                                                       ; 0x44040f
loop: if sx8(i8[territory + 0x20]) + 1 != 0     # the territory has an owner (not -1) ; 0x440411-0x440416
    ptr player = 0x4ed50c + sx8(i8[territory + 0x20]) * 0x25e     # owner's player record ; 0x440418-0x440422
    i32 tax = TaxOfTerritory 0x43f5dc(player, territory)         ; 0x440428-0x44042a
    i32[player + 0xc] = i32[player + 0xc] + sx16(trunc16(tax))     # treasury; only the lower 16 bits of the tax, signed, are added; wraps ; 0x44042f-0x440432
end
territory = territory + 0x6ce     # next territory record        ; 0x440435
test: if territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned), go to loop     # up to the last territory (territory count) ; 0x44043b-0x440450
frame pop esi; pop ebx; pop ebp; ret                             ; 0x440452-0x440455
```
