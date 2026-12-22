# 0x443d36 ShippingRouteSearch
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x443d36 |
| Name | ShippingRouteSearch |
| Range | 0x443d36-0x443e2a 244 sha256:1f805729cc94e898ac437bc51929d501ac4356693ec5e32c523c3c4a3923a782 |
| System | 4 |
| File | 04_economy/0x443d36_ShippingRouteSearch.md |
| Status | written |
| Build order | 0 |
| Tracker | 1452 |
| Rules | F22.2 |
| Arguments | stdcall ret 20; territory:ptr@[ebp+8] (territory record, the step reached); destination:ptr@[ebp+0xc] (territory record); step:i32@[ebp+0x10] (1 at the start); player:i32@[ebp+0x14] (player number of the shipping colony); tier:i32@[ebp+0x18] (route tier allowed, 0 to 2) |
| Returns | none (the answer is 0x5728bc: 1 when the destination was reached) |
| Reads | 0x5728bc:u32 route found flag; 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); territory + 0x5c0 (7 x i16 neighbor bits, bit j of value g = territory 16 g + j); neighbor + 0x1d (u8, bit 0 = flags bit 0x100 unused), + 0x20 (i8 owner), + 0x21 (u8 terrain, 0 ocean), + 0x662 + 2 x player (u16 step mark) |
| Writes | 0x5728bc:u32 route found flag; territory + 0x1c (u32 flags, bit 0x1000 << player: visited), + 0x662 + 2 x player (u16 step mark) |
| Random | none |
| Calls | 0x443d36 ShippingRouteSearch |
| Called by | 0x41eaf4 ComputerTaskForceOwnSeasAction; 0x443d36 ShippingRouteSearch; 0x443e2a ShippingRouteTier; 0x443f96 ShipmentSupplierFind; 0x4506ff ComputerTaskForceAttackTargetChoose |
| Data | none |
| Tests | T3-0x443d36-01 |

## What it does

Searches for a shipping route, depth first (spec F22.2). It marks the territory it is called on as visited by the player (flags bit 0x1000 shifted left by the player number) and writes the step number into the player's step mark (territory + 0x662 + 2 x player, 16 bits); children get the step plus 1. If this territory is the destination, or a route was already found (0x5728bc not 0), it sets 0x5728bc to 1 and stops. Otherwise it walks the neighbor bits (+ 0x5c0, 7 values of 16 bits, in order of territory number) and steps into each neighbor that has no step mark yet, is not flagged unused, and is land or allowed at tier 2 or more (ocean); then by owner: the player's own territory at any tier; an unowned territory or the destination at tier 1 or more; another colony's territory only at tier 3 or more (never, with the tiers 0 to 2 the callers pass). The loop goes on after a find: later neighbors are still marked (their call sets the flag and returns), so the step marks depend on this exact order. The caller clears the visited bits and step marks before the search (0x4350f5, 0x422f15).

## How it is used

Called by the route tier 0x443e2a (tiers 0, 1, 2 in turn, step 1, starting at the source; F22.2) and by itself; also by the supplier search 0x443f96 (F22.1) and by computer-player code: the OwnSeas task force action 0x41eaf4 and the Attack, Ghosts and Suicide target choice 0x4506ff (F33.15).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx, ebx, esi, edi            ; 0x443d36-0x443d3c
i32 tier = argument 5                                            ; 0x443d3d
i32 player = argument 4                                          ; 0x443d40
u32[territory + 0x1c] = u32[territory + 0x1c] | (0x1000 << player)     # territory = argument 1; visited by the player ; 0x443d43-0x443d4d
u16[territory + player * 2 + 0x662] = trunc16(step)     # step = argument 3; step mark ; 0x443d50-0x443d5a
step = step + 1                                                  ; 0x443d62
if territory == destination or u32[0x5728bc] != 0     # destination = argument 2 ; 0x443d65-0x443d74
    u32[0x5728bc] = 1     # route found                          ; 0x443d76
    return                                                       ; 0x443d80
end
i32 group = 0                                                    ; 0x443d85-0x443d87
group_loop: i16 bits = i16[territory + group * 2 + 0x5c0]     # neighbor bits of territories 16 group to 16 group + 15 ; 0x443d8a-0x443d90
i32 bit = 0                                                      ; 0x443d98
go to bit_test                                                   ; 0x443d9a
bit_loop: if bits & 1 != 0                                       ; 0x443d9c-0x443da1
    ptr next = 0x4f241e + (group * 16 + bit) * 0x6ce             ; 0x443da3-0x443db1
    if u16[next + player * 2 + 0x662] == 0 and u8[next + 0x1d] & 1 == 0     # no step mark yet, not unused ; 0x443db7-0x443dc9
        if u8[next + 0x21] != 0 or tier >= 2 (signed)     # land, or ocean at tier 2 and up ; 0x443dcb-0x443dd4
            if sx8(i8[next + 0x20]) == player, go to step_in     # own territory ; 0x443dd6-0x443ddd
            if sx8(i8[next + 0x20]) == -1, go to open     # unowned ; 0x443ddf-0x443de4
            if next == destination, go to open                   ; 0x443de6-0x443de9
            if tier < 3 (signed), go to skip     # another colony's territory ; 0x443deb-0x443dee
            go to step_in                                        ; 0x443df0
            open: if tier < 1 (signed), go to skip               ; 0x443df2-0x443df5
            step_in: ShippingRouteSearch 0x443d36(next, destination, step, player, tier) ; 0x443df7-0x443e02
        end
    end
end
skip: bit = bit + 1                                              ; 0x443e07
bits = bits >> 1     # 16-bit arithmetic shift: the sign bit is copied ; 0x443e08
bit_test: if bits != 0 and bit < 16 (signed), go to bit_loop     ; 0x443e0b-0x443e13
group = group + 1                                                ; 0x443e15
if group < 7 (signed), go to group_loop                          ; 0x443e18-0x443e1c
frame pop edi, esi, ebx, ecx; pop ebp; ret 20                    ; 0x443e22-0x443e27
```
