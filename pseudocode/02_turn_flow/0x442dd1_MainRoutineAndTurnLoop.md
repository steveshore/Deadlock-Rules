# 0x442dd1 MainRoutineAndTurnLoop
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x442dd1 |
| Name | MainRoutineAndTurnLoop |
| Range | 0x442dd1-0x44346b 1690 + 0x440808-0x44084c 68 + 0x465bbf-0x465be4 37 sha256:0b52e46a06c35d39c25e5932d7bfb92afd8c59ee4d4a6fcd3a0a6a1b74ec4aba |
| System | 2 |
| File | 02_turn_flow/0x442dd1_MainRoutineAndTurnLoop.md |
| Status | written |
| Build order | 31 |
| Tracker | 1432 |
| Rules | Formulas 23; F23.2 |
| Arguments | stdcall ret 0x10; program_handle:u32@[ebp+8]; previous_handle:u32@[ebp+0xc]; command_line:ptr@[ebp+0x10]; show_code:u32@[ebp+0x14] |
| Returns | i32@eax 0 after a normal exit or when another Deadlock window exists; -1 window classes not registered; -2 screen set-up failed; -3 main window not created; -4 introduction failed |
| Reads | 0x4dd918:u32 quit flag; 0x4dd91c:u32 exit flag; 0x4ed500:u32 turn number; 0x47fa7c:u32 loaded-game flag; 0x4b4cac:u32 MPLAYER mode; 0x47fabc:u32 TEN mode; 0x47fab0:u32 connection kind (-1 no network); 0x47fa70:u32 hard-disk copy found; 0x479338:u32 version limits routine; 0x4dd8c4:u32 main window; 0x4dd8cc:u32 background window; 0x47fc80:u32 Ctl3dRegister address; 0x47fc84:u32 Ctl3dAutoSubclass address; 0x47fc90:u32 BWCCRegister address; 0x47fc98:u32 ChangeDisplaySettingsA address; 0x4a16a8:u32 pointer to the text Possible display problems; 0x4a16ac:u32 pointer to the 256-color warning text; 0x4a16f4:u32 pointer to the CD not found text; 0x4a16f8:u32 pointer to the text Deadlock Demo; 0x4a1710:u32 pointer to the text Deadlock CD-ROM Not Found; 0x47fcf4-0x47ff72 library names, mode 16-bit values, start-up step names and turn step labels; 0x57ce7105: not an address, a relocation entry at 0x440812 left over from the code the GOG patch replaced (inside the instruction at 0x440811; the program always loads at 0x400000, so it is never applied) |
| Writes | 0x4dd8bc:u32 program handle; 0x4b4cac:u32 MPLAYER mode; 0x47fabc:u32 TEN mode; 0x47fac0:u32 PLAYONTEN mode; 0x47d51c:u32 tiled dialog backgrounds; 0x47fc98:u32 ChangeDisplaySettingsA address; 0x57ce05-0x57ce99 display settings record (Windows DEVMODE): 0x57ce29:u16 record size, 0x57ce2d:u32 fields set, 0x57ce6d:u32 bits per pixel, 0x57ce71:u32 width, 0x57ce75:u32 height; 0x4ed500:u32 turn number; 0x47faa0:u32 game running; 0x4bf68c:u32 orders phase; 0x4dd91c:u32 exit flag |
| Random | none |
| Calls | indirect@0x440845; 0x465995; 0x465a43; 0x4300e0 DebugLogCreate; 0x430477 SystemInformationDebugLogWrite; 0x45f514; 0x4409db ControlAndDrawingLibrariesLoad; indirect@0x442ecc; indirect@0x442ed5; 0x41f2dd MemoryAllocationTableFreeAll; 0x446b24 MainRoutineStartUpStepEmpty; 0x4408e1 MainWindowClassesRegister; 0x440c75 ScreenSizeReadAndLibrariesLoad; 0x465b81; 0x4406b8 FirstGeneratorSetSeed; 0x440ce2 MainWindowCreate; 0x430140 DebugLogLineWrite; 0x46597d; 0x465b4b; 0x45a5fc MessageBoxShow; 0x465a7f; 0x440730 GameCdFolderFind; 0x465aaf; 0x440f71 SalesPitchDialogRun; 0x43be88 SpriteSetGlobalAndFontsLoad; 0x43cb4e StartupIntroductionAndSettingsFileLoad; 0x454694 VideoSmackerLibraryFree; 0x45458f VideoSmackerLibraryLoad; 0x44e1db SoundDriverLibraryLoadAndStart; 0x4657a0; 0x4636cc SecondGeneratorSetSeed; 0x442c84 MemoryAvailableCheckAndSmallSpritesApply; 0x43b318 HelpTreeInitialize; 0x44f579 MusicTitleModeStart; 0x44195c GameVariablesReset; 0x43de1c SetupStateMachineRun; 0x441680 NewGamePlayersAndWorldSetup; 0x441fd2 TerritoriesRefreshAtEndOfTurn; 0x44279a MainWindowGameScreenSetUpAtPlayStart; 0x43018d DebugLogGameSettingsWrite; 0x4530cc VictoryStateReset; 0x41f02c SetupWorkingRaceTableBuild; 0x44dfdc TechnologyTableReset; 0x453109 VictoryTerritoryAndCityCenterCount; 0x43fef6 AllTerritoriesMoraleUpdate; 0x441d36 SeenLevelsOfAllTerritoriesRefresh; 0x4253ce MapAreaLayOutAgainAndRedraw; 0x465a13; 0x465947; 0x465a67; 0x43ba6c SpriteSetSettlementPhaseLoad; 0x42b357 ComputerPlayerMessageQueueClear; 0x4371aa MessageLogClear; 0x44f52c MusicRaceModeStart; 0x4333a0 HumanPlayersCount; 0x446d6c NetworkPlayEndForLastHuman; 0x430296 StepLabelDoNothing; 0x448774 RandomEventTurnStep; 0x44269b StartOfTurnMessagesPost; 0x4424e5 NetworkSynchronizationWait; 0x443536 ShipmentLogMessagesPost; 0x43727e EventLogSortAndCurrentEventsDialogOpen; 0x442b65 ResearchAutomaticChoice; 0x442929 HomeTerritoryLostSurrenderPrompt; 0x4428d6 HomeTerritoryForgetWhenOwnedByOthers; 0x440456 AllTerritoriesBarsRefresh; 0x44267d WorldOrSettlementViewToolbarAndSpriteSetLoad; 0x44275c TutorialStepSetForTurn; 0x4362ca AllPlayersOrdersGive; 0x442da8 TerritorySquaresBuildingTypeAndRaceRefreshAll; 0x43846e SavedGameFileWrite; 0x4155a0 ComputerPlayerReactionFlagsClear; 0x44265d ModelessDialogClose; 0x45417a MovieAndAdvisorClipWindowsClose; 0x442c6b UnitAndBuildingOrderListsBuild; 0x451365 MissionPassResultsApply; 0x4404a9 EconomyStepOfTurn; 0x42fbd6 EndOfTurnBattlesStep; 0x43fa10 UnitUpkeepPay; 0x453338 VictoryCityCenterCheck; 0x43d049 SetupSettingsFileWrite; 0x440fac GameCloseAndResourcesFree; 0x441073 ProgramExitCleanUpAndQuit; indirect@0x465bbf; 0x4658bd; 0x465845 |
| Called by | ptr@0x470044 |
| Data | none |
| Tests |  |

## What it does

This is the program's main routine (the Windows entry routine that the runtime library calls with the program handle, the previous-program handle, the command line and the show-window code). It does everything from start to exit, in four stages (spec F23.2 .197021, Formulas 23):

1. **Program start, once.** If a Deadlock window already exists, it brings that window to the front and returns 0. Otherwise it opens the debug log, reads three words from the start of the command line (`MPLAYER`, `TEN`, `PLAYONTEN`: the online-service modes) and `-p` (plain dialog backgrounds), loads the helper libraries, switches the display to 1,024 x 768 pixels at 32 bits per pixel (code added by the GOG release), registers the window classes, sets up the screen, seeds the first generator with the millisecond clock, creates the main window, warns on a 16-color display, looks for the CD (always the full game in this release), loads sprites, plays the introduction, loads the video and sound libraries and seeds the second generator with the clock time in seconds.
2. **Game set-up, once per game.** It checks memory, sets up help, reloads sprites, starts the introduction music, clears every game record (ResetVariables) and runs the setup screens. If the setup screens are canceled, the program exits. For a new game (not one loaded on the setup screens) it then sets up the players and the world, runs the territory refresh once, sets the menu and the view, and sets the turn number to 1. For a new or loaded game it builds the working race table, resets the technology table (new game only), counts territories and City Centers, updates morale, refreshes what each player sees, draws the world and clears the message lists.
3. **The turn loop, once per turn until the quit flag is set.** Start-of-turn steps (developer labels "0.1" to "0.8"), then orders ("1" to "9"), then the resolve steps ("10" to "23"), then the turn number goes up by 1. The order of the calls is the order in which the game's rules run, so it must be kept exactly. The quit flag is tested at five places inside one turn; where it is set, the rest of that turn's steps are skipped, but the turn number still goes up by 1 before the loop ends.
4. **After a game.** It saves the preferences file, closes the game, and goes back to stage 2 for another game, unless the exit flag is set. In the `MPLAYER` and `TEN` modes the exit flag is always set here, so the program exits after one game.

The GOG release's added code (0x440808-0x44084c and 0x465bbf-0x465be4) works only because the program always loads at its preferred address 0x400000 (the exe allows no other): the relocation table still lists the replaced code's entries, five of which (0x4407ff, 0x440812, 0x440837, 0x440845, 0x442ec5) fall inside the new instructions, and the new absolute addresses (0x57ce05 and its fields, 0x47fc98) have no entries.

The step labels are passed to a routine that does nothing (0x430296); they are kept in the pseudocode because the spec and the tracker name the steps by them. The labels do not run in number order: "6" (shipping messages) is a start-of-turn step, "10" (make the order lists again) runs after "14", and there is no "3".

Return values: 0 after a normal exit, or when another Deadlock window was found; -1 when the window classes cannot be registered; -2 when the screen set-up fails; -3 when the main window cannot be created; -4 when the introduction routine reports a failure.

## How it is used

The runtime library's start-up code calls it once (its address is stored at 0x470044). Nothing else calls it.

For the new version, stage 3 is the part that matters most: it is the list of what happens in a turn, and in what order. Stages 1, 2 and 4 show the order in which the two random generators are seeded (first generator: the millisecond clock at program start, 0x442f16; second generator: the clock time in seconds at program start, 0x443050, and again inside the new-game set-up 0x441680), and which steps a game loaded on the setup screens skips.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8 (two local 32-bit numbers); push ebx, esi, edi ; 0x442dd1-0x442dd9
# Arguments (stdcall, 16 bytes): program_handle [ebp + 8], previous_handle [ebp + 0xc], command_line [ebp + 0x10], show_code [ebp + 0x14]
ptr text_block = 0x47fcf4         # ebx: start of the block of library names, mode 16-bit values and step labels; every "label" below is text_block + offset ; 0x442dda
ptr quit_flag_address = 0x4dd918  # esi: u32[0x4dd918] quit_flag, 1 = leave the turn loop ; 0x442ddf
ptr turn_address = 0x4ed500       # edi: u32[0x4ed500] turn_number ; 0x442de4
u32[0x4dd8bc] program_handle_copy = u32[ebp + 8] ; 0x442de9-0x442dec

# ---- Stage 1: program start ----
u32 existing_window = FindWindowA 0x465995("XenoMainWnd" 0x47fa27, 0)    # class name, no window name ; 0x442df1-0x442dfd
if existing_window != 0                                         ; 0x442e00-0x442e02
    SetForegroundWindow 0x465a43(existing_window)                        ; 0x442e04-0x442e07
    return 0                      # jumps to the frame exit     ; 0x442e0c-0x442e0e
end
DebugLogCreate 0x4300e0()                   # open the debug log DEBUG.TXT and write the version line ; 0x442e13
SystemInformationDebugLogWrite 0x430477()                   # write display and memory facts to the debug log ; 0x442e18
# 0x45f514(text_a, text_b, count) compares the first count characters of two texts and returns 0 when they are equal (cdecl)
if 0x45f514(command_line, "MPLAYER" text_block + 0x161, 7) == 0 ; 0x442e1d-0x442e33
    u32[0x4b4cac] mplayer_mode = 1                              ; 0x442e35-0x442e3f
else
    u32[0x4b4cac] = 0                                           ; 0x442e41-0x442e43
end
u32[0x47fabc] ten_mode = 1 if 0x45f514(command_line, "TEN" text_block + 0x169, 3) == 0, else 0 ; 0x442e48-0x442e64
u32[0x47fac0] play_on_ten_mode = 1 if 0x45f514(command_line, "PLAYONTEN" text_block + 0x16d, 9) == 0, else 0 ; 0x442e69-0x442e85
# u32[0x47d51c] tiled_backgrounds is 1 in the program file; it is cleared in either online mode, or when the command line starts with "-p"
if u32[0x4b4cac] != 0 or u32[0x47fabc] != 0                     ; 0x442e8a-0x442e9a
    u32[0x47d51c] tiled_backgrounds = 0                         ; 0x442eb4-0x442eb6
else
    if 0x45f514(command_line, "-p" text_block + 0x177, 2) == 0, then also u32[0x47d51c] = 0 at 0x442eb4 ; 0x442e9c-0x442eb2
end
ControlAndDrawingLibrariesLoad 0x4409db()                   # load CTL3D32.DLL, BWCC32.DLL and WING32.DLL and store their function addresses ; 0x442ebb
# The GOG release's added code: a jump out to 0x465bbf, on to 0x440808, and back to 0x442ec9
push program_handle; jump to 0x465bbf (the byte after the jump, 0x442ec8, is a filler that never runs) ; 0x442ec0-0x442ec3
call u32[0x47fc90](program_handle)          # BWCC32.DLL BWCCRegister (indirect@0x465bbf) ; 0x465bbf
u32 user32 = GetModuleHandleA 0x4658bd("USER32" 0x47fe4d)                ; 0x465bc5-0x465bca
u32[0x47fc98] change_display_settings = GetProcAddress 0x465845(user32, "ChangeDisplaySettingsA" 0x47fe36) ; 0x465bcf-0x465bda
jump to 0x440808                                                ; 0x465bdf
# display settings record at 0x57ce05 (the Windows DEVMODE record, 148 bytes)
u16[0x57ce29] record_size = 0x94  # record + 0x24: 148           ; 0x440808
u32[0x57ce71] width = 0x400       # record + 0x6c: 1,024 pixels  ; 0x440811
u32[0x57ce75] height = 0x300      # record + 0x70: 768 pixels    ; 0x44081b
u32[0x57ce6d] bits_per_pixel = 0x20         # record + 0x68: 32  ; 0x440825
u32[0x57ce2d] fields_set = 0x1c0000         # record + 0x28: bits per pixel, width and height are given ; 0x44082f
call u32[0x47fc98](0x57ce05, 4)   # ChangeDisplaySettingsA(record, 4 = full screen, not saved); the result is not used (indirect@0x440845) ; 0x440839-0x440845
jump back to 0x442ec9                                           ; 0x440847
call u32[0x47fc80](program_handle)          # CTL3D32.DLL Ctl3dRegister (indirect@0x442ecc) ; 0x442ec9-0x442ecc
call u32[0x47fc84](program_handle)          # CTL3D32.DLL Ctl3dAutoSubclass (indirect@0x442ed5) ; 0x442ed2-0x442ed5
MemoryAllocationTableFreeAll 0x41f2dd()                   # free loaded resources ; 0x442edb
MainRoutineStartUpStepEmpty 0x446b24()                   # empty routine ; 0x442ee0
if u32[ebp + 0xc] previous_handle == 0                          ; 0x442ee5-0x442ee9
    if 0x4408e1(program_handle) == 0        # register the window classes ; 0x442eeb-0x442ef5
        return -1                                               ; 0x442ef7-0x442efa
    end
end
if trunc16(0x440c75(program_handle)) != 0   # screen measurements and video set-up; only the lower 16 bits of the result are tested ; 0x442eff-0x442f0a
    return -2                                                   ; 0x442f0c-0x442f11
end
u32 milliseconds = timeGetTime 0x465b81()                                ; 0x442f16
FirstGeneratorSetSeed(milliseconds)         # 0x4406b8: first generator seed = milliseconds since Windows started ; 0x442f1b-0x442f1c
if trunc16(0x440ce2(show_code)) != 0        # create the main window, menu and child windows; lower 16 bits tested ; 0x442f21-0x442f2c
    return -3                                                   ; 0x442f2e-0x442f33
end
DebugLogLineWrite 0x430140("GetDeviceCaps" text_block + 0x17a)   # 0x430140 writes a start-up step name to the debug log; no effect on play ; 0x442f38-0x442f3f
u32 screen_context = GetDC 0x46597d(0)     # kept in the local [ebp - 8]  ; 0x442f44-0x442f4b
if GetDeviceCaps 0x465b4b(screen_context, 0x18) == 0x10      # item 24, the number of colors, is 16 ; 0x442f4e-0x442f5b
    MessageBoxShow 0x45a5fc(u32[0x4a16a8], u32[0x4a16ac], 4, 0, 0x481adc)  # message box: title "Possible display problems", text "Deadlock is designed to run with at least 256-colors ...", type 4, picture record 0x481adc; the answer is not used ; 0x442f5d-0x442f72
end
ReleaseDC 0x465a7f(0, screen_context)                                    ; 0x442f77-0x442f7c
find_cd: DebugLogLineWrite 0x430140("FindCD" text_block + 0x188) ; 0x442f81-0x442f88
u32 cd_found = 0x440730()         # look for the game CD; it always sets the full game (u32[0x479338] = 0x42fdf4) ; 0x442f8d
if cd_found == 0 and u32[0x47fa70] hard_disk_copy_found == 0    ; 0x442f92-0x442f9d
    u32 answer = 0x45a5fc(u32[0x4a1710], u32[0x4a16f4], 6, 0, 0x481aec)  # message box: title "Deadlock CD-ROM Not Found", text "The Deadlock CD-ROM is not in your CD-ROM drive. ...", type 6, picture record 0x481aec ; 0x442f9f-0x442fb4
    if answer == 1, go to find_cd # OK: look again              ; 0x442fb9-0x442fba
end
DebugLogLineWrite 0x430140("SalesPitch" text_block + 0x18f) ; 0x442fbc-0x442fc3
if u32[0x479338] version_limits_routine != 0x42fdf4 # not the full game: never true in this release, because 0x440730 has just set it ; 0x442fc8-0x442fd3
    SetWindowTextA 0x465aaf(u32[0x4dd8c4] main_window, u32[0x4a16f8])    # window title "Deadlock Demo" ; 0x442fd5-0x442fe1
    SalesPitchDialogRun 0x440f71(0)              # the Sales Pitch dialog ; 0x442fe6-0x442fe8
end
DebugLogLineWrite 0x430140("PreloadSprites1 " text_block + 0x19a) ; 0x442fed-0x442ff4
SpriteSetGlobalAndFontsLoad 0x43be88()                   # load the sprites every screen uses ; 0x442ff9
DebugLogLineWrite 0x430140("Intro" text_block + 0x1ab) ; 0x442ffe-0x443005
if 0x43cb4e() != 0                # introduction videos                 ; 0x44300a-0x443011
    return -4                                                   ; 0x443013-0x443018
end
DebugLogLineWrite 0x430140("FreeSmacker" text_block + 0x1b1) ; 0x44301d-0x443024
VideoSmackerLibraryFree 0x454694()                   # unload the video library ; 0x443029
DebugLogLineWrite 0x430140("LoadSmacker" text_block + 0x1bd) ; 0x44302e-0x443035
VideoSmackerLibraryLoad 0x45458f()                   # load the video library ; 0x44303a
DebugLogLineWrite 0x430140("LoadWail" text_block + 0x1c9) ; 0x44303f-0x443046
SoundDriverLibraryLoadAndStart 0x44e1db()                   # load the sound library ; 0x44304b
u32 seconds = 0x4657a0(0)         # the runtime library's clock time in seconds (cdecl, one argument) ; 0x443050-0x443057
SecondGeneratorSetSeed(seconds)   # 0x4636cc (cdecl)             ; 0x443058-0x44305e
go to after_game_test             # so the first game starts only if u32[0x4dd91c] exit_flag is still 0 ; 0x44305f

# ---- Stage 2: game set-up ----
new_game: DebugLogLineWrite 0x430140("TestMemory" text_block + 0x1d2) ; 0x443064-0x44306b
MemoryAvailableCheckAndSmallSpritesApply 0x442c84()                   # check the memory available ; 0x443070
DebugLogLineWrite 0x430140("InitHelp" text_block + 0x1dd) ; 0x443075-0x44307c
HelpTreeInitialize 0x43b318()                   # set up help ; 0x443081
DebugLogLineWrite 0x430140("PreloadSprite2" text_block + 0x1e6) ; 0x443086-0x44308d
SpriteSetGlobalAndFontsLoad 0x43be88()                   # load the sprites every screen uses (again) ; 0x443092
DebugLogLineWrite 0x430140("StartIntroMusic" text_block + 0x1f5) ; 0x443097-0x44309e
MusicTitleModeStart 0x44f579()                   # start the introduction music ; 0x4430a3
DebugLogLineWrite 0x430140("ResetVariables" text_block + 0x205) ; 0x4430a8-0x4430af
call 0x44195c(1)                  # clear the game records; clears u32[0x47fa7c] loaded_game_flag; draws the game seed ; 0x4430b4-0x4430b6
DebugLogLineWrite 0x430140("GetGameOptions" text_block + 0x214) ; 0x4430bb-0x4430c2
if 0x43de1c() == 0, go to program_exit      # the setup screens; 0 = the player left them ; 0x4430c7-0x4430ce
if u32[0x47fa7c] loaded_game_flag == 0 and u32[0x4dd918] quit_flag == 0 ; 0x4430d4-0x4430e0
    call 0x441680()               # new game: players, world, starting colonies; sets the turn number to 0 ; 0x4430e2
    if u32[0x4dd918] quit_flag == 0                             ; 0x4430e7-0x4430ea
        call 0x441fd2(0)          # territory refresh, once before turn 1 (F23.4) ; 0x4430ec-0x4430ee
        MainWindowGameScreenSetUpAtPlayStart 0x44279a()           # set the menu and center the view ; 0x4430f3
        u32[0x4ed500] turn_number = 1                           ; 0x4430f8
    end
end
DebugLogGameSettingsWrite 0x43018d()                   # write the game settings to the debug log ; 0x4430fe
if u32[0x4dd918] quit_flag == 0                                 ; 0x443103-0x443106
    call 0x4530cc()               # reset the victory tracking   ; 0x443108
    call 0x41f02c()               # build the working race table from the setup options ; 0x44310d
    if u32[0x47fa7c] loaded_game_flag == 0                      ; 0x443112-0x443119
        call 0x44dfdc()           # reset the technology table (F24.1) ; 0x44311b
    end
    call 0x453109()               # count owned territories and City Centers ; 0x443120
    call 0x43fef6(1)              # morale update, all territories ; 0x443125-0x443127
    call 0x441d36()               # refresh what each player sees (F23.6) ; 0x44312c
    MapAreaLayOutAgainAndRedraw 0x4253ce()               # draw the world map ; 0x443131
    UpdateWindow 0x465a13(u32[0x4dd8cc] background_window)               ; 0x443136-0x44313c
    SetCursor 0x465a67(LoadCursorA 0x465947(0, 0x7f02))       # the hourglass pointer ; 0x443141-0x44314e
    SpriteSetSettlementPhaseLoad 0x43ba6c()               # load the settlement-view sprites ; 0x443153
    SetCursor 0x465a67(LoadCursorA 0x465947(0, 0x7f00))       # the arrow pointer  ; 0x443158-0x443165
    call 0x42b357()               # clear the computer players' message list ; 0x44316a
    MessageLogClear 0x4371aa()               # clear the event-message list ; 0x44316f
    MusicRaceModeStart 0x44f52c()               # music set-up ; 0x443174
end
u32[0x47faa0] game_running = 1                                  ; 0x443179
go to turn_loop_test                                            ; 0x443183

# ---- Stage 3: the turn loop. 0x430296(label) does nothing; the labels are the developers' step names ----
turn_loop: if HumanPlayersCount() == 1 and u32[0x47fab0] connection != -1  # 0x4333a0; connection -1 = not a network game ; 0x443188-0x443197
    call 0x446d6c()               # NetworkPlayEndForLastHuman         ; 0x443199
end
call 0x430296("0.1" text_block + 0x223)                         ; 0x44319e-0x4431a5
call 0x448774()                   # random events (Formulas 14, F15.1) ; 0x4431aa
call 0x430296("0.2" text_block + 0x227)                         ; 0x4431af-0x4431b6
if i32[0x4ed500] turn_number > 1  # signed                      ; 0x4431bb-0x4431be
    call 0x44269b()               # StartOfTurnMessagesPost: battle reports (30), new orders (69) ; 0x4431c0
end
call 0x430296("0.3" text_block + 0x22b)                         ; 0x4431c5-0x4431cc
call 0x4424e5(u32[0x4ed500])      # NetworkSynchronizationWait(turn_number) ; 0x4431d1-0x4431d3
if u32[0x4dd918] quit_flag == 0                                 ; 0x4431d8-0x4431db
    call 0x430296("0.4" text_block + 0x22f)                     ; 0x4431dd-0x4431e4
    SetCursor 0x465a67(LoadCursorA 0x465947(0, 0x7f00))       # the arrow pointer  ; 0x4431e9-0x4431f6
    call 0x430296("6" text_block + 0x233)                       ; 0x4431fb-0x443202
    call 0x443536()               # shipping messages (48) logged during the last resolve ; 0x443207
    call 0x430296("0.5" text_block + 0x235)                     ; 0x44320c-0x443213
    EventLogSortAndCurrentEventsDialogOpen 0x43727e()               # open Current Events (dialog 10150): this turn's event messages ; 0x443218
    call 0x430296("0.6" text_block + 0x239)                     ; 0x44321d-0x443224
    call 0x442b65()               # automatic research choice (F24.2) ; 0x443229
    call 0x430296("0.7" text_block + 0x23d)                     ; 0x44322e-0x443235
    call 0x442929()               # surrender prompt (F25.1)     ; 0x44323a
    call 0x430296("0.8" text_block + 0x241)                     ; 0x44323f-0x443246
    call 0x4428d6()               # forget lost home territories (F25.1) ; 0x44324b
end
if u32[0x4dd918] quit_flag != 0, go to turn_end_no_label        ; 0x443250-0x443253
call 0x430296("1" text_block + 0x225)                           ; 0x443259-0x443260
call 0x440456()                   # AllTerritoriesBarsRefresh (F23.1) ; 0x443265
call 0x430296("2" text_block + 0x1f3)                           ; 0x44326a-0x443271
WorldOrSettlementViewToolbarAndSpriteSetLoad 0x44267d()                   # load the map or settlement sprites for the view ; 0x443276
call 0x430296("4" text_block + 0x231)                           ; 0x44327b-0x443282
u32[0x4bf68c] orders_phase = 1    # while 1, the display runs edge scrolling, the turn timer and the animation tick ; 0x443287
call 0x430296("5" text_block + 0x237)                           ; 0x443291-0x443298
TutorialStepSetForTurn 0x44275c()                   # hint page number on turns 1 to 4 ; 0x44329d
call 0x430296("7" text_block + 0x23f)                           ; 0x4432a2-0x4432a9
call 0x4362ca()                   # AllPlayersOrdersGive: returns when every player has ended the turn ; 0x4432ae
call 0x430296("8" text_block + 0x243)                           ; 0x4432b3-0x4432ba
SetCursor 0x465a67(LoadCursorA 0x465947(0, 0x7f02))           # the hourglass pointer ; 0x4432bf-0x4432cc
TerritorySquaresBuildingTypeAndRaceRefreshAll 0x442da8()                   # copy the buildings into each territory's squares ; 0x4432d1
call 0x430296("9" text_block + 0x245)                           ; 0x4432d6-0x4432dd
call 0x43846e("AUTOSAVE.SAV" text_block + 0x247, 0) # autosave: holds this turn's orders before they are resolved ; 0x4432e2-0x4432eb
call 0x4155a0()                   # clear the computer players' reaction flags ; 0x4432f0
if u32[0x4dd918] quit_flag != 0, go to turn_end                 ; 0x4432f5-0x4432f8
u32[0x4bf68c] orders_phase = 0                                  ; 0x4432fe-0x443300
call 0x430296("11" text_block + 0x254)                          ; 0x443305-0x44330c
MessageLogClear 0x4371aa()                   # clear the event-message list ; 0x443311
call 0x430296("12" text_block + 0x257)                          ; 0x443316-0x44331d
ModelessDialogClose 0x44265d()                   # close a window ; 0x443322
call 0x430296("13" text_block + 0x25a)                          ; 0x443327-0x44332e
MovieAndAdvisorClipWindowsClose 0x45417a()                   # close the video window ; 0x443333
call 0x430296("14" text_block + 0x25d)                          ; 0x443338-0x44333f
call 0x4424e5(u32[0x4ed500])      # NetworkSynchronizationWait(turn_number) ; 0x443344-0x443346
call 0x430296("10" text_block + 0x260)                          ; 0x44334b-0x443352
call 0x442c6b()                   # make the order lists of units and buildings again, sorted by number, no draw (F27.1) ; 0x443357
if u32[0x4dd918] quit_flag != 0, go to turn_end                 ; 0x44335c-0x44335f
call 0x430296("15" text_block + 0x263)                          ; 0x443365-0x44336c
call 0x451365(1)                  # missions, first pass (F27.1) ; 0x443371-0x443373
call 0x430296("16" text_block + 0x266)                          ; 0x443378-0x44337f
call 0x4404a9()                   # the economy step (F23.5)     ; 0x443384
call 0x430296("17" text_block + 0x269)                          ; 0x443389-0x443390
call 0x42fbd6()                   # battles (F23.3)              ; 0x443395
call 0x430296("18" text_block + 0x26c)                          ; 0x44339a-0x4433a1
call 0x43fa10()                   # unit upkeep (Formulas 32)    ; 0x4433a6
call 0x430296("19" text_block + 0x26f)                          ; 0x4433ab-0x4433b2
call 0x440456()                   # AllTerritoriesBarsRefresh (F23.1) ; 0x4433b7
call 0x430296("20" text_block + 0x272)                          ; 0x4433bc-0x4433c3
call 0x451365(2)                  # missions, second pass (F27.1) ; 0x4433c8-0x4433ca
call 0x430296("21" text_block + 0x275)                          ; 0x4433cf-0x4433d6
call 0x441fd2(0)                  # territory refresh, step 7 (F23.4) ; 0x4433db-0x4433dd
call 0x430296("22" text_block + 0x278)                          ; 0x4433e2-0x4433e9
call 0x453338()                   # City Center victory check (Formulas 25, 34) ; 0x4433ee
turn_end: call 0x430296("23" text_block + 0x27b)                          ; 0x4433f3-0x4433fa
turn_end_no_label: SetCursor 0x465a67(LoadCursorA 0x465947(0, 0x7f00))           # the arrow pointer  ; 0x4433ff-0x44340c
u32[0x4ed500] turn_number = turn_number + 1 # also when the quit flag ended the turn early ; 0x443411
turn_loop_test: if u32[0x4dd918] quit_flag == 0, go to turn_loop                ; 0x443413-0x443416

# ---- Stage 4: after a game ----
call 0x43d049()                   # save the preferences file DEADLOCK.PRF ; 0x44341c
GameCloseAndResourcesFree 0x440fac(1)                  # close the game and free what it used; clears u32[0x47faa0] ; 0x443421-0x443423
if u32[0x4b4cac] mplayer_mode != 0                              ; 0x443428-0x44342f
    u32[0x4dd91c] exit_flag = 1                                 ; 0x443431
end
if u32[0x47fabc] ten_mode != 0                                  ; 0x44343b-0x443442
    u32[0x4dd91c] exit_flag = 1                                 ; 0x443444
end
after_game_test: if u32[0x4dd91c] exit_flag == 0, go to new_game                 ; 0x44344e-0x443455
program_exit: ProgramExitCleanUpAndQuit 0x441073()                   # program exit: free everything, restore the display, destroy the windows ; 0x44345b
return 0                                                        ; 0x443460
frame pop edi, esi, ebx; pop ecx twice (drops the two locals); pop ebp; ret 0x10 (removes the four arguments) ; 0x443462-0x443468
```
