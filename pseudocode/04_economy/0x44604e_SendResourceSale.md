# 0x44604e SendResourceSale
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44604e |
| Name | SendResourceSale |
| Range | 0x44604e-0x4460a1 83 sha256:7f9c8aa50a702caf741b1020fba4e0a1a7d60f04b100c0f638bb530faf82944f |
| System | 4 |
| File | 04_economy/0x44604e_SendResourceSale.md |
| Status | written |
| Build order | 23 |
| Tracker | 1532 |
| Rules | R7 |
| Arguments | stdcall ret 0x14; source:ptr@[ebp+8] (the seller's territory record); destination:ptr@[ebp+0xc] (the buyer's territory record); resource:i32@[ebp+0x10] (1 to 10); amount:i32@[ebp+0x14]; price:i32@[ebp+0x18] (credits per unit, at most 200) |
| Returns | i32@eax the sale's result: 1 made, 0 not made |
| Reads | source + 0x1a (u16 territory number), + 0x20 (i8 owner); destination + 0x1a (u16 territory number) |
| Writes | none (0x443c1e writes) |
| Random | none |
| Calls | 0x443c1e ResourceSaleBetweenColonies; 0x446945 SendCommand |
| Called by | 0x434904 StockpileDropOnWorldMapTerritory |
| Data | none |
| Tests |  |

## What it does

Makes an accepted sale between colonies on the seller's machine (spec R7): runs the sale 0x443c1e and, when it was made, sends command 40 from the seller (source owner) with the territory pair (source number << 8 | destination number), the offered amount and resource << 8 | price, so the other machines repeat the sale (0x445fd6).

## How it is used

Called by the resource drop 0x434904 when the waiting box 0x4461a4 returns 4.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x44604e-0x446053
ptr destination = argument 2     # the buyer's territory record ; 0x446054
ptr source = argument 1     # the seller's territory record ; 0x446057
i32 sold = ResourceSaleBetweenColonies 0x443c1e(source, destination, argument 3, argument 4, argument 5)     # resource, amount, price per unit ; 0x44605a-0x44606a
if sold != 0                                                     ; 0x44606c-0x44606e
    u16 pair = trunc16((u16[source + 0x1a] << 8) | u16[destination + 0x1a])     # source number << 8 | destination number ; 0x446070-0x446077
    i32 resource_and_price = (argument 3 << 8) | argument 5     # wraps; the price is not masked to 8 bits here ; 0x44607b-0x446081
    SendCommand 0x446945(sx8(i8[source + 0x20]), 0x28, sx16(pair), argument 4, resource_and_price)     # sends command 40 from the seller (source owner) ; 0x446084-0x446093
end
return sold                                                      ; 0x446098
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x14               ; 0x44609a-0x44609e
```
