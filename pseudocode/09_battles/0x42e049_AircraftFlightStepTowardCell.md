# 0x42e049 AircraftFlightStepTowardCell
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42e049 |
| Name | AircraftFlightStepTowardCell |
| Range | 0x42e049-0x42e1b5 364 sha256:92b3aaa0ff075a375bf6e785533a15fe63f43cca6cf7072df375a49604f5a655 |
| System | 9 |
| File | 09_battles/0x42e049_AircraftFlightStepTowardCell.md |
| Status | written |
| Build order | 0 |
| Tracker | 991 |
| Rules | F20.2 |
| Arguments | stdcall ret 0xc; unit:ptr@[ebp+8] (battle unit record); target_column:u32@[ebp+0xc] (column the unit heads for); target_row:u32@[ebp+0x10] (row the unit heads for) |
| Returns | none |
| Reads | 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540; 9 warhead); 0x47901d:u8 aircraft turn table (13 x 13 bytes, [heading][target direction mask]); 0x479010:u8 aircraft veer table (13 bytes by heading); 0x4d186c:u32 movement type of the unit acting (1 ground, 2 sea, 3 air); 0x4d10c4:ptr current battle record, + 0x58 (ptr first battle unit of the battle list); unit + 0x4 (u32 unit type), + 0x19 (i8 column), + 0x1a (i8 row), + 0x1d (u8 heading: 1 north, 2 east, 4 south, 8 west, or two of them); other battle units + 0x4 (u32 unit type), + 0x17 (u8 living), + 0x1b (u8 previous column), + 0x1c (u8 previous row), + 0x1d (u8 heading), + 0x30 (ptr next battle unit) |
| Writes | unit + 0x1d (u8 heading), + 0x19 (u8 column), + 0x1a (u8 row) |
| Random | none |
| Calls | none |
| Called by | 0x42e239 BattleGroundOrShipStepToLowestPathCost; 0x42e5ab BattleUnitMoveStep |
| Data | battle_tables.json#tables.aircraft_turn; battle_tables.json#tables.aircraft_veer; units.csv |
| Tests | T3-0x42e049-01 |

## What it does

Flies a battle unit one cell toward a target cell (spec F20.2 .264187): a target column above 21 or row above 18 (compared unsigned) counts as 9; unless |dx| + |dy| is at most 1 the heading turns one eighth toward the target's sign direction (table 0x47901d); for an air mover (0x4d186c = 3) a living unit of the same type earlier in the battle list whose previous cell is this cell and whose heading is the same makes it veer once (table 0x479010); then column and row step by the heading bits. A warhead (class 9) would steer with dy = 0 and have its row kept within 0 to 18, but no warhead reaches this routine.

## How it is used

Called by the move 0x42e5ab for every air unit that is not a warhead, and by the ground and ship step 0x42e239 with (9, 9) when a ship has none of its 3 cells ahead to take.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi ; 0x42e049-0x42e050
u32 target_row = argument 3                                      ; 0x42e051
u32 target_column = argument 2                                   ; 0x42e054
ptr unit = argument 1     # battle unit record                  ; 0x42e057
if target_column > 0x15 (unsigned), target_column = 9     # column above 21 (or below 0) steers for column 9 ; 0x42e05a-0x42e05f
if target_row > 0x12 (unsigned), target_row = 9     # row above 18 (or below 0) steers for row 9 ; 0x42e064-0x42e069
i32 delta_column = target_column - sx8(i8[unit + 0x19])     # unit column ; 0x42e06e-0x42e074
i32 delta_row = target_row - sx8(i8[unit + 0x1a])     # unit row  ; 0x42e076-0x42e07c
i32 unit_type = u32[unit + 0x4]                                  ; 0x42e07e
if sx8(i8[0x49854b + unit_type * 24]) == 9     # unit table byte 11 class: warhead ; 0x42e081-0x42e097
    delta_row = 0                                                ; 0x42e099
end
i32 direction = 0     # direction mask of the target, local [ebp-4] ; 0x42e09b-0x42e09d
if delta_column > 0 (signed)                                     ; 0x42e0a0-0x42e0a2
    direction = 2     # east                                     ; 0x42e0a4-0x42e0ab
else
    if delta_column < 0 (signed), direction = 8     # west       ; 0x42e0ad-0x42e0b1
end
if delta_row < 0 (signed)                                        ; 0x42e0b8-0x42e0ba
    direction = direction | 1     # north                        ; 0x42e0bc-0x42e0c0
else
    if delta_row > 0 (signed), direction = direction | 4     # south ; 0x42e0c2-0x42e0c6
end
i32 distance = abs(delta_column)     # through locals [ebp-8]; cdq, xor, sub ; 0x42e0ca-0x42e0d5
distance = distance + abs(delta_row) - 1     # delta_row through local [ebp-0xc] ; 0x42e0d7-0x42e0e4
if distance > 0 (signed)     # |dx| + |dy| at least 2: turn one eighth toward the target ; 0x42e0e5
    u8[unit + 0x1d] heading = u8[0x47901d + zx8(u8[unit + 0x1d]) * 13 + direction]     # aircraft turn table ; 0x42e0e7-0x42e0fa
end
if u32[0x4d186c] moving unit's movement type == 3     # air      ; 0x42e0fd-0x42e104
    ptr other = u32[u32[0x4d10c4] + 0x58]     # current battle record: first battle unit ; 0x42e106-0x42e10b
    while other != 0                                             ; 0x42e10e-0x42e110, 0x42e14f-0x42e151
        if other == unit, go to move     # only the units before this one in the battle list are looked at ; 0x42e112-0x42e114
        if u8[other + 0x17] != 0 and u32[other + 0x4] == u32[unit + 0x4] and u8[other + 0x1b] == u8[unit + 0x19] and u8[other + 0x1c] == u8[unit + 0x1a] and u8[other + 0x1d] == u8[unit + 0x1d]     # living, same type, its previous cell is this cell, same heading ; 0x42e116-0x42e13a
            u8[unit + 0x1d] = u8[0x479010 + zx8(u8[unit + 0x1d])]     # aircraft veer table ; 0x42e13c-0x42e147
            go to move                                           ; 0x42e14a
        end
        other = u32[other + 0x30]     # next battle unit          ; 0x42e14c
    end
end
move: if (u8[unit + 0x1d] & 2) != 0                              ; 0x42e153-0x42e157
    u8[unit + 0x19] = trunc8(u8[unit + 0x19] + 1)     # east     ; 0x42e159-0x42e15c
else
    if (u8[unit + 0x1d] & 8) != 0, u8[unit + 0x19] = trunc8(u8[unit + 0x19] - 1)     # west ; 0x42e15e-0x42e164
end
if (u8[unit + 0x1d] & 1) != 0                                    ; 0x42e167-0x42e16b
    u8[unit + 0x1a] = trunc8(u8[unit + 0x1a] - 1)     # north    ; 0x42e16d-0x42e170
else
    if (u8[unit + 0x1d] & 4) != 0, u8[unit + 0x1a] = trunc8(u8[unit + 0x1a] + 1)     # south ; 0x42e172-0x42e178
end
unit_type = u32[unit + 0x4]                                      ; 0x42e17b
if sx8(i8[0x49854b + unit_type * 24]) == 9     # warhead: keep the row within 0 to 18 ; 0x42e17e-0x42e194
    if i8[unit + 0x1a] < 0 (signed), u8[unit + 0x1a] = 0         ; 0x42e196-0x42e19c
    if sx8(i8[unit + 0x1a]) > 0x12 (signed), u8[unit + 0x1a] = 0x12 ; 0x42e1a0-0x42e1a9
end
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc           ; 0x42e1ad-0x42e1b2
```
