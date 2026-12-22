# 0x44a387 SettlementViewCaptionDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44a387 |
| Name | SettlementViewCaptionDraw |
| Range | 0x44a387-0x44a494 269 sha256:416b97e3d97117157ddd641f763ae98426ce765489f49569997e20d79613d4d9 |
| System | 13 |
| File | 13_interface/0x44a387_SettlementViewCaptionDraw.md |
| Status | written |
| Build order | 5 |
| Tracker | 1641 |
| Rules | F23.6 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record of the settlement view, 0x577f7c at the caller) |
| Returns | none |
| Reads | 0x477edc:i32 screen-part rectangles, 5 records of 0x20 bytes: left edge of the view (part 0); 0x477ee0:i32 top edge of the view; 0x477ee4:i32 view width; 0x478024:i32 vertical scroll bar width (0 when there is none); 0x478f44:u32 watched battle replay flag; 0x4dd920:i32 local player; 0x4a1778:ptr text "Population %d/%d"; 0x480c35 text "%s\n"; territory+0x0 name (text); territory+0x21:u8 terrain (0 ocean); territory+0x30:i16 colonists; territory+0x38:i16 colonists saved at the last end-of-turn step 7; territory+0x66+player:i8 seen level per player (0 to 4) |
| Writes | none (the caption is drawn on the current screen surface by the callees) |
| Random | none |
| Calls | 0x461e8c; 0x44fbc1 TextDrawRightAligned; 0x43f788 HousingRoomOfTerritory; 0x43130d SettlementViewOwnerUnitIconsDraw; 0x43134d SettlementViewWaitingUnitIconsDraw; 0x4312cd SettlementViewOtherPlayersUnitIconsDraw |
| Called by | 0x44a66f SettlementViewDraw |
| Data | strings.json#tables.string_pointers; strings.json#tables.code_literals |
| Tests |  |

## What it does

Draws the settlement view's caption (spec F23.6): the territory name, right-aligned so it ends 16 pixels left of the view's vertical scroll bar, 16 pixels below the view's top; then, unless a battle is being replayed and only when the local player sees the territory at level 3 or more, on land the line "Population colonists/housing room" 14 pixels lower (colonists now at seen level 4, else those saved at the last step 7), and three rows of unit icons starting 16 pixels in from the view's left: the owner's units 32 pixels below the name, the units waiting in building queues 40 lower, and the other players' units another 40 lower (only 40 below the owner's row when nothing is waiting).

## How it is used

Called last in the settlement view's drawing pass 0x44a66f, after the squares and buildings and before the remaining sprites (up to depth 0x7fff) are drawn, with the shown territory 0x577f7c; that pass runs on each redraw of the view and on each animation tick (0x44ab03).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x108; push ebx; push esi; push edi ; 0x44a387-0x44a392
ptr territory = argument 1     # the territory of the settlement view (0x577f7c at the caller) ; 0x44a393
i32 left = u32[0x477edc] + 0x10     # screen-part rectangles: left edge of the view, 16 pixels in ; 0x44a396-0x44a39c
i32 top = u32[0x477ee0] + 0x10     # top edge of the view, 16 pixels in ; 0x44a39f-0x44a3a5
i32 view_width = u32[0x477ee4] - u32[0x478024]     # view width less the vertical scroll bar width ; 0x44a3a8-0x44a3b3
# text is the 256-byte local at ebp - 0x108 (up to ebp - 0x8)
call 0x461e8c(text, 0x480c35 "%s\n", territory)     # C runtime sprintf: the territory name (record +0) and a line break; cdecl, 12 bytes removed ; 0x44a3b6-0x44a3c8
TextDrawRightAligned 0x44fbc1(left, top, view_width - 0x20, text, 0xff)     # right-aligned: ends 16 pixels left of the vertical scroll bar ; 0x44a3cb-0x44a3e0
if u32[0x478f44] != 0     # watched battle replay flag      ; 0x44a3e5-0x44a3ec
    return     # jumps to the frame exit                     ; 0x44a3ec
end
if sx8(i8[territory + u32[0x4dd920] + 0x66]) < 3 (signed)     # the local player's seen level of the territory ; 0x44a3f2-0x44a3ff
    return     # jumps to the frame exit                     ; 0x44a3ff
end
if u8[territory + 0x21] != 0     # terrain: land (0 ocean)      ; 0x44a405-0x44a409
    if sx8(i8[territory + u32[0x4dd920] + 0x66]) == 4     # seen level 4: the territory's colonists now ; 0x44a40b-0x44a418
        i32 colonists = sx16(i16[territory + 0x30])     # colonists ; 0x44a41a-0x44a421
    else
        colonists = sx16(i16[territory + 0x38])     # colonists saved at the last end-of-turn step 7 ; 0x44a423-0x44a427
    end
    i32 room = HousingRoomOfTerritory 0x43f788(territory)    ; 0x44a42a-0x44a42b
    call 0x461e8c(text, u32[0x4a1778] "Population %d/%d", colonists, room)     # C runtime sprintf; cdecl, 16 bytes removed ; 0x44a430-0x44a446
    TextDrawRightAligned 0x44fbc1(left, top + 0xe, view_width - 0x20, text, 0xff)     # 14 pixels below the name, right-aligned as the name ; 0x44a449-0x44a461
end
i32 row_y = top + 0x20     # first unit row, 32 pixels below the name ; 0x44a466
SettlementViewOwnerUnitIconsDraw 0x43130d(territory, left, row_y)     # the owner's units in the territory ; 0x44a469-0x44a46c
row_y = row_y + 0x28                                         ; 0x44a471
i32 any_waiting = SettlementViewWaitingUnitIconsDraw 0x43134d(territory, left, row_y)     # units finished and waiting in a building's queue; 1 when it drew any ; 0x44a474-0x44a477
if any_waiting != 0                                          ; 0x44a47c-0x44a47e
    row_y = row_y + 0x28                                     ; 0x44a480
end
SettlementViewOtherPlayersUnitIconsDraw 0x4312cd(territory, left, row_y)     # other players' units in the territory ; 0x44a483-0x44a486
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x44a48b-0x44a491
```
