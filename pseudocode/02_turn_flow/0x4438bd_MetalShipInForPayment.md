# 0x4438bd MetalShipInForPayment
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4438bd |
| Name | MetalShipInForPayment |
| Range | 0x4438bd-0x443935 120 sha256:374ca1c61260860fdec809df00e3c702ad91a8086fff9bfd30899ad0191ea4d5 |
| System | 2 |
| File | 02_turn_flow/0x4438bd_MetalShipInForPayment.md |
| Status | written |
| Build order | 9 |
| Tracker | 1445 |
| Rules | F23.5; R1 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record that pays; stock of resource k at + 0x3a + 4 x k); owed:i32@[ebp+0xc] (metal value still owed, more than the territory's metal value when 0x443935 calls) |
| Returns | none (eax is left holding the units counted in the last pass, or as the caller left it when owed is 0 or less; 0x443935 does not read it) |
| Reads | 0x47ff78:i32 metal order (4 32-bit values: resources 7 triidium, 6 endurium, 5 steel, 4 iron); 0x47ff88:i32 metal values (4 32-bit values: 10, 5, 5, 1); territory + 0x3a + 4 x resource (i32 stock of the metal, read after the shipment) |
| Writes | none (stocks and the treasury change inside MaterialCollectByShipping 0x4440a0) |
| Random | none |
| Calls | 0x4440a0 MaterialCollectByShipping |
| Called by | 0x443935 RequiredMaterialsCollectAndPay |
| Data | formula_tables.json#tables.metal_order; formula_tables.json#tables.metal_value |
| Tests |  |

## What it does

Ships metal into a territory for a metal cost (R1): for triidium, endurium, steel and iron in turn, while the value r (starting at owed) is above 0, it asks MaterialCollectByShipping 0x4440a0 (ship and pay) for r / value rounded up units of that metal (signed division of r + value - 1, the sum wrapping in 32 bits, rounded toward zero), then lowers r by value x the smaller of that count and the territory's stock of the metal after the shipment (lower 32 bits of the product). Units the territory already held are not taken off the count asked for, but they count toward the drop of r.

## How it is used

Only the metal branch of 0x443935 calls it, when the metal value owed is above the territory's metal value (0x443896).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x4438bd-0x4438c3
i32 owed_value = argument 2     # metal value still to cover, r of R1 (edi) ; 0x4438c4
i32 order_index = 0     # 0 to 3 in metal_order (ebx)            ; 0x4438c7
while order_index < 4 (signed) and owed_value > 0 (signed)     # tested before each pass ; 0x4438c9, 0x443924-0x44392b
    i32 metal = i32[0x47ff78 + order_index * 4]     # metal_order: resource 7 triidium, 6 endurium, 5 steel, 4 iron (esi) ; 0x4438cb
    i32 units_wanted = (i32[0x47ff88 + order_index * 4] + owed_value - 1) / i32[0x47ff88 + order_index * 4]     # metal_value 10, 5, 5, 1; the 32-bit sum wraps; signed division rounds toward zero, quotient kept: owed / value rounded up (local_0x4) ; 0x4438d2-0x4438e4
    if units_wanted > 0 (signed)                                 ; 0x4438e7-0x4438eb
        MaterialCollectByShipping 0x4440a0(argument 1 territory, metal, units_wanted, 1)     # ship and pay; result not read ; 0x4438ed-0x4438f6
    end
    i32 units_counted = units_wanted; if i32[argument 1 + 0x3a + metal * 4] < units_wanted (signed), units_counted = that stock     # the smaller of the stock now held and the units wanted ; 0x4438fb-0x443915
    owed_value = owed_value - i32[0x47ff88 + order_index * 4] * units_counted     # signed multiply, lower 32 bits kept; wraps ; 0x443917-0x443921
    order_index = order_index + 1                                ; 0x443923
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8     # eax holds units_counted of the last pass, or what the caller left when no pass ran ; 0x44392d-0x443932
```
