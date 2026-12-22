# 0x443e2a ShippingRouteTier
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x443e2a |
| Name | ShippingRouteTier |
| Range | 0x443e2a-0x443e91 103 sha256:ddeccbace64bcc129b1708fc18e9d52d9cd1c48546e565ce9a9ec421eddfab4c |
| System | 4 |
| File | 04_economy/0x443e2a_ShippingRouteTier.md |
| Status | written |
| Build order | 1 |
| Tracker | 1453 |
| Rules | F22.2 |
| Arguments | stdcall ret 8; source:ptr@[ebp+8] (territory record); destination:ptr@[ebp+0xc] (territory record) |
| Returns | i32@eax the route tier: the lowest of 0, 1, 2 with a route, else 3 |
| Reads | 0x5728bc:u32 route found flag; source + 0x20 (i8 owner) |
| Writes | 0x5728bc:u32 route found flag (set to 0 at the start; the search sets it) |
| Random | none |
| Calls | 0x4350f5 FlagBitsOfAllTerritoriesClear; 0x422f15 RouteCostsOfPlayerSetAll; 0x443d36 ShippingRouteSearch |
| Called by | 0x443f34 ShippingPriceBetweenTerritories |
| Data | none |
| Tests |  |

## What it does

Gives the shipping route tier from a source territory to a destination (spec F22.2), for the source's owner. It clears the route found flag 0x5728bc, then for tier 0, 1 and 2 in turn: clears the owner's visited bits (0x4350f5 with 0x1000 shifted left by the owner) and step marks (0x422f15(0, owner)), and runs the route search 0x443d36(source, destination, step 1, owner, tier). The first tier whose search finds the destination is the result; when none does, the result is 3.

## How it is used

Its only caller is the price between territories 0x443f34 (F22.1, Formulas 22), which passes the tier to the price per unit 0x443e91.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi, edi                 ; 0x443e2a-0x443e2f
ptr destination = argument 2                                     ; 0x443e30
ptr source = argument 1                                          ; 0x443e33
i32 tier = 0                                                     ; 0x443e36
u32[0x5728bc] = 0     # route found flag                         ; 0x443e38-0x443e3a
go to test                                                       ; 0x443e3f
loop: call 0x4350f5(0x1000 << u8[source + 0x20])     # clear the owner's visited bits; the shift count is taken mod 32 ; 0x443e41-0x443e4c
call 0x422f15(0, sx8(i8[source + 0x20]))     # clear the owner's step marks ; 0x443e51-0x443e58
call 0x443d36(source, destination, 1, sx8(i8[source + 0x20]), tier)     # ShippingRouteSearch ; 0x443e5d-0x443e67
if u32[0x5728bc] != 0                                            ; 0x443e6c-0x443e73
    return tier     # jumps to the frame exit                    ; 0x443e75-0x443e77
end
tier = tier + 1                                                  ; 0x443e79
test: if u32[0x5728bc] == 0 and tier < 3 (signed), go to loop    ; 0x443e7a-0x443e86
return tier                                                      ; 0x443e88
frame pop edi, esi, ebx; pop ebp; ret 8                          ; 0x443e8a-0x443e8e
```
