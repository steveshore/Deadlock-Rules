# 0x44279a MainWindowGameScreenSetUpAtPlayStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44279a |
| Name | MainWindowGameScreenSetUpAtPlayStart |
| Range | 0x44279a-0x4428d6 316 sha256:93bf0ebc0c16077fe63c4daabc2dbc55626213ef6f97acb4322e22849b60f620 |
| System | 13 |
| File | 13_interface/0x44279a_MainWindowGameScreenSetUpAtPlayStart.md |
| Status | written |
| Build order | 14 |
| Tracker | 1419;175 |
| Rules | UI U3.2; UI U9.5 + F23.2 |
| Arguments | cdecl; none |
| Returns | none (eax as the last call or the loop left it; neither caller reads it) |
| Reads | 0x4dd8c4:u32 main window; 0x4dd8d0:u32 game menu (menu 100); 0x4dd8cc:u32 map-area window handle (read back after 0x442586); 0x4dd8c8:u32 toolbar window handle (read back after 0x442586); 0x4dd920:u32 local player; 0x4ed512:i16 player records (0x4ed50c, 0x25e bytes each) + 6 home territory, indexed by the local player; 0x478014:i32 selected territory number (read back); 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number): territory + 0x7e (u8 cell count, not 0 when in use), + 0x20 (i8 owner), + 0x80 (ptr cell list entry 0, the first world cell: its bytes + 0 column and + 1 row read as i8); 0x47fb68:i16 territory count; 0x4a16c8:ptr text 'Out of Memory Error' (message box title); 0x4a16cc:ptr text 'There is not enough memory to run the game. Try playing Deadlock in a lower screen resolution or on a smaller map.' (message box text); 0x481adc:ptr frame record 0 of the 64 x 64 frame table of sprite group 014 (the message box picture, passed on) |
| Writes | 0x478014:i32 selected territory number (the home territory; when that is 0 or -1, the first territory in use); 0x4dd918:u32 quit flag (1 when the picture buffer or a child window cannot be had); through 0x43532a the view origin, the selected territory and the territory flags + 0x1c; through 0x442586 the window handles 0x4dd8cc and 0x4dd8c8; through 0x44af6c the picture buffer 0x480a70 |
| Random | none |
| Calls | 0x465a07; 0x44af6c SettlementPictureBufferAllocate; 0x442586 MainWindowChildWindowsCreate; 0x44267d WorldOrSettlementViewToolbarAndSpriteSetLoad; 0x43532a WorldMapViewCenterOnTerritoryAtCell; 0x45a5fc MessageBoxShow |
| Called by | 0x438579 SavedGameFileRead; 0x442dd1 MainRoutineAndTurnLoop |
| Data | dialogs.json; strings.json#tables.string_pointers; menus_keys.json |
| Tests |  |

## What it does

When play begins, puts the game menu bar on the main window (SetMenu), takes the settlement picture buffer (0x44af6c), makes the map-area and toolbar child windows (0x442586) and loads the toolbar and sprite set of the view (0x44267d); then it writes the local player's home territory (player + 6) into the selected territory 0x478014 and centers the world view on that territory's first cell (0x43532a), or, when the home territory is 0 or -1, selects the first territory in use (cell count + 0x7e not 0) whoever owns it and centers on the first territory in use that the local player owns (none: nothing is centered). If the picture buffer or either child window cannot be had, it shows the 'Out of Memory Error' box (OK only) and sets the quit flag 0x4dd918, and nothing after that step is done.

## How it is used

New game: the main routine 0x442dd1 at 0x4430f3, after the new-game setup 0x441680 and the territory refresh 0x441fd2(0) when the quit flag is 0, just before the turn number is set to 1. Loaded game: SavedGameFileRead 0x438579 at 0x43877d, only when the loaded world settings differ from those in memory (the old game has been closed by 0x440fac, which takes the menu bar and the child windows away, and the world picture remade) and the quit flag is 0, after the Terrain Color palette 0x43965c. Both callers test the quit flag next (0x443103, 0x438795). Both run after GameVariablesReset 0x44195c has set the view 0x47fa9c to 0 (world), and no save block reads the view back, so 0x43532a always centers here. Draw order: no draw of its own and none on the failure paths; by direct call the only draws come through WorldMapViewCenterOnTerritoryAtCell 0x43532a when a territory is centered: its SelectedTerritorySet 0x435117 always redraws (second argument 1) through MapAreaRedraw 0x425168, and in the isometric world view (0x47faf4 not 0) that runs WorldMapViewIsometricDraw 0x432dfc, which on every fourth run of diamonds calls SoundTick 0x44e7fa and its music tick MusicNextTrackPickAndStart 0x44f5a3, at most one first-generator draw per call: the wait draw at 0x44f62f when a race track has ended, or one track draw (0x44f662 title, 0x44f66f race, 0x44f6a8 combat) when a track starts, so draws come only when a track ends during the drawing; in the top-down world view nothing draws; SetMenu, 0x44af6c, 0x442586, 0x44267d and 0x45a5fc make no draw by direct call (the map-area window's WM_SIZE during 0x442586 runs MapAreaWindowSizeChanged 0x4256bd, whose map relayout 0x4253ce in the world view can make the same music-tick draws, as its file says).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                                ; 0x44279a-0x44279d
ptr selected_territory_address = 0x478014     # ebx holds the address of i32[0x478014] selected_territory for the whole routine ; 0x44279e
SetMenu 0x465a07(u32[0x4dd8c4] main_window, u32[0x4dd8d0] game_menu)     # puts menu 100 on the main window; Windows function, stdcall, arguments pushed last to first; the result is not used ; 0x4427a3-0x4427af
if SettlementPictureBufferAllocate 0x44af6c() == 0, go to no_picture_buffer     # 0: neither picture buffer could be had ; 0x4427b4-0x4427bb
MainWindowChildWindowsCreate 0x442586()     # the map area (handle 0x4dd8cc) and the toolbar (handle 0x4dd8c8) ; 0x4427c1
if u32[0x4dd8cc] map_area_window == 0, go to no_child_window   ; 0x4427c6-0x4427cd
if u32[0x4dd8c8] toolbar_window == 0, go to no_child_window    ; 0x4427d3-0x4427da
WorldOrSettlementViewToolbarAndSpriteSetLoad 0x44267d()        ; 0x4427e0
i32 home_territory = sx16(i16[0x4ed512 + u32[0x4dd920] local_player * 0x25e])     # player record (0x4ed50c, 0x25e bytes each) + 6 home territory; the index is local player x 0x12f (signed, lower 32 bits kept), then x 2 ; 0x4427e5-0x4427ef
i32[0x478014] selected_territory = home_territory     # written directly, not through SelectedTerritorySet 0x435117 ; 0x4427f7
if i32[0x478014] selected_territory != 0 and i32[0x478014] selected_territory != -1 ; 0x4427f9-0x442801
    ptr home_record = 0x4f241e + i32[0x478014] * 0x6ce     # territory record; signed, lower 32 bits kept ; 0x442803-0x442809
    ptr home_first_cell = u32[home_record + 0x80]     # cell list entry 0: + 0 column, + 1 row ; 0x44280f
    WorldMapViewCenterOnTerritoryAtCell 0x43532a(sx8(i8[home_first_cell + 0]), sx8(i8[home_first_cell + 1]))     # (column, row); stdcall ret 8; the row is read and pushed first ; 0x442815-0x442824
    frame pop ebx; pop ebp; ret                                 ; 0x442829-0x44282b
end
# no home territory: the first territory in use becomes the selected one, and the view centers on the first one the local player owns
i32 territory_number = 1                                        ; 0x44282c-0x442831
while territory_number <= sx16(i16[0x47fb68]) territory_count (signed)     # tested before each pass; the jmp at 0x442831 enters at the test ; 0x44287a-0x442883
    ptr territory = 0x4f241e + territory_number * 0x6ce     # signed, lower 32 bits kept ; 0x442833-0x442839
    if u8[territory + 0x7e] cell_count != 0     # the territory is in use ; 0x44283f-0x442843
        if i32[0x478014] selected_territory == 0 or i32[0x478014] selected_territory == -1 ; 0x442845-0x44284d
            i32[0x478014] selected_territory = territory_number     # whoever owns it ; 0x44284f
        end
        if sx8(i8[territory + 0x20]) owner == u32[0x4dd920] local_player ; 0x442851-0x44285b
            ptr first_cell = u32[territory + 0x80]     # cell list entry 0 ; 0x44285d
            WorldMapViewCenterOnTerritoryAtCell 0x43532a(sx8(i8[first_cell + 0]), sx8(i8[first_cell + 1]))     # (column, row); the row is read and pushed first ; 0x442863-0x442872
            go to leave                                         ; 0x442877
        end
    end
    territory_number = territory_number + 1                     ; 0x442879
end
frame pop ebx; pop ebp; ret     # the local player owns no territory in use: nothing is centered ; 0x442885-0x442887
# the two failures below lie after the last return of the main path in the code, so they keep their labels
no_child_window: MessageBoxShow 0x45a5fc(u32[0x4a16c8] "Out of Memory Error", u32[0x4a16cc] "There is not enough memory to run the game. ...", 4, 0, 0x481adc)     # title, text, buttons 4 (OK, template 10402), no advice, picture frame record 0 of sprite group 014; the answer is not used ; 0x442888-0x44289d
u32[0x4dd918] quit_flag = 1                                     ; 0x4428a2
frame pop ebx; pop ebp; ret                                     ; 0x4428ac-0x4428ae
no_picture_buffer: MessageBoxShow 0x45a5fc(u32[0x4a16c8] "Out of Memory Error", u32[0x4a16cc] "There is not enough memory to run the game. ...", 4, 0, 0x481adc)     # the same box ; 0x4428af-0x4428c4
u32[0x4dd918] quit_flag = 1                                     ; 0x4428c9
leave: frame pop ebx; pop ebp; ret                              ; 0x4428d3-0x4428d5
```
