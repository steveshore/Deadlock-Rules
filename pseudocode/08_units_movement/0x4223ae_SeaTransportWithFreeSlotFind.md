# 0x4223ae SeaTransportWithFreeSlotFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4223ae |
| Name | SeaTransportWithFreeSlotFind |
| Range | 0x4223ae-0x42240c 94 sha256:5ab80d4392f9f183d6d174f115d43e7dd01d4611ec631d252d1062c7eb4bd344 |
| System | 8 |
| File | 08_units_movement/0x4223ae_SeaTransportWithFreeSlotFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 762 |
| Rules | F12.2; U2 |
| Arguments | stdcall ret 4; first_unit:ptr@[ebp+8] (unit record where the walk starts; the walk follows unit + 0x54, may be 0) |
| Returns | ptr@eax the record of the first Sea Transport from first_unit on that has a free cargo slot (and, while computer code moves a unit, is in that unit's task force), else 0 |
| Reads | 0x477928:ptr unit being moved by computer code (0 when none); 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c; 3 or more = computer); unit + 6 (i8 type, 12 Sea Transport), + 0x36 (u16 task force), + 0x48 (3 x ptr cargo slots), + 0x54 (ptr next unit); moving unit + 8 (i8 owner), + 0x36 (u16 task force) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x42243d UnitBoardSeaTransport; 0x422521 TerritoryHasRoomForUnitType |
| Data | units.csv |
| Tests |  |

## What it does

Walks a unit list from the given unit and returns the first Sea Transport (unit type 12) with one of its 3 cargo slots (+0x48, +0x4c, +0x50) empty, or 0 when there is none (spec F12.2, U2). While computer code is moving a unit (0x477928 not 0) whose owner is a computer colony (player type 3 or more), a transport whose task force (16-bit value +0x36) differs from that unit's is skipped.

## How it is used

The room check 0x422521 passes the first defender of an ocean territory for a ground unit; boarding 0x42243d passes the boarding unit itself, which 0x422318 (a move, 0x422969) or 0x422656 (a mercenary landing, 0x42808f) has just put at the head of the ocean territory's defenders list. It tests no owner, but that list holds only the ocean owner's units, so in play it never returns another colony's transport (spec F12.2).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4223ae-0x4223af
ptr unit = argument 1     # first unit of the walk, the walk follows unit + 0x54 ; 0x4223b1
ptr moving_unit_slot = 0x477928     # holds the unit being moved by computer code, or 0 ; 0x4223b4
if unit == 0, go to none_found                                   ; 0x4223b9-0x4223bb
while unit != 0     # tested at the end of each pass, the first pass always runs ; 0x422402-0x422404
    if sx8(i8[unit + 6]) type == 12     # Sea Transport   ; 0x4223bd-0x4223c4
        if u32[moving_unit_slot] != 0     # a unit is being moved by computer code ; 0x4223c6-0x4223c9
            ptr moving_unit = u32[moving_unit_slot]              ; 0x4223cb
            i32 moving_owner = sx8(i8[moving_unit + 8])     # owner ; 0x4223cd
            i32 owner_type = sx8(i8[0x4ed50d + moving_owner * 0x12f * 2])     # player records + 1 player type, 0x12f x 2 = 0x25e-byte records ; 0x4223d1-0x4223d7
            if owner_type >= 3 (signed)     # computer colony      ; 0x4223df-0x4223e2
                ptr moving_unit_again = u32[moving_unit_slot]    ; 0x4223e4
                u16 moving_task_force = u16[moving_unit_again + 0x36]     # task force ; 0x4223e6
                if moving_task_force != u16[unit + 0x36], go to next_unit     # transport of another task force is skipped ; 0x4223ea-0x4223ee
            end
        end
        i32 slot = 0                                             ; 0x4223f0
        while slot < 3 (signed)     # tested at the end of each pass, the first pass always runs ; 0x4223fa-0x4223fd
            if u32[unit + 0x48 + slot * 4] cargo == 0, return unit     # a free cargo slot: eax already holds the transport ; 0x4223f2-0x4223f7
            slot = slot + 1                                      ; 0x4223f9
        end
    end
    next_unit: unit = u32[unit + 0x54]     # next unit        ; 0x4223ff
end
none_found: return 0                                             ; 0x422406
frame pop ebp; ret 4                                             ; 0x422408-0x422409
```
