# 0x425a5b MapAreaPointerLeftButtonDown
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x425a5b |
| Name | MapAreaPointerLeftButtonDown |
| Range | 0x425a5b-0x425b38 221 sha256:c21105de8cfdf6e5b3c6f3168505d8ee7fc33921b2c1ebc2fcd89eba623d82f9 |
| System | 13 |
| File | 13_interface/0x425a5b_MapAreaPointerLeftButtonDown.md |
| Status | written |
| Build order | 14 |
| Tracker | 842 |
| Rules | F37.13 |
| Arguments | stdcall ret 8; point:u32@[ebp+8] (the message's lParam: x in the lower 16 bits, y in the upper 16 bits, map-area window coordinates, both read unsigned); keys:u32@[ebp+0xc] (the message's wParam key state, not read here, passed on to 0x434bed and 0x433e99, which test its value 4 MK_SHIFT) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle); 0x499c20:u32 tutorial runs |
| Writes | none (through callees: the pointer picture record 0x4d1e20-0x4d1e48 cleared by 0x430a38; the view origin, the selected territory 0x478014 and the territory flags + 0x1c through 0x43532a, 0x425069 and 0x434bed; what the drop routine and the press routines 0x434bed and 0x433e99 write) |
| Random | none |
| Calls | 0x430a58 PointerPictureIsHeld; 0x430a38 PointerPictureDrop; 0x424ff8 MainWindowPartAtPoint; 0x44d4b6 TutorialLastMessageShowAgain; 0x44b740 WorldMapViewSatellitePointToCell; 0x43532a WorldMapViewCenterOnTerritoryAtCell; 0x425069 SettlementViewShowTerritoryAtWorldCell; 0x434bed WorldMapViewPointerLeftButtonDown; 0x433e99 SettlementViewPointerLeftButtonDown |
| Called by | 0x425b38 MapAreaPointerMove; 0x425ebc MapAreaWindowProcedure |
| Data | none |
| Tests |  |

## What it does

The map area's left-button press (F37.13): when a picture is on the pointer (0x430a58) it only drops it at the point (0x430a38, which runs its drop routine); otherwise, by the screen part under the point (0x424ff8): on the satellite map (part 1) the tutorial (0x499c20, at any step) refuses the press with the current message again (0x44d4b6), else the world cell under the point (0x44b740) is centered in the world view (0x43532a) or, in the settlement view, its territory is shown when the local colony sees it at level 3 or more (0x425069, which makes that seen-level test); on the map part (part 0) the press goes to 0x434bed in the world view or to 0x433e99 in the settlement view; parts 2 to 4 (population bar, technology bar, stockpile box), no part, and the battle view do nothing.

## How it is used

The map-area window procedure 0x425ebc sends it WM_LBUTTONDOWN (0x201, at 0x425fa6, with lParam and wParam) while no busy bit 0x47fa90 is set, and the mouse move 0x425b38 (at 0x425b71) repeats it with the move's lParam and wParam while the left button is held, Shift is up and nothing is on the pointer, so dragging over the satellite map keeps recentering and dragging over the world map keeps pressing cells. Draw order: it draws no random number itself, and one callee path runs per press: with a picture on the pointer, the drop routine run by 0x430a38 (the drops 0x434387, 0x434649, 0x434904, 0x4339cd, 0x433b44, 0x435e0a redraw the map through 0x425168, whose draws their own files give); a satellite press outside the tutorial: in the world view 0x43532a (its redraw can make at most one first-generator draw in the music tick 0x44f5a3 in the isometric view, none in the top-down view), in the settlement view 0x425069 (only at seen level 3 or more: the draws of 0x44b0d5, then those of the settlement redraw of 0x425168, in the order 0x425069 gives); a world-view map press 0x434bed (its redraw 0x425168 at 0x434eed, unless the tutorial refused the press: in the isometric view the same music-tick draw); a settlement-view map press 0x433e99 draws nothing; the tutorial refusal 0x44d4b6 draws nothing; while its box (0x44d48e) is open, the main window's timer step GameTimerStep 0x444445 can run, with the draws its file gives in order (movie tick, music tick, received commands, then the copy check 0x42fe65 from turn 20).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x425a5b-0x425a63
u32 point = argument 1     # lParam of WM_LBUTTONDOWN (or of the WM_MOUSEMOVE that repeats the press): x in the lower 16 bits, y in the upper 16 bits, map-area window coordinates ; 0x425a64
i32 x = zx16(trunc16(point))     # lower 16 bits, read unsigned         ; 0x425a67
i32 y = zx16(trunc16(point >> 16))     # upper 16 bits; the shift is unsigned and the mask 0xffff changes nothing ; 0x425a6a-0x425a74
if PointerPictureIsHeld 0x430a58() != 0     # a picked-up picture is on the pointer ; 0x425a77-0x425a7e
    PointerPictureDrop 0x430a38(x, y)     # puts the map back, clears the record and runs the picture's drop routine with the point; the press does nothing else ; 0x425a80-0x425a82
    go to done                                                   ; 0x425a87
end
i32 part = MainWindowPartAtPoint 0x424ff8(x, y, address of inside_x, address of inside_y)     # i32 inside_x (local_0x4), inside_y (local_0x8): the point less the part's top left corner; 0 map, 1 satellite map, 2 population bar, 3 technology bar, 4 stockpile box ; 0x425a8c-0x425a96
if part == -1, go to done     # no part, or the battle view       ; 0x425a9b-0x425aa0
if part == 0     # the map part (part - 1 borrows)                 ; 0x425aa6-0x425aa9
    if u32[0x47fa9c] view == 0     # world view                   ; 0x425afb-0x425b02
        WorldMapViewPointerLeftButtonDown 0x434bed(x, y, inside_x, inside_y, argument 2)     # argument 2: the wParam key state (value 4, MK_SHIFT) ; 0x425b04-0x425b0f
        go to done                                               ; 0x425b14
    end
    if u32[0x47fa9c] view == 2, go to done     # battle view (not reached: 0x424ff8 gives -1 there) ; 0x425b16-0x425b1d
    SettlementViewPointerLeftButtonDown 0x433e99(x, y, inside_x, inside_y, argument 2)     # settlement view (and any view value but 0 and 2); then on to done ; 0x425b1f-0x425b2a
end
if part == 1     # the satellite map (part - 1 is zero)            ; 0x425aab
    if u32[0x499c20] tutorial_runs != 0     # the tutorial refuses a press on the satellite map, at every step ; 0x425ab5-0x425abc
        TutorialLastMessageShowAgain 0x44d4b6()     # shows the current tutorial message again ; 0x425abe
        go to done                                               ; 0x425ac3
    end
    WorldMapViewSatellitePointToCell 0x44b740(inside_x, inside_y, address of column, address of row)     # i32 column (local_0xc), row (local_0x10): the world cell under the point ; 0x425ac5-0x425ad3
    if u32[0x47fa9c] view == 0     # world view                   ; 0x425ad8-0x425adf
        WorldMapViewCenterOnTerritoryAtCell 0x43532a(column, row)     # centers the map on the cell's territory (the isometric view on the pressed cell itself) and selects it ; 0x425ae1-0x425ae7
        go to done                                               ; 0x425aec
    end
    SettlementViewShowTerritoryAtWorldCell 0x425069(column, row)     # any other view (the settlement view): shows that territory, only when the local colony sees it at level 3 or more (the seen-level test is in 0x425069) ; 0x425aee-0x425af4
    go to done                                                   ; 0x425af9
end
if part - 2 < 3 (unsigned), go to done     # parts 2 to 4 (population bar, technology bar, stockpile box): nothing; the code subtracts 1, 1 and 3 and tests the last borrow ; 0x425aad-0x425ab1
go to done     # any other part number: nothing; both ways lead to done ; 0x425ab3
done: frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x425b2f-0x425b35
```
