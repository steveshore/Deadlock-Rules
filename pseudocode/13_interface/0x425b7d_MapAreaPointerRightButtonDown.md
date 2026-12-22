# 0x425b7d MapAreaPointerRightButtonDown
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x425b7d |
| Name | MapAreaPointerRightButtonDown |
| Range | 0x425b7d-0x425de4 615 sha256:e619e5969cee90146801940e2e44bb1f7326d77329fce45d8043e328dfb1f61b |
| System | 13 |
| File | 13_interface/0x425b7d_MapAreaPointerRightButtonDown.md |
| Status | written |
| Build order | 6 |
| Tracker | 844 |
| Rules | F37.7 |
| Arguments | stdcall ret 8; window:u32@[ebp+8] (the map-area window handle, passed as the help dialog's owner); point:u32@[ebp+0xc] (the message's lParam: x in the lower 16 bits, y in the upper 16 bits, map-area window coordinates, both read unsigned) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x499c20:u32 tutorial runs; 0x47fa9c:u32 view (0 world, 1 settlement); 0x47faf4:u32 isometric world view switch; 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4ee5a0:i16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, block (x, y) at + 400 x y + 10 x x); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); 0x47fb68:i16 territory count; 0x47fa98:u32 stockpile display switch (Toggle Units/Stockpiles); 0x4dd920:u32 local player; 0x478040:i32 help entry in the Colony Upkeep topic by terrain (5 numbers: 11 Oceans, 7 Plains, 8 Forests, 10 Swamps, 9 Mountains); 0x577f7c:ptr territory of the settlement view; territory + 0x21 (i8 terrain), + 0x66 + player (i8 seen level); settlement-view territory + 0x144 + 32 x square (u8 square bonus, square record + 4) |
| Writes | none |
| Random | none |
| Calls | 0x424ff8 MainWindowPartAtPoint; 0x43b9d9 HelpDialogOpenAtEntry; 0x431418 WorldMapViewTopDownPointToCell; 0x43238b WorldMapViewIsometricPointToCell; 0x43417e WorldMapViewTerritoryInformationBlockHitTest; 0x449ba1 SettlementViewPartPointToSquare; 0x43392c SettlementSquareBuildingFind |
| Called by | 0x425ebc MapAreaWindowProcedure |
| Data | strings.json#tables.help_tree |
| Tests |  |

## What it does

The map area's right-button-down step (F37.7): outside the tutorial it opens the Deadlock Help dialog (0x43b9d9) at the entry for what lies under the point: on the world map by what the cell hits on its territory's information block (territory marker: Interface, Territory Population; another object: Resources, Transporting Resources when the stockpile display is on and the territory is seen at level 4, else Interface, Moving Units; nothing: the terrain's Colony Upkeep entry), on the settlement view by the square (a building: Buildings, Production Bars; a bonus: Colony Upkeep, Square Bonuses; else Settlement Ground Types), and fixed Interface entries for the satellite view, population bar, technology bar and stockpile box. A point off the world, off the 6 x 6 grid or on no screen part does nothing.

## How it is used

The map-area window procedure 0x425ebc sends it WM_RBUTTONDOWN (0x204) with the window and lParam while no busy bit 0x47fa90 is set. It changes no game state, but its information-block hit test 0x43417e can reset the unit position counter 0x47a720 (UI U4.4 mghqw6rscwp.190283). It draws no random number itself, and none of the entries it opens has the random narrator clip (help tree clip 1353); entries the player then moves to inside the help dialog are not followed here.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x425b7d-0x425b85
u32 point = argument 2     # lParam of WM_RBUTTONDOWN: x in the lower 16 bits, y in the upper 16 bits, map-area window coordinates ; 0x425b86
i32 x = zx16(trunc16(point))     # lower 16 bits, read unsigned         ; 0x425b89
i32 y = zx16(trunc16(point >> 16))     # upper 16 bits; the shift is unsigned and the mask 0xffff changes nothing ; 0x425b8c-0x425b96
if u32[0x499c20] tutorial_runs != 0, go to done     # no right-click help in the tutorial ; 0x425b99-0x425ba0
i32 part = MainWindowPartAtPoint 0x424ff8(x, y, address of inside_x, address of inside_y)     # i32 inside_x (local_0x4), inside_y (local_0x8): the point less the part's top left corner ; 0x425ba6-0x425bb5
if part == -1, go to done     # no part, or the battle view       ; 0x425bb7-0x425bba
if part > 4 (unsigned), go to done                               ; 0x425bc0-0x425bc3
switch part through jump table 0x425bd0     # cases from d.sh func ; 0x425bc9
# table 0x425bd0, 20 bytes (jump): 0 -> 0x425bf5, 1 -> 0x425be4, 2 -> 0x425db3, 3 -> 0x425dc1, 4 -> 0x425dcf
case 1: HelpDialogOpenAtEntry 0x43b9d9(argument 1, 0, 0x14)     # satellite view; window = argument 1, the map-area window; Interface: Satellite View ; 0x425be4-0x425beb
    go to done                                                   ; 0x425bf0
case 0: if u32[0x47fa9c] view == 0     # map part, world view     ; 0x425bf5-0x425bfc
        if u32[0x47faf4] isometric_world_view_switch == 0        ; 0x425c02-0x425c09
            WorldMapViewTopDownPointToCell 0x431418(inside_x, inside_y, address of column, address of row)     # i32 column (local_0xc), row (local_0x10); then past the isometric call ; 0x425c0b-0x425c1e
        else
            WorldMapViewIsometricPointToCell 0x43238b(inside_x, inside_y, address of column, address of row) ; 0x425c20-0x425c2e
        end
        if column < 0 (signed), go to done                       ; 0x425c33-0x425c37
        if sx8(i8[0x47fb6a] world_width_in_cells) <= column (signed), go to done ; 0x425c3d-0x425c47
        if row < 0 (signed), go to done                          ; 0x425c4d-0x425c51
        if sx8(i8[0x47fb6b] world_height_in_cells) <= row (signed), go to done ; 0x425c57-0x425c61
        ptr territory = 0x4f241e territory_records + 0x6ce * sx16(i16[0x4ee5a0 + row * 400 + column * 10])     # the cell's territory (world cell + 2 territory number); products signed, lower 32 bits kept ; 0x425c67-0x425c82
        i32 hit = WorldMapViewTerritoryInformationBlockHitTest 0x43417e(column, row, 1)     # 1: every player's units and territories count ; 0x425c88-0x425c95
        if hit != -1     # something on the territory's information block   ; 0x425c97-0x425c9a
            if hit <= sx16(i16[0x47fb68] territory_count) (signed)     # a territory number: the territory marker ; 0x425c9c-0x425ca5
                HelpDialogOpenAtEntry 0x43b9d9(argument 1, 0, 0x13)     # Interface: Territory Population ; 0x425ca7-0x425cae
                go to done                                       ; 0x425cb3
            end
            if u32[0x47fa98] stockpile_display_switch != 0 and sx8(i8[territory + 0x66 + u32[0x4dd920] local_player]) == 4     # seen level 4: the local colony's own territory ; 0x425cb8-0x425cce
                HelpDialogOpenAtEntry 0x43b9d9(argument 1, 2, 0xd)     # Resources: Transporting Resources ; 0x425cd0-0x425cd7
                go to done                                       ; 0x425cdc
            end
            HelpDialogOpenAtEntry 0x43b9d9(argument 1, 0, 0x12)     # Interface: Moving Units ; 0x425ce1-0x425ce8
            go to done                                           ; 0x425ced
        end
        HelpDialogOpenAtEntry 0x43b9d9(argument 1, 1, i32[0x478040 + sx8(i8[territory + 0x21]) * 4])     # empty cell: the Colony Upkeep entry of the terrain (table 11, 7, 8, 10, 9: Oceans, Plains, Forests, Swamps, Mountains) ; 0x425cf2-0x425d02
        go to done                                               ; 0x425d07
    end
    if u32[0x47fa9c] view == 1     # settlement view             ; 0x425d0c-0x425d13
        SettlementViewPartPointToSquare 0x449ba1(inside_x, inside_y, address of column, address of row) ; 0x425d19-0x425d27
        if column < 0 (signed), go to done                       ; 0x425d2c-0x425d30
        if column >= 6 (signed), go to done                      ; 0x425d36-0x425d3a
        if row < 0 (signed), go to done                          ; 0x425d40-0x425d44
        if row >= 6 (signed), go to done                         ; 0x425d4a-0x425d4e
        i32 square = row * 6 + column     # 0 to 35                 ; 0x425d54-0x425d5c
        if SettlementSquareBuildingFind 0x43392c(square) != 0     # a building covers the square ; 0x425d5f-0x425d67
            HelpDialogOpenAtEntry 0x43b9d9(argument 1, 4, 0x22)     # Buildings: Production Bars ; 0x425d69-0x425d70
            go to done                                           ; 0x425d75
        end
        square = square << 5     # 32-byte square records          ; 0x425d77
        if u8[u32[0x577f7c] territory_of_the_settlement_view + square + 0x144] != 0     # square record + 4: the bonus ; 0x425d7a-0x425d87
            HelpDialogOpenAtEntry 0x43b9d9(argument 1, 1, 0xd)     # Colony Upkeep: Square Bonuses ; 0x425d89-0x425d90
            go to done                                           ; 0x425d95
        end
        HelpDialogOpenAtEntry 0x43b9d9(argument 1, 1, 0xc)     # Colony Upkeep: Settlement Ground Types ; 0x425d97-0x425d9e
        go to done                                               ; 0x425da3
    end
    HelpDialogOpenAtEntry 0x43b9d9(argument 1, 5, -1)     # any other view: the Military Units topic itself; never reached, since 0x424ff8 gives -1 in the battle view ; 0x425da5-0x425dac
    go to done                                                   ; 0x425db1
case 2: HelpDialogOpenAtEntry 0x43b9d9(argument 1, 0, 0x15)     # population bar (Morale part): Interface: Population Bar ; 0x425db3-0x425dba
    go to done                                                   ; 0x425dbf
case 3: HelpDialogOpenAtEntry 0x43b9d9(argument 1, 0, 0x16)     # technology bar (Research part): Interface: Technology Bar ; 0x425dc1-0x425dc8
    go to done                                                   ; 0x425dcd
case 4: HelpDialogOpenAtEntry 0x43b9d9(argument 1, 0, 0x17)     # stockpile box (Production part): Interface: Colony Stockpile Box; goes on to done ; 0x425dcf-0x425dd6
end
done: frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x425ddb-0x425de1
```
