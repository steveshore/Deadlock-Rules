# 0x434387 UnitDropOnWorldMapTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x434387 |
| Name | UnitDropOnWorldMapTerritory |
| Range | 0x434387-0x4345df 600 sha256:ef0a836c559ab6e25de7c73b694b4e843166860ddfc1c6e34081e42d67fe9fe3 |
| System | 8 |
| File | 08_units_movement/0x434387_UnitDropOnWorldMapTerritory.md |
| Status | written |
| Build order | 25 |
| Tracker | 1109 |
| Rules | M6; F37.12 |
| Arguments | stdcall ret 8; x:i32@[ebp+8] (mouse x of the drop); y:i32@[ebp+0xc] (mouse y of the drop) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x47faf4:u32 isometric world view switch (0 top-down view 0x431c82, else isometric view 0x432dfc); 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4ee5a0:i16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, 0x190 a row); 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); 0x499c20:u32 tutorial runs; 0x499c34:u32 current tutorial step; 0x4dd920:i32 local player number; 0x4d1e70:ptr selected unit (the unit on the pointer, set by the world-map press 0x434bed); 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a1584:ptr text "Missiles can only be launched into neutral or enemy territories."; 0x481b6c: picture record passed as the fifth argument of the message box 0x45a5fc (group 014 frame 9; not read here); unit + 0x7 (i8 class), + 0x8 (u8 owner), + 0x38 (ptr start-of-turn territory), + 0x3c (ptr current territory), + 0x54 (ptr next unit of its list); destination + 0x20 (i8 owner); current territory + 0x21 (i8 terrain, 0 ocean), + 0x76 (ptr first defender), + 0x7a (ptr first invader) |
| Writes | 0x499c30:u32 tutorial step action done (step 28, a drop on a territory that is not the local colony's); unit + 0x44 (ptr destination territory: the drop territory, or 0 when dropped on the unit's current territory), of the selected unit or, with Alt, of each matching unit of its list; the move order itself is written by 0x412293 |
| Random | none |
| Calls | 0x424ff8 MainWindowPartAtPoint; 0x431418 WorldMapViewTopDownPointToCell; 0x43238b WorldMapViewIsometricPointToCell; 0x45a5fc MessageBoxShow; 0x46596b; 0x430b7a SeaStackCategoryOfUnit; 0x430dea LandStackCategoryOfUnit; 0x42277d UnitListContainsUnit; 0x412293 UnitMoveTowardDestination; 0x4350f5 FlagBitsOfAllTerritoriesClear; 0x425168 MapAreaRedraw |
| Called by | ptr in 0x434bed |
| Data | none |
| Tests |  |

## What it does

Drops the selected unit (0x4d1e70) on the world-map territory under the mouse and makes that territory its destination (unit + 0x44) with a move order toward it (0x412293(unit, destination, 0); spec M6); with Alt held, every unit of the same colony and stack-limit category in the list (defenders + 0x76 or invaders + 0x7a) of its current territory that holds it gets the same destination and order. A drop on the unit's current territory clears its destination; a warhead (class 9) dropped on a territory of its own colony other than its current or start-of-turn territory is refused with a message box (and skipped in the Alt group), and after any order or clearing the reach marks (flag bit 2, 0x4350f5) are cleared and the map redrawn.

## How it is used

The drop routine that the world-map press 0x434bed puts on the pointer (0x430a66, pushed at 0x434e81) when it picks up a unit; 0x430a38 runs it through the stored pointer 0x4d1e44 with the mouse position (low and upper 16 bits of lParam) on the next press (0x425a82) or release (0x425eb3) in the map area (F37.13). Draws no random number itself; the move order UnitMoveTowardDestination 0x412293 draws nothing (its sends 0x4456e2 and 0x44575c wait and apply received commands only for a computer player, 0x446989); the only draws are those of MapAreaRedraw 0x425168 (in the isometric world view the music tick 0x44f5a3, at most one first-generator draw per tick and only when a track ends during the drawing; none in the top-down view).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x18; push ebx; push esi; push edi     # locals 0x18 bytes ; 0x434387-0x43438f
i32 part_x, part_y     # local_0x4, local_0x8: the point within the screen part ; 0x434390-0x434397
if MainWindowPartAtPoint 0x424ff8(argument 1, argument 2, address of part_x, address of part_y) != 0, go to done     # screen part under the drop point (argument 1 mouse x, argument 2 mouse y); only part 0, the map area, goes on (-1, no part, also stops) ; 0x434398-0x4343a5
# i32 column, row: local_0xc, local_0x10, the world map cell under the point
if u32[0x47faf4] isometric_view == 0     # 0: the top-down world view (0x431c82) ; 0x4343ab-0x4343b2
    WorldMapViewTopDownPointToCell 0x431418(part_x, part_y, address of column, address of row)     # map cell under the point in the top-down view ; 0x4343b4-0x4343c7
else
    WorldMapViewIsometricPointToCell 0x43238b(part_x, part_y, address of column, address of row)     # map cell under the point in the isometric view (0x432dfc, the default) ; 0x4343c9-0x4343d7
end
if column < 0 or column >= sx8(i8[0x47fb6a]) world_width or row < 0 or row >= sx8(i8[0x47fb6b]) world_height (signed), go to done     # outside the map ; 0x4343dc-0x43440a
i32 destination_number = sx16(i16[0x4ee5a0 + row * 400 + column * 10])     # world cell + 2: territory number of the cell (row * 0x32 * 8, column * 5 * 2) ; 0x434410-0x434421
ptr destination = 0x4f241e + destination_number * 0x6ce     # esi: territory record under the drop; product signed, lower 32 bits kept ; 0x434425-0x43442b
if u32[0x499c20] tutorial_runs != 0 and u32[0x499c34] current_tutorial_step == 28 and sx8(i8[destination + 0x20]) != u32[0x4dd920] local_player     # step 28 (0x1c): dropped on a territory that is not the local colony's ; 0x434431-0x43444e
    u32[0x499c30] = 1     # the step's action is done (set before the selection test and the warhead refusal below) ; 0x434450
end
if u32[0x4d1e70] selected_unit == 0, go to done     # no unit is selected ; 0x43445a-0x434461
# u32[0x4d1e70] is the selected unit, the one on the pointer (the code reads 0x4d1e70 again before each use)
if sx8(i8[u32[0x4d1e70] + 0x7]) == 9 and u8[u32[0x4d1e70] + 0x8] == u8[destination + 0x20] and destination != u32[u32[0x4d1e70] + 0x3c] and destination != u32[u32[0x4d1e70] + 0x38]     # a warhead (class 9) sent to a territory of its own colony that is neither its current (+ 0x3c) nor its start-of-turn (+ 0x38) territory ; 0x434467-0x434494
{
    MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a1584], 4, 0, 0x481b6c)     # message box "Oolan's Advice": "Missiles can only be launched into neutral or enemy territories." (buttons 4, OK; help 0; picture record 0x481b6c) ; 0x434496-0x4344ab
    go to done     # no order, no redraw                            ; 0x4344b0
}
if destination == u32[u32[0x4d1e70] + 0x3c]     # dropped on the unit's current territory ; 0x4344b5-0x4344bd
{
    u32[u32[0x4d1e70] + 0x44] = 0     # its destination is cleared (with Alt too, only the selected unit's) ; 0x4344bf-0x4344c6
    go to finish                                                 ; 0x4344c9
}
if (GetKeyState 0x46596b(0x12) & 0x8000) != 0     # Alt (virtual key 0x12) held: bit 7 of ah; no tutorial test ; 0x4344ce-0x4344d8
{
    ptr here = u32[u32[0x4d1e70] + 0x3c]     # the selected unit's current territory ; 0x4344de-0x4344e3
    i32 terrain = sx8(i8[here + 0x21])     # local_0x14: 0 ocean, else land ; 0x4344e6-0x4344ea
    # i32 category: local_0x18, the selected unit's stack-limit category (spec F12.2)
    if terrain == 0                                              ; 0x4344ed-0x4344f1
        category = SeaStackCategoryOfUnit 0x430b7a(u32[0x4d1e70])         ; 0x4344f3-0x4344fe
    else
        category = LandStackCategoryOfUnit 0x430dea(u32[0x4d1e70])        ; 0x434500-0x434506
    end
    # both branches store category at 0x43450b
    category = the result above     # the store into local_0x18     ; 0x43450b
    ptr next_unit = 0     # edi: the next unit of the list to look at ; 0x43450e
    if UnitListContainsUnit 0x42277d(u32[0x4d1e70], here + 0x76) != 0     # the selected unit is in its territory's defenders list ; 0x434510-0x434529
        next_unit = u32[here + 0x76]     # first unit of the defenders list ; 0x43452b-0x434533
    end
    if UnitListContainsUnit 0x42277d(u32[0x4d1e70], here + 0x7a) != 0     # the selected unit is in its territory's invaders list ; 0x434536-0x43454f
        next_unit = u32[here + 0x7a]     # first unit of the invaders list ; 0x434551-0x434559
    end
    while next_unit != 0     # in neither list: no unit gets an order, not even the selected one ; 0x43455c-0x43455e, 0x4345ae-0x4345b0
    {
        ptr member = next_unit     # ebx                            ; 0x434560
        next_unit = u32[member + 0x54]     # next unit of the list  ; 0x434562
        # i32 member_category (eax): sea or land by the selected unit's territory
        if terrain == 0                                          ; 0x434565-0x434569
            member_category = SeaStackCategoryOfUnit 0x430b7a(member)     ; 0x43456b-0x434571
        else
            member_category = LandStackCategoryOfUnit 0x430dea(member)     ; 0x434573-0x434574
        end
        if u8[u32[0x4d1e70] + 0x8] != u8[member + 0x8], continue     # another colony's unit ; 0x434579-0x434585
        if member_category != category, continue     # another stack-limit category ; 0x434587-0x43458a
        if sx8(i8[member + 0x7]) == 9 and destination != u32[member + 0x38] and u8[destination + 0x20] == u8[member + 0x8], continue     # a warhead that would go to a territory of its own colony other than its start-of-turn territory is skipped (no message) ; 0x43458c-0x4345a0
        u32[member + 0x44] = destination     # the member's destination ; 0x4345a2
        UnitMoveTowardDestination 0x412293(member, destination, 0)     # move order toward the destination ; 0x4345a5-0x4345a9
    }
    go to finish                                                 ; 0x4345b2
}
u32[u32[0x4d1e70] + 0x44] = destination     # Alt up: only the selected unit's destination ; 0x4345b4-0x4345b9
UnitMoveTowardDestination 0x412293(u32[0x4d1e70], destination, 0)     # move order toward the destination ; 0x4345bc-0x4345c5
finish: FlagBitsOfAllTerritoriesClear 0x4350f5(2)     # clears the reach marks (flag bit 2) that the press 0x434bed set through 0x422f48 ; 0x4345ca-0x4345cc
MapAreaRedraw 0x425168()     # redraw the map ; 0x4345d1
done: frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8     # the selection 0x4d1e70 is kept ; 0x4345d6-0x4345dc
```
