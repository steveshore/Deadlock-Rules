# 0x4584b5 StatisticsDialogListEntryOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4584b5 |
| Name | StatisticsDialogListEntryOpen |
| Range | 0x4584b5-0x45858f 218 sha256:ee459c264e8a75bc67367168d1d5095566979c4c3d27ba457e3ed555df03cc6d |
| System | 13 |
| File | 13_interface/0x4584b5_StatisticsDialogListEntryOpen.md |
| Status | written |
| Build order | 21 |
| Tracker | 1938 |
| Rules | F37.9; F37.12; UI U7 |
| Arguments | stdcall ret 4; dialog:u32@[ebp+8] (the Statistics dialog window; owner of the building orders box and the window whose list control 6 is redrawn) |
| Returns | none |
| Reads | 0x57eb58:u32 Statistics list window handle (control 6); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); territory + 0x20 (i8 owner), + 0x154 + 32 x square (ptr building held by square 0 to 35); 0x4dd920:u32 local player; 0x47fa78:ptr local player record (passed to 0x44c27b); 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; unit + 0x8 (i8 owner) |
| Writes | none directly (the building orders boxes of 0x433f8f and Unit Orders 0x4567a7 change the building or unit) |
| Random | none |
| Calls | 0x465a73; 0x433f8f BuildingOrdersDialogOpen; 0x44c27b ToolbarReadoutsRefresh; 0x4454cd UnitFindByNumber; 0x465ab5; 0x465a61; 0x465929 |
| Called by | 0x45858f StatisticsDialogCommand |
| Data | dialogs.json |
| Tests |  |

## What it does

Opens the Statistics list entry that was double-clicked (LB_GETCURSEL, then LB_GETITEMDATA): a building entry (bit 0x20000000; territory number in the low byte, square in the next) in a territory the local player owns (+ 0x20) whose square holds a building opens its orders (0x433f8f, owned by the Statistics dialog) and then refreshes the toolbar readouts (0x44c27b); a unit entry (bit 0x10000000; unit number in the low 16 bits) found by 0x4454cd and owned by the local player (+ 0x8) opens Unit Orders (dialog 12900, procedure 0x4567a7, owned by the main window) and then redraws the list (control 6, InvalidateRect without erasing). Colony, territory, research and technologies entries do nothing.

## How it is used

Called only by the Statistics dialog's command handler 0x45858f for a double-click on the list (at 0x458617). Draw order: it draws nothing itself, nor do 0x4454cd and 0x44c27b (whose stats-bar path reaches 0x42a312 only as a forecast, which skips its Art roll); for a building, BuildingOrdersDialogOpen 0x433f8f after Building Production closes redraws the map area (MapAreaRedraw 0x425168), which in the settlement view draws through 0x44ac60, for each road traffic mover it adds in drawing order, the mover's speed (0x451ee5) and then its first way (0x451dea), and then 0x421ac3(1) once for each random script entry (0x421d17) in sprite-list order, and in the isometric world view can make at most one first-generator draw in the music tick 0x44f5a3 (only when a track ends during the drawing); the building boxes' procedures 0x457aaa and 0x45b64b and their command routines, and the Unit Orders procedure 0x4567a7, draw as their own files say; while any of these boxes is open its message loop lets the main window's timer run the copy check, one first-generator draw a tick from turn 20 (spec .496108).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x4584b5-0x4584b8
i32 selected = SendMessageA 0x465a73(u32[0x57eb58] Statistics list window, 0x188 LB_GETCURSEL, 0, 0)     # the entry double-clicked ; 0x4584b9-0x4584c8
u32 entry = SendMessageA 0x465a73(u32[0x57eb58] Statistics list window, 0x199 LB_GETITEMDATA, selected, 0)     # the entry's kind and numbers, as 0x45803b stored them; selected is not tested: with no selection both calls give -1 (LB_ERR), which has both kind bits (whether the double-click arrives with no selection is open) ; 0x4584cd-0x4584e0
if (entry & 0x20000000) != 0     # a building entry: 0x20000000 | square << 8 | territory number ; 0x4584e2-0x4584e8
    ptr territory = 0x4f241e + (entry & 0xff) * 0x6ce     # territory record by the low byte (product signed, low 32 bits kept) ; 0x4584ea-0x4584f7
    if sx8(i8[territory + 0x20]) == u32[0x4dd920]     # owner is the local player ; 0x4584fd-0x458507
        ptr building = u32[territory + 0x154 + ((entry >> 8 (signed)) & 0xff) * 32]     # the building held by square 0 to 35 ; 0x458509-0x458517
        if building != 0                                         ; 0x45851e-0x458520
            BuildingOrdersDialogOpen 0x433f8f(building, argument 1 dialog)     # the Statistics dialog owns the orders box ; 0x458522-0x458526
            ToolbarReadoutsRefresh 0x44c27b(u32[0x47fa78] local player record) ; 0x45852b-0x458531
        end
    end
end
if (entry & 0x10000000) != 0     # a unit entry: 0x10000000 | unit number ; 0x458536-0x45853c
    ptr unit = UnitFindByNumber 0x4454cd(entry & 0xffff)         ; 0x45853e-0x458545
    if unit != 0                                                 ; 0x45854a-0x45854c
        if sx8(i8[unit + 0x8]) == u32[0x4dd920]     # owner is the local player ; 0x45854e-0x458558
            DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program handle, 0x3264 (Unit Orders, dialog 12900), u32[0x4dd8c4] main window, 0x4567a7 (Unit Orders procedure), unit)     # owned by the main window, not the Statistics dialog ; 0x45855a-0x458571
            InvalidateRect 0x465929(GetDlgItem 0x465a61(argument 1 dialog, 6), 0, 0)     # the list (control 6) redrawn without erasing; not filled again ; 0x458576-0x458585
        end
    end
end
frame pop ebx; pop ebp; ret 4                                    ; 0x45858a-0x45858c
```
