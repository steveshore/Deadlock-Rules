# 0x443c1e ResourceSaleBetweenColonies
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x443c1e |
| Name | ResourceSaleBetweenColonies |
| Range | 0x443c1e-0x443d36 280 sha256:dccb13677fdbea20059725c92baeb1f3ba59c93dd70ce865c94e5edc75d61985 |
| System | 4 |
| File | 04_economy/0x443c1e_ResourceSaleBetweenColonies.md |
| Status | written |
| Build order | 20 |
| Tracker | 1451 |
| Rules | F22.2; R7 + F22.1 |
| Arguments | stdcall ret 0x14; source:ptr@[ebp+8] (the seller's territory record); destination:ptr@[ebp+0xc] (the buyer's territory record); resource:i32@[ebp+0x10] (resource number, 1 to 10); amount:i32@[ebp+0x14] (units offered); price:i32@[ebp+0x18] (credits per unit to the seller) |
| Returns | i32@eax 1 when the sale was made, 0 when the source has no owner or the source no longer holds the amount (0x443b45) |
| Reads | 0x4ed518:i32 player records + 0xc treasury (0x25e-byte records from 0x4ed50c), of the buyer (destination owner) and the seller (source owner); 0x47fa78:u32 local player record (pointer passed to 0x44c27b); source + 0x20 (i8 owner); destination + 0x20 (i8 owner) |
| Writes | 0x4ed518:i32 player records + 0xc treasury: buyer minus (shipping + price) x amount when it can pay, seller plus amount x price; local amounts (11 x i32, the cut amount at the resource's place) passed to 0x443b45, which moves the stock |
| Random | none |
| Calls | 0x45f34c; 0x443f34 ShippingPriceBetweenTerritories; 0x443b45 ResourcesMoveBetweenTerritories; 0x430287 DebugLogMessageWrite; 0x44c27b ToolbarReadoutsRefresh |
| Called by | 0x445fd6 ReceiveResourceSale; 0x44604e SendResourceSale |
| Data | none |
| Tests |  |

## What it does

Carries out a sale of one resource between colonies (spec R7, F22.1): the buyer (destination owner) owes (shipping price per unit 0x443f34 + price) x amount; when its treasury is below that, the amount is cut to treasury / (shipping + price) (signed, rounds toward zero), or to the whole treasury when shipping + price is 0 or less. The amount is moved by 0x443b45; if that fails nothing else happens and 0 is returned. Otherwise the buyer pays the recomputed cost if its treasury covers it (else only a DEBUG.TXT line 'Not enough money in _SellMaterials' and no charge), and the seller is always paid amount x price; products are 32-bit signed with the low 32 bits kept.

## How it is used

Run on the seller's machine by 0x44604e after the buyer accepted, and on every other machine by the command 40 receiver 0x445fd6, so each machine applies the same sale.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x30; push ebx; push esi; push edi ; 0x443c1e-0x443c26
i32 price = argument 5     # credits per unit the buyer pays the seller ; 0x443c27
i32 amount = argument 4     # units of the resource ; 0x443c2a
ptr destination = argument 2     # the buyer's territory record ; 0x443c2d
ptr source = argument 1     # the seller's territory record ; 0x443c30
if sx8(i8[source + 0x20]) == -1, go to refused     # source has no owner (inc gives 0) ; 0x443c33-0x443c38
call 0x45f34c(address of amounts, 0, 0x2c)     # memset: i32 amounts[11] (local_0x30) all 0 ; 0x443c3e-0x443c4b
i32 shipping = call 0x443f34(source, destination)     # shipping price per unit between the two territories ; 0x443c4e-0x443c57
i32 cost = lower32((shipping + price) * amount)     # one-operand imul, signed, upper half dropped ; 0x443c59-0x443c5e
if i32[0x4ed518 + sx8(i8[destination + 0x20]) * 0x25e] < cost (signed)     # player records + 0xc treasury of the buyer (destination owner) ; 0x443c61-0x443c75
    if shipping + price > 0 (signed)                             ; 0x443c77-0x443c7c
        amount = i32[0x4ed518 + sx8(i8[destination + 0x20]) * 0x25e] / (shipping + price)     # buyer's treasury; signed, rounds toward zero, quotient kept ; 0x443c7e-0x443c99
    else
        amount = i32[0x4ed518 + sx8(i8[destination + 0x20]) * 0x25e]     # the buyer's whole treasury ; 0x443c9b-0x443ca5
    end
end
cost = lower32((shipping + price) * amount)     # signed, low 32 bits kept ; 0x443cac-0x443cb1
amounts[argument 3] = amount     # argument 3 is the resource number, 1 to 10 ; 0x443cb4-0x443cb7
if ResourcesMoveBetweenTerritories 0x443b45(source, destination, address of amounts) == 0, go to refused     # the source lacks the amount ; 0x443cbb-0x443cca
if i32[0x4ed518 + sx8(i8[destination + 0x20]) * 0x25e] >= cost (signed) ; 0x443ccc-0x443ce0
    i32[0x4ed518 + sx8(i8[destination + 0x20]) * 0x25e] = i32[0x4ed518 + sx8(i8[destination + 0x20]) * 0x25e] - cost     # the buyer pays ; 0x443ce2-0x443cf6
else
    DebugLogMessageWrite 0x430287(0x480026)     # DEBUG.TXT line 'Not enough money in _SellMaterials'; the buyer pays nothing ; 0x443cf8-0x443cfd
end
i32[0x4ed518 + sx8(i8[source + 0x20]) * 0x25e] = i32[0x4ed518 + sx8(i8[source + 0x20]) * 0x25e] + lower32(amount * price)     # the seller (source owner) is paid either way ; 0x443d02-0x443d12
ToolbarReadoutsRefresh 0x44c27b(u32[0x47fa78])     # redraws the readouts of the local player record ; 0x443d19-0x443d1f
return 1                                                         ; 0x443d24-0x443d29
refused: return 0                                                ; 0x443d2b
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14 ; 0x443d2d-0x443d33
```
