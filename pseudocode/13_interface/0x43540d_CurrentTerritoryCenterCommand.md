# 0x43540d CurrentTerritoryCenterCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43540d |
| Name | CurrentTerritoryCenterCommand |
| Range | 0x43540d-0x43544b 62 sha256:ee278d0edc112caacb602aee46bca61fa96d32ee98ca0baecf61bcd9ed579078 |
| System | 13 |
| File | 13_interface/0x43540d_CurrentTerritoryCenterCommand.md |
| Status | written |
| Build order | 14 |
| Tracker | 1124 |
| Rules | F37.1 |
| Arguments | cdecl; none |
| Returns | none (eax as 0x43532a left it in the world view, else unchanged; the command switch 0x444b09 does not read it) |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle); 0x478014:i32 selected (current) territory number; 0x4f249e:ptr territory + 0x80 cell list entry 0, the territory's first listed world cell (territory records 0x4f241e, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n); cell + 0 (i8 world cell column), + 1 (i8 world cell row) |
| Writes | none directly; through 0x43532a the view origin (top-down 0x478018, 0x47801c through 0x435171, or isometric 0x47a70c, 0x47a710 through 0x435205), the selected territory 0x478014 and the territory flags + 0x1c (0x435117) |
| Random | none |
| Calls | 0x43532a WorldMapViewCenterOnTerritoryAtCell |
| Called by | 0x444b09 MainWindowCommand |
| Data | none |
| Tests |  |

## What it does

In the world view only (0x47fa9c = 0), centers the map on the selected (current) territory 0x478014: it passes that territory's first listed world cell (territory + 0x80, cell list entry 0; bytes + 0 column and + 1 row, read signed) to 0x43532a, which centers the view there and selects the territory again with a redraw. In the settlement and battle views it does nothing.

## How it is used

Command 409 (key C, Map: Center on Territory) of the main window's command switch 0x444b09 (case at 0x4450a2); the switch does not read the result. The routine has no tutorial test of its own. Draw order: no draw of its own; in the world view 0x43532a always redraws through 0x435117, and in the isometric view MapAreaRedraw 0x425168 can reach a first-generator draw in the music tick 0x44f5a3 (at most one, only when a track ends during the drawing); the top-down view draws nothing, and in the settlement and battle views nothing runs.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43540d-0x43540e
if u32[0x47fa9c] view == 0     # world view only; in the settlement view (1) and the battle view (2) nothing is done ; 0x435410-0x435417
    # the selected territory's first listed cell: territory + 0x80 cell list entry 0 (territory n at 0x4f241e + 0x6ce x n), its bytes + 0 column and + 1 row
    ptr first_cell = u32[0x4f249e + i32[0x478014] selected_territory * 0x6ce]     # number x 0x367 x 2, signed, lower 32 bits kept ; 0x435419-0x435423
    i32 first_column = sx8(i8[first_cell])                       ; 0x43542a
    first_cell = u32[0x4f249e + i32[0x478014] * 0x6ce]     # read again ; 0x43542d-0x435437
    i32 first_row = sx8(i8[first_cell + 0x1])                    ; 0x43543e
    WorldMapViewCenterOnTerritoryAtCell 0x43532a(first_column, first_row)     # centers the view on that cell's territory and selects it with a redraw ; 0x435442-0x435444
end
frame pop ebp; ret     # eax is no result: the command switch does not read it ; 0x435449-0x43544a
```
