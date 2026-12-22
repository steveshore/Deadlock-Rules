# 0x434fc5 WorldMapViewPointerDoubleClick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x434fc5 |
| Name | WorldMapViewPointerDoubleClick |
| Range | 0x434fc5-0x4350d6 273 sha256:b0c494bd0c19561ba58de7b163d6cb3b5928d3eefc88682e36bd21467dd211c8 |
| System | 13 |
| File | 13_interface/0x434fc5_WorldMapViewPointerDoubleClick.md |
| Status | written |
| Build order | 21 |
| Tracker | 1116 |
| Rules | F37.13 + F37.12 |
| Arguments | stdcall ret 8; inside_x:i32@[ebp+8] (the point less the map part's left edge, from 0x424ff8); inside_y:i32@[ebp+0xc] (the point less the map part's top edge) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x47faf4:u32 isometric world view switch; 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4ee5a0:i16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, 400 a row); 0x47fb68:i16 territory count; 0x47fa98:u32 stockpile display switch; 0x499c20:u32 tutorial runs; 0x499c34:u32 current tutorial step; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window handle; unit + 0x6 (i8 type) |
| Writes | none directly (through 0x435117 the selected territory 0x478014, the territory flags + 0x1c and the picker marks; through 0x43417e its unit position counter 0x47a720 and 0x47a724; through 0x434f00 the view 0x47fa9c and the map-area layout; the Unit Orders box's procedure 0x4567a7 changes the unit) |
| Random | none |
| Calls | 0x431418 WorldMapViewTopDownPointToCell; 0x43238b WorldMapViewIsometricPointToCell; 0x435117 SelectedTerritorySet; 0x43417e WorldMapViewTerritoryInformationBlockHitTest; 0x4454cd UnitFindByNumber; 0x44d4b6 TutorialLastMessageShowAgain; 0x465ab5; 0x434f00 ZoomInOrOutCommand |
| Called by | 0x425de4 MapAreaPointerDoubleClick |
| Data | none |
| Tests |  |

## What it does

The world view's double-click on the map part (F37.13): it finds the map cell under the point (top-down 0x431418 or isometric 0x43238b; off the map nothing happens), makes the cell's territory current (0x435117 with 0, redraw only on a change) and asks the hit test 0x43417e (local player's things only) what lies there: empty ground zooms in (0x434f00); a territory marker, or any object while the stockpile display is on, does nothing; a unit (0x4454cd) opens Unit Orders (dialog 12900, procedure 0x4567a7, the unit as its parameter, owned by the main window), which the tutorial allows only at step 26 for a Colonizer (unit type 24), else showing its current message again (0x44d4b6).

## How it is used

Called only by the map-area double-click 0x425de4 (at 0x425e74) with the point inside the map part, when the point is on the map part and the view is the world view (0x47fa9c = 0); the first press of the double-click has already gone to 0x434bed. Draw order: it draws no random number itself; first SelectedTerritorySet 0x435117 (it redraws only when the selection changed; then in the isometric view the music tick 0x44f5a3 of MapAreaRedraw 0x425168 can make at most one first-generator draw, only when a track ends during the drawing; the top-down view draws nothing); then either ZoomInOrOutCommand 0x434f00 on empty ground, with the draws its How it is used gives (a zoom into the settlement view: the first-generator draws of the relayout MapAreaLayOutAgainAndRedraw 0x4253ce > 0x424d2f > 0x44b0d5 in that routine's order; the colony summary path 0x43f4b5 > 0x43f3b8 > 0x42a312 is only a forecast and draws nothing, spec .344005; a refused tutorial zoom: the same music-tick draw through 0x43532a in the isometric view), or the Unit Orders box (procedure UnitOrdersDialogProcedure 0x4567a7, which draws nothing; its send waits only for a computer player, 0x446989); while any box is open the main window's timer runs the copy check, one first-generator draw a tick from turn 20 (spec .496108); the hit test 0x43417e, 0x4454cd and the tutorial refusal 0x44d4b6 draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi ; 0x434fc5-0x434fcc
# i32 column (local_0x4) and row (local_0x8) are written by the point-to-cell routines
i32 inside_y = argument 2     # the point less the map part's top edge ; 0x434fcd
i32 inside_x = argument 1     # the point less the map part's left edge ; 0x434fd0
if u32[0x47faf4] isometric_world_view == 0 ; 0x434fd3-0x434fda
    WorldMapViewTopDownPointToCell 0x431418(inside_x, inside_y, address of column, address of row) ; 0x434fdc-0x434feb
else
    WorldMapViewIsometricPointToCell 0x43238b(inside_x, inside_y, address of column, address of row) ; 0x434fed-0x434ff7
end
if column < 0 (signed), go to done     # off the map: nothing happens ; 0x434ffc-0x435000
if sx8(i8[0x47fb6a] world_width_in_cells) <= column (signed), go to done ; 0x435006-0x435010
if row < 0 (signed), go to done ; 0x435016-0x43501a
if sx8(i8[0x47fb6b] world_height_in_cells) <= row (signed), go to done ; 0x435020-0x43502a
i32 cell_territory_number = sx16(i16[0x4ee5a0 + row * 400 + column * 10])     # world cell + 2: territory number; products signed, lower 32 bits kept ; 0x435032-0x435043
SelectedTerritorySet 0x435117(cell_territory_number, 0)     # the cell's territory becomes current; 0: redraw only when the selection changed ; 0x435030, 0x435047-0x435048
i32 hit = WorldMapViewTerritoryInformationBlockHitTest 0x43417e(column, row, 0)     # 0: only the local player's units and territories; -1 nothing, a territory number (colonists), a stockpile slot | 0xF000, or a unit number ; 0x43504d-0x43505a
if hit == -1     # empty ground (or a cell outside the information block) ; 0x43505c-0x43505f
    ZoomInOrOutCommand 0x434f00()     # zooms into the current territory (seen level 3 needed; in the tutorial only at its allowed steps) ; 0x4350c9
else if hit > sx16(i16[0x47fb68] territory_count) (signed) and u32[0x47fa98] stockpile_display == 0     # a territory marker, or any object while the stockpile display is on: nothing ; 0x435061-0x435073
    # any other hit is taken as a unit number
    ptr unit = UnitFindByNumber 0x4454cd(hit)     # unit record, or 0 ; 0x435075-0x43507b
    if unit != 0 ; 0x43507d-0x43507f
        if u32[0x499c20] tutorial_runs != 0 ; 0x435081-0x435088
            if u32[0x499c34] current_tutorial_step != 26 ; 0x43508a-0x435092
                TutorialLastMessageShowAgain 0x44d4b6()     # the current message again ; 0x4350a4
                go to done ; 0x4350a9
            end
            if sx8(i8[unit + 0x6]) != 24     # unit + 6 type; 24 Colonizer ; 0x435094-0x43509b
                TutorialLastMessageShowAgain 0x44d4b6() ; 0x43509d
                go to done ; 0x4350a2
            end
        end
        DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_handle, 0x3264, u32[0x4dd8c4] main_window, 0x4567a7, unit)     # Unit Orders, dialog 12900, procedure 0x4567a7, the unit as its parameter; the result is not read; then to done ; 0x4350ab-0x4350c7
    end
end
done: frame pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 8 ; 0x4350ce-0x4350d3
```
