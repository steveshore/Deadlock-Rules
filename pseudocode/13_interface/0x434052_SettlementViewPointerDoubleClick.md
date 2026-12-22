# 0x434052 SettlementViewPointerDoubleClick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x434052 |
| Name | SettlementViewPointerDoubleClick |
| Range | 0x434052-0x434158 262 sha256:f79fef5b3fe5008713481ca53ec85e54ca16580b52ec8d1ec9fbb5df000f7a48 |
| System | 13 |
| File | 13_interface/0x434052_SettlementViewPointerDoubleClick.md |
| Status | written |
| Build order | 21 |
| Tracker | 1106 |
| Rules | F37.13 + F37.12 |
| Arguments | stdcall ret 0xc; inside_x:i32@[ebp+8] (the point less the map part's left edge, from 0x424ff8); inside_y:i32@[ebp+0xc] (the point less the map part's top edge); keys:u8@[ebp+0x10] (the double-click's wParam, low byte: value 4, MK_SHIFT) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x577f7c:ptr territory of the settlement view; 0x4dd920:u32 local player; 0x499c20:u32 tutorial runs; 0x499c34:u32 current tutorial step; 0x4dd8c4:u32 main window handle; territory + 0x66 + player (i8 seen level), + 0x21 (u8 terrain, 0 ocean); building + 0x4 (i8 type) |
| Writes | 0x499c34:u32 current tutorial step (18, at step 17 on the City Center); through callees what the square information box 0x433d96 and the building orders 0x433f8f change |
| Random | none |
| Calls | 0x449ba1 SettlementViewPartPointToSquare; 0x43392c SettlementSquareBuildingFind; 0x433d96 SettlementViewSquareInformationBoxShow; 0x44d4b6 TutorialLastMessageShowAgain; 0x433f8f BuildingOrdersDialogOpen |
| Called by | 0x425de4 MapAreaPointerDoubleClick |
| Data | none |
| Tests |  |

## What it does

The settlement view's double-click on the map part (F37.13): in a land territory (+ 0x21 not 0) that the local colony sees at level 2 or more, on one of the 6 x 6 squares (0x449ba1), it finds the square's building (0x43392c); outside the tutorial, on a square without a building or with Shift held it opens the square information box (0x433d96), and on a building in the colony's own territory (seen level 4) the building's orders (0x433f8f, owned by the main window). In the tutorial there is no square box and, in the colony's own territory, step 17 accepts only the City Center (type 33, and sets step 18 before the orders open), step 33 the Farm (type 4) or an empty square (building 0 passed on), and anything else shows the current message again (0x44d4b6).

## How it is used

Called only by the map-area double-click 0x425de4 (at 0x425e8d) with the point inside the map part and the wParam key state, when the point is on the map part and the view is neither the world nor the battle view (the settlement view); the first press of the double-click has already gone to 0x433e99, which may have put a colonist figure on the pointer that the release 0x425e9b then dropped. Draw order: it draws no random number itself; 0x449ba1, 0x43392c, the square information box 0x433d96 and the tutorial refusal 0x44d4b6 draw nothing; the building orders 0x433f8f give the draws its How it is used lists (the Building Production procedure 0x457aaa draws through its commands 0x457318, as its file says: the draws of SettlementViewSpritesCreate 0x44ac60 on OK and Cancel and those of the map redraw after Add Unit.. and Delete Unit; the construction-site procedure 0x45b64b draws nothing; after Building Production closes, 0x44c27b's colony summary path 0x43f4b5 > 0x43f3b8 > 0x42a312 is only a forecast and draws nothing, spec .344005, then MapAreaRedraw 0x425168 in the settlement view: 0x44ac60 draws, for each road traffic mover it adds in drawing order, the mover's speed (0x451ee5) and then its first way (0x451dea), and then 0x421ac3(1) draws once for each random script entry (0x421d17) in sprite-list order); while any box is open the main window's timer runs the copy check, one first-generator draw a tick from turn 20 (spec .496108).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi ; 0x434052-0x434059
# i32 column (local_0x4) and row (local_0x8) are written by 0x449ba1
i32 seen_level = sx8(i8[u32[0x577f7c] territory_of_the_settlement_view + u32[0x4dd920] local_player + 0x66])     # territory + 0x66 + player: the local player's seen level ; 0x43405a-0x434065
if seen_level < 2 (signed), go to done ; 0x43406a-0x43406d
if u8[u32[0x577f7c] + 0x21] == 0, go to done     # territory + 0x21 terrain: 0 ocean ; 0x434073-0x43407c
SettlementViewPartPointToSquare 0x449ba1(argument 1, argument 2, address of column, address of row)     # argument 1, 2: the point inside the map part ; 0x434082-0x434090
if column < 0 (signed), go to done ; 0x434095-0x434099
if column >= 6 (signed), go to done ; 0x43409f-0x4340a3
if row < 0 (signed), go to done ; 0x4340a9-0x4340ad
if row >= 6 (signed), go to done ; 0x4340b3-0x4340b7
i32 square = row * 6 + column     # 0 to 35 ; 0x4340bd-0x4340c5
ptr building = SettlementSquareBuildingFind 0x43392c(square)     # building record, or 0 ; 0x4340c8-0x4340c9
if u32[0x499c20] tutorial_runs == 0 and (building == 0 or (u8 argument 3 & 4) != 0)     # argument 3: the double-click's wParam; value 4, MK_SHIFT ; 0x4340ce-0x4340df
    SettlementViewSquareInformationBoxShow 0x433d96(square)     # the square information box ; 0x4340e1-0x4340e2
    go to done ; 0x4340e7
end
if seen_level != 4, go to done     # a building outside the colony's own territory, or anything there in the tutorial: nothing ; 0x4340e9-0x4340ec
if u32[0x499c20] tutorial_runs != 0 ; 0x4340ee-0x4340f5
    i32 step = u32[0x499c34] current_tutorial_step ; 0x4340f7
    if step == 17 ; 0x4340fd-0x434100
        if building == 0 or sx8(i8[building + 0x4]) != 33     # building + 4 type; 33 City Center ; 0x434109-0x434114
            TutorialLastMessageShowAgain 0x44d4b6() ; 0x434122
            go to done ; 0x434127
        end
        u32[0x499c34] current_tutorial_step = 18     # set before the orders open ; 0x434116-0x434120
    else if step == 33     # step - 17 - 16 ; 0x434102-0x434105
        if building != 0 and sx8(i8[building + 0x4]) != 4     # 4 Farm ; 0x434129-0x434134
            TutorialLastMessageShowAgain 0x44d4b6() ; 0x434136
            go to done ; 0x43413b
        end
        # the Farm, or an empty square, which passes building 0 on
    else
        TutorialLastMessageShowAgain 0x44d4b6()     # any other step ; 0x434107, 0x43413d
        go to done ; 0x434142
    end
end
BuildingOrdersDialogOpen 0x433f8f(building, u32[0x4dd8c4] main_window)     # the main window owns the box ; 0x434144-0x43414b
done: frame pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0xc ; 0x434150-0x434155
```
