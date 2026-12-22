# 0x435e0a BuildingSetDownClickOnSettlementSquare
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x435e0a |
| Name | BuildingSetDownClickOnSettlementSquare |
| Range | 0x435e0a-0x436018 526 sha256:9af663411e982e51601a2e805b14527be9fef28eb51c3078bb8bb2529af9eb84 |
| System | 3 |
| File | 03_territories/0x435e0a_BuildingSetDownClickOnSettlementSquare.md |
| Status | written |
| Build order | 24 |
| Tracker | 1147 |
| Rules | Formulas 19 (.463555) + F37.13 |
| Arguments | stdcall ret 8; x:i32@[ebp+8] (mouse x of the click); y:i32@[ebp+0xc] (mouse y of the click) |
| Returns | none |
| Reads | 0x4d1e74:i32 building type on the mouse pointer (set by 0x436018); 0x4979ad:i8 building table byte 9 size (0x4979a4 + 40 x type; 2 = 2 x 2); 0x577f7c:ptr territory of the settlement view; 0x499c20:u32 tutorial runs; 0x499c34:u32 current tutorial step; 0x47fa78:ptr local player record; 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a15e8:ptr text "You must start a settlement before you can make buildings there. ..."; 0x4a15ec:ptr text "This building cannot be set down here. You have placed it over the edge of the settlement."; 0x4a15f0:ptr text "Buildings cannot be built on top of each other. ..."; 0x4a15f4:ptr text "There is too much water in this square. ..."; 0x4a15f8:ptr text "You can only build ports in territories that are next to water."; 0x4a15fc:ptr text "You already have a City Center in this territory. ..."; 0x481b9c: address passed as the fifth argument of the message box 0x45a5fc, picture record sprite group 014 frame 12 (not read here); territory + 0x30 (u16 population, tested against 0) |
| Writes | 0x499c30:u32 tutorial step action done |
| Random | none |
| Calls | 0x424ff8 MainWindowPartAtPoint; 0x449ba1 SettlementViewPartPointToSquare; 0x428d62 BuildingOfFamilyFind; 0x45a5fc MessageBoxShow; 0x428f5b BuildingPlacementCheck; 0x4457ff SendBuildingStart; 0x44c27b ToolbarReadoutsRefresh; 0x425168 MapAreaRedraw; 0x44d4b6 TutorialLastMessageShowAgain; 0x436018 BuildingChosenPointerPictureAttach |
| Called by | ptr in 0x436018 |
| Data | buildings.csv; strings.json; sprite_groups.json |
| Tests |  |

## What it does

Sets down the building picked in Select Building where the mouse is clicked on the settlement view (spec .463555): a 2 x 2 building is placed from 50 pixels left of the pointer; the click must be in the map area and on the 6 x 6 grid (else no message). A territory with no population and no Housing-family building refuses with its own message; otherwise BuildingPlacementCheck 0x428f5b decides: 0 sends the Start a building command (0x4457ff) and refreshes the readouts and the map, 1 to 5 each show their own refusal in an "Oolan's Advice" box. In the tutorial a placement at step 15 or 38 marks the step done, and any click that places nothing (except the empty-settlement refusal) shows the tutorial message again and, at step 15 or 38, puts the Farm or the University back on the pointer.

## How it is used

The click routine that 0x436018 puts on the mouse pointer with the building type (after Select Building, and in the tutorial); 0x430a38 takes the image off the pointer and then runs it with the mouse position on the next press or release in the map area (F37.13), so the building leaves the pointer on every click, refused or not. The routine draws no random number itself; SendBuildingStart 0x4457ff draws nothing (its apply 0x429329 has no draw, and its send 0x446945 waits and applies received commands only for a computer player, 0x446989), nor does ToolbarReadoutsRefresh 0x44c27b; the only draws are those of MapAreaRedraw 0x425168 (in the settlement view, first generator: each road traffic mover's speed 0x451ee5 and first way 0x451dea, then one draw per random script entry, 0x421d17).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x435e0a-0x435e12
i32 x = argument 1     # mouse x of the click                    ; 0x435e13
i32 type = u32[0x4d1e74]     # building type on the mouse pointer ; 0x435e16
i32 placed = 0     # set to 1 when the building is started       ; 0x435e1c
if sx8(i8[0x4979ad + u32[0x4d1e74] * 40]) == 2     # building table byte 9 size: a 2 x 2 building ; 0x435e1e-0x435e31
    x = x - 50     # placed from half a square left of the pointer ; 0x435e33
end
i32 part_x, part_y     # [ebp - 4], [ebp - 8]: the click point inside the screen part ; 0x435e36-0x435e3d
if MainWindowPartAtPoint 0x424ff8(x, argument 2, address of part_x, address of part_y) == 0     # screen part under the point: 0 is the map area ; 0x435e3e-0x435e49
    i32 column, row     # [ebp - 0xc], [ebp - 0x10]              ; 0x435e4f-0x435e56
    SettlementViewPartPointToSquare 0x449ba1(part_x, part_y, address of column, address of row)     # settlement grid cell under the point ; 0x435e57-0x435e5d
    if column >= 0 and column < 6 and row >= 0 and row < 6 (signed)     # on the 6 x 6 grid; off it no message ; 0x435e62-0x435e84
        i32 square = row * 6 + column     # the anchor square, 0 to 35 ; 0x435e8a-0x435e92
        if u16[u32[0x577f7c] + 0x30] == 0 and BuildingOfFamilyFind 0x428d62(u32[0x577f7c], 13, 0) == -1     # the settlement-view territory has no population and no Housing-family building ; 0x435e95-0x435eb1
            MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a15e8], 4, 0, 0x481b9c)     # message box "Oolan's Advice" (OK only, picture sprite group 014 frame 12): "You must start a settlement before you can make buildings there. ..." ; 0x435eb3-0x435ec8
            return     # jumps to the frame exit, past the tutorial handling below ; 0x435ecd
        end
        i32 code = BuildingPlacementCheck 0x428f5b(u32[0x577f7c], type, square)     # 0 may be placed, 1 to 5 the reason it may not ; 0x435ed2-0x435eda
        if code == 0     # jump table 0x435eef (6 entries for codes 0 to 5, 24 bytes); a code above 5 (unsigned) shows nothing ; 0x435edf-0x435ee8
            if u32[0x499c20] != 0     # the tutorial runs          ; 0x435f07-0x435f0e
                i32 step = u32[0x499c34]     # current tutorial step ; 0x435f10
                if step == 15 or step == 38     # the two placing steps (sub 0xf, then sub 0x17) ; 0x435f15-0x435f1f
                    u32[0x499c30] = 1     # the step's action is done ; 0x435f21
                end
            end
            call 0x4457ff(u32[0x577f7c], type, square)     # send the Start a building command for the type at the anchor square ; 0x435f2b-0x435f33
            ToolbarReadoutsRefresh 0x44c27b(u32[0x47fa78])     # refresh the local player's readouts ; 0x435f38-0x435f3e
            MapAreaRedraw 0x425168()     # redraw the map part of the current view ; 0x435f43
            placed = 1                                           ; 0x435f48-0x435f4d
        else if code == 1, MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a15ec], 4, 0, 0x481b9c)     # a square off the grid: "This building cannot be set down here. You have placed it over the edge of the settlement." ; 0x435f52-0x435f6c
        else if code == 2, MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a15f0], 4, 0, 0x481b9c)     # a square taken: "Buildings cannot be built on top of each other. ..." ; 0x435f6e-0x435f88
        else if code == 3, MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a15f4], 4, 0, 0x481b9c)     # ocean territory or water square: "There is too much water in this square. ..." ; 0x435f8a-0x435fa4
        else if code == 5, MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a15f8], 4, 0, 0x481b9c)     # port with no ocean border: "You can only build ports in territories that are next to water." ; 0x435fa6-0x435fc0
        else if code == 4, MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a15fc], 4, 0, 0x481b9c)     # a second City Center: "You already have a City Center in this territory. ..." ; 0x435fc2-0x435fd7
        end
    end
end
# every path but the empty-settlement refusal comes here (0x435fdc): off the map area, off the grid, a placement code, or placed
if u32[0x499c20] != 0 and placed == 0     # the tutorial runs and nothing was started ; 0x435fdc-0x435fe7
    TutorialLastMessageShowAgain 0x44d4b6()     # show the current tutorial message again ; 0x435fe9
    i32 current_step = u32[0x499c34]                             ; 0x435fee
    if current_step == 15     # sub 0xf gives 0                  ; 0x435ff3-0x435ff6
        BuildingChosenPointerPictureAttach 0x436018(4)     # put the Farm (building 4) back on the pointer ; 0x435fff-0x436006
    else if current_step == 38     # 0xf + 0x17; any other step: nothing more ; 0x435ff8-0x435ffd
        BuildingChosenPointerPictureAttach 0x436018(17)     # put the University (building 17) back on the pointer ; 0x436008-0x43600a
    end
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x43600f-0x436015
```
