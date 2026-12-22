# 0x443f96 ShipmentSupplierFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x443f96 |
| Name | ShipmentSupplierFind |
| Range | 0x443f96-0x4440a0 266 sha256:3ae30c6132c6a830db10cf2cf7c424e585adf88cf39befc48e85d8da7b26a447 |
| System | 4 |
| File | 04_economy/0x443f96_ShipmentSupplierFind.md |
| Status | written |
| Build order | 1 |
| Tracker | 1457 |
| Rules | F22.1 |
| Arguments | stdcall ret 8; destination:ptr@[ebp+8] (territory record that wants the resource); resource:i32@[ebp+0xc] (resource 1 to 10) |
| Returns | i32@eax 1 when a supplier was set in destination + 0x6c8, else 0 |
| Reads | 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); 0x4f2aec:territory 1 record, the loop start (the address is used as a number); 0x47fb68:i16 territory count; 0x5728bc:u32 route found flag; 0x4ed518:i32 player records + 0xc treasury (0x25e-byte records from 0x4ed50c); destination + 0x20 (i8 owner); territory + 0x20 (i8 owner), + 0x3a + 4 x resource (i32 stock), + 0x670 + 4 x resource (i32 wanted level) |
| Writes | 0x5728bc:u32 route found flag (set to 0 before each candidate's search; the search sets it); destination + 0x6c8 (ptr supplier territory), + 0x6cc (u16 shipping price per unit) |
| Random | none |
| Calls | 0x4350f5 FlagBitsOfAllTerritoriesClear; 0x422f15 RouteCostsOfPlayerSetAll; 0x443d36 ShippingRouteSearch; 0x443e91 ShippingPricePerUnit |
| Called by | 0x4440a0 MaterialCollectByShipping |
| Data | none |
| Tests |  |

## What it does

Looks in territory order for a supplier of one resource for a destination territory (spec F22.1): a territory other than the destination, with the same owner byte, whose stock of the resource is above its own wanted level, and with a shipping route of tier 0 to 2 (tiers tried from 0 up, 0x443d36). The first one found is kept with its tier; it is taken (destination + 0x6c8 and the price per unit 0x443e91 in + 0x6cc, return 1) only if the owner's treasury is at least the price per unit. If not, the scan goes on, but a later territory only replaces it when it has a route of a strictly lower tier, and every later check prices the remembered one; with nothing affordable it returns 0.

## How it is used

Called by Collect Material 0x4440a0 (0x44410b) when the destination has no supplier yet (+ 0x6c8 = 0) or its supplier's stock is not above that supplier's wanted level; on a return of 0 the caller jumps to 0x444256.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x443f96-0x443f9e
ptr destination = argument 1                                     ; 0x443f9f
i32 owner = sx8(i8[destination + 0x20])     # destination owner  ; 0x443fa2-0x443fa6
i32 best_tier = 3                                                ; 0x443fa9
ptr supplier = 0                                                 ; 0x443fae-0x443fb0
ptr candidate = 0x4f2aec     # territory 1 record, the loop start ; 0x443fb3
go to test                                                       ; 0x443fb8
loop: if candidate == destination, go to check     # not the destination itself ; 0x443fbd-0x443fc0
if u8[destination + 0x20] != u8[candidate + 0x20], go to check     # same owner (byte compare) ; 0x443fc2-0x443fcb
if i32[candidate + 0x3a + argument 2 * 4] <= i32[candidate + 0x670 + argument 2 * 4] (signed), go to check     # stock of resource argument 2 not above the candidate's wanted level ; 0x443fcd-0x443fde
i32 tier = 0                                                     ; 0x443fe0
u32[0x5728bc] = 0     # route found flag                         ; 0x443fe2-0x443fe4
while u32[0x5728bc] == 0 and best_tier > tier (signed)     # tested first ; 0x443fe9, 0x44402b-0x444036
    call 0x4350f5(0x1000 << u8[candidate + 0x20])     # clear the owner's visited bits; the shift count is taken mod 32 ; 0x443feb-0x443ff6
    call 0x422f15(0, sx8(i8[candidate + 0x20]))     # clear the owner's step marks ; 0x443ffb-0x444002
    ShippingRouteSearch 0x443d36(candidate, destination, 1, sx8(i8[candidate + 0x20]), tier) ; 0x444007-0x444013
    if u32[0x5728bc] != 0     # a route of this tier             ; 0x444018-0x44401f
        best_tier = tier                                         ; 0x444021
        supplier = candidate                                     ; 0x444023
        if best_tier == 0, go to price     # skips the test below ; 0x444026-0x444028
    end
    tier = tier + 1                                              ; 0x44402a
end
check: if supplier == 0, go to next     # no supplier found yet  ; 0x444038-0x44403c
price: i32 unit_price = ShippingPricePerUnit 0x443e91(best_tier, owner) ; 0x44403e-0x444042
if unit_price > i32[0x4ed518 + owner * 0x25e] (signed), go to next     # owner's treasury ; 0x444047-0x444055
ptr[destination + 0x6c8] = supplier     # supplier for the shipment ; 0x444057-0x44405d
u16[destination + 0x6cc] = trunc16(unit_price)     # shipping price per unit ; 0x444063-0x444066
return 1     # jumps to the frame exit                           ; 0x44406d-0x444072
next: candidate = candidate + 0x6ce     # next territory record  ; 0x444074
test: if candidate <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned), go to loop     # up to the last territory (territory count) ; 0x44407a-0x44408f
return 0                                                         ; 0x444095
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 8 ; 0x444097-0x44409d
```
