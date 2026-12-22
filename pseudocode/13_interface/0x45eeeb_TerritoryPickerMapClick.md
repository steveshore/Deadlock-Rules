# 0x45eeeb TerritoryPickerMapClick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45eeeb |
| Name | TerritoryPickerMapClick |
| Range | 0x45eeeb-0x45efa5 186 sha256:b4b66baba2fce3557aec282a2b6f378fa570035df76b4fe8c3c121054ee3763c |
| System | 13 |
| File | 13_interface/0x45eeeb_TerritoryPickerMapClick.md |
| Status | written |
| Build order | 7 |
| Tracker | 2063 |
| Rules |  |
| Arguments | stdcall ret 0xc; dialog:ptr@[ebp+8] (window of a territory picker); mouse_message:u32@[ebp+0xc] (the map window's mouse message); click_point:u32@[ebp+0x10] (x in the low 16 bits, y in the high 16 bits) |
| Returns | none (eax holds what the last instruction left) |
| Reads | 0x57f810:i32 territory-picker map scale (pixels per world cell); 0x4ee5a0:i16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, block (x, y) at + 400 x y + 10 x x); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number): + 0x7e (u8 cell count), + 0x1c (u32 flags: bit 0x4 barred, bit 0x100 unused); 0x4af4d4:i32 picked territory of the territory-picker dialogs; 0x4f243a:u32 territory records + 0x1c flags |
| Writes | 0x4f243a:u32 territory records + 0x1c flags (bit 0x2 picked, cleared on the old pick and set on the clicked territory); 0x4af4d4:i32 picked territory of the territory-picker dialogs (the clicked territory) |
| Random | none |
| Calls | 0x45ed10 TerritoryPickerMapDraw; 0x465a97 |
| Called by | 0x426539 SkirineenInformationPurchaseDialogMapClick; 0x4271fc MercenaryLandingDialogMapClick; 0x455811 SelectShipLaunchSiteDialogMapClick; 0x45c8e5 LandingDialogMapClick; 0x45f0d7 |
| Data | dialogs.json#dialogs.9875 |
| Tests |  |

## What it does

Handles a mouse message from a territory picker's map: when the clicked cell's territory has cells and is neither barred nor flagged unused, a left press moves the pick there and redraws the map, and a double click posts OK to the dialog. Other messages are ignored.

## How it is used

The map window posts its mouse messages to the dialog as message 0x1A0A; the dialogs pass them on through 0x426539, 0x4271fc, 0x455811, 0x45c8e5 and 0x45f0d7.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi ; 0x45eeeb-0x45eeef
u32 click_point = argument 3     # the click point in the map window: x in the low 16 bits, y in the high 16 bits ; 0x45eef0
u32 mouse_message = argument 2     # the map window's mouse message ; 0x45eef3
if mouse_message == 0x201 or mouse_message == 0x203     # WM_LBUTTONDOWN or WM_LBUTTONDBLCLK; any other message does nothing ; 0x45eef6-0x45ef04
    i32 pixel_x = zx16(trunc16(click_point)) ; 0x45ef0a
    i32 pixel_y = zx16(trunc16(click_point >> 16))     # shift unsigned ; 0x45ef0d-0x45ef17
    i32 cell_column = pixel_x / i32[0x57f810]     # 0x57f810 map scale, pixels per world cell; signed, rounds toward zero, remainder dropped ; 0x45ef1a-0x45ef23
    i32 cell_row = pixel_y / i32[0x57f810]     # signed, rounds toward zero, remainder dropped ; 0x45ef25-0x45ef28
    i32 territory_number = sx16(i16[0x4ee5a0 + cell_row * 400 + cell_column * 10])     # 0x4ee5a0 world cell + 2 territory number (10-byte cells from 0x4ee59e, 400 bytes a row); no test that the cell lies inside the world ; 0x45ef2e-0x45ef3b
    ptr territory = 0x4f241e + territory_number * 0x6ce     # territory record ; 0x45ef3f-0x45ef45
    if u8[territory + 0x7e] != 0 and (u32[territory + 0x1c] & 0x104) == 0     # the territory has cells, and is neither barred (bit 0x4) nor flagged unused (bit 0x100) ; 0x45ef4b-0x45ef58
        if mouse_message == 0x201     # WM_LBUTTONDOWN: the pick moves here ; 0x45ef5a-0x45ef60
            u32[0x4f243a + i32[0x4af4d4] * 0x6ce] = u32[0x4f243a + i32[0x4af4d4] * 0x6ce] & 0xfffffffd     # 0x4af4d4 picked territory; clears bit 0x2 (picked) of the old pick's + 0x1c flags ; 0x45ef62-0x45ef6c
            u32[0x4f243a + territory_number * 0x6ce] = u32[0x4f243a + territory_number * 0x6ce] | 2     # sets bit 0x2 (picked) on the clicked territory ; 0x45ef74-0x45ef7a
            i32[0x4af4d4] = territory_number ; 0x45ef82
            TerritoryPickerMapDraw 0x45ed10() ; 0x45ef87-0x45ef8c
        else
            PostMessageA 0x465a97(argument 1, 0x111, 1, 0)     # a double click posts WM_COMMAND with id 1 (OK) to the dialog ; 0x45ef8e-0x45ef9a
        end
    end
end
frame pop esi; pop ebx; pop ebp; ret 0xc ; 0x45ef9f-0x45efa2
```
