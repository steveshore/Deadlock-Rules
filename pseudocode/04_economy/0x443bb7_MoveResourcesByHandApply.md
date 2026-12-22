# 0x443bb7 MoveResourcesByHandApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x443bb7 |
| Name | MoveResourcesByHandApply |
| Range | 0x443bb7-0x443c1e 103 sha256:2291ea7406ef65c211e741e098e68ebd0fdd0b5d64a1cc9ed4802f88a5f7b6bb |
| System | 4 |
| File | 04_economy/0x443bb7_MoveResourcesByHandApply.md |
| Status | written |
| Build order | 3 |
| Tracker | 1450 |
| Rules | R6 |
| Arguments | stdcall ret 0xc; source:ptr@[ebp+8] (territory record); destination:ptr@[ebp+0xc] (territory record); amounts:ptr@[ebp+0x10] (11 x i32, amount of resources 0 to 10; resource 0 is not used) |
| Returns | i32@eax the fee paid, or -1 when refused (source unowned, fee above the treasury, or a stock too small) |
| Reads | 0x4ed518:i32 player records + 0xc treasury (0x25e-byte records from 0x4ed50c); source + 0x20 (i8 owner, -1 none) |
| Writes | 0x4ed518:i32 player records + 0xc treasury of the source's owner (fee taken; wraps) |
| Random | none |
| Calls | 0x443f34 ShippingPriceBetweenTerritories; 0x443b8f TransferFeeForAmounts; 0x443b45 ResourcesMoveBetweenTerritories |
| Called by | 0x445f02 ReceiveMoveResourcesByHand; 0x445f7b SendMoveResourcesByHand |
| Data | none |
| Tests |  |

## What it does

Moves amounts of resources from one territory to another and charges the source's owner the shipping fee (spec R6): fee = sum of amount x price per unit (0x443f34, 0x443b8f); refused with -1 when the source has no owner, the fee is above the owner's treasury (signed), or the move fails (0x443b45: a stock too small). The fee is taken only after the move succeeded.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x443bb7-0x443bbc
ptr destination = argument 2                                     ; 0x443bbd
ptr source = argument 1                                          ; 0x443bc0
if sx8(i8[source + 0x20]) + 1 == 0, go to refused     # the source has no owner (-1) ; 0x443bc3-0x443bc8
i32 price = ShippingPriceBetweenTerritories 0x443f34(source, destination)     # per unit, for the source's owner ; 0x443bca-0x443bcc
i32 fee = TransferFeeForAmounts 0x443b8f(source, destination, argument 3, price)     # argument 3: amounts of resources 0 to 10 ; 0x443bd1-0x443bdc
if fee > i32[0x4ed518 + sx8(i8[source + 0x20]) * 0x25e] (signed), go to refused     # owner's treasury ; 0x443bde-0x443bef
if ResourcesMoveBetweenTerritories 0x443b45(source, destination, argument 3) == 0, go to refused     # a stock is too small ; 0x443bf1-0x443bfd
i32[0x4ed518 + sx8(i8[source + 0x20]) * 0x25e] = i32[0x4ed518 + sx8(i8[source + 0x20]) * 0x25e] - fee     # owner's treasury, wraps ; 0x443bff-0x443c09
return fee     # jumps to the frame exit                         ; 0x443c10-0x443c12
refused: return -1                                               ; 0x443c14
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x443c17-0x443c1b
```
