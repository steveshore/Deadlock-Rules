# 0x438579 SavedGameFileRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x438579 |
| Name | SavedGameFileRead |
| Range | 0x438579-0x4387fc 643 sha256:b7130a615e0ab078415d872d2c1f61516cc4c04b6023b6704764be7e40c8a255 |
| System | 16 |
| File | 16_files/0x438579_SavedGameFileRead.md |
| Status | written |
| Build order | 22 |
| Tracker | 1207 |
| Rules | F33.16; F23.4; UI U1.2; Formulas 30 + F25.4 |
| Arguments | stdcall ret 8; name:ptr@[ebp+8] (path of the save file); restore_local_player:u32@[ebp+0xc] (1 from Load Game 0x4387fc, 0 from the network rejoin load 0x410565; passed to GameVariablesReset, the header reader and the block 12 reader) |
| Returns | i32@eax 1 when the game was loaded; 0 when the file could not be opened, is not a saved game, a block failed to read, or the quit flag 0x4dd918 is set after the reading |
| Reads | 0x47fb60-0x47fb74:u8 world settings, 0x14 bytes (copied to the stack before the load and compared with it after); 0x47fb64:u32 world seed 2; 0x47fb4c:u32 City Centers to win; 0x47fb78:u32 Auto End timer on; 0x47fb7c:u32 Auto End seconds; 0x4a17f8:u32 pointer to the text "Could not open file %s."; 0x4a17fc:u32 pointer to the text "Load Game Error"; 0x4a1800:u32 pointer to the text "%s is not a valid saved game.  Unable to load game."; 0x4a1804:u32 pointer to the text "Load Game Error"; 0x4a1808:u32 pointer to the text "%s is corrupt.  Unable to load game."; 0x4a180c:u32 pointer to the text "Load Game Error"; 0x481adc:ptr frame record 0 of the 64 x 64 frame table of sprite group 014 (the message box picture, passed on); 0x4d2d10:u32 progress box window (dialog 9850); 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; 0x4dd918:u32 quit flag |
| Writes | 0x47fb60-0x47fb74:u8 world settings, 0x14 bytes (set to 0 when the quit flag is set after the world picture was made again); 0x47a718:u32 orders restart flag (1); 0x47faa0:u32 game running (1); 0x4a75cc:u32 movie repeat count (0, before the world picture); 0x4d2d10:u32 progress box window (dialog 9850, while the world picture is made); 0x4dd918:u32 quit flag (1 when a block fails to read); 0x57e870:u32 City Center victory target (set from 0x47fb4c) |
| Random | none |
| Calls | 0x45f2dc; 0x46582d; 0x465a85; 0x45a5fc MessageBoxShow; 0x43746c SaveFileIdentifierBlockRead; 0x46590b; 0x44195c GameVariablesReset; 0x4371aa MessageLogClear; 0x44265d ModelessDialogClose; 0x4375a8 SaveFileGameHeaderBlockRead; 0x4376a8 SaveFileWorldSeedsBlockRead; 0x4376ed SaveFilePlayerRecordsBlockRead; 0x437742 SaveFileRaceTableBlockRead; 0x4377ca SaveFileTechnologiesBlockRead; 0x4378f0 SaveFileMessageLogBlockRead; 0x4379f5 SaveFileWorldCellsBlockRead; 0x437b3c SaveFileBuildingsBlockRead; 0x437d05 SaveFileUnitsBlockRead; 0x437ea3 SaveFileTerritoriesBlockRead; 0x43817a SaveFileComputerPlayersBlockRead; 0x448525 SkirineenDealLogClear; 0x42b445 SkirineenVisitCheckAndSchedule; 0x438340 BuildingAndUnitListsRebuildAfterLoad; 0x45f480; 0x440fac GameCloseAndResourcesFree; 0x43be88 SpriteSetGlobalAndFontsLoad; 0x465abb; 0x4636cc SecondGeneratorSetSeed; 0x43f115 WorldPictureMake; 0x4659c5; 0x43965c WorldTerrainColorPaletteLoad; 0x44279a MainWindowGameScreenSetUpAtPlayStart; 0x45f34c; 0x4120a4 ComputerPlayerPersonalitySetup; 0x441fd2 TerritoriesRefreshAtEndOfTurn; 0x4360f7 TurnCountdownStart; 0x4361eb LastPlayerCountdownStartWhenDue |
| Called by | 0x410565 NetworkLoadSavedGameAndClaimColony; 0x4387fc LoadGameCommand |
| Data | none |
| Tests |  |

## What it does

Loads a saved game (UI .192186, Appendix .498032): copies the world settings, opens the file (Could not open box on failure), checks the id block (not a valid saved game box on failure), resets the game state, reads blocks 2 to 12 in file order (on the first failure it sets the quit flag and shows the corrupt box), then clears the deal log, sets the black market's next-visit turn and rebuilds the building and unit lists. When the loaded world settings differ from the copy it closes the old game and makes the world picture again behind progress box 9850 with the second generator seeded from world seed 2, then loads the Terrain Color palette and sets up the view, or clears the settings when the quit flag is set; unless quitting it sets up every slot's computer colony again, refreshes the territories with 1, sets the City Center target from the setup option, sets the orders restart and game running flags, starts the Auto End countdown when on and checks the Last Player countdown, and returns 1.

## How it is used

It draws no random number itself. Draws of its callees, in order: GameVariablesReset (second generator x1 @0x441965), SkirineenVisitCheckAndSchedule(1) (first generator x1 @0x42b4e0, the next-visit turn), then only when the settings differ the world picture 0x43f115 after the seed is set from world seed 2, then 0x4120a4 for slots 0 to 6 (the computer colonies' setups, F33.16); callees whose draws their own files give (0x4371aa, 0x44265d, the save file's block readers, of which only SaveFileComputerPlayersBlockRead 0x43817a draws (first generator, 0x438263), 0x438340, 0x440fac, 0x43be88, 0x44279a) are not counted.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x64; push ebx; push esi; push edi ; 0x438579-0x438581
u32 restore_local_player = argument 2     # 1 from Load Game 0x4387fc, 0 from the network rejoin load 0x410565 ; 0x438582
ptr name = argument 1     # the file path                     ; 0x438585
# u8 settings_copy[0x14] = local_0x64 (ebp-0x64 to ebp-0x50); u8 text[0x50] = local_0x50 (ebp-0x50 to ebp)
call 0x45f2dc(address of settings_copy, 0x47fb60, 0x14)     # memcpy: copy of the world settings 0x47fb60-0x47fb74; cdecl ; 0x438588-0x438598
# CreateFileA(name, GENERIC_READ 0x80000000, no sharing 0, no security 0, OPEN_EXISTING 3, FILE_FLAG_SEQUENTIAL_SCAN 0x8000000, no template 0); arguments pushed last to first
u32 file = CreateFileA 0x46582d(name, 0x80000000, 0, 0, 3, 0x8000000, 0) ; 0x43859b-0x4385b3
if file == -1     # INVALID_HANDLE_VALUE                       ; 0x4385b5-0x4385b8
    wsprintfA 0x465a85(address of text, u32[0x4a17f8], name)     # "Could not open file %s."; cdecl; the 0x50-byte text buffer is not checked ; 0x4385ba-0x4385ca
    MessageBoxShow 0x45a5fc(u32[0x4a17fc], address of text, 4, 0, 0x481adc)     # message box "Load Game Error", style 4 (OK) ; 0x4385cd-0x4385e0
    return 0                                                  ; 0x4385e5-0x4385e7
end
if SaveFileIdentifierBlockRead 0x43746c(file) == 0     # id block reader: copyright line and version check ; 0x4385ec-0x4385f4
    wsprintfA 0x465a85(address of text, u32[0x4a1800], name)     # "%s is not a valid saved game.  Unable to load game." ; 0x4385f6-0x438606
    MessageBoxShow 0x45a5fc(u32[0x4a1804], address of text, 4, 0, 0x481adc)     # "Load Game Error", OK ; 0x438609-0x43861c
    CloseHandle 0x46590b(file)                                ; 0x438621-0x438622
    return 0                                                  ; 0x438627-0x438629
end
GameVariablesReset 0x44195c(restore_local_player)     # also clears the loaded-game flag 0x47fa7c ; 0x43862e-0x43862f
MessageLogClear 0x4371aa()     # clears the message log ; 0x438634
ModelessDialogClose 0x44265d()     # closes the modeless box 0x4dd908 ; 0x438639
# each block reader returns 0 on a failed read; the first 0 stops the chain and goes to corrupt
if SaveFileGameHeaderBlockRead 0x4375a8(file, restore_local_player) == 0, go to corrupt     # block 2 ; 0x43863e-0x438647
if SaveFileWorldSeedsBlockRead 0x4376a8(file) == 0, go to corrupt     # block 3 ; 0x438649-0x438651
if SaveFilePlayerRecordsBlockRead 0x4376ed(file) == 0, go to corrupt     # block 4 ; 0x438653-0x43865b
if SaveFileRaceTableBlockRead 0x437742(file) == 0, go to corrupt     # block 5 ; 0x43865d-0x438665
if SaveFileTechnologiesBlockRead 0x4377ca(file) == 0, go to corrupt     # block 6 ; 0x438667-0x43866f
if SaveFileMessageLogBlockRead 0x4378f0(file) == 0, go to corrupt     # block 7, message log ; 0x438671-0x438679
if SaveFileWorldCellsBlockRead 0x4379f5(file) == 0, go to corrupt     # block 8 ; 0x43867b-0x438683
if SaveFileBuildingsBlockRead 0x437b3c(file) == 0, go to corrupt     # block 9, buildings ; 0x438685-0x43868d
if SaveFileUnitsBlockRead 0x437d05(file) == 0, go to corrupt     # block 10, units ; 0x43868f-0x438697
if SaveFileTerritoriesBlockRead 0x437ea3(file) == 0, go to corrupt     # block 11, territories ; 0x438699-0x4386a1
if SaveFileComputerPlayersBlockRead 0x43817a(file, restore_local_player) == 0     # block 12, computer players ; 0x4386a3-0x4386ac
    corrupt: u32[0x4dd918] quit_flag = 1                      ; 0x4386ae
    wsprintfA 0x465a85(address of text, u32[0x4a1808], name)     # "%s is corrupt.  Unable to load game." ; 0x4386b8-0x4386c8
    MessageBoxShow 0x45a5fc(u32[0x4a180c], address of text, 4, 0, 0x481adc)     # "Load Game Error", OK ; 0x4386cb-0x4386de
    CloseHandle 0x46590b(file)                                ; 0x4386e3-0x4386e4
    return 0     # the game state is already reset and partly overwritten ; 0x4386e9-0x4386eb
end
CloseHandle 0x46590b(file)                                    ; 0x4386f0-0x4386f1
SkirineenDealLogClear 0x448525()                              ; 0x4386f6
SkirineenVisitCheckAndSchedule 0x42b445(1)     # 1 = only set the next-visit turn ; 0x4386fb-0x4386fd
BuildingAndUnitListsRebuildAfterLoad 0x438340()     # rebuilds the building and unit lists after the load ; 0x438702
if call 0x45f480(0x47fb60, address of settings_copy, 0x14) != 0     # memcmp: the loaded world settings differ; cdecl ; 0x438707-0x43871c
    GameCloseAndResourcesFree 0x440fac(0)     # closes the old game ; 0x43871e-0x438720
    SpriteSetGlobalAndFontsLoad 0x43be88() ; 0x438725
    # CreateDialogParamA(program handle, dialog 0x267a = 9850, owner main window, procedure 0x457b5c, 0); arguments pushed last to first
    u32[0x4d2d10] progress_box_window = CreateDialogParamA 0x465abb(u32[0x4dd8bc] program_handle, 0x267a, u32[0x4dd8c4] main_window, 0x457b5c, 0) ; 0x43872a-0x438747
    u32[0x4a75cc] movie_repeat_count = 0                      ; 0x43874c-0x43874e
    SecondGeneratorSetSeed 0x4636cc(u32[0x47fb64] world_seed_2)     # cdecl, pop ecx removes the argument ; 0x438753-0x43875e
    WorldPictureMake 0x43f115()     # makes the world picture again ; 0x43875f
    DestroyWindow 0x4659c5(u32[0x4d2d10] progress_box_window) ; 0x438764-0x43876a
    if u32[0x4dd918] quit_flag == 0                           ; 0x43876f-0x438776
        WorldTerrainColorPaletteLoad 0x43965c()               ; 0x438778
        MainWindowGameScreenSetUpAtPlayStart 0x44279a()     # view and menu set-up ; 0x43877d-0x438782
    else
        call 0x45f34c(0x47fb60, 0, 0x14)     # memset: clears the world settings 0x47fb60-0x47fb74; cdecl ; 0x438784-0x438792
    end
end
if u32[0x4dd918] quit_flag != 0                               ; 0x438795-0x43879c
    return 0                                                  ; 0x4387f1
end
i32 slot = 0                                                  ; 0x43879e
while slot < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4387a7-0x4387aa
    call 0x4120a4(slot)     # sets up the slot's computer colony again (F33.16) ; 0x4387a0-0x4387a1
    slot = slot + 1                                           ; 0x4387a6
end
TerritoriesRefreshAtEndOfTurn 0x441fd2(1)     # 1 = loading a save ; 0x4387ac-0x4387ae
u32[0x57e870] city_center_victory_target = u32[0x47fb4c] city_centers_to_win ; 0x4387b3-0x4387b8
u32[0x47a718] orders_restart_flag = 1                         ; 0x4387bd
u32[0x47faa0] game_running = 1                                ; 0x4387c7
if u32[0x47fb78] auto_end_timer_on != 0                       ; 0x4387d1-0x4387d8
    TurnCountdownStart 0x4360f7(u32[0x47fb7c] auto_end_seconds) ; 0x4387da-0x4387e0
end
LastPlayerCountdownStartWhenDue 0x4361eb()                    ; 0x4387e5
return 1                                                      ; 0x4387ea-0x4387ef
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x4387f3-0x4387f9
```
