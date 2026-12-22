# 0x425069 SettlementViewShowTerritoryAtWorldCell
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x425069 |
| Name | SettlementViewShowTerritoryAtWorldCell |
| Range | 0x425069-0x4250d5 108 sha256:c2edc8ae60427ebe2ce2ef097d7fa77d40cadd02a1a5784532c4da23f90ec4c7 |
| System | 13 |
| File | 13_interface/0x425069_SettlementViewShowTerritoryAtWorldCell.md |
| Status | written |
| Build order | 11 |
| Tracker | 819 |
| Rules | F37.13; UI U5.5 + .391296 |
| Arguments | stdcall ret 8; cell_column:i32@[ebp+8] (world cell column, 0 to 39); cell_row:i32@[ebp+0xc] (world cell row, 0 to 39) |
| Returns | none (eax is left as the last step left it; no caller reads it) |
| Reads | 0x4ee5a0:i16 world cells + 2 territory number (10-byte cells from 0x4ee59e, 400 bytes per row; -1 none, not tested here); 0x4f241e:address territory records, 0x6ce bytes each (the address is used as a number); territory + 0x66 + player (i8 seen level of the territory by each player, 0 to 4), + 0x74 (i8 entry of the settlement cell in the cell list), + 0x80 (cell pointer list, 4 bytes per entry; cell + 0 i8 world cell column, + 1 i8 world cell row); 0x4dd920:u32 local player; 0x47faf0:u32 View Stats Bar setting (passed to 0x44b0d5) |
| Writes | none (through callees: the settlement view set-up of 0x44b0d5, among it the shown territory 0x577f7c; the selected territory 0x478014 and the territory flags + 0x1c of 0x435117) |
| Random | none |
| Calls | 0x44b0d5 SettlementViewSetUpAtWorldCell; 0x435117 SelectedTerritorySet |
| Called by | 0x425a5b MapAreaPointerLeftButtonDown; 0x435b3f NextOwnTerritorySelectCommand; 0x435bea PreviousOwnTerritorySelectCommand |
| Data | none |
| Tests |  |

## What it does

Shows in the settlement view the territory of world cell (column, row): when the local colony sees that territory at level 3 or more (territory + 0x66 + local player), it sets up the settlement view at the territory's settlement cell (0x44b0d5, with the View Stats Bar setting 0x47faf0) and makes the territory the selected one with a forced redraw (0x435117(territory, 1)); below level 3 it does nothing. The cell's territory number is not tested for -1 (no territory).

## How it is used

Called in the settlement view only: by the map area's left button down 0x425a5b (at 0x425af4) for a press on the Satellite Map (screen part 1, the point turned into a world cell by 0x44b740; in the world view 0x43532a centers the map instead), and by Next Territory 0x435b3f (N, command 630) and Previous Territory 0x435bea (P), which pass the first cell (cell list + 0x80, entry 0) of the next own territory after selecting it themselves with 0x435117(territory, 1), so the selection and its redraw run twice; an own territory is seen at level 4, so the test always passes for them. Draw order (first generator 0x440696, all through callees; this routine has no draw site), only when the seen level is 3 or more: first the draws of 0x44b0d5 in its order (the picture 0x44aed7, the moving sprites 0x44ac60, then the ambience 0x44f431 only when the shown territory changed); then the redraw 0x425168 that 0x435117 runs, in the settlement view the draws of 0x44ac60 again (each road traffic mover's speed 0x451ee5 then its first way 0x451dea, then one draw per random script entry of 0x421ac3(1)); 0x4350d6 and 0x42521a draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x425069-0x42506c
i32 cell_column = argument 1     # world cell column             ; 0x42506d
i32 column_offset = cell_column * 5     # in 16-bit values: 10-byte cells ; 0x425070
i32 row_offset = argument 2 cell_row * 0x32     # signed, lower 32 bits kept; then x 8: 400 bytes per row ; 0x425073
ptr row_territory_numbers = row_offset * 8 + 0x4ee5a0     # 0x4ee5a0 world cells + 2 territory number ; 0x425077
i32 territory_number = sx16(i16[row_territory_numbers + column_offset * 2])     # -1 for a cell with no territory, not tested here ; 0x42507e
ptr territory = territory_number * 0x6ce + 0x4f241e     # signed, lower 32 bits kept; 0x4f241e territory records, 0x6ce bytes each ; 0x425082-0x425088
i32 local_player = u32[0x4dd920] local_player                    ; 0x42508e
i32 seen_level = sx8(i8[territory + local_player + 0x66])     # the local colony's seen level of the territory, 0 to 4 ; 0x425094
if seen_level >= 3 (signed)                                      ; 0x425099-0x42509c
    i32 settlement_cell_entry = sx8(i8[territory + 0x74])     # entry of the settlement cell in the cell list ; 0x42509e
    ptr settlement_cell = u32[territory + settlement_cell_entry * 4 + 0x80]     # cell list, 4 bytes per entry ; 0x4250a2
    i32 settlement_cell_row = sx8(i8[settlement_cell + 0x1])     # cell + 1 world cell row ; 0x4250a9-0x4250ad
    settlement_cell_entry = sx8(i8[territory + 0x74])     # read again ; 0x4250ae
    settlement_cell = u32[territory + settlement_cell_entry * 4 + 0x80] ; 0x4250b2
    i32 settlement_cell_column = sx8(i8[settlement_cell])     # cell + 0 world cell column ; 0x4250b9-0x4250bc
    SettlementViewSetUpAtWorldCell 0x44b0d5(u32[0x47faf0] view_stats_bar_setting, settlement_cell_column, settlement_cell_row) ; 0x4250bd-0x4250c3
    SelectedTerritorySet 0x435117(territory_number, 1)     # 1: redraw the map area and the Satellite Map even when already selected ; 0x4250c8-0x4250cb
end
frame pop ebx; pop ebp; ret 8     # eax is no result: no caller reads it ; 0x4250d0-0x4250d2
```
