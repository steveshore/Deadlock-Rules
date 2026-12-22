# 0x41e1c4 UnitCanMoveToTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41e1c4 |
| Name | UnitCanMoveToTerritory |
| Range | 0x41e1c4-0x41e24f 139 sha256:2a0f49793b3459dd52eb4a09df7acd221c63c481d5e4dcba19e90142b3fa2698 |
| System | 8 |
| File | 08_units_movement/0x41e1c4_UnitCanMoveToTerritory.md |
| Status | written |
| Build order | 4 |
| Tracker | 683 |
| Rules | F12.1 |
| Arguments | stdcall ret 8; unit:ptr@[ebp+8] (unit record); destination:ptr@[ebp+0xc] (territory record) |
| Returns | i32@eax 1 when the owner's cheapest route from the unit's start territory of the turn to the destination costs no more than the unit type's move points (signed), else 0 |
| Reads | 0x498550:i8 unit table byte 16 move points (24-byte records from 0x498540); 0x498551:i8 unit table byte 17 move type (1 ground, 2 sea, 3 air); 0x477928:ptr unit being moved by computer code (saved and put back); unit + 0x6 (i8 unit type), + 0x8 (i8 owner), + 0x38 (ptr start territory of the turn); destination + 0x662 + 2 x owner (i16 route cost of the owner) |
| Writes | 0x477928:ptr unit being moved by computer code (the unit during the search, then the saved value again) |
| Random | none |
| Calls | 0x422f9c RouteSearchToTarget |
| Called by | 0x412293 UnitMoveTowardDestination; 0x41c4b0 ComputerTaskForceMembersMove; 0x41e24f ComputerTaskForceNonShipMembersReachDestinationCheck |
| Data | units.csv |
| Tests |  |

## What it does

Says whether a unit can reach a territory this turn (F12.1): with the unit as the unit being moved (0x477928, so the boarding test of 0x422521 sees it), it runs the route search 0x422f9c from the unit's start territory of the turn to the destination with the unit type's full move points, its move type as path mode (ground 1 becomes 5, which may board a Sea Transport in its own ocean) and flag 0x1000 << owner, then returns 1 when the owner's route cost at the destination is at most the move points.

## How it is used

The same test as UnitMoveToTerritory 0x422886 makes before a move; UnitMoveTowardDestination 0x412293 (human and computer units) and the computer-player code 0x41c4b0 and 0x41e24f use it to check a move before ordering it. It leaves the owner's route costs and flag bits 0x1000 << owner as the search set them.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi        ; 0x41e1c4-0x41e1c9
ptr destination = argument 2     # destination territory record   ; 0x41e1ca
ptr unit = argument 1     # unit record                           ; 0x41e1cd
i32 path_mode = sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24])     # unit table byte 17 move type of the unit's type (+0x6): 1 ground, 2 sea, 3 air ; 0x41e1d0-0x41e1d7
ptr saved_unit = u32[0x477928]     # unit being moved by computer code ; 0x41e1df
u32[0x477928] = unit                                              ; 0x41e1e5
if path_mode == 1, path_mode = 5     # ground: may also enter its own oceans (boarding a Sea Transport) ; 0x41e1eb-0x41e1f0
u32 flag = 0x1000 << u8[unit + 0x8]     # flag bit of the owner (+0x8), shift count from the low 5 bits ; 0x41e1f5-0x41e1fd
i32 move_points = sx8(i8[0x498550 + sx8(i8[unit + 0x6]) * 24])     # unit table byte 16 move points ; 0x41e206-0x41e20d
call 0x422f9c(u32[unit + 0x38], destination, move_points, path_mode, sx8(i8[unit + 0x8]), flag)     # RouteSearchToTarget, from the start territory of the turn (+0x38) ; 0x41e1ff-0x41e205, 0x41e215-0x41e21a
u32[0x477928] = saved_unit                                        ; 0x41e21f
i32 route_cost = sx16(i16[destination + 0x662 + sx8(i8[unit + 0x8]) * 2])     # the owner's route cost to the destination (1000 when not reached) ; 0x41e225-0x41e229
move_points = sx8(i8[0x498550 + sx8(i8[unit + 0x6]) * 24])     # read again ; 0x41e231-0x41e238
return 1 if route_cost <= move_points (signed), else 0     # setle, then and 1 clears the upper bits ; 0x41e240-0x41e245
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                   ; 0x41e248-0x41e24c
```
