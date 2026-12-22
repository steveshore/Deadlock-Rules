# 0x429f55 LaborMinisterBarOutputWithWorkers
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x429f55 |
| Name | LaborMinisterBarOutputWithWorkers |
| Range | 0x429f55-0x42a07a 293 sha256:796fd1d1d945237bb208c06a36f3b60b08760a46f23e5a78b2c7ea1340178b0f |
| System | 12 |
| File | 12_computer_players/0x429f55_LaborMinisterBarOutputWithWorkers.md |
| Status | written |
| Build order | 1 |
| Tracker | 942 |
| Rules | F33.13 |
| Arguments | stdcall ret 0x14; player:ptr@[ebp+8] (player record, only + 2 race is read); territory:ptr@[ebp+0xc] (territory record); square:i32@[ebp+0x10] (square 0 to 35 of the territory grid); bar:i32@[ebp+0x14] (bar 0 to 4 of the building); workers:i32@[ebp+0x18] (the worker count to work it out for, column of the efficiency table) |
| Returns | i32@eax the bar's output with that many workers at the bar's present share (0 for no building, a switched-off building or a bar with no code) |
| Reads | 0x4979b0:u8 building table energy upkeep (table 0x4979a4 + 0xc, 40-byte records, low byte); 0x4977ac:i32 building efficiency table, 11 x 11 (row = worker limit, column = workers, neither capped here); 0x4b8600:i16 working race table (row = bar code, 14 bytes per row, value per race); 0x4979b2:i16 building table rates of bars 0 to 4 (table + 0xe); 0x4979ad:i8 building table size (table + 9); 0x47fb54:u32 Fast Production option; player + 2 (i8 race); territory + 0x35 (i8 energy %), + 0x140 + 32 x square (square records: + 0x14 ptr building); building + 2 (u8 flags, bit 0x4 switched on), + 4 (i8 type), + 0x14 (u16 labor left, 0 finished), + 0x19 + bar (i8 bar share %), + 0x1e + bar (i8 bar code) |
| Writes | none |
| Random | none |
| Calls | 0x4280c8 WorkerLimitOfBuilding; 0x429c1e YieldOfBuildingSquares |
| Called by | 0x4129a9 ComputerPlayerBuildingWithLargestWorkerGain |
| Data | buildings.csv; races.csv; formula_tables.json#tables.building_efficiency |
| Tests |  |

## What it does

Works out the output of one bar of the building on a square as if it had the given number of workers, in the same way as BarOutputsOfBuilding 0x429d62 in actual mode: efficiency (0x4977ac, row the worker limit 0x4280c8, column the workers argument, neither capped at 10) x the bar's share % (first scaled by the territory's energy % / 100 for a finished building that uses energy) x race % (race table row = bar code) x the building table rate of the bar, each product signed with the lower 32 bits kept, divided by 1,000,000 rounding toward zero. Bar codes 3, 4, 12, 13 and 15 (iron, endurium, food, wood, energy) then go through the squares' yield 0x429c1e, any other bar is doubled under Fast Production; no building, a switched-off building or a bar with no code gives 0.

## How it is used

The farm choice 0x4129a9 (F33.13 staffing) calls it twice per farm, with the building's workers + 1 and with its workers, and takes the difference as the gain of one more worker; the bar passed is the food bar (code 12) in both of its callers' uses.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x429f55-0x429f5d
ptr square = argument 3 * 32 + argument 2 + 0x140     # square record of the territory grid (argument 3: square 0 to 35) ; 0x429f5e-0x429f6c
ptr building = ptr[square + 0x14]     # building of the square   ; 0x429f6f-0x429f72
i32 output = 0                                                   ; 0x429f75
i32 race = sx8(i8[argument 1 + 2])     # player record + 2: race ; 0x429f77-0x429f7e
if building == 0, return 0     # jumps to the frame exit         ; 0x429f81-0x429f83
if u8[building + 2] & 4 == 0, return 0     # switched off; jumps to the frame exit ; 0x429f89-0x429f8d
i32 type = sx8(i8[building + 4])     # building type             ; 0x429f93-0x429f97
i32 code = sx8(i8[building + 0x1e + argument 4])     # bar code of bar argument 4 (0 = no bar) ; 0x429f9a-0x429f9d
if code != 0                                                     ; 0x429fa2-0x429fa4
    i32 share = sx8(i8[building + 0x19 + argument 4])     # bar share % ; 0x429fa6-0x429fa9
    if u8[0x4979b0 + type * 40] != 0 and u16[building + 0x14] == 0     # building table energy upkeep: uses energy; labor left 0: finished ; 0x429fae-0x429fc3
        share = (sx8(i8[argument 2 + 0x35]) * share) / 100     # territory energy %; product signed, lower 32 bits kept; division signed, rounds toward zero ; 0x429fc5-0x429fd6
    end
    i32 row = WorkerLimitOfBuilding 0x4280c8(building)     # not capped at 10 ; 0x429fd8-0x429fd9
    output = i32[0x4977ac + row * 44 + argument 5 * 4]     # building efficiency table, 11 x 11: row = worker limit, column = argument 5 workers, neither capped ; 0x429fde-0x429feb
    output = output * share     # signed, lower 32 bits kept     ; 0x429fee
    output = output * sx16(i16[0x4b8600 + code * 14 + race * 2])     # working race table, row = bar code; signed, lower 32 bits kept ; 0x429ff0-0x42a005
    output = output * sx16(i16[0x4979b2 + type * 40 + argument 4 * 2])     # building table rate of the bar; signed, lower 32 bits kept ; 0x42a007-0x42a01b
    output = output / 1000000     # lower 32 bits sign-extended; signed, rounds toward zero ; 0x42a01d-0x42a023
end
if code == 4 or code == 3 or code == 13 or code == 12 or code == 15     # endurium, iron, wood, food, energy ; 0x42a025-0x42a03c
    i32 size = sx8(i8[0x4979ad + sx8(i8[building + 4]) * 40])     # building table size ; 0x42a03e-0x42a045
    return YieldOfBuildingSquares 0x429c1e(argument 2, square, code, output, size)     # jumps to the frame exit ; 0x42a04d-0x42a05b
end
i32 factor = 2                                                   ; 0x42a05d
if u32[0x47fb54] == 0, factor = factor - 1     # Fast Production off ; 0x42a062-0x42a06b
output = factor * output     # signed, lower 32 bits kept; 0 when code is 0 ; 0x42a06c-0x42a06f
return output                                                    ; 0x42a077
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14     # returns output in eax ; 0x42a071-0x42a077
```
