# 0x45efa5 CombatReportPickerMapClick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45efa5 |
| Name | CombatReportPickerMapClick |
| Range | 0x45efa5-0x45f05b 182 sha256:6550421183bc0b63c1fbe0a7220bc49e0d6801458d00617b005f52a0aa1b2e2d |
| System | 13 |
| File | 13_interface/0x45efa5_CombatReportPickerMapClick.md |
| Status | written |
| Build order | 7 |
| Tracker | 2064 |
| Rules | Formulas 21 (.65958); UI U7 |
| Arguments | stdcall ret 0xc; dialog:ptr@[ebp+8] (the Combat Report picker, template 9875); mouse_message:u32@[ebp+0xc] (the map window's mouse message, 0x201 to 0x206, posted as message 0x1a0a's wParam by the picture window 0x4211f7); click_point:u32@[ebp+0x10] (the click point in the map window's client area: x in the low 16 bits, y in the high 16 bits) |
| Returns | none (eax holds what the last instruction left; the caller 0x457f11 returns 1 itself) |
| Reads | 0x57f810:i32 territory-picker map scale (pixels per world cell, set by 0x45ed91); 0x4ee5a0:i16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, block (x, y) at + 400 x y + 10 x x); 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number): + 0x7e (u8 cell count), + 0x1c (u32 flags: bit 0x4 barred, bit 0x100 unused); 0x4af4d4:i32 picked territory of the territory-picker dialogs; 0x4f243a:u32 territory records + 0x1c flags (territory n at 0x4f241e + 0x6ce x n + 0x1c) |
| Writes | 0x4f243a:u32 territory records + 0x1c flags (territory n at 0x4f241e + 0x6ce x n + 0x1c): bit 0x2 picked cleared on the old pick and set on the clicked territory; 0x4af4d4:i32 picked territory of the territory-picker dialogs (the clicked territory) |
| Random | none |
| Calls | 0x45ed10 TerritoryPickerMapDraw; 0x4659a7 |
| Called by | 0x457f11 CombatReportPickerDialogProcedure |
| Data | dialogs.json |
| Tests |  |

## What it does

Handles a click on the Combat Report picker's map: the click point divided by the map scale 0x57f810 gives a world cell, whose territory counts only when it has cells (+ 0x7e) and is neither barred (+ 0x1c bit 0x4, no battle the local player can watch, set by 0x457d00) nor unused (bit 0x100). A left button press on such a territory moves the pick there (bit 0x2 off the old pick 0x4af4d4, on the new one, 0x4af4d4 set) and redraws the map (0x45ed10); a double-click ends the dialog with 0x1a0a; any other mouse message, or a click elsewhere, does nothing.

## How it is used

Called only by the Combat Report picker's procedure 0x457f11 (at 0x457f8a) for message 0x1a0a, which the map window (class XenoWinG, made by 0x45ed91) posts for each mouse button message. The Combat Report 0x4357dc then replays, for the result 0x1a0a, the battle of the picked territory that the local player can watch (0x42f6c7 at 0x4358ad, BattleReplayStart 0x452e86); a double-click is preceded by the press of its first click, which has already made the clicked territory the pick. It is a copy of the shared territory-picker click 0x45eeeb except that a double-click ends the dialog with 0x1a0a instead of posting OK.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi              ; 0x45efa5-0x45efa9
u32 click_point = argument 3     # the click point in the map window's client area: column in the low 16 bits, row in the high 16 bits ; 0x45efaa
u32 mouse_message = argument 2     # the map window's mouse message number, posted as message 0x1a0a's wParam ; 0x45efad
if mouse_message == 0x201 or mouse_message == 0x203     # WM_LBUTTONDOWN or WM_LBUTTONDBLCLK; any other message returns at once ; 0x45efb0-0x45efbe
    i32 pixel_x = zx16(trunc16(click_point))                 ; 0x45efc4
    i32 pixel_y = zx16(trunc16(click_point >> 16))     # shift unsigned, then the low 16 bits kept twice ; 0x45efc7-0x45efd1
    i32 cell_column = pixel_x / i32[0x57f810]     # 0x57f810 map scale, pixels per world cell; signed, rounds toward zero, remainder dropped ; 0x45efd4-0x45efdd
    i32 cell_row = pixel_y / i32[0x57f810]     # signed, rounds toward zero, remainder dropped ; 0x45efdf-0x45efe2
    # world cell (column, row) is the 10-byte record at 0x4ee59e + 400 x row + 10 x column; its + 2 16-bit value is the territory number
    i32 territory_number = sx16(i16[0x4ee5a0 + cell_row * 400 + cell_column * 10])     # 0x4ee5a0 world cell + 2 territory number; no test that the cell lies inside the world ; 0x45efe8-0x45eff5
    ptr territory = 0x4f241e + territory_number * 0x6ce     # territory record (0x6ce bytes each); product signed, lower 32 bits kept ; 0x45eff9-0x45efff
    if u8[territory + 0x7e] != 0 and (u32[territory + 0x1c] & 0x104) == 0     # the territory has cells, and is neither barred (bit 0x4: no battle to watch) nor flagged unused (bit 0x100) ; 0x45f005-0x45f012
        if mouse_message == 0x201     # WM_LBUTTONDOWN: move the pick here ; 0x45f014-0x45f01a
            u32[0x4f243a + i32[0x4af4d4] * 0x6ce] = u32[0x4f243a + i32[0x4af4d4] * 0x6ce] & 0xfffffffd     # 0x4af4d4 picked territory; clears bit 0x2 (picked) of the old pick's + 0x1c flags (0x4f243a = 0x4f241e + 0x1c); the old pick is not tested for -1 ; 0x45f01c-0x45f026
            u32[0x4f243a + territory_number * 0x6ce] = u32[0x4f243a + territory_number * 0x6ce] | 2     # sets bit 0x2 (picked) on the clicked territory ; 0x45f02e-0x45f034
            i32[0x4af4d4] = territory_number                         ; 0x45f03c
            TerritoryPickerMapDraw 0x45ed10()     # redraws the map with the new pick ; 0x45f041-0x45f046
        else
            EndDialog 0x4659a7(argument 1, 0x1a0a)     # WM_LBUTTONDBLCLK: ends the Combat Report picker with 0x1a0a, which makes the caller replay the battle of the picked territory 0x4af4d4 ; 0x45f048-0x45f050
        end
    end
end
frame pop esi; pop ebx; pop ebp; ret 0xc     # eax holds what the last instruction left; the caller ignores it ; 0x45f055-0x45f058
```
