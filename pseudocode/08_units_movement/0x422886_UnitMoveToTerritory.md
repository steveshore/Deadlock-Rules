# 0x422886 UnitMoveToTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x422886 |
| Name | UnitMoveToTerritory |
| Range | 0x422886-0x4229fb 373 sha256:e9f47f6aa9b95babb0c552cf07cb339a8648ae2382a659e6edff5293cad51f42 |
| System | 8 |
| File | 08_units_movement/0x422886_UnitMoveToTerritory.md |
| Status | written |
| Build order | 22 |
| Tracker | 772 |
| Rules | F12.1 + F20.4 |
| Arguments | stdcall ret 0xc; unit:ptr@[ebp+8] (unit record); destination:ptr@[ebp+0xc] (destination territory record); came_from:ptr@[ebp+0x10] (territory record the move says the unit came from, stored in unit + 0x40; 0 for none) |
| Returns | i32@eax 1 when the move was made, 0 when it was refused (route too dear, no room in an own destination, a ground unit into an ocean not its own, or a ship onto land not its own) |
| Reads | 0x498550:i8 unit table byte 16 move points (24-byte records from 0x498540); 0x498551:i8 unit table byte 17 move type (1 ground, 2 sea, 3 air); unit + 0x6 (i8 unit type), + 0x8 (i8 owner), + 0x25 (i8 mission), + 0x38 (ptr start territory of the turn), + 0x3c (ptr current territory, read again after the move), + 0x48 (ptr ship link); current territory + 0x20 (u8 owner); destination + 0x20 (u8 owner), + 0x21 (u8 terrain, 0 ocean), + 0x662 + 2 x owner (i16 route cost of the owner) |
| Writes | unit + 0xa (u8 move points left), + 0x25 (i8 mission, set to 0), + 0x40 (ptr territory the unit came from); the unit's list links and + 0x3c through 0x422318; the cargo through 0x4224ef; ship links and cargo slots through 0x4224a2 and 0x42243d; route costs, flag bits and 0x4bf66c, 0x477a28, 0x477a2c through 0x422f9c |
| Random | none |
| Calls | 0x422f9c RouteSearchToTarget; 0x422521 TerritoryHasRoomForUnitType; 0x422318 UnitListMoveUnit; 0x4224ef TransportCargoMoveWithTransport; 0x4224a2 UnitLeaveShip; 0x42243d UnitBoardSeaTransport |
| Called by | 0x42c88a BattleTicksRunAndAfterEffectsApply; 0x42e3da BattleUnitLeaveFieldAndMoveToRetreatTerritory; 0x44562e ReceiveUnitMove; 0x4456e2 SendUnitMove |
| Data | units.csv |
| Tests | T3-0x422886-01 |

## What it does

Carries out a move order (spec F12.1, F12.2, M5): it searches the cheapest route from the unit's start territory of the turn (+0x38) to the destination with the unit type's move points (path mode from the move type, ground 1 becoming 5; flag 0x1000 << owner) and refuses (0) when the owner's route cost there is above the move points, when the destination is the owner's own and has no room for the unit type (0x422521), or when a ground unit would enter an ocean, or a ship land, not its own. Otherwise it moves the unit from its current territory's defender or invader list to the destination's defenders (own) or invaders (UnitListMoveUnit 0x422318), ends mission Repair (10), and Suppress Population (12) when the destination is not its own, moves a Sea Transport's cargo with it (0x4224ef) or makes a ground unit leave its ship (0x4224a2) and board one when the destination is ocean (0x42243d), sets move points left (+0xa) to the low 8 bits of move points minus route cost and the came-from territory (+0x40) to the third argument or, when that is 0, to the destination, and gives 1.

## How it is used

The command 19 routines 0x44562e and 0x4456e2 pass the came-from territory; the battle results 0x42c88a and leave-the-field 0x42e3da move a unit to its retreat territory with 0 as the third argument, after setting +0xa to 127 and +0x44 to 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x422886-0x42288e
ptr destination = argument 2     # destination territory record ; 0x42288f
ptr unit = argument 1     # unit record                         ; 0x422892
i32 path_mode = sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24])     # unit table byte 17 move type of the unit's type (+0x6): 1 ground, 2 sea, 3 air ; 0x422895-0x42289c
if path_mode == 1, path_mode = 5     # ground: may also enter its own oceans (boarding a Sea Transport) ; 0x4228a4-0x4228a9
u32 flag = 0x1000 << u8[unit + 0x8]     # flag bit of the owner (+0x8), shift count from the low 5 bits ; 0x4228ae-0x4228b6
RouteSearchToTarget 0x422f9c(u32[unit + 0x38], destination, sx8(i8[0x498550 + sx8(i8[unit + 0x6]) * 24]), path_mode, sx8(i8[unit + 0x8]), flag)     # from the start territory of the turn (+0x38), budget the unit table byte 16 move points ; 0x4228b8-0x4228d3
i32 route_cost = sx16(i16[destination + 0x662 + sx8(i8[unit + 0x8]) * 2])     # the owner's route cost to the destination (1000 when not reached) ; 0x4228d8-0x4228e4
ptr current = u32[unit + 0x3c]     # the territory the unit stands in ; 0x4228e7
ptr from_list                                                   ; 0x4228ea
if u8[current + 0x20] == u8[unit + 0x8]     # the unit's colony owns it ; 0x4228ea-0x4228f0
{
    from_list = current + 0x76     # defenders                  ; 0x4228f2-0x4228f8
}
else
{
    from_list = current + 0x7a     # invaders                   ; 0x4228fa-0x4228fd
}
if sx8(i8[0x498550 + sx8(i8[unit + 0x6]) * 24]) < route_cost (signed)     # move points read again; the route costs too much ; 0x422900-0x422912
{
    return 0                                                    ; 0x4229f0
}
ptr to_list                                                     ; 0x422918
if u8[destination + 0x20] == u8[unit + 0x8]     # the destination is the unit's colony's own ; 0x422918-0x42291e
{
    if TerritoryHasRoomForUnitType 0x422521(destination, sx8(i8[unit + 0x6])) == 0     # no room for the unit type ; 0x422920-0x42292d
    {
        return 0                                                ; 0x422937-0x422939
    }
    to_list = destination + 0x76     # joins the defenders      ; 0x42292f-0x422935
}
else
{
    if (u8[destination + 0x21] == 0 and path_mode == 5) or (u8[destination + 0x21] != 0 and path_mode == 2)     # a ground unit into an ocean (terrain + 0x21 = 0) not its own, or a ship onto land ; 0x42293e-0x422952
    {
        return 0                                                ; 0x422954-0x422956
    }
    to_list = destination + 0x7a     # joins the invaders       ; 0x42295b-0x42295e
}
UnitListMoveUnit 0x422318(unit, destination, from_list, to_list)     # also sets unit + 0x3c to the destination; the result is not checked ; 0x422961-0x422969
if sx8(i8[unit + 0x25]) == 10 or (sx8(i8[unit + 0x25]) == 12 and u8[destination + 0x20] != u8[unit + 0x8])     # mission Repair, or Suppress Population into a territory not its own ; 0x42296e-0x422986
{
    u8[unit + 0x25] = 0     # no mission                        ; 0x422988
}
if sx8(i8[unit + 0x6]) == 12     # Sea Transport                ; 0x42298c-0x422993
{
    TransportCargoMoveWithTransport 0x4224ef(unit, destination, from_list, to_list)     # the units on board move with it ; 0x422995-0x4229a2
}
else if path_mode == 5     # a ground unit                      ; 0x4229a4-0x4229a7
{
    if u32[unit + 0x48] != 0     # carried: leaves its ship     ; 0x4229a9-0x4229ad
    {
        UnitLeaveShip 0x4224a2(unit)                            ; 0x4229af-0x4229b0
    }
    if u8[destination + 0x21] == 0     # into an ocean: boards a Sea Transport there; the result is not checked ; 0x4229b5-0x4229b9
    {
        UnitBoardSeaTransport 0x42243d(unit)                    ; 0x4229bb-0x4229bc
    }
}
u8[unit + 0xa] = trunc8(u8[0x498550 + sx8(i8[unit + 0x6]) * 24] - u8 route_cost)     # move points left = table move points - route cost, low 8 bits ; 0x4229c1-0x4229d2
if argument 3 != 0     # the territory the move order says the unit came from ; 0x4229d5-0x4229d9
{
    u32[unit + 0x40] = argument 3                               ; 0x4229db-0x4229e1
}
else
{
    u32[unit + 0x40] = u32[unit + 0x3c]     # the territory it now stands in, the destination ; 0x4229e3-0x4229e6
}
return 1                                                        ; 0x4229e9-0x4229ee
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x4229f2-0x4229f8
```
