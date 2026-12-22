# 0x434f00 ZoomInOrOutCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x434f00 |
| Name | ZoomInOrOutCommand |
| Range | 0x434f00-0x434fc5 197 sha256:cc519a9088f504a1702a79df1cbe6abbe668fd47f53c60d3b8c37e029f115a29 |
| System | 13 |
| File | 13_interface/0x434f00_ZoomInOrOutCommand.md |
| Status | written |
| Build order | 20 |
| Tracker | 1115 |
| Rules | F37.1; F37.12 (.417751) + F37.13 |
| Arguments | cdecl; none |
| Returns | none (eax holds the last call's result; no caller reads it) |
| Reads | 0x478014:i32 current territory number; 0x4f241e:address territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number; + 0x1a u16 territory number, + 0x66 + player i8 seen level); 0x499c20:u32 tutorial runs; 0x499c34:u32 current tutorial step; 0x47fa78:ptr local player record (+ 6 home territory number, read u16 for the test and i16 for the cell); 0x4f249e:ptr territory + 0x80 cell list entry 0, the territory's first listed world cell (its bytes + 0 column and + 1 row, read as i8); 0x4dd920:u32 local player number; 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a15bc:ptr text "You may only view settlements if they are next to your colony, you have a unit spying in them, or you have bought information from the Skirineen."; 0x481b6c:address picture record of the Oolan's Advice boxes, passed as the fifth argument of the message box 0x45a5fc (the address is used as a number) |
| Writes | none directly; through 0x435b18 the view 0x47fa9c (0 <-> 1), the pointer picture record 0x4d1e20 (cleared by 0x430a1d) and the map-area layout (0x4253ce); through 0x43532a, in the refused tutorial zoom in the world view, the view origin and the selected territory 0x478014 (0x435117) |
| Random | none |
| Calls | 0x44d4b6 TutorialLastMessageShowAgain; 0x43532a WorldMapViewCenterOnTerritoryAtCell; 0x435b18 WorldAndSettlementViewSwitch; 0x45a5fc MessageBoxShow |
| Called by | 0x425de4 MapAreaPointerDoubleClick; 0x434fc5 WorldMapViewPointerDoubleClick; 0x444b09 MainWindowCommand; ptr@0x480fe0; ptr@0x481430 |
| Data | dialogs.json; strings.json#tables.string_pointers; menus_keys.json |
| Tests |  |

## What it does

Zoom In and Zoom Out (spec F37.1, F37.12 .417751, F37.13): while the tutorial runs it goes ahead only at steps 11, 23, 30 and 43 and only when the current territory (0x478014) is the local colony's home territory (player record + 6); otherwise it shows the current tutorial message again (0x44d4b6) and centers the world view on the home territory's first cell (0x43532a, which does nothing in the settlement view). Going ahead, when the local colony's seen level of the current territory is 3 or more it switches between the world and the settlement view (0x435b18: view 0 to 1 zooms in, 1 to 0 zooms out); else Oolan's Advice says "You may only view settlements if they are next to your colony, you have a unit spying in them, or you have bought information from the Skirineen." (OK only) and the view stays.

## How it is used

The routine does not test the view; its callers do: command 650 Zoom In (keypad +, 0x4450fc) only in the world view and 651 Zoom Out (keypad -, 0x44510c) only in the settlement view, from the command switch 0x444b09; the world toolbar's Zoom In to Settlement button (pointer 0x480fe0, record 17) and the settlement toolbar's Zoom Out to World View button (pointer 0x481430, record 18); the satellite panel double-click in the world view (0x425de4 at 0x425e5e, after 0x435117(territory under the point, 0) made that territory current without a redraw); a double-click on empty ground of the world map (0x434fc5 at 0x4350c9, after 0x435117 made the cell's territory current). So every caller but 651 and the settlement toolbar button zooms in, and the seen-level test applies to Zoom Out too. Draw order (this routine draws nothing itself): when the view is switched, 0x435b18 (no draw of its own; 0x430a1d draws nothing) runs MapAreaLayOutAgainAndRedraw 0x4253ce in the new view: after a zoom in (settlement view) the first-generator draws of 0x424d2f > 0x44b0d5 in that routine's order (the picture 0x44aed7 > 0x449bd3 with 0x448f63, 0x4496e9 and the music tick 0x44e7fa > 0x44f5a3; the moving sprites 0x44ac60; the ambience 0x44f431 when the shown territory changed), after a zoom out (world view) the isometric drawing 0x432dfc's sound tick 0x44e7fa every fourth run of diamonds, whose music tick 0x44f5a3 makes at most one first-generator draw per call (the top-down drawing draws nothing); then in both, while the stats bar is shown (0x47faf0 = 0), 0x4247b3 > ColonySummaryBuild 0x43f4b5 > 0x43f3b8 ColonySummaryAddTerritory > TerritoryProductionBarsApply 0x42a312, then the same path again through 0x4242c8; both reach 0x42a312 only as a forecast (second argument 0), which skips its only draw, the Art roll at 0x42a497 (0x440678 RandomBelowLimit, second generator; skipped at 0x42a47c), so that path draws no random number. When the tutorial refuses, 0x44d4b6 draws nothing and 0x43532a, in the isometric world view only, redraws through 0x435117 > MapAreaRedraw 0x425168, whose music tick 0x44f5a3 can make at most one first-generator draw (only when a track ends during the drawing); in the settlement view it does nothing. The Oolan's Advice box 0x45a5fc draws nothing; while any box is open its message loop lets the main window's timer run the copy check, one first-generator draw a tick from turn 20 (spec .496108).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x434f00-0x434f01
ptr territory = 0x4f241e + u32[0x478014] * 0x6ce     # the current territory's record; the multiply is signed, low 32 bits kept ; 0x434f03-0x434f0d
if u32[0x499c20] != 0     # the tutorial runs                       ; 0x434f13-0x434f1a
    # the zoom goes ahead only at tutorial steps 11, 23, 30 and 43, and only on the home territory
    if not ((u32[0x499c34] == 11 or u32[0x499c34] == 23 or u32[0x499c34] == 30 or u32[0x499c34] == 43) and u16[u32[0x47fa78] + 6] == u16[territory + 0x1a])     # current tutorial step; local player record + 6 home territory number; territory + 0x1a its number ; 0x434f1c-0x434f4e
        TutorialLastMessageShowAgain 0x44d4b6()                  ; 0x434f50
        ptr home_first_cell = u32[0x4f249e + sx16(i16[u32[0x47fa78] + 6]) * 0x6ce]     # home territory + 0x80 cell list entry 0; the multiply (by 0x367, then 2) is signed, low 32 bits kept ; 0x434f55-0x434f64
        i32 column = sx8(i8[home_first_cell + 0])                ; 0x434f6b
        ptr home_first_cell_again = u32[0x4f249e + sx16(i16[u32[0x47fa78] + 6]) * 0x6ce]     # the same cell read again ; 0x434f6e-0x434f7e
        i32 row = sx8(i8[home_first_cell_again + 1])             ; 0x434f85
        WorldMapViewCenterOnTerritoryAtCell 0x43532a(column, row)     # in the world view only; in the settlement view it returns at once ; 0x434f89-0x434f8b
        frame pop ebp; ret                                       ; 0x434f90-0x434f91
    end
end
if sx8(i8[territory + 0x66 + u32[0x4dd920]]) >= 3 (signed)     # the local colony's seen level of the current territory ; 0x434f92-0x434fa0
    WorldAndSettlementViewSwitch 0x435b18()     # world and settlement view switch: drops the pointer picture, view 0 <-> 1, relayout and redraw ; 0x434fa2
    frame pop ebp; ret                                           ; 0x434fa7-0x434fa8
else
    MessageBoxShow 0x45a5fc(u32[0x4a1054] "Oolan's Advice", u32[0x4a15bc] "You may only view settlements if they are next to your colony, you have a unit spying in them, or you have bought information from the Skirineen.", 4 (OK), 0 (no help), 0x481b6c (picture record of the Oolan's Advice boxes)) ; 0x434fa9-0x434fbe
    frame pop ebp; ret                                           ; 0x434fc3-0x434fc4
end
```
