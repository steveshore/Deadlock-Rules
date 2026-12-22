# 0x425de4 MapAreaPointerDoubleClick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x425de4 |
| Name | MapAreaPointerDoubleClick |
| Range | 0x425de4-0x425e9b 183 sha256:2cf583b7835c5c92bb57e5eeef07351cb4a96c48eef00c2ebee96419e89c7b4a |
| System | 13 |
| File | 13_interface/0x425de4_MapAreaPointerDoubleClick.md |
| Status | written |
| Build order | 22 |
| Tracker | 845 |
| Rules | F37.13; F37.12 |
| Arguments | stdcall ret 8; point:u32@[ebp+8] (the message's lParam: x in the lower 16 bits, y in the upper 16 bits, map-area window coordinates, both read unsigned); keys:u32@[ebp+0xc] (the message's wParam key state, not read here, passed on to 0x434052 only, which tests its value 4 MK_SHIFT) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle); 0x4ee5a0:i16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, 400 a row) |
| Writes | none (through callees: the selected territory 0x478014 and the territory flags + 0x1c through 0x435117; the view 0x47fa9c and the map-area layout through 0x434f00; what 0x434fc5 and 0x434052 write) |
| Random | none |
| Calls | 0x424ff8 MainWindowPartAtPoint; 0x44b740 WorldMapViewSatellitePointToCell; 0x435117 SelectedTerritorySet; 0x434f00 ZoomInOrOutCommand; 0x434fc5 WorldMapViewPointerDoubleClick; 0x434052 SettlementViewPointerDoubleClick |
| Called by | 0x425ebc MapAreaWindowProcedure |
| Data | none |
| Tests |  |

## What it does

The map area's left-button double-click (F37.13): by the screen part under the point (0x424ff8): on the map part (part 0) it goes to the world view's double-click 0x434fc5 in the world view or to the settlement view's 0x434052 in any view but the world and battle views; on the satellite map (part 1) it finds the world cell under the point (0x44b740) and, in the world view only, makes that cell's territory current (0x435117 with 0, redraw only on a change) and zooms into it (0x434f00); parts 2 to 4, no part and the battle view do nothing.

## How it is used

The map-area window procedure 0x425ebc sends it WM_LBUTTONDBLCLK (0x203, at 0x425fc1, with lParam and wParam) while no busy bit 0x47fa90 is set; Windows sends that message for the second press of a double-click, after the first press went to 0x425a5b and its release to 0x425e9b, so every double-click first acts as a press. Draw order: it draws no random number itself, and one path runs per double-click: on the satellite map in the world view, SelectedTerritorySet 0x435117 (it redraws only when the selection changed; then in the isometric world view the music tick 0x44f5a3 of MapAreaRedraw 0x425168 can make at most one first-generator draw, only when a track ends during the drawing; the top-down view draws nothing), then ZoomInOrOutCommand 0x434f00 with the draws its How it is used gives (a zoom into the settlement view: the first-generator draws of the relayout MapAreaLayOutAgainAndRedraw 0x4253ce > 0x424d2f > 0x44b0d5 in that routine's order; the colony summary path 0x43f4b5 > 0x43f3b8 > 0x42a312 is only a forecast and draws nothing, spec .344005; a refused tutorial zoom: the same music-tick draw through 0x43532a in the isometric view; while its Oolan's Advice box is open the main window's timer runs the copy check, one first-generator draw a tick from turn 20, spec .496108); on the map part the draws of 0x434fc5 or 0x434052, as their How it is used cells give.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x425de4-0x425dec
u32 point = argument 1     # lParam of WM_LBUTTONDBLCLK: x in the lower 16 bits, y in the upper 16 bits, map-area window coordinates ; 0x425ded
i32 x = zx16(trunc16(point))     # lower 16 bits, read unsigned ; 0x425df0
i32 y = zx16(trunc16(point >> 16))     # upper 16 bits; the shift is unsigned and the mask 0xffff changes nothing ; 0x425df3-0x425dfd
i32 part = MainWindowPartAtPoint 0x424ff8(x, y, address of inside_x, address of inside_y)     # i32 inside_x (local_0x4), inside_y (local_0x8): the point less the part's top left corner; 0 map, 1 satellite map, 2 population bar, 3 technology bar, 4 stockpile box ; 0x425e00-0x425e0f
if part == -1, go to done     # no part, or the battle view ; 0x425e11-0x425e14
if part == 0     # the map part (part - 1 borrows) ; 0x425e16-0x425e19
    if u32[0x47fa9c] view == 0     # world view ; 0x425e65-0x425e6c
        WorldMapViewPointerDoubleClick 0x434fc5(inside_x, inside_y)     # then on to done ; 0x425e6e-0x425e79
    else if u32[0x47fa9c] view != 2     # settlement view (and any view value but 0 and 2); the battle view is not reached: 0x424ff8 gives -1 there ; 0x425e7b-0x425e82
        SettlementViewPointerDoubleClick 0x434052(inside_x, inside_y, argument 2)     # argument 2: the wParam key state (value 4, MK_SHIFT); then on to done ; 0x425e84-0x425e8d
    end
else if part == 1     # the satellite map (part - 1 is zero) ; 0x425e1b
    WorldMapViewSatellitePointToCell 0x44b740(inside_x, inside_y, address of column, address of row)     # i32 column (local_0xc), row (local_0x10): the world cell under the point; run in every view ; 0x425e25-0x425e33
    if u32[0x47fa9c] view == 0     # world view only; in any other view the double-click does nothing more ; 0x425e38-0x425e3f
        i32 territory_number = sx16(i16[0x4ee5a0 + row * 400 + column * 10])     # world cell + 2: territory number; products signed, lower 32 bits kept ; 0x425e41-0x425e52
        SelectedTerritorySet 0x435117(territory_number, 0)     # 0: redraw only when the selection changed; no tutorial test here ; 0x425e56-0x425e59
        ZoomInOrOutCommand 0x434f00()     # zooms into the now current territory (seen level 3 needed; in the tutorial only at its allowed steps); then on to done ; 0x425e5e-0x425e63
    end
else
    # parts 2 to 4 (population bar, technology bar, stockpile box) and any other part number: nothing; the code subtracts 1, 1 and 3 and tests the last borrow, and both ways lead to done
    if part - 2 < 3 (unsigned), go to done ; 0x425e1d-0x425e21
    go to done ; 0x425e23
end
done: frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x425e92-0x425e98
```
