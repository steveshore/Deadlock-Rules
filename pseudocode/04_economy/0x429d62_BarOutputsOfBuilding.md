# 0x429d62 BarOutputsOfBuilding
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x429d62 |
| Name | BarOutputsOfBuilding |
| Range | 0x429d62-0x429f55 499 sha256:9ee085847bba728515c269de4809f7181947f8f1b4c6aee84e2dc7278476e4a6 |
| System | 4 |
| File | 04_economy/0x429d62_BarOutputsOfBuilding.md |
| Status | written |
| Build order | 1 |
| Tracker | 941 |
| Rules | Formulas 2; B10; Appendix |
| Arguments | stdcall ret 0x14; player:ptr@[ebp+8] (player record whose race is used: the owner's, or the local player's 0x47fa78 on the Building Production screen); territory:ptr@[ebp+0xc] (territory record); square:i32@[ebp+0x10] (square 0 to 35 of the territory grid); outputs:ptr@[ebp+0x14] (five i32, one per bar 0 to 4); potential:i32@[ebp+0x18] (0 = actual output with the building's workers and shares; not 0 = potential output with the table bars, the table worker limit and every share at 100) |
| Returns | none (the results are written to outputs; eax is left as the last step left it) |
| Reads | 0x4979bc:i8 building table bar codes (table 0x4979a4 + 0x18, 40-byte records, 5 bytes); 0x4979ac:i8 building table worker limit (table + 8); 0x4979b0:i8 building table energy upkeep (table + 0xc, low byte); 0x4979b2:i16 building table rates of bars 0 to 4 (table + 0xe); 0x4979ad:i8 building table size (table + 9); 0x4977ac:i32 building efficiency table, 11 x 11 (row = worker limit, column = workers, both at most 10); 0x4b8600:i16 working race table (row = bar code, 14 bytes per row, value per race); 0x47fb54:u32 Fast Production option; player + 2 (i8 race); territory + 0x35 (i8 energy %), + 0x140 + 32 x square (square records: + 0x14 ptr building); building + 2 (u8 flags, bit 0x4 switched on), + 4 (i8 type), + 0x14 (u16 labor left), + 0x18 (i8 workers), + 0x19 (5 x i8 bar shares), + 0x1e (5 x i8 bar codes) |
| Writes | outputs[0..4] (i32 output of each bar), not written when the square has no building |
| Random | none |
| Calls | 0x43f788 HousingRoomOfTerritory; 0x4280c8 WorkerLimitOfBuilding; 0x429c1e YieldOfBuildingSquares |
| Called by | 0x414602 ComputerPlayerColonyOutputOfBarKind; 0x416c7c ComputerPlayerPowerPlantsStaff; 0x417361; 0x417493; 0x418055 CommerceMinisterForecastFill; 0x418a96 LaborMinisterFoodOutputOfFarms; 0x418b83 LaborMinisterMuseumWantedAndTerritoryTaxSet; 0x41afa1 WarMinisterBarSharesSet; 0x42a312 TerritoryProductionBarsApply; 0x45692e BarShareSetOnProductionScreen; 0x456fac BarShareForOutputStep; 0x457093 BuildingProductionDialogBarRowsFill |
| Data | buildings.csv; races.csv; formula_tables.json#tables.building_efficiency |
| Tests | T3-0x429d62-01 |

## What it does

Works out the output of each of the five bars of the building on one square (spec Formulas 2, B10): for a bar with a code, efficiency (0x4977ac by the worker limit 0x4280c8 and the workers, both capped at 10) x share % x race % (race table row = bar code) x the building's rate for the bar, each product signed with the lower 32 bits kept, divided by 1,000,000 rounding toward zero; in actual mode a finished building that uses energy has its share first scaled by the territory's energy % (divided by 100, toward zero). Bars making iron, endurium, food, wood or energy (codes 3, 4, 12, 13, 15) then go through the squares' yield 0x429c1e; any other bar is doubled under Fast Production. A square with no building leaves the outputs as they were; a switched-off building in actual mode gets all five set to 0. In potential mode (argument 5 not 0) the bar codes come from the building table, the share is 100 and the workers are the smaller of the table worker limit and the territory's housing room (0x43f788), while the efficiency row still uses the building's current limit 0x4280c8.

## How it is used

The bar refresh 0x42a312 (0x42a3a0) and the Building Production screen (0x45692e, 0x456fac) ask for the actual output (argument 5 = 0); the computer players' routines pass either mode.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x30; push ebx; push esi; push edi ; 0x429d62-0x429d6a
ptr square = argument 2 + 0x140 + argument 3 * 32     # square record of the territory grid (argument 3: square 0 to 35) ; 0x429d6b-0x429d79
ptr building = ptr[square + 0x14]     # building of the square   ; 0x429d7c-0x429d7f
if building == 0, return     # jumps to the frame exit; the outputs are not written ; 0x429d82-0x429d84
if u8[building + 2] & 4 == 0 and argument 5 == 0     # switched off, and actual output asked ; 0x429d8a-0x429d94
    i32 clear_bar = 0                                            ; 0x429f3c
    clear: i32[argument 4 + clear_bar * 4] = 0     # outputs                    ; 0x429f3e-0x429f43
    clear_bar = clear_bar + 1                                    ; 0x429f46
    if clear_bar < 5 (signed), go to clear                       ; 0x429f47-0x429f4a
    return     # falls into the frame exit                       ; 0x429f4a
end
i32 race = sx8(i8[argument 1 + 2])     # player record + 2: race ; 0x429d9a-0x429da1
i32 type = sx8(i8[building + 4])     # building type             ; 0x429da4-0x429da8
i32 bar = 0                                                      ; 0x429dab
bar_loop: i32 output = 0                                         ; 0x429dad-0x429daf
if argument 5 != 0     # potential output                        ; 0x429db2-0x429db6
    i32 code = sx8(i8[0x4979bc + sx8(i8[building + 4]) * 40 + bar])     # building table bar code ; 0x429db8-0x429dc6
else                                                             ; 0x429dca
    code = sx8(i8[building + 0x1e + bar])     # the building's own bar code ; 0x429dcc
end
if code != 0                                                     ; 0x429dd1-0x429dd3
    if argument 5 != 0     # potential output                    ; 0x429dd9-0x429ddd
        i32 room = call 0x43f788(argument 2)     # housing room of the territory ; 0x429ddf-0x429de7
        i32 limit = sx8(i8[0x4979ac + sx8(i8[building + 4]) * 40])     # building table worker limit ; 0x429dea-0x429df9
        i32 workers = limit < room (signed) ? limit : room       ; 0x429dfc-0x429e0e
        i32 share = 100                                          ; 0x429e11
    else                                                         ; 0x429e18
        workers = sx8(i8[building + 0x18])     # workers         ; 0x429e1a-0x429e1e
        share = sx8(i8[building + 0x19 + bar])     # bar share % ; 0x429e21-0x429e26
        if u8[0x4979b0 + type * 40] != 0 and u16[building + 0x14] == 0     # uses energy, and finished ; 0x429e29-0x429e3e
            share = (sx8(i8[argument 2 + 0x35]) * share) / 100     # territory energy %; product signed, lower 32 bits kept; division signed, rounds toward zero ; 0x429e40-0x429e52
        end
    end
    i32 row = call 0x4280c8(building)     # the building's worker limit now ; 0x429e55-0x429e62
    if row >= 10 (signed), row = 10                              ; 0x429e65-0x429e72
    i32 column = workers                                         ; 0x429e7f-0x429e86
    if column >= 10 (signed), column = 10                        ; 0x429e89-0x429e96
    i32 efficiency = i32[0x4977ac + row * 44 + column * 4]     # building efficiency table, 11 x 11 ; 0x429e75-0x429e78, 0x429e98
    output = efficiency * share     # signed, lower 32 bits kept ; 0x429e9b
    output = output * sx16(i16[0x4b8600 + code * 14 + race * 2])     # race table row = bar code; signed, lower 32 bits kept ; 0x429e9e-0x429eb3
    output = output * sx16(i16[0x4979b2 + type * 40 + bar * 2])     # building table rate of the bar; signed, lower 32 bits kept ; 0x429eb5-0x429ec6
    output = output / 1000000     # signed, rounds toward zero   ; 0x429ec8-0x429ed0
end
if code == 4 or code == 3 or code == 13 or code == 12 or code == 15     # endurium, iron, wood, food, energy ; 0x429ed3-0x429eea
    i32 size = sx8(i8[0x4979ad + sx8(i8[building + 4]) * 40])     # building table size ; 0x429eec-0x429efb
    i32[argument 4 + bar * 4] = YieldOfBuildingSquares 0x429c1e(argument 2, square, code, output, size) ; 0x429efe-0x429f13
else                                                             ; 0x429f16
    i32 factor = 2                                               ; 0x429f18
    if u32[0x47fb54] == 0, factor = factor - 1     # Fast Production off ; 0x429f1d-0x429f26
    i32[argument 4 + bar * 4] = factor * output     # signed, lower 32 bits kept ; 0x429f27-0x429f2d
end
bar = bar + 1                                                    ; 0x429f30
if bar < 5 (signed), go to bar_loop                              ; 0x429f31-0x429f34
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14     # 0x429f3a jumps here ; 0x429f3a, 0x429f4c-0x429f52
```
