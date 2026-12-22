# 0x433f8f BuildingOrdersDialogOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x433f8f |
| Name | BuildingOrdersDialogOpen |
| Range | 0x433f8f-0x434052 195 sha256:d71a92877abe773c419b127245164f933e6a7fc2e47004aad22d31c3ac99a096 |
| System | 13 |
| File | 13_interface/0x433f8f_BuildingOrdersDialogOpen.md |
| Status | written |
| Build order | 20 |
| Tracker | 1105 |
| Rules | F37.9; UI U6.2 + F37.13 |
| Arguments | stdcall ret 8; building:ptr@[ebp+8] (building record, may be 0); owner_window:u32@[ebp+0xc] (window handle that owns the Building Production or construction-site dialog: the main window 0x4dd8c4 from the settlement view, the Statistics dialog's window from its list) |
| Returns | none (eax holds the last call's result; no caller reads it) |
| Reads | building + 0x2 (u8 flags, bit 0x2 all materials in), + 0x4 (i8 type), + 0x8 (i16 territory number); 0x4f2484:i8 seen level of a territory by player (territory records 0x4f241e + 0x6ce x number, + 0x66 + player number); 0x4dd920:u32 local player number; 0x4979c0:u8 building table + 0x1c bar 4 kind code (40-byte records from 0x4979a4, by the building's type; 11 units for the types that build units, else 0); 0x4dd8bc:u32 program handle; 0x47fa78:ptr local player record (passed to 0x44c27b); 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a1580:ptr text "You are not able to change the production of your opponent's buildings. However, congratulations on your clever idea!"; 0x481b6c:address picture record of the Oolan's Advice boxes, passed as the fifth argument of the message box 0x45a5fc (the address is used as a number) |
| Writes | none directly (the dialogs' procedures 0x457aaa and 0x45b64b change the building) |
| Random | none |
| Calls | 0x465ab5; 0x44c27b ToolbarReadoutsRefresh; 0x425168 MapAreaRedraw; 0x45a5fc MessageBoxShow |
| Called by | 0x434052 SettlementViewPointerDoubleClick; 0x4584b5 StatisticsDialogListEntryOpen |
| Data | buildings.csv; dialogs.json; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Opens a building's orders (spec F37.9 .407192, UI U6.2): for no building (0) or a building in a territory whose seen level for the local colony is not 4, Oolan's Advice gives the opponent's-buildings refusal (with buttons 0 and help 4, so the template's OK, Cancel and Advice all show). A building with all its materials in (+ 0x2 bit 0x2) opens Building Production (procedure 0x457aaa, the building as its parameter), dialog 12500 when its type's bar 4 kind code (building table + 0x1c) is not 0, that is for the types that build units, else 12600, and afterwards refreshes the local player's toolbar readouts and stats-bar parts (0x44c27b) and redraws the map area (0x425168); any other building opens the construction-site box 10400 (procedure 0x45b64b) and nothing is refreshed after it.

## How it is used

Called by the settlement view's double-click 0x434052 at 0x43414b with the main window as owner (outside the tutorial on a building of the colony's own territory; in the tutorial at step 17 for the City Center and at step 33 for the Farm or an empty square, which passes 0) and by the Statistics dialog's list double-click 0x4584b5 at 0x458526 with the Statistics window as owner (one of the local colony's buildings, never 0), which refreshes the toolbar readouts (0x44c27b) once more afterwards. Draw order (this routine draws nothing itself): the boxes' procedures 0x457aaa and 0x45b64b and their command routines (0x457318, whose OK calls SettlementViewSpritesCreate 0x44ac60, and 0x45b3d0) draw as their own files say; while any box is open its message loop lets the main window's timer run the copy check, one first-generator draw a tick from turn 20 (spec .496108). After Building Production closes: ToolbarReadoutsRefresh 0x44c27b, for the local player, through StatsBarProductionRedraw 0x425287 and StatsBarResearchRedraw 0x425361 while the stats bar is shown (0x47faf0 = 0): each reaches ColonySummaryBuild 0x43f4b5 > 0x43f3b8 ColonySummaryAddTerritory > TerritoryProductionBarsApply 0x42a312, only as a forecast (second argument 0), which skips its only draw, the Art roll at 0x42a497 (0x440678 RandomBelowLimit, second generator; skipped at 0x42a47c), so that path draws no random number; then MapAreaRedraw 0x425168 in the current view: in the settlement view 0x44ac60 draws, for each road traffic mover it adds in drawing order, the mover's speed (0x451ee5) and then its first way (0x451dea), and then 0x421ac3(1) draws once for each random script entry (0x421d17) in sprite-list order; in the isometric world view the music tick 0x44f5a3 can make at most one first-generator draw (only when a track ends during the drawing); the top-down world view and the battle view draw nothing. The refusal box 0x45a5fc and the construction-site box's initialization 0x45b4b0 draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                         ; 0x433f8f-0x433f92
u32 owner_window = argument 2                                  ; 0x433f93
ptr building = argument 1                                      ; 0x433f96
if building == 0, go to refuse     # no building: the same refusal as an opponent's building ; 0x433f99-0x433f9b
ptr seen_levels = 0x4f2484 + sx16(i16[building + 0x8]) * 0x6ce     # the building's territory + 0x66; the multiply (by 0x367, then 2) is signed, low 32 bits kept ; 0x433fa1-0x433fab
u32 local_player = u32[0x4dd920]                               ; 0x433fb2
if sx8(i8[seen_levels + local_player]) != 4, go to refuse     # not the local colony's own territory ; 0x433fb8-0x433fbf
if (u8[building + 0x2] & 0x2) != 0     # all materials are in      ; 0x433fc1-0x433fc5
    if u8[0x4979c0 + sx8(i8[building + 0x4]) * 40] != 0     # building table + 0x1c bar 4 kind code of the building's type (units) ; 0x433fc7-0x433fd6
        DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 12500 (0x30d4), owner_window, 0x457aaa, building)     # Building Production with the unit bar; the result is not used ; 0x433fd8-0x433fef
    else
        DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 12600 (0x3138), owner_window, 0x457aaa, building)     # Building Production without it ; 0x433ff1-0x434003
    end
    ToolbarReadoutsRefresh 0x44c27b(u32[0x47fa78])     # toolbar readouts and stats-bar Production and Research parts of the local player ; 0x434008-0x43400e
    MapAreaRedraw 0x425168()                                   ; 0x434013
    return     # jumps to the frame exit                       ; 0x434018
else
    DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 10400 (0x28a0), owner_window, 0x45b64b, building)     # the construction-site box; the result is not used ; 0x43401a-0x43402c
    return     # jumps to the frame exit                       ; 0x434031
end
refuse: MessageBoxShow 0x45a5fc(u32[0x4a1054] "Oolan's Advice", u32[0x4a1580] "You are not able to change the production of your opponent's buildings. However, congratulations on your clever idea!", 0 (buttons), 4 (help), 0x481b6c (picture record of the Oolan's Advice boxes))     # buttons and help the other way round from every other call (UI .217779) ; 0x434033-0x434048
frame pop ebx; pop ebp; ret 8                                  ; 0x43404d-0x43404f
```
