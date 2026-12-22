# 0x434649 ColonistsDropOnWorldMapTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x434649 |
| Name | ColonistsDropOnWorldMapTerritory |
| Range | 0x434649-0x434904 699 sha256:0b428a1d4411281c3610461a0327ac5a051e6afbd458c5dbe5d89f581c7daa69 |
| System | 3 |
| File | 03_territories/0x434649_ColonistsDropOnWorldMapTerritory.md |
| Status | written |
| Build order | 24 |
| Tracker | 1111 |
| Rules | W5 |
| Arguments | stdcall ret 8; x:i32@[ebp+8] (mouse x of the drop); y:i32@[ebp+0xc] (mouse y of the drop) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x4d1e7c:i32 number of the territory whose colonists are on the pointer (0 none; set by the world-map press 0x434bed); 0x47faf4:u32 isometric world view switch (0 top-down view 0x431c82, else isometric view 0x432dfc); 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4ee5a0:i16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, 0x190 a row); 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); 0x4ed518:i32 player records + 0xc treasury (0x25e-byte records from 0x4ed50c), of the source's owner; 0x499c20:u32 tutorial runs; 0x499c34:u32 current tutorial step; 0x47fa78:ptr local player record; 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a1588:ptr text "Abandoning Territory"; 0x4a158c:ptr text "You will abandon this territory if you move everyone out of it.\nAre you sure that you want to leave %s?"; 0x4a1590:ptr text "You can only move colonists into territories you own."; 0x4a1594:ptr text "You must first send a Colonizer here and give it the Build\nSettlement mission. ..."; 0x4a1598:ptr text "Transfer failed"; 0x4a159c:ptr text "You need 25 credits to move each colonist."; 0x4a15a0:ptr text "%s is full of colonists. ..."; 0x4a15a4:ptr text "For some reason your colonists did not move into this territory.  Please try again."; 0x481b8c: picture record passed as the fifth argument of the message box 0x45a5fc (group 014 frame 11; not read here); 0x481b9c: picture record (group 014 frame 12, record 16-bit value 0x124c0; not read here); 0x481bec: picture record (record 16-bit value 0x174c0, frame 17 by the same reading; not read here); source + 0 (name), + 0x20 (i8 owner), + 0x30 (i16 colonists); destination + 0 (name), + 0x20 (i8 owner), + 0x30 (i16 colonists) |
| Writes | 0x4d1e7c:i32 territory whose colonists are on the pointer, set to 0 (not on the Cancel path); 0x499c30:u32 tutorial step action done (step 44); the move itself is written by 0x43f65c through 0x445dd5 |
| Random | none |
| Calls | 0x424ff8 MainWindowPartAtPoint; 0x431418 WorldMapViewTopDownPointToCell; 0x43238b WorldMapViewIsometricPointToCell; 0x43f788 HousingRoomOfTerritory; 0x461e8c; 0x45a5fc MessageBoxShow; 0x425168 MapAreaRedraw; 0x428d62 BuildingOfFamilyFind; 0x44d4b6 TutorialLastMessageShowAgain; 0x445dd5 SendMoveColonistsBetweenTerritories; 0x430287 DebugLogMessageWrite; 0x44c27b ToolbarReadoutsRefresh |
| Called by | ptr in 0x434bed |
| Data | none |
| Tests |  |

## What it does

Drops the colonists picked up from a territory on the world map onto the territory under the mouse (spec F37.13, W5): it moves 100 colonists, or all of them when the source has fewer than 200, cut down to the housing room left in the destination, by command 30 (0x445dd5, with full re-staffing of both territories). Before that it asks for confirmation when the source would be emptied (Cancel ends the drop: the picture has already left the pointer, and only the 16-bit value 0x4d1e7c stays set, which nothing else reads), and refuses with a message box when the owners differ, the destination has no housing, the owner has fewer credits than amount / 4 rounded up, or the destination has no room; in the tutorial only step 44 allows the move.

## How it is used

The drop routine that the world-map press 0x434bed puts on the pointer (0x430a66) for a territory marker; 0x430a38 runs it with the mouse position on the next press or release in the map area (F37.13). A failed command 30 only writes a line to DEBUG.TXT. Draws no random number itself; SendMoveColonistsBetweenTerritories 0x445dd5 draws nothing (the move 0x43f65c with its re-staffing 0x4281d3 and 0x42836a has no draw, and its send 0x446945 waits and applies received commands only for a computer player, 0x446989), nor does ToolbarReadoutsRefresh 0x44c27b; the only draws are those of MapAreaRedraw 0x425168 (in the isometric world view the music tick 0x44f5a3, at most one first-generator draw per tick and only when a track ends during the drawing; none in the top-down view).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x11c; push ebx; push esi     # locals 0x11c bytes; a text buffer of 260 bytes at [ebp - 0x11c] ; 0x434649-0x434653
if u32[0x4d1e7c] picked_territory == 0, go to clear     # no territory's colonists are on the pointer ; 0x434654-0x43465b
i32 part_x, part_y     # local_0x4, local_0x8: the point within the screen part ; 0x434661-0x434668
if MainWindowPartAtPoint 0x424ff8(argument 1, argument 2, address of part_x, address of part_y) != 0, go to clear     # screen part under the drop point (argument 1 mouse x, argument 2 mouse y); only part 0, the map area, goes on ; 0x434669-0x434676
# i32 column, row: local_0xc, local_0x10, the world map cell under the point
if u32[0x47faf4] isometric_view == 0     # 0: the top-down world view (0x431c82) ; 0x43467c-0x434683
    WorldMapViewTopDownPointToCell 0x431418(part_x, part_y, address of column, address of row)     # map cell under the point in the top-down view ; 0x434685-0x434698
else
    WorldMapViewIsometricPointToCell 0x43238b(part_x, part_y, address of column, address of row)     # map cell under the point in the isometric view (0x432dfc, the default) ; 0x43469a-0x4346a8
end
if column < 0 or column >= sx8(i8[0x47fb6a]) world_width or row < 0 or row >= sx8(i8[0x47fb6b]) world_height (signed), go to clear     # outside the map ; 0x4346ad-0x4346db
i32 destination_number = sx16(i16[0x4ee5a0 + row * 400 + column * 10])     # world cell + 2: territory number of the cell (row * 0x32 * 8, column * 5 * 2) ; 0x4346e1-0x4346f2
if destination_number == u32[0x4d1e7c], go to redraw     # dropped on the territory they came from: nothing moves ; 0x4346f6-0x4346fc
ptr source = 0x4f241e + u32[0x4d1e7c] * 0x6ce     # territory record of the picked-up colonists; product signed, lower 32 bits kept ; 0x434702-0x43470c
ptr destination = 0x4f241e + destination_number * 0x6ce     # territory record under the drop ; 0x434712-0x434718
# i32 amount: local_0x14
if i16[source + 0x30] < 200 (signed)     # the source's colonists ; 0x43471e-0x434724
    amount = sx16(i16[source + 0x30])     # fewer than 200: all of them ; 0x434726-0x43472a
else
    amount = 100     # one icon                                  ; 0x43472c
end
# both branches store amount at 0x434731
i32 room = HousingRoomOfTerritory 0x43f788(destination) - sx16(i16[destination + 0x30])     # local_0x18: housing room left in the destination (may be 0 or below) ; 0x434731-0x434740
amount = min(amount, room) (signed)                              ; 0x434743-0x434755
if sx16(i16[source + 0x30]) <= amount (signed)     # everyone would leave the source ; 0x434758-0x43475f
{
    call 0x461e8c(address of buffer, u32[0x4a158c], source)     # sprintf, cdecl (the caller removes 0xc bytes): "You will abandon this territory if you move everyone out of it.\nAre you sure that you want to leave %s?" with the source's name (territory + 0) ; 0x434761-0x434774
    if MessageBoxShow 0x45a5fc(u32[0x4a1588], address of buffer, 6, 0, 0x481b9c) == 2     # message box "Abandoning Territory", buttons 6 (OK and Cancel), help 0, picture record 0x481b9c; 2 is Cancel ; 0x434777-0x434795
    {
        MapAreaRedraw 0x425168()     # redraw the map ; 0x434797
        return     # the pointer 16-bit value 0x4d1e7c is left as it is ; 0x43479c
    }
}
if u8[destination + 0x20] != u8[source + 0x20]     # the owners differ ; 0x4347a1-0x4347a7
{
    MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a1590], 4, 0, 0x481b8c)     # message box "Oolan's Advice": "You can only move colonists into territories you own." (buttons 4, OK) ; 0x4347a9-0x4347be
    go to refresh                                                ; 0x4347c3
}
if BuildingOfFamilyFind 0x428d62(destination, 13, 0) == -1     # the destination holds no housing (family 13) ; 0x4347c8-0x4347d3
{
    MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a1594], 4, 0, 0x481b8c)     # "Oolan's Advice": "You must first send a Colonizer here and give it the Build\nSettlement mission. ..." ; 0x4347d5-0x4347ea
    go to refresh                                                ; 0x4347ef
}
i32 treasury = i32[0x4ed518 + sx8(i8[source + 0x20]) * 0x25e]     # credits of the source's owner (player records + 0xc) ; 0x4347f4-0x4347fe
i32 fee = amount + 3     # 1 credit per 4 colonists, rounded up    ; 0x434805-0x434808
if fee < 0 (signed), fee = fee + 3     # so that the shift rounds toward zero ; 0x43480b-0x43480f
fee = fee >> 2 (signed)                                          ; 0x434812
if treasury < fee (signed)                                       ; 0x434815-0x434817
{
    MessageBoxShow 0x45a5fc(u32[0x4a1598], u32[0x4a159c], 4, 0, 0x481bec)     # message box "Transfer failed": "You need 25 credits to move each colonist." ; 0x434819-0x43482e
    go to refresh                                                ; 0x434833
}
if HousingRoomOfTerritory 0x43f788(destination) <= sx16(i16[destination + 0x30]) (signed)     # no room left ; 0x434838-0x434844
{
    call 0x461e8c(address of buffer, u32[0x4a15a0], destination)     # sprintf, cdecl: "%s is full of colonists.  There isn't room for more colonists to move in here. ..." with the destination's name ; 0x434846-0x434859
    MessageBoxShow 0x45a5fc(u32[0x4a1054], address of buffer, 4, 0, 0x481b8c)     # message box "Oolan's Advice" ; 0x43485c-0x434872
    go to refresh                                                ; 0x434877
}
if u32[0x499c20] tutorial_runs != 0                              ; 0x434879-0x434880
{
    if u32[0x499c34] current_tutorial_step == 44                 ; 0x434882-0x43488a
        u32[0x499c30] = 1     # the step's action is done; the move goes on ; 0x43488c-0x434896
    else
        TutorialLastMessageShowAgain 0x44d4b6()     # refuse: show the current tutorial message again ; 0x434898
        u32[0x4d1e7c] = 0     # nothing is on the pointer any more ; 0x43489d-0x43489f
        return     # no refresh and no redraw                    ; 0x4348a4
    end
}
i32 room_now = HousingRoomOfTerritory 0x43f788(destination) - sx16(i16[destination + 0x30])     # local_0x1c: the room left, read again ; 0x4348a6-0x4348b2
amount = min(amount, room_now) (signed)                          ; 0x4348b5-0x4348c7
if SendMoveColonistsBetweenTerritories 0x445dd5(source, destination, amount, 1) == 0     # command 30; 1: both territories re-staffed by the automatic assignment 0x4281d3 ; 0x4348ca-0x4348d8
    DebugLogMessageWrite 0x430287(u32[0x4a15a4])     # writes "For some reason your colonists did not move into this territory.  Please try again." to DEBUG.TXT only (not shown) ; 0x4348da-0x4348e0
end
refresh: ToolbarReadoutsRefresh 0x44c27b(u32[0x47fa78] local_player_record)     # redraws the readouts of the local player record ; 0x4348e5-0x4348eb
redraw: MapAreaRedraw 0x425168()     # redraw the map ; 0x4348f0
clear: u32[0x4d1e7c] = 0     # nothing is on the pointer any more ; 0x4348f5-0x4348f7
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8             ; 0x4348fc-0x434901
```
