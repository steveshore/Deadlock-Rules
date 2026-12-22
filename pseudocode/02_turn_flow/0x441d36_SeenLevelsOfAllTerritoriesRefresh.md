# 0x441d36 SeenLevelsOfAllTerritoriesRefresh
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x441d36 |
| Name | SeenLevelsOfAllTerritoriesRefresh |
| Range | 0x441d36-0x441d70 58 sha256:ea6d76bc8f4420e5e6481132120fe4e28dab4d96c114a8c45c1fee560596e645 |
| System | 2 |
| File | 02_turn_flow/0x441d36_SeenLevelsOfAllTerritoriesRefresh.md |
| Status | written |
| Build order | 2 |
| Tracker | 1400;182 |
| Rules | F23.6; F23.4 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each (the loop start, record 0) |
| Writes | territory + 0x66 + player (u8 seen level 0 to 4, 7 players) |
| Random | none |
| Calls | 0x441c11 SeenLevelOfTerritoryForPlayer |
| Called by | 0x410565 NetworkLoadSavedGameAndClaimColony; 0x430561 DebugSwitchesCommand; 0x441fd2 TerritoriesRefreshAtEndOfTurn; 0x442dd1 MainRoutineAndTurnLoop; 0x4483ab EventHandlerNoSatellite |
| Data | none |
| Tests |  |

## What it does

Recomputes the seen level of every territory for every player 0 to 6 (SeenLevelOfTerritoryForPlayer 0x441c11) and stores its low byte at territory + 0x66 + player (spec F23.6). The loop runs over records 0 to the territory count, both included: record 0, which is not a territory, is filled too.

## How it is used

Step 7 of the turn (0x441fd2, F23.4), new-game setup and loading in the main routine (0x442dd1), ion storm start and end (0x4483ab, F15.5), the network rejoin load after owners are renumbered (0x410565) and the developer command that toggles the see-all switch 0x4d1d14 (0x430561).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi     ; 0x441d36-0x441d3b
i32 territory_index = 0     # record 0 too: territories are numbered from 1 ; 0x441d3c
go to territory_test                                            ; 0x441d3e
next_territory: ptr territory = 0x4f241e + territory_index * 0x6ce     # territory record; signed, lower 32 bits kept ; 0x441d40-0x441d46
i32 player = 0                                                  ; 0x441d4c
while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x441d5a-0x441d5d
    u8[territory + 0x66 + player] = trunc8(SeenLevelOfTerritoryForPlayer 0x441c11(territory, player))     # seen level 0 to 4 ; 0x441d4e-0x441d55
    player = player + 1                                         ; 0x441d59
end
territory_index = territory_index + 1                           ; 0x441d5f
territory_test: if territory_index <= sx16(i16[0x47fb68]) (signed), go to next_territory     # territory count: the last territory is included ; 0x441d60-0x441d69
frame pop edi; pop esi; pop ebx; pop ebp; ret                   ; 0x441d6b-0x441d6f
```
