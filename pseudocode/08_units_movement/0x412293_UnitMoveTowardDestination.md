# 0x412293 UnitMoveTowardDestination
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x412293 |
| Name | UnitMoveTowardDestination |
| Range | 0x412293-0x41242e 411 sha256:595adb222f0bfa5e11c6ce18f76fa20d86c9d3fa66fd40823ac234e91fba6227 |
| System | 8 |
| File | 08_units_movement/0x412293_UnitMoveTowardDestination.md |
| Status | written |
| Build order | 24 |
| Tracker | 475 |
| Rules | F20.5; M5 + M6 |
| Arguments | stdcall ret 0xc; unit:ptr@[ebp+8] (unit record); destination:ptr@[ebp+0xc] (destination territory record); route_mode:i32@[ebp+0x10] (passed to 0x422c72 as its fifth argument: 0 from the world-map click 0x434387 and the turn start 0x4345df; 0x41c4b0 passes 1 for Attack, 0 for Ghosts) |
| Returns | i32@eax 1 when the unit moved one turn's step toward the destination (0x4456e2), else 0 (no step, a refused warhead or aircraft step, No to the plane-crash question, or 0x422886 refused the move) |
| Reads | 0x498550:i8 unit table byte 16 move points (24-byte records from 0x498540); 0x498551:i8 unit table byte 17 move type (1 ground, 2 sea, 3 air); 0x4f241e:ptr territory records, 0x6ce bytes each (the address is used as a number); 0x4f248b:i8 territory records + 0x6d refuel mark per player (0x4f241e + 0x6ce x number + 0x6d + owner); 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c; 3 or more a computer colony); 0x4dd920:u32 local player; 0x4a1550:ptr text 'WARNING!  WARNING!  PLANE CRASH!'; 0x4a1554:ptr text of the plane-crash question; 0x481bac:record frame record 13 of sprite group 014 (its address is passed to the message box); unit + 0x6 (i8 unit type), + 0x7 (i8 unit class: 3 aircraft, 9 warhead), + 0x8 (i8 owner), + 0x38 (ptr start territory of the turn), + 0x3c (ptr current territory); destination + 0x21 (u8 terrain, 0 ocean); territory + 0x1a (i16 territory number), + 0x20 (u8 owner) of each route list entry; local_0xcc route list of territory record addresses ended by 0 |
| Writes | 0x477928:ptr unit being moved by computer code (the unit, then 0 after a move or when there is no step; left set to the unit on a refused warhead or aircraft step); unit + 0x44 (ptr destination, 0 when the local player answers No); the owner's route costs and flag bits 0x1000 << owner through 0x422f48 and 0x422c72; the unit through 0x4456e2 |
| Random | none |
| Calls | 0x41e1c4 UnitCanMoveToTerritory; 0x422f48 ReachableTerritoriesSearch; 0x422c72 RouteStepTowardDestination; 0x45a5fc MessageBoxShow; 0x4456e2 SendUnitMove |
| Called by | 0x41c4b0 ComputerTaskForceMembersMove; 0x41c995 WarMinisterStackLimitEnforce; 0x434387 UnitDropOnWorldMapTerritory; 0x4345df HumanUnitsMoveTowardDestinations |
| Data | units.csv; strings.json#tables.string_pointers; dialogs.json; sprite_groups.json |
| Tests |  |

## What it does

Moves a unit one turn's step toward its destination (M6 .450021): it computes the owner's route costs from the unit's start territory of the turn (0x422f48, budget 100; path mode from the move type, ground becoming 5 only when the destination is ocean and 0x41e1c4 says the unit can reach it), picks the step with 0x422c72 and moves there with 0x4456e2, passing as the came-from territory the first route list entry owned by the unit's owner (else the start territory of the turn, F20.5 .286314). A warhead moves only when the step is the destination; an aircraft whose step is beyond its fuel reach (refuel mark above its type) is refused for a computer colony or when the step is its own territory, and for the local player asks the plane-crash question, where No clears the destination.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xcc; push ebx; push esi; push edi ; 0x412293-0x41229e
ptr destination = argument 2     # destination territory record   ; 0x41229f
ptr unit = argument 1     # unit record                           ; 0x4122a2
i32 result = 0     # local_0x4                                    ; 0x4122a5-0x4122a7
i32 path_mode = sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24])     # unit table byte 17 move type of the unit's type (+0x6): 1 ground, 2 sea, 3 air ; 0x4122aa-0x4122b1
u32[0x477928] = unit     # unit being moved by computer code       ; 0x4122b9
if path_mode == 1 and u8[destination + 0x21] == 0     # a ground unit sent to an ocean territory ; 0x4122bf-0x4122c8
    if UnitCanMoveToTerritory 0x41e1c4(unit, destination) != 0, path_mode = 5     # it can reach it (boarding a Sea Transport): ground that may also enter its own oceans ; 0x4122ca-0x4122d5
end
u32 flag = 0x1000 << u8[unit + 0x8]     # flag bit of the owner (+0x8), shift count from the low 5 bits ; 0x4122da-0x4122e2
ReachableTerritoriesSearch 0x422f48(u32[unit + 0x38], 100, path_mode, sx8(i8[unit + 0x8]), flag)     # from the start territory of the turn (+0x38), budget 100: the owner's route costs over the map ; 0x4122e4-0x4122f0
ptr route_list = address of local_0xcc     # 51 32-bit territory record addresses, filled by 0x422c72 and ended by 0 ; 0x4122f5
i32 move_points = sx8(i8[0x498550 + sx8(i8[unit + 0x6]) * 24])     # unit table byte 16 move points ; 0x412304-0x41230b
i32 step_number = RouteStepTowardDestination 0x422c72(destination, u32[unit + 0x38], sx8(i8[unit + 0x8]), move_points, argument 3, sx8(i8[unit + 0x6]), route_list)     # territory number of this turn's step toward the destination, -1 when there is none ; 0x4122fb-0x412301, 0x412313-0x412322
if step_number == -1, go to finish     # no step: returns 0     ; 0x412324-0x412327
if sx8(i8[unit + 0x7]) == 9     # unit class 9 warhead: only a move that reaches the destination in one step ; 0x41232d-0x412334
    if destination != 0x4f241e + step_number * 0x6ce     # the step's territory record; signed, lower 32 bits kept ; 0x412336-0x412344
        return 0     # 0x477928 is left set to the unit       ; 0x412346-0x412348
    end
end
if sx8(i8[unit + 0x7]) == 3     # unit class 3 aircraft         ; 0x41234d-0x412354
    i8 refuel_mark = i8[0x4f248b + step_number * 0x6ce + sx8(i8[unit + 0x8])]     # territory + 0x6d + owner: refuel mark of the step ; 0x412356-0x412367
    if refuel_mark > i8[unit + 0x6] (signed)     # the step is beyond the fuel reach of this aircraft type ; 0x41236a-0x41236d
        if sx8(i8[0x4ed50d + sx8(i8[unit + 0x8]) * 0x25e]) >= 3 (signed) or step_number == sx16(i16[u32[unit + 0x3c] + 0x1a])     # owner's player type 3 or more (a computer colony), or the step is the territory the unit stands in (+0x3c, territory number + 0x1a) ; 0x41236f-0x41238f
            return 0     # 0x477928 is left set to the unit       ; 0x412391-0x412393
        end
        if sx8(i8[unit + 0x8]) == u32[0x4dd920]     # the owner is the local player ; 0x412398-0x4123a2
            i32 answer = MessageBoxShow 0x45a5fc(u32[0x4a1550], u32[0x4a1554], 6, 0, 0x481bac)     # message box 'WARNING!  WARNING!  PLANE CRASH!', 'If you move your airplane unit to this territory, it will crash at the end of the turn.Do you still feel like moving it?', buttons 6 (OK and Cancel), picture frame 13 of sprite group 014 ; 0x4123a4-0x4123b9
            if answer == 2     # Cancel                             ; 0x4123be-0x4123c1
                u32[unit + 0x44] = 0     # destination cleared       ; 0x4123c3-0x4123c5
                return 0     # 0x477928 is left set to the unit   ; 0x4123c8-0x4123ca
            end
        end
    end
end
ptr came_from = 0                                                       ; 0x4123cc
i32 entry = 0                                                     ; 0x4123ce-0x4123d0
while u32[route_list + entry * 4] != 0     # counts the entries up to the ending 0 ; 0x4123d3-0x4123db
    entry = entry + 1     # the jump at 0x4123d0 enters the loop at the test ; 0x4123d2
end
entry = entry - 1     # the last entry                            ; 0x4123dd
while entry >= 0 (signed)     # from the last entry down to the first ; 0x4123de-0x4123e0, 0x4123f9-0x4123fb
    ptr listed = u32[route_list + entry * 4]                      ; 0x4123e2
    if u8[listed + 0x20] == u8[unit + 0x8], came_from = u32[route_list + entry * 4]     # territory owned by the unit's owner: the lowest such entry is kept ; 0x4123e9-0x4123f1
    entry = entry - 1                                             ; 0x4123f8
end
if came_from == 0, came_from = u32[unit + 0x38]     # none: the start territory of the turn ; 0x4123fd-0x412401
result = SendUnitMove 0x4456e2(unit, 0x4f241e + step_number * 0x6ce, came_from)     # moves the unit to the step and sends command 19; 1 moved, 0 refused ; 0x412404-0x412418
finish: u32[0x477928] = 0     # no unit being moved              ; 0x41241b-0x41241d
return result                                                     ; 0x412422
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc   ; 0x412425-0x41242b
```
