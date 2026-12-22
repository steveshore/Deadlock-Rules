# 0x442da8 TerritorySquaresBuildingTypeAndRaceRefreshAll
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x442da8 |
| Name | TerritorySquaresBuildingTypeAndRaceRefreshAll |
| Range | 0x442da8-0x442dd1 41 sha256:9bf112420110cdc7e53fa64261106e8987a1595f1a1736c83b5631709fbf7ae7 |
| System | 13 |
| File | 13_interface/0x442da8_TerritorySquaresBuildingTypeAndRaceRefreshAll.md |
| Status | written |
| Build order | 1 |
| Tracker | 1431;202 |
| Rules |  |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is passed only) |
| Writes | none (through 0x42f361: the building type and race copies of the squares) |
| Random | none |
| Calls | 0x42f361 TerritorySquaresBuildingTypeAndRaceRefresh |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

Refreshes the building type and race copies held by the squares (0x42f361) of every territory record from 0 to the territory count, record 0 included.

## How it is used

The main routine calls it every turn after all orders are given (0x4432d1), between the hourglass pointer and the autosave 0x43846e.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx ; 0x442da8-0x442dab
i32 territory_number = 0 ; 0x442dac
while territory_number <= sx16(i16[0x47fb68] territory_count) (signed)     # tested before each pass; the jump at 0x442dae enters the loop at this test ; 0x442dae, 0x442dc3-0x442dcc
    ptr territory = 0x4f241e + territory_number * 0x6ce     # the territory record; record 0 is included ; 0x442db0-0x442db6
    TerritorySquaresBuildingTypeAndRaceRefresh 0x42f361(territory) ; 0x442dbc-0x442dbd
    territory_number = territory_number + 1 ; 0x442dc2
end
frame pop ebx; pop ebp; ret ; 0x442dce-0x442dd0
```
