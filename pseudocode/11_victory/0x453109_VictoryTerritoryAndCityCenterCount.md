# 0x453109 VictoryTerritoryAndCityCenterCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x453109 |
| Name | VictoryTerritoryAndCityCenterCount |
| Range | 0x453109-0x45318c 131 sha256:460e2b472153dae5b88bf8020500d78759528fa0a709ed14f8f1b82b4550c620 |
| System | 11 |
| File | 11_victory/0x453109_VictoryTerritoryAndCityCenterCount.md |
| Status | written |
| Build order | 1 |
| Tracker | 1843;180 |
| Rules | F25.2 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e territory records, 0x6ce bytes each, numbered from 1 (records 0 to the count are read); territory+0x7e:u8 world cell count; territory+0x1d:u8 flag byte (bit 0x1 = flag 0x100 of + 0x1c, territory unused); territory+0x20:i8 owner (-1 = none); 0x4a7590-0x4a75ac:u32 territory count per colony slot (7, incremented); 0x57e854-0x57e870:u32 finished City Center count per colony slot (7, incremented) |
| Writes | 0x4a7590-0x4a75ac:u32 territory count per colony slot (7; cleared, then counted); 0x57e854-0x57e870:u32 finished City Center count per colony slot (7; cleared, then counted) |
| Random | none |
| Calls | 0x45f34c; 0x428d9a FinishedBuildingOfFamilyFind |
| Called by | 0x442dd1 MainRoutineAndTurnLoop; 0x4530cc VictoryStateReset; 0x453338 VictoryCityCenterCheck |
| Data | none |
| Tests | T3-0x453109-01 |

## What it does

Clears and then counts, for each of the 7 colony slots, the territories it owns that have world cells and are not marked unused (0x4a7590), and among them those that hold a finished City Center, a family 9 building with no labor left found by 0x428d9a (0x57e854). The loop runs over territory records 0 to the territory count, both included.

## How it is used

The victory check 0x453338 (F25.3) runs it every turn before comparing the City Center counts with the target 0x57e870 and eliminating colonies with no counted territory; new-game setup 0x4530cc and the main routine (call 30, 0x443120) run it once at the start of a game.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                                    ; 0x453109-0x45310c
call 0x45f34c(0x57e854, 0, 0x1c)     # memset: City Center count of each of the 7 colonies to 0; cdecl ; 0x45310d-0x45311b
call 0x45f34c(0x4a7590, 0, 0x1c)     # memset: territory count of each of the 7 colonies to 0; cdecl ; 0x45311e-0x45312c
ptr territory = 0x4f241e     # territory 0 record (territories are numbered from 1) ; 0x45312f
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # records 0 to the territory count, both included; signed product, lower 32 bits kept; the code jumps to this test before the first pass ; 0x453134, 0x453172-0x453187
    if u8[territory + 0x7e] != 0     # in use: world cell count not 0   ; 0x453136-0x45313a
        if (u8[territory + 0x1d] & 1) == 0     # not marked unused (flag 0x100 of the flags 16-bit value + 0x1c) ; 0x45313c-0x453140
            if sx8(i8[territory + 0x20]) != -1     # owned                   ; 0x453142-0x453147
                i32 owner = sx8(i8[territory + 0x20])                      ; 0x453149
                u32[0x4a7590 + owner * 4] territory_count = u32[0x4a7590 + owner * 4] territory_count + 1     # territory count of the owner ; 0x45314d
                if FinishedBuildingOfFamilyFind 0x428d9a(territory, 9, 0) != -1     # a finished City Center (family 9, no labor left) ; 0x453154-0x45315f
                    owner = sx8(i8[territory + 0x20])                      ; 0x453161
                    u32[0x57e854 + owner * 4] city_center_count = u32[0x57e854 + owner * 4] city_center_count + 1     # City Center count of the owner ; 0x453165
                end
            end
        end
    end
    territory = territory + 0x6ce     # next territory record              ; 0x45316c
end
frame pop ebx; pop ebp; ret                                               ; 0x453189-0x45318b
```
