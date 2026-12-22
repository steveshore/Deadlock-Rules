# 0x444805 HousingFillCheat
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x444805 |
| Name | HousingFillCheat |
| Range | 0x444805-0x444853 78 sha256:450b994ee2870f1d3bf51da3bb03859ef5327f0f526fcf739bc5e7bc2e496a83 |
| System | 13 |
| File | 13_interface/0x444805_HousingFillCheat.md |
| Status | written |
| Build order | 10 |
| Tracker | 1475 |
| Rules | F37.8; UI U6.6 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4dd920:u32 local player; 0x4f241e: territory records, 0x6ce bytes each (record 0 at 0x4f241e; the address is used as a number); territory + 0x20 (i8 owner) |
| Writes | territory + 0x30 (u16 population) |
| Random | none |
| Calls | 0x43f788 HousingRoomOfTerritory; 0x4281d3 TerritoryWorkersAssignAutomatically; 0x4252f4 StatsBarMoraleRedraw; 0x425168 MapAreaRedraw |
| Called by | 0x444a4a CheatCodeCommand; 0x444b09 MainWindowCommand |
| Data | none |
| Tests |  |

## What it does

The FRODO command code: for each territory 1 to the territory count whose owner is the local player, sets the population to the territory's housing room (0x43f788, 0 to 5,000) and reassigns its labor (0x4281d3); then redraws the morale stats bar and the map.

## How it is used

Called by the Command Code Input opener 0x444a4a for result 3 (FRODO, at 0x444aba) and by the menu command switch 0x444b09 for command 962 (at 0x44511a), which no key or menu item sends (spec F37.8 .406075).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x444805-0x444809
i32 territory_number = 1     # record 0 is skipped              ; 0x44480a
while territory_number <= sx16(i16[0x47fb68]) (signed)     # territory count; tested first (the jump enters at the test) ; 0x44480f, 0x44483a-0x444843
    ptr territory = territory_number * 0x6ce + 0x4f241e     # territory records, 0x6ce bytes each; signed multiply, lower 32 bits kept ; 0x444811-0x444817
    if sx8(i8[territory + 0x20]) == u32[0x4dd920]     # owner is the local player ; 0x44481d-0x444827
        u16[territory + 0x30] = trunc16(HousingRoomOfTerritory 0x43f788(territory))     # population = housing room, 0 to 5,000 ; 0x444829-0x44482f
        TerritoryWorkersAssignAutomatically 0x4281d3(territory)     # reassigns the labor ; 0x444833-0x444834
    end
    territory_number = territory_number + 1                      ; 0x444839
end
StatsBarMoraleRedraw 0x4252f4()                                  ; 0x444845
MapAreaRedraw 0x425168()                                         ; 0x44484a
frame pop esi; pop ebx; pop ebp; ret                             ; 0x44484f-0x444852
```
