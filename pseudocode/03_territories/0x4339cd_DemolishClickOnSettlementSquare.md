# 0x4339cd DemolishClickOnSettlementSquare
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4339cd |
| Name | DemolishClickOnSettlementSquare |
| Range | 0x4339cd-0x433abe 241 sha256:39ebb209b54abcc12746c49358aaaa123befe06a9faa283c83b2b02cb04e3acc |
| System | 3 |
| File | 03_territories/0x4339cd_DemolishClickOnSettlementSquare.md |
| Status | written |
| Build order | 24 |
| Tracker | 1100 |
| Rules | G9 + F37.13 |
| Arguments | stdcall ret 8; x:i32@[ebp+8] (mouse x of the click); y:i32@[ebp+0xc] (mouse y of the click) |
| Returns | none |
| Reads | 0x577f7c:ptr territory of the settlement view; 0x47fa78:ptr local player record; 0x4979a4:ptr building table name pointer (40-byte records, + 0, by the building's type); 0x4a1560:ptr text "Demolish Building" (message box title); 0x4a1564:ptr text "Demolishing this %s will give you back half the resources you used to build it. ... Are you sure you want to demolish your %s?"; 0x481b9c: address passed as the fifth argument of the message box 0x45a5fc, picture record sprite group 014 frame 12 (not read here); building + 4 (i8 type), + 7 (i8 anchor square) |
| Writes | none |
| Random | none |
| Calls | 0x424ff8 MainWindowPartAtPoint; 0x449ba1 SettlementViewPartPointToSquare; 0x43392c SettlementSquareBuildingFind; 0x461e8c; 0x45a5fc MessageBoxShow; 0x44587e SendBuildingDemolish; 0x44c27b ToolbarReadoutsRefresh; 0x425168 MapAreaRedraw |
| Called by | ptr in 0x433abe |
| Data | buildings.csv; strings.json; sprite_groups.json |
| Tests |  |

## What it does

Handles the click of the Demolish pointer on the settlement view: when the click is in the map area, on the 6 x 6 grid and on a square that holds a building (any square of a 4-square building), it asks "Demolish Building" with the building's name (OK and Cancel); on OK it sends command 22 for the building's anchor square (0x44587e, which removes it at once with the G9 refund), then refreshes the local player's readouts and redraws the map part. Any other click does nothing.

## How it is used

The click routine that the Demolish button 0x433abe puts on the mouse pointer (0x430a66); 0x430a38 takes the image off the pointer and then runs it with the mouse position on the next press or release in the map area (F37.13). It does not test ownership or the tutorial itself: the button allows Demolish only in the local colony's own territory. The routine draws no random number itself; SendBuildingDemolish 0x44587e draws nothing (its apply 0x428caa has no draw, and its send 0x446945 waits and applies received commands only for a computer player, 0x446989), nor does ToolbarReadoutsRefresh 0x44c27b; the only draws are those of MapAreaRedraw 0x425168 (in the settlement view, first generator: each road traffic mover's speed 0x451ee5 and first way 0x451dea, then one draw per random script entry, 0x421d17).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x210; push ebx; push esi ; 0x4339cd-0x4339d7
i32 part_x, part_y     # [ebp - 4], [ebp - 8]: the click point inside the screen part ; 0x4339d8-0x4339df
if MainWindowPartAtPoint 0x424ff8(argument 1, argument 2, address of part_x, address of part_y) == 0     # screen part under the click: 0 is the map area; any other part (or -1) does nothing ; 0x4339e0-0x4339ed
    i32 column, row     # [ebp - 0xc], [ebp - 0x10]          ; 0x4339f3-0x4339fa
    SettlementViewPartPointToSquare 0x449ba1(part_x, part_y, address of column, address of row)     # settlement grid cell under the point ; 0x4339fb-0x433a01
    if column >= 0 and column < 6 and row >= 0 and row < 6 (signed)     # on the 6 x 6 grid; off it nothing happens ; 0x433a06-0x433a28
        i32 square = row * 6 + column                            ; 0x433a2e-0x433a36
        ptr building = SettlementSquareBuildingFind 0x43392c(square)     # the building covering the square in the settlement-view territory (any square of a 4-square building), or 0 ; 0x433a39-0x433a3f
        if building != 0                                         ; 0x433a41-0x433a43
            # buffer: 512 bytes of text at [ebp - 0x210]
            call 0x461e8c(address of buffer, u32[0x4a1564], u32[0x4979a4 + sx8(i8[building + 4]) * 40], u32[0x4979a4 + sx8(i8[building + 4]) * 40])     # sprintf, cdecl: "Demolishing this %s will give you back half the resources ... Are you sure you want to demolish your %s?" with the building's name twice (building table name pointer by the building's type) ; 0x433a45-0x433a73
            if MessageBoxShow 0x45a5fc(u32[0x4a1560], address of buffer, 6, 0, 0x481b9c) == 1     # message box "Demolish Building", buttons 6 = OK (result 1) and Cancel (result 2), no help, picture record 0x481b9c (sprite group 014 frame 12); a box already open makes 0x45a5fc return 1 at once ; 0x433a76-0x433a92
                call 0x44587e(u32[0x577f7c], sx8(i8[building + 7]), 0)     # command 22: demolish the building at its anchor square at once, with the G9 refund ; 0x433a94-0x433aa1
                ToolbarReadoutsRefresh 0x44c27b(u32[0x47fa78])     # refresh the local player's readouts ; 0x433aa6-0x433aac
                MapAreaRedraw 0x425168()     # redraw the map part of the current view ; 0x433ab1
            end
        end
    end
end
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x433ab6-0x433abb
```
