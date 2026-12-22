# 0x435117 SelectedTerritorySet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x435117 |
| Name | SelectedTerritorySet |
| Range | 0x435117-0x435171 90 sha256:9b8f12e70ec4d8b3e53b4dff015340a2ff349c849e01b606cda8939de315b536 |
| System | 13 |
| File | 13_interface/0x435117_SelectedTerritorySet.md |
| Status | written |
| Build order | 10 |
| Tracker | 1119 |
| Rules | F37.13 |
| Arguments | stdcall ret 8; territory_number:i32@[ebp+8] (number of the territory to select, not range checked); redraw_always:u32@[ebp+0xc] (not 0: redraw the map and the satellite map even when the territory was already selected) |
| Returns | none (eax is 0 when nothing changed and redraw_always is 0, else as 0x42521a left it; no caller reads it) |
| Reads | 0x478014:i32 selected territory number; 0x4f243a:u32 territory + 0x1c flags (territory records 0x4f241e, 0x6ce bytes each, indexed by 0x6ce x number) |
| Writes | 0x478014:i32 selected territory number; 0x4f243a:u32 territory + 0x1c flags (bit 0 cleared on the old selected territory, set on the new one); territory flags bit 1 (value 2) of every territory through 0x4350d6 |
| Random | none |
| Calls | 0x4350d6 PickerMarkOfAllTerritoriesClear; 0x425168 MapAreaRedraw; 0x42521a WorldMapViewSatellitePanelRefresh |
| Called by | 0x425069 SettlementViewShowTerritoryAtWorldCell; 0x425de4 MapAreaPointerDoubleClick; 0x434fc5 WorldMapViewPointerDoubleClick; 0x43532a WorldMapViewCenterOnTerritoryAtCell; 0x435b3f NextOwnTerritorySelectCommand; 0x435bea PreviousOwnTerritorySelectCommand |
| Data | none |
| Tests |  |

## What it does

Makes a territory the selected territory (UI .59965): when it is not already the selected one (0x478014), it clears the picker marks of all territories (0x4350d6), clears bit 0 of + 0x1c on the old one, stores the new number and sets bit 0 on the new one; then, if the selection changed or the second argument is not 0, it redraws the map area (0x425168) and the Satellite Map panel (0x42521a).

## How it is used

Second argument 1 (redraw always): the settlement view's move to the territory at a cell 0x425069 (a satellite press in the settlement view, and N or P there), the world view's centering on a cell 0x43532a (a satellite press, N, P), and the Next and Previous Territory commands 0x435b3f (N) and 0x435bea (P) in the settlement view, which select the territory and then call 0x425069, so it runs twice and redraws twice. Second argument 0 (redraw only on a change): the world view's double-click on a map cell 0x434fc5 and the double-click on the Satellite Map in the world view 0x425de4, which then zooms into the territory (0x434f00). The world view's press 0x434bed does the same selection inline. Draw order: no draw of its own; when it redraws, MapAreaRedraw 0x425168 can draw: in the isometric world view the music tick 0x44f5a3 (first generator, only when a track ends during the drawing), in the settlement view the road traffic movers of 0x44ac60 and the script entries of 0x421ac3, as 0x425168 says; the Satellite Map refresh 0x42521a and the mark clearing 0x4350d6 draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                              ; 0x435117-0x43511a
i32 territory_number = argument 1                                  ; 0x43511b
u32 changed = 0                                                    ; 0x43511e
if territory_number != u32[0x478014] selected_territory            ; 0x435120-0x435126
    PickerMarkOfAllTerritoriesClear 0x4350d6()     # flag + 0x1c bit 1 (value 2) cleared on every territory ; 0x435128
    u32[0x4f243a + u32[0x478014] * 0x6ce] = u32[0x4f243a + u32[0x478014] * 0x6ce] & 0xfffffffe     # territory + 0x1c bit 0 cleared on the old one; index x 0x367 x 2, signed, lower 32 bits kept ; 0x43512d-0x435137
    u32[0x478014] selected_territory = territory_number            ; 0x43513f
    u32[0x4f243a + territory_number * 0x6ce] = u32[0x4f243a + territory_number * 0x6ce] | 1     # territory + 0x1c bit 0 set on the new one ; 0x435145-0x43514b
    changed = 1                                                    ; 0x435153
end
if changed != 0 or argument 2 != 0     # argument 2: redraw even when the territory was already selected ; 0x435158-0x435160
    MapAreaRedraw 0x425168()                                       ; 0x435162
    WorldMapViewSatellitePanelRefresh 0x42521a()                   ; 0x435167
end
frame pop ebx; pop ebp; ret 8                                      ; 0x43516c-0x43516e
```
