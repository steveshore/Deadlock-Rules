# 0x4345df HumanUnitsMoveTowardDestinations
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4345df |
| Name | HumanUnitsMoveTowardDestinations |
| Range | 0x4345df-0x434649 106 sha256:5cd29b082d20026c29e535acb390430535a9214a931f7ce4ec5a464e68e13ba4 |
| System | 8 |
| File | 08_units_movement/0x4345df_HumanUnitsMoveTowardDestinations.md |
| Status | written |
| Build order | 25 |
| Tracker | 1110 |
| Rules | M6 + F27.1 |
| Arguments | cdecl, no arguments read |
| Returns | none (eax is left as the last instruction left it) |
| Reads | 0x4de8e8:i32 unit order list, 560 record numbers (rebuilt by 0x442be2); 0x56545e:ptr unit records, 560 of 0x5c bytes (the address is used as a number); 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c; 3 or more a computer colony); unit + 0x6 (u8 unit type, 0 record free), + 0x8 (i8 owner), + 0x3c (ptr current territory), + 0x44 (ptr destination, 0 none) |
| Writes | unit + 0x44 (ptr destination, set to 0 when it equals the current territory); the units through 0x412293 |
| Random | none |
| Calls | 0x442be2 UnitOrderListBuild; 0x412293 UnitMoveTowardDestination |
| Called by | 0x4362ca AllPlayersOrdersGive |
| Data | none |
| Tests |  |

## What it does

At the start of each turn's orders (M6 .450021) it rebuilds the unit order list (0x442be2, F27.1) and, in that order, gives every unit in use of a colony whose player type is below 3 (not a computer colony) that has a destination it is not at a move order toward it (0x412293 with route mode 0); right after each record's turn in that order (in the same pass, with no type test) a record whose current territory equals its destination has the destination cleared, so a carried unit earlier in the order whose ship later brings it to its destination keeps the destination until the next turn's pass.

## How it is used

Called once a turn by 0x4362ca AllPlayersOrdersGive at the start of orders, on every machine.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x4345df-0x4345e3
call 0x442be2()     # rebuilds the unit order list 0x4de8e8 (record numbers 0 to 559, sorted) ; 0x4345e4
i32 order_index = 0                                              ; 0x4345e9
while order_index < 560 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43463c-0x434643
    ptr unit = 0x56545e + i32[0x4de8e8 + order_index * 4] * 0x5c     # unit record; signed, lower 32 bits kept ; 0x4345eb-0x4345f3
    if u8[unit + 0x6] != 0 and u32[unit + 0x44] != 0 and u32[unit + 0x3c] != u32[unit + 0x44]     # record in use, a destination, not there yet ; 0x4345f9-0x43460b
        if sx8(i8[0x4ed50d + sx8(i8[unit + 0x8]) * 0x25e]) < 3 (signed)     # owner's player type: below 3 is not a computer colony ; 0x43460d-0x434622
            UnitMoveTowardDestination 0x412293(unit, u32[unit + 0x44], 0)     # one turn's move toward the destination, mode 0 ; 0x434624-0x43462a
        end
    end
    if u32[unit + 0x3c] == u32[unit + 0x44], u32[unit + 0x44] = 0     # at the destination: destination cleared ; 0x43462f-0x434639
    order_index = order_index + 1                                ; 0x43463c
end
frame pop esi; pop ebx; pop ebp; ret                             ; 0x434645-0x434648
```
