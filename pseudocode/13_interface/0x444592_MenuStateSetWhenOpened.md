# 0x444592 MenuStateSetWhenOpened
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x444592 |
| Name | MenuStateSetWhenOpened |
| Range | 0x444592-0x444768 470 sha256:666142b6f72a3621104db8c4dec20bd254cc1b823eb93837c97e168229c88e38 |
| System | 13 |
| File | 13_interface/0x444592_MenuStateSetWhenOpened.md |
| Status | written |
| Build order | 0 |
| Tracker | 1472 |
| Rules | F37.2 |
| Arguments | stdcall ret 4; menu:u32@[ebp+8] (the menu handle of the WM_INITMENU message) |
| Returns | none |
| Reads | 0x4dd8d0:u32 game menu handle (menu 100); 0x47fa78:ptr local player record, + 0xb i8 tax level (0 to 5); 0x4d1d10:u32 debug flag of command 991; 0x4d1d14:u32 debug see-all flag (command 992); 0x4d1d18:u32 debug flag of command 993; 0x4d1d1c:u32 debug flag of command 994; 0x4dd928:u32 network game flag; 0x4dd920:u32 local player; 0x47fab8:u32 host player; 0x4b4cac:u32 MPLAYER mode; 0x479338:ptr version routine (0x42fdf4 the full game); 0x478f44:u32 watched battle replay flag |
| Writes | none (the menu's item states, through CheckMenuItem and EnableMenuItem) |
| Random | none |
| Calls | 0x4659dd; 0x4659b3 |
| Called by | 0x445199 MainWindowProcedure |
| Data | menus_keys.json#menu_state |
| Tests |  |

## What it does

When the menu opened is the game's menu, sets check marks on commands 513 to 518 (the local player's tax level) and 991 to 994 (the debug flags), none of which is an item of the menu; grays Load Game (120) in a network game for a player who is not the host; grays New Game (110) under MPLAYER, else Load Game and Save Game (130) in the limited version; and grays the nine Map items 630, 640, 650, 651, 995, 405, 408, 409 and 350 while a watched battle is replayed, enabling them otherwise.

## How it is used

Called by the main window procedure 0x445199 for WM_INITMENU (0x4452cb) with the message's menu handle; it does nothing for any other menu.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x444592-0x444596
ptr game_menu = 0x4dd8d0     # holds the game's menu handle (menu 100) ; 0x444597
u32 menu_opened = argument 1     # the menu handle of WM_INITMENU ; 0x44459c
if menu_opened == u32[game_menu]     # else nothing is done      ; 0x44459f-0x4445a1
    # check marks on commands 513 to 518 (tax levels 0 to 5); none of them is an item of the menu
    i32 level = 0                                                ; 0x4445a7
    while level < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4445d8-0x4445dc
        if level == sx8(i8[u32[0x47fa78] + 0xb])     # the local player record's tax level ; 0x4445a9-0x4445b4
            CheckMenuItem 0x4659dd(u32[game_menu], level + 513, 8)     # 8: check mark on ; 0x4445b6-0x4445c6
        else
            CheckMenuItem 0x4659dd(u32[game_menu], level + 513, 0)     # 0: check mark off ; 0x4445c8-0x4445d3
        end
        level = level + 1                                        ; 0x4445d8
    end
    # check marks on the debug commands 991 to 994, by the four debug flags
    u32 mark = 8                                                 ; 0x4445de
    if u32[0x4d1d10] == 0, mark = 0     # debug flag of command 991 ; 0x4445e3-0x4445ec
    CheckMenuItem 0x4659dd(u32[game_menu], 991, mark)            ; 0x4445ef-0x4445f7
    mark = 8                                                     ; 0x4445fc
    if u32[0x4d1d14] == 0, mark = 0     # debug see-all flag, command 992 ; 0x444601-0x44460a
    CheckMenuItem 0x4659dd(u32[game_menu], 992, mark)            ; 0x44460d-0x444615
    mark = 8                                                     ; 0x44461a
    if u32[0x4d1d18] == 0, mark = 0     # debug flag of command 993 ; 0x44461f-0x444628
    CheckMenuItem 0x4659dd(u32[game_menu], 993, mark)            ; 0x44462b-0x444633
    mark = 8                                                     ; 0x444638
    if u32[0x4d1d1c] == 0, mark = 0     # debug flag of command 994 ; 0x44463d-0x444646
    CheckMenuItem 0x4659dd(u32[game_menu], 994, mark)            ; 0x444649-0x444651
    if u32[0x4dd928] != 0 and u32[0x4dd920] != u32[0x47fab8]     # network game, and the local player is not the host ; 0x444656-0x44466a
        EnableMenuItem 0x4659b3(u32[game_menu], 120, 1)     # gray Load Game ; 0x44466c-0x444672
    end
    if u32[0x4b4cac] != 0     # MPLAYER mode                     ; 0x444677-0x44467e
        EnableMenuItem 0x4659b3(u32[game_menu], 110, 1)     # gray New Game ; 0x444680-0x44468b
    else
        if u32[0x479338] != 0x42fdf4     # the version routine is not the full-game one: limited version ; 0x44468d-0x444698
            EnableMenuItem 0x4659b3(u32[game_menu], 120, 1)     # gray Load Game ; 0x44469a-0x4446a0
            EnableMenuItem 0x4659b3(u32[game_menu], 130, 1)     # gray Save Game ; 0x4446a5-0x4446ae
        end
    end
    # nine Map items: grayed (1) while a watched battle is replayed, enabled (0) otherwise
    u32 gray = 1                                                 ; 0x4446b3
    if u32[0x478f44] == 0, gray = 0     # watched battle replay flag ; 0x4446b8-0x4446c1
    EnableMenuItem 0x4659b3(u32[game_menu], 630, gray)     # Next Territory; the flags are gray or 0 ; 0x4446c2-0x4446cf
    EnableMenuItem 0x4659b3(u32[game_menu], 640, gray)     # Previous Territory ; 0x4446d4-0x4446e1
    EnableMenuItem 0x4659b3(u32[game_menu], 650, gray)     # Zoom In ; 0x4446e6-0x4446f3
    EnableMenuItem 0x4659b3(u32[game_menu], 651, gray)     # Zoom Out ; 0x4446f8-0x444705
    EnableMenuItem 0x4659b3(u32[game_menu], 995, gray)     # Top-down World ; 0x44470a-0x444717
    EnableMenuItem 0x4659b3(u32[game_menu], 405, gray)     # View Stats Bar ; 0x44471c-0x444729
    EnableMenuItem 0x4659b3(u32[game_menu], 408, gray)     # Change Borders ; 0x44472e-0x44473b
    EnableMenuItem 0x4659b3(u32[game_menu], 409, gray)     # Center on Territory ; 0x444740-0x44474d
    EnableMenuItem 0x4659b3(u32[game_menu], 350, gray)     # End Turn ; 0x444752-0x44475d
end
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x444762-0x444765
```
