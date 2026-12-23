# 0x441fd2 TerritoriesRefreshAtEndOfTurn
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x441fd2 |
| Name | TerritoriesRefreshAtEndOfTurn |
| Range | 0x441fd2-0x44214a 376 sha256:1b2ef023a5989b6011ffbc799e5b86b869c7221c9bd1e5b5d708e46cf43773fc |
| System | 2 |
| File | 02_turn_flow/0x441fd2_TerritoriesRefreshAtEndOfTurn.md |
| Status | written |
| Build order | 20 |
| Tracker | 1404;174;216 |
| Rules | F23.2; F23.4; Appendix Save file layout |
| Arguments | stdcall ret 4; loading:i32@[ebp+8] (0 end of turn or new game, 1 loading a save) |
| Returns | none |
| Reads | 0x4f2aec:territory 1 record, the loop start; 0x47fb68:i16 territory count; 0x4979ad:i8 building table size (table 0x4979a4 + 9, 40-byte records); 0x4ed500:i32 turn; 0x47fa9c:u32 view (1 settlement view); 0x577f7c:ptr territory of the settlement view; 0x4dd920:u32 local player; territory + 0x140 (36 squares of 32 bytes: + 2 u16 kind and marks, + 3 u8 marks, + 0x10 u8 road links, + 0x14 ptr building), + 0x30 (u16 population), + 0x76 (ptr first defender), + 0x66 (7 x i8 seen level); building + 4 (type), + 6 (race), + 0x14 (labor left, low byte), + 0x18 (workers) |
| Writes | square + 0x19 (u8 remembered race), + 0x1a (u8 remembered type), + 0x1b (u8 remembered labor), + 0x1c (u8 remembered roads), + 0x1d (u8 remembered workers), + 0x1e (u16 remembered kind); territory + 0x36 (u8 unhappy icons), + 0x1c (u32 flags, bit 0x40 cleared), + 0x38 (u16 last turn's colonists) |
| Random | none |
| Calls | 0x423210 RefuelCoverageOfAllPlayersRefresh; 0x440114 HappyAndUnhappyColonistIcons; 0x4232da TerritoryCleanUpAfterBattle; 0x42351d TerritoryUnitPlacementCheck; 0x441f8e TerritoryOwnerChange; 0x441d36 SeenLevelsOfAllTerritoriesRefresh; 0x448c8b WorldMapRoadsRebuild; 0x440456 AllTerritoriesBarsRefresh; 0x44dc78 TimeDilationBonusPay; 0x435b18 WorldAndSettlementViewSwitch; 0x44f431 AmbienceSettlementStart |
| Called by | 0x438579 SavedGameFileRead; 0x442dd1 MainRoutineAndTurnLoop |
| Data | buildings.csv |
| Tests |  |

## What it does

Step 7 of the end of turn, the territory refresh (spec F23.4 .199220). The argument is 0 for the turn's step 7 and the new-game call, 1 when a save is loaded. In order:

1. Refuel coverage for every player (0x423210, Formulas 26).
2. For each territory record from 1 to the territory count + 1 (signed 16-bit 0x47fb68): the loop counter runs from 0 to the count while the record pointer starts at territory 1, so the last pass works on the record after the last territory, a cleared record (the array 0x4f241e holds 112 records, 0x2fa20 bytes, cleared at 0x441a10 and 0x437eb1; the world build keeps the count far below 111).
   - Each of the 36 squares (+ 0x140 + 32 x square) gets its remembered fields for other colonies' views: a square holding a building (+ 0x14) of size 1 (building table byte 9) copies the building's type (+ 4) to + 0x1a, race (+ 6) to + 0x19, the low byte of its labor left (+ 0x14) to + 0x1b and its workers (+ 0x18) to + 0x1d; a square holding a 2 × 2 building (its anchor, the bottom-left square) keeps its old values; an empty square marked 0x80 in byte + 3 (the top-right square of a 2 × 2 building) copies the same four from the building of square + 5 (the anchor); any other empty square gets type 0 and workers 0 and keeps its race and labor bytes. Every square copies its road links (+ 0x10) to + 0x1c and its kind and marks (16-bit + 2) to + 0x1e.
   - The unhappy colonist count from 0x440114 (its second result, low byte) is stored at + 0x36; the happy count is not kept.
   - Flag bit 0x40 of the territory flags (+ 0x1c, the crop-plague icon) is cleared.
   - The population (16-bit + 0x30) is copied to last turn's colonists (+ 0x38).
   - With argument 0: TerritoryCleanUpAfterBattle 0x4232da, TerritoryUnitPlacementCheck 0x42351d, then a territory with population 0 and an empty defenders list (+ 0x76) becomes unowned (TerritoryOwnerChange 0x441f8e with -1).
3. Visibility levels (0x441d36, F23.6), the world map's roads between the local player's settled territories (0x448c8b, W4) and the bar refresh (AllTerritoriesBarsRefresh 0x440456, F23.1).
4. With argument 0 and the turn (0x4ed500) above 1: Time Dilation (0x44dc78, Formulas 16).
5. When the settlement view is open (view 0x47fa9c equal to 1) on a territory (0x577f7c not 0) whose seen level for the local player (signed byte territory + 0x66 + local player 0x4dd920) is below 3, the view switches back to the world view (0x435b18). Then, if the settlement view is still open on a territory, its ambience sounds are started again (0x44f431, UI U11.3), which draws from the first generator.

## How it is used

Called by MainRoutineAndTurnLoop 0x442dd1 with 0 before turn 1 of a new game (0x4430ee, not for a game loaded at setup) and in every turn's step 7 (0x4433dd), and by the load routine 0x438579 with 1 (0x4387ae).

## Pseudocode

```
frame push ebp; mov ebp, esp; reserve 8 bytes (happy at ebp - 4, unhappy at ebp - 8); push ebx, esi, edi ; 0x441fd2-0x441fda
ptr territory = 0x4f2aec     # territory 1 record               ; 0x441fdb
call 0x423210()     # refuel coverage for every player          ; 0x441fe0
i32 counter = 0; go to territory_test                           ; 0x441fe5-0x441fe7
territory_loop: i32 square_number = 0                           ; 0x441fec
square_loop: ptr square = territory + 0x140 + square_number * 32 ; 0x441fee-0x441ff5
if u32[square + 0x14] building == 0, go to empty_square         ; 0x441ffa-0x441ffe
if sx8(i8[0x4979a4 + sx8(i8[u32[square + 0x14] + 4]) type * 40 + 9]) size - 1 != 0, go to copy_roads     # 2 x 2 anchor: old values stay ; 0x442000-0x442013
ptr building = u32[square + 0x14]                               ; 0x442015
u8[square + 0x1a] remembered_type = u8[building + 4]            ; 0x442018-0x44201b
u8[square + 0x19] remembered_race = u8[building + 6]            ; 0x44201e-0x442021
u8[square + 0x1b] remembered_labor = u8[building + 0x14]     # low byte of labor left ; 0x442024-0x442027
u8[square + 0x1d] remembered_workers = u8[building + 0x18]      ; 0x44202a-0x44202d
go to copy_roads                                                ; 0x442030
empty_square: if u8[square + 3] & 0x80 == 0, go to clear_square     # not the top-right square of a 2 x 2 building ; 0x442032-0x442036
building = u32[square + 0xb4]     # building of square + 5, the anchor ; 0x442038
u8[square + 0x1a] remembered_type = u8[building + 4]            ; 0x44203e-0x442041
u8[square + 0x19] remembered_race = u8[building + 6]            ; 0x442044-0x442047
u8[square + 0x1b] remembered_labor = u8[building + 0x14]        ; 0x44204a-0x44204d
u8[square + 0x1d] remembered_workers = u8[building + 0x18]      ; 0x442050-0x442053
go to copy_roads                                                ; 0x442056
clear_square: u8[square + 0x1a] remembered_type = 0             ; 0x442058
u8[square + 0x1d] remembered_workers = 0                        ; 0x44205c
copy_roads: u8[square + 0x1c] remembered_roads = u8[square + 0x10] road_links ; 0x442060-0x442063
u16[square + 0x1e] remembered_kind = u16[square + 2] kind_and_marks ; 0x442066-0x44206a
square_number = square_number + 1                               ; 0x44206e
if square_number < 36 (signed), go to square_loop               ; 0x44206f-0x442072
call 0x440114(territory, address of happy, address of unhappy)     # happy and unhappy colonist icons ; 0x442078-0x442081
u8[territory + 0x36] unhappy_icons = low byte of unhappy        ; 0x442086-0x442089
u32[territory + 0x1c] flags = flags & ~0x40     # crop-plague icon off ; 0x44208c
u16[territory + 0x38] last_turn_colonists = u16[territory + 0x30] population ; 0x442090-0x442094
if argument 1 != 0, go to territory_next     # loading a save   ; 0x442098-0x44209c
call 0x4232da(territory)     # TerritoryCleanUpAfterBattle      ; 0x44209e-0x44209f
call 0x42351d(territory)     # TerritoryUnitPlacementCheck    ; 0x4420a4-0x4420a5
if u16[territory + 0x30] population != 0, go to territory_next  ; 0x4420aa-0x4420af
if u32[territory + 0x76] first_defender != 0, go to territory_next ; 0x4420b1-0x4420b5
call 0x441f8e(territory, -1)     # TerritoryOwnerChange: unowned ; 0x4420b7-0x4420ba
territory_next: counter = counter + 1; territory = territory + 0x6ce ; 0x4420bf-0x4420c0
territory_test: if counter <= sx16(i16[0x47fb68]) territory_count (signed), go to territory_loop ; 0x4420c6-0x4420cf
call 0x441d36()     # visibility levels                         ; 0x4420d5
call 0x448c8b()     # world map roads of the local player       ; 0x4420da
call 0x440456()     # AllTerritoriesBarsRefresh               ; 0x4420df
if argument 1 != 0, go to view_check                            ; 0x4420e4-0x4420e8
if i32[0x4ed500] turn <= 1 (signed), go to view_check           ; 0x4420ea-0x4420f1
call 0x44dc78()     # Time Dilation payout                      ; 0x4420f3
view_check: if u32[0x47fa9c] view != 1, go to ambience          ; 0x4420f8-0x4420ff
if u32[0x577f7c] view_territory == 0, go to ambience            ; 0x442101-0x442108
if sx8(i8[u32[0x577f7c] + 0x66 + u32[0x4dd920] local_player]) seen_level >= 3 (signed), go to ambience ; 0x44210a-0x44211d
WorldAndSettlementViewSwitch 0x435b18()     # switch to the world view ; 0x44211f
ambience: if u32[0x47fa9c] view != 1, go to done                ; 0x442124-0x44212b
if u32[0x577f7c] view_territory == 0, go to done                ; 0x44212d-0x442134
AmbienceSettlementStart 0x44f431(u32[0x577f7c])     # start the settlement ambience ; 0x442136-0x44213c
done: frame pop edi, esi, ebx; release 8 bytes (pop ecx twice); pop ebp; ret 4 ; 0x442141-0x442147
```
