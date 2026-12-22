# 0x4440a0 MaterialCollectByShipping
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4440a0 |
| Name | MaterialCollectByShipping |
| Range | 0x4440a0-0x44427c 476 sha256:b9503e460d5d96f8bf4c1f66ae686682ec7c8f053116f39626749b26b0d0b040 |
| System | 4 |
| File | 04_economy/0x4440a0_MaterialCollectByShipping.md |
| Status | written |
| Build order | 8 |
| Tracker | 1458 |
| Rules | F22.1; F23.5 |
| Arguments | stdcall ret 0x10; territory:ptr@[ebp+8] (receiving territory record); resource:i32@[ebp+0xc] (resource 1 to 10, the stock slot + 0x3a + 4 x resource); amount:i32@[ebp+0x10] (units wanted); move:i32@[ebp+0x14] (1 = ship and pay, 0 = only work out the fee) |
| Returns | i32@eax the total shipping fee when the whole amount was shipped (0 for an amount of 0), else -1 (part still missing, or a negative amount) |
| Reads | 0x4ed50c:player records (0x25e bytes each; the address is used as a number); player + 0xc (i32 treasury); territory + 0x20 (i8 owner), + 0x3a + 4 x resource (i32 stock), + 0x6c8 (ptr current supplier territory), + 0x6cc (i16 shipping price per unit); supplier + 0x3a + 4 x resource (i32 stock), + 0x670 + 4 x resource (i32 wanted level) |
| Writes | territory + 0x6c8 (ptr current supplier; cleared when it cannot be paid, put back afterwards when move is 0); with move 1: territory + 0x3a + 4 x resource, supplier + 0x3a + 4 x resource (i32 stocks), player + 0xc (i32 treasury); with move 0: supplier + 0x670 + 4 x resource (i32 wanted level, raised by what would be shipped) |
| Random | none |
| Calls | 0x430296 StepLabelDoNothing; 0x443f96 ShipmentSupplierFind; 0x44346c ShipmentLogAdd |
| Called by | 0x42a312 TerritoryProductionBarsApply; 0x4438bd MetalShipInForPayment; 0x443935 RequiredMaterialsCollectAndPay; 0x44427c AllTerritoriesMaterialCollect; 0x444316 MissingMaterialsShippingFeeEstimate |
| Data | none |
| Tests |  |

## What it does

"Collect Material" (spec F22.1, F23.5): ships up to the wanted amount of one resource into a territory from its owner's other territories, batch by batch. Each batch comes from the current supplier (or a new one from 0x443f96 when there is none or its stock is not above its wanted level) and is the smallest of the amount still wanted, the supplier's stock above its wanted level, the treasury / price per unit (signed, rounds toward zero; the treasury itself when the price is 0) and the room below 10,000; the fee is price x batch. It stops when the amount is met, no supplier is found or a batch comes to 0, and returns the sum of the fees, or -1 if part of the amount is still missing.

## How it is used

With move 1 by the automatic shipping L-6 (0x44427c, up to 10 units at a time), by production pass 2 (0x42a312, iron and endurium before the steel and triidium bars), by the metal payment 0x4438bd and by "Collect Req. Res" 0x443935. With move 0 by 0x444316, which adds up the shipping fees of the shortfalls shown by Select Building and Build Unit. The current supplier (+0x6c8) and its price (+0x6cc) are cleared only by L-6 (0x443f61 at 0x44428a), so every other call can reuse a supplier and price left by an earlier call, also from an earlier turn; a move-0 call puts the supplier back but leaves the price of its last search.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx, esi, edi ; 0x4440a0-0x4440a8
i32 resource = argument 2                                        ; 0x4440a9
ptr territory = argument 1                                       ; 0x4440ac
i32 total_fee = 0     # local_0x4                                ; 0x4440af-0x4440b1
ptr player = 0x4ed50c + sx8(i8[territory + 0x20]) * 0x25e     # the owner's player record ; 0x4440b4-0x4440be
if argument 4 == 0, ptr saved_supplier = ptr[territory + 0x6c8]     # check only: keep the supplier to put back (local_0x8) ; 0x4440c4-0x4440d0
call 0x430296("Collect Material" 0x480049)     # no-op step label ; 0x4440d3-0x4440d8
if argument 3 <= 0 (signed), go to done     # amount wanted      ; 0x4440dd-0x4440e1
next: if ptr[territory + 0x6c8] == 0 or i32[ptr[territory + 0x6c8] + 0x3a + resource * 4] <= i32[ptr[territory + 0x6c8] + 0x670 + resource * 4] (signed)     # no supplier, or its stock is not above its wanted level ; 0x4440e7-0x444107
    if call 0x443f96(territory, resource) == 0, go to done     # supplier search; on success it sets +0x6c8 and the price +0x6cc ; 0x444109-0x444112
end
if ptr[territory + 0x6c8] != 0 and sx16(i16[territory + 0x6cc]) <= i32[player + 0xc] (signed)     # a supplier, and one unit's price fits the treasury ; 0x444118-0x44412f
    i32 surplus = i32[ptr[territory + 0x6c8] + 0x3a + resource * 4] - i32[ptr[territory + 0x6c8] + 0x670 + resource * 4]     # local_0x10 ; 0x444135-0x44414c
    i32 batch = argument 3; if batch >= surplus (signed), batch = surplus     # local_0xc ; 0x44414f-0x444161
    if u16[territory + 0x6cc] != 0                               ; 0x444164-0x44416c
        i32 affordable = i32[player + 0xc] / sx16(i16[territory + 0x6cc])     # signed, rounds toward zero, quotient kept (local_0x14) ; 0x44416e-0x44417f
        if affordable < batch (signed), batch = affordable       ; 0x444182-0x444197
    else
        if i32[player + 0xc] < batch (signed), batch = i32[player + 0xc]     # price 0: still no more than the treasury ; 0x444199-0x4441ab
    end
    if 10000 - i32[territory + 0x3a + resource * 4] < batch (signed), batch = 10000 - i32[territory + 0x3a + resource * 4]     # room below 10,000 (local_0x18) ; 0x4441ae-0x4441cc
    if batch < 0 (signed), batch = 0     # 0 kept in local_0x1c  ; 0x4441cf-0x4441e6
    if batch == 0, go to done                                    ; 0x4441e9-0x4441ed
    i32 fee = sx16(i16[territory + 0x6cc]) * batch     # signed 64-bit product, lower 32 bits kept ; 0x4441ef-0x4441f6
    total_fee = total_fee + fee                                  ; 0x4441f9
    argument 3 = argument 3 - batch                              ; 0x4441fc-0x4441ff
    if argument 4 != 0     # move the goods                      ; 0x444202-0x444206
        i32[territory + 0x3a + resource * 4] = i32[territory + 0x3a + resource * 4] + batch ; 0x444208-0x44420b
        i32[ptr[territory + 0x6c8] + 0x3a + resource * 4] = i32[ptr[territory + 0x6c8] + 0x3a + resource * 4] - batch ; 0x44420f-0x444218
        i32[player + 0xc] = i32[player + 0xc] - fee     # treasury   ; 0x44421c
        call 0x44346c(territory, ptr[territory + 0x6c8], resource, batch, fee)     # write the shipment log ; 0x44421f-0x444230
    else
        i32[ptr[territory + 0x6c8] + 0x670 + resource * 4] = i32[ptr[territory + 0x6c8] + 0x670 + resource * 4] + batch     # check only: raise the supplier's wanted level ; 0x444232-0x444242
    end
else
    ptr[territory + 0x6c8] = 0     # drop the supplier           ; 0x444244-0x444246
end
if argument 3 > 0 (signed), go to next                           ; 0x44424c-0x444250
done: if argument 4 == 0, ptr[territory + 0x6c8] = saved_supplier ; 0x444256-0x44425f
if argument 3 == 0                                               ; 0x444265-0x444269
    return total_fee                                             ; 0x44426b-0x44426e
else
    return -1     # not all of the amount could be shipped       ; 0x444270
end
frame pop edi, esi, ebx; mov esp, ebp; pop ebp; ret 0x10        ; 0x444273-0x444279
```
