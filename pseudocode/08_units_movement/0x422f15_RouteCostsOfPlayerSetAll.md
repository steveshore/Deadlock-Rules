# 0x422f15 RouteCostsOfPlayerSetAll
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x422f15 |
| Name | RouteCostsOfPlayerSetAll |
| Range | 0x422f15-0x422f48 51 sha256:61044879a53317ff303fe41599e1d0396b737ea2f422734a5dea4d3a8f1beb65 |
| System | 8 |
| File | 08_units_movement/0x422f15_RouteCostsOfPlayerSetAll.md |
| Status | written |
| Build order | 0 |
| Tracker | 775 |
| Rules | F12.1 |
| Arguments | stdcall ret 8; cost:u32@[ebp+8] (value to set, low 16 bits kept; 1000 or 0 in the callers); player:i32@[ebp+0xc] (player number 0 to 6) |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:ptr territory records, 0x6ce bytes each (the address is used as a number) |
| Writes | territory + 0x662 + 2 x player:i16 route cost of the player, in territory records 0 through the territory count |
| Random | none |
| Calls | none |
| Called by | 0x41eaf4 ComputerTaskForceOwnSeasAction; 0x422f48 ReachableTerritoriesSearch; 0x422f9c RouteSearchToTarget; 0x443e2a ShippingRouteTier; 0x443f96 ShipmentSupplierFind; 0x4506ff ComputerTaskForceAttackTargetChoose |
| Data | none |
| Tests | T3-0x422f15-01 |

## What it does

Sets the player's route cost (territory + 0x662 + 2 x player) to the given value in every territory record from record 0 through the territory count, both included (F12.1).

## How it is used

The route searches 0x422f48 and 0x422f9c set 1000 before a search; 0x41eaf4, ShippingRouteTier 0x443e2a, ShipmentSupplierFind 0x443f96 and 0x4506ff set 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x422f15-0x422f19
i32 player = argument 2     # player number 0 to 6               ; 0x422f1a
u32 cost = argument 1     # the cost to set (1000 or 0 in the callers) ; 0x422f1d
ptr territory = 0x4f241e     # territory record 0 (0x6ce-byte records) ; 0x422f20
i32 index = 0                                                    ; 0x422f25
go to test                                                       ; 0x422f27
loop: u16[territory + 0x662 + player * 2] = trunc16(cost)     # route cost of the player ; 0x422f29
index = index + 1                                                ; 0x422f31
territory = territory + 0x6ce                                    ; 0x422f32
test: i32 count = sx16(i16[0x47fb68])     # territory count      ; 0x422f37
if index <= count (signed), go to loop     # records 0 through the count, both included ; 0x422f3e-0x422f40
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x422f42-0x422f45
```
