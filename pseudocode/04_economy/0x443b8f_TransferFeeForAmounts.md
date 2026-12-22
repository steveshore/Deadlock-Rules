# 0x443b8f TransferFeeForAmounts
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x443b8f |
| Name | TransferFeeForAmounts |
| Range | 0x443b8f-0x443bb7 40 sha256:6e95006fcdba89b25ec36cd3a636bc10151b4111833542fa2769cbfbe200bcee |
| System | 4 |
| File | 04_economy/0x443b8f_TransferFeeForAmounts.md |
| Status | written |
| Build order | 0 |
| Tracker | 1449 |
| Rules | R6 |
| Arguments | stdcall ret 16; source:ptr@[ebp+8] (not read); destination:ptr@[ebp+0xc] (not read); amounts:ptr@[ebp+0x10] (i32 per resource, 1 to 10 used); price:i32@[ebp+0x14] (per-unit route price) |
| Returns | i32@eax the fee: the sum over resources 1 to 10 of amount x price, 32-bit, wraps |
| Reads | amounts + 4 x resource (i32, resources 1 to 10) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x443bb7 MoveResourcesByHandApply |
| Data | none |
| Tests |  |

## What it does

Gives the fee for moving resources by hand (spec R6): the sum over resources 1 to 10 (Food to Art; resource 0 is not counted) of amount x price, where price is the per-unit route price the caller worked out. Every product and the sum are 32-bit signed and wrap; nothing is rounded. The first two arguments, the two territories, are not read.

## How it is used

Its only caller is 0x443bb7, the handler of command 37 (spec R6), which passes the source and destination territories, the amounts and the per-unit price from 0x443f34 (Formulas 22), and refuses the move when the fee is more than the colony's credits.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi                      ; 0x443b8f-0x443b93
i32 price = argument 4                                           ; 0x443b94
ptr amounts = argument 3                                         ; 0x443b97
i32 fee = 0                                                      ; 0x443b9a
i32 resource = 1                                                 ; 0x443b9c
loop: fee = fee + i32[amounts + resource * 4] * price     # signed, lower 32 bits kept; the sum wraps ; 0x443ba1-0x443ba7
resource = resource + 1                                          ; 0x443ba9
if resource < 11 (signed), go to loop                            ; 0x443baa-0x443bad
return fee                                                       ; 0x443baf
frame pop esi, ebx; pop ebp; ret 16                              ; 0x443bb1-0x443bb4
```
