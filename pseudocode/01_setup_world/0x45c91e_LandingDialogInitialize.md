# 0x45c91e LandingDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45c91e |
| Name | LandingDialogInitialize |
| Range | 0x45c91e-0x45ca25 263 sha256:8814a9352743738b3081826d49147abc3a9b97a78de5fd6bd28234b5118c18b5 |
| System | 1 |
| File | 01_setup_world/0x45c91e_LandingDialogInitialize.md |
| Status | written |
| Build order | 9 |
| Tracker | 2008 |
| Rules | F29.1 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the Select Your Landing Site window, dialog template 9875) |
| Returns | i32@eax 1 when the first landing picker is the local player (0x4dd920), else 0; the dialog procedure 0x45ca9b returns it for WM_INITDIALOG |
| Reads | 0x4a14cc:ptr landing dialog title text ("Select Landing Sites"); 0x47fab0:i32 connection kind (-1 single player); 0x47fb58:i32 computer skill; 0x47fb48:i32 player count; 0x57f2c4:i32 race-pick order list (player numbers in the order they picked a race, 7 entries, indexed by 0x57f5f0); 0x57f5f0:i32 landing pick position; 0x57f5e4:i32 picking player; 0x4b4cac:u32 MPLAYER mode; 0x4dd920:u32 local player |
| Writes | 0x57f5ec:ptr landing dialog window; 0x57f5e0:u32 neighbor rule dropped for computer picks (set to 0); 0x57f5e8:u32 landing finished (set to 0); 0x57f5f0:i32 landing pick position (index into 0x57f2c4); 0x57f5e4:i32 picking player; 0x57f3dc:i32 first landing picker |
| Random | second generator x1 @0x45c9c7 |
| Calls | 0x45c66a LandingPickPrepare; 0x465aaf; 0x45ed91 TerritoryPickerMapWindowMake; 0x465a37; 0x430287 DebugLogMessageWrite; 0x4659a7; 0x440678 RandomBelowLimit; 0x45c6c7 LandingDialogPickingPlayerShow; 0x4111c7 LandingDialogMplayerQuitGameRestyle; 0x441390 LandingDialogPlace |
| Called by | 0x45ca9b LandingDialogProcedure |
| Data | strings.json#tables.string_pointers; strings.json#tables.code_literals; dialogs.json#opening; dialogs.json#control_calls |
| Tests |  |

## What it does

Starts the Select Your Landing Site dialog (F29.1): keeps the window, prepares the first pick (0x45c66a), sets the title, makes the territory picker (0x45ed91), clears the neighbor-rule and finished flags and starts a one-second timer (on failure it logs "Couldn't get a timer." and ends the dialog with 0, but goes on). It then chooses the position in the race-pick order list where landing starts: a random one (RandomBelowLimit(players), "SelectInit") in a single-player game, whatever the computer skill, or the last one (players - 1) in a network game; that entry's player is both the picking player and the first picker, the screen shows them (0x45c6c7), Mplayer gets its own controls (0x4111c7) and the dialog is placed (0x441390).

## How it is used

Run by the landing dialog procedure 0x45ca9b on WM_INITDIALOG. Draw order: one second-generator draw (SelectInit, 0x45c9c7) in a single-player game only, none in a network game; none of its callees draw. The draw also happens when the timer could not be started, before the landing stage 0x45cd1c gives every colony its computer pick.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x45c91e-0x45c921
ptr dialog = argument 1     # the Select Your Landing Site window ; 0x45c922
u32[0x57f5ec] landing_dialog = dialog                        ; 0x45c925
LandingPickPrepare 0x45c66a()                                ; 0x45c92b
SetWindowTextA 0x465aaf(dialog, u32[0x4a14cc] landing_title_text)     # "Select Landing Sites" ; 0x45c930-0x45c937
TerritoryPickerMapWindowMake 0x45ed91(dialog)     # territory picker window over the dialog ; 0x45c93c-0x45c93d
u32[0x57f5e0] neighbor_rule_dropped = 0                     ; 0x45c942-0x45c944
u32[0x57f5e8] landing_finished = 0                           ; 0x45c949-0x45c94b
u32 timer = SetTimer 0x465a37(dialog, 1, 1000, 0)     # timer id 1, one second ; 0x45c950-0x45c95a
if timer == 0                                                ; 0x45c95f-0x45c961
    DebugLogMessageWrite 0x430287(0x4af357)     # debug log "Couldn't get a timer." ; 0x45c963-0x45c968
    EndDialog 0x4659a7(dialog, 0)     # the dialog ends with 0, but this routine goes on ; 0x45c96d-0x45c970
end
if i32[0x47fab0] connection_kind == -1     # single player   ; 0x45c975-0x45c97c
    # switch on computer skill; every case falls through to the random roll, so only the roll counts
    i32 skill_minus_one = i32[0x47fb58] computer_skill - 1   ; 0x45c97e-0x45c983
    if computer_skill == 0 (unsigned below 1), go to skill_0 ; 0x45c986
    if skill_minus_one == 0, go to skill_1     # skill 1      ; 0x45c988
    skill_minus_one = skill_minus_one - 1; if skill_minus_one == 0, go to skill_2     # skill 2 ; 0x45c98a-0x45c98b
    skill_minus_one = skill_minus_one - 1; if skill_minus_one == 0, go to roll     # skill 3 ; 0x45c98d-0x45c98e
    go to roll     # skill 4, 5 or any other value               ; 0x45c990
    skill_0: u32[0x57f5f0] pick_position = 0                  ; 0x45c992-0x45c994
    skill_1: u32[0x57f5f0] pick_position = i32[0x47fb48] player_count >> 1     # signed, rounds toward minus infinity ; 0x45c999-0x45c9a0
    skill_2: i32 three_quarters = i32[0x47fb48] player_count * 3 ; 0x45c9a5-0x45c9aa
    if three_quarters < 0 (signed)                           ; 0x45c9ad-0x45c9af
        three_quarters = three_quarters + 3     # so the shift rounds toward zero ; 0x45c9b1
    end
    u32[0x57f5f0] pick_position = three_quarters >> 2     # signed ; 0x45c9b4-0x45c9b7
    roll: u32[0x57f5f0] pick_position = RandomBelowLimit 0x440678(i32[0x47fb48] player_count, 0x4af36d "SelectInit")     # second generator, 0 to player count - 1 ; 0x45c9bc-0x45c9d1
else
    u32[0x57f5f0] pick_position = i32[0x47fb48] player_count - 1     # network game: the last entry of the order list ; 0x45c9d3-0x45c9d9
end
i32 first_picker = i32[0x57f2c4 + u32[0x57f5f0] pick_position * 4]     # race-pick order list: player number ; 0x45c9de-0x45c9e3
u32[0x57f5e4] picking_player = first_picker                  ; 0x45c9ea
u32[0x57f3dc] first_landing_picker = first_picker            ; 0x45c9ef
LandingDialogPickingPlayerShow 0x45c6c7(dialog)     # show the picking player (texts, controls, race movie) ; 0x45c9f4-0x45c9f5
if u32[0x4b4cac] mplayer_mode != 0                           ; 0x45c9fa-0x45ca01
    LandingDialogMplayerQuitGameRestyle 0x4111c7(dialog)     # Mplayer: system menu removed, Cancel renamed "Quit Game" ; 0x45ca03-0x45ca04
end
LandingDialogPlace 0x441390(dialog)     # place the dialog on the screen ; 0x45ca09-0x45ca0a
u32 result = (u32[0x57f5e4] picking_player == u32[0x4dd920] local_player) ? 1 : 0     # sete al; and eax, 1 ; 0x45ca0f-0x45ca1d
return result                                                ; 0x45ca1d
frame pop ebx; pop ebp; ret 4                                ; 0x45ca20-0x45ca22
```
