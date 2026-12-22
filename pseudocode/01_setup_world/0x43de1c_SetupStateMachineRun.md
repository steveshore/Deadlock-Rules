# 0x43de1c SetupStateMachineRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43de1c |
| Name | SetupStateMachineRun |
| Range | 0x43de1c-0x43dfe7 459 sha256:d2cc230fde2c15b601613213ce6b031f6d5c531bd544db2e0e5798acb1df3f90 |
| System | 1 |
| File | 01_setup_world/0x43de1c_SetupStateMachineRun.md |
| Status | written |
| Build order | 26 |
| Tracker | 1329;172 |
| Rules | F29.3 |
| Arguments | cdecl; none |
| Returns | i32@eax 1 when setup ends in state 18 (start the game); 0 when it ends in state 0 (quit), including when NetInitialize fails on a TEN launch |
| Reads | 0x4b4cac:u32 MPLAYER mode; 0x47fabc:u32 TEN mode; 0x5748e0:ptr NetInitialize of the network library; 0x57494c:ptr TenCheckMaster of the network library (not 0 on the TEN host); 0x4a1a68:ptr text pointer 'Netbios Error' (message box title); 0x4a1a64:ptr text pointer 'Couldn't initialize connection.' (message box text); 0x481b6c picture record of the message box (the address is passed); 0x4af718 menu colors (236 entries of 4 bytes, copied by memcpy; the address is passed) |
| Writes | 0x47fab0:u32 connection kind (0 on a TEN launch); 0x47f3c8:u32 chosen network game number (0 on a TEN launch); 0x4afc18 live palette entries 10 to 245 (0x3b0 bytes written by memcpy 0x45f2dc on a TEN launch; the address is passed) |
| Random | none |
| Calls | indirect@0x43de4b; 0x45a5fc MessageBoxShow; indirect@0x43de74; 0x45f2dc; 0x439bc0 PaletteRebuildAndMainWindowInvalidate; 0x43d135 SetupStateOneToStartMenu; 0x43d264 SetupStateTwoStartMenu; 0x43d3c2 SetupGameStyleDialogRun; 0x43d43f SetupStateFourMultiPlayerSetup; 0x43d4d3 SetupStateFiveEmailNotImplemented; 0x43d4e7 SetupModemConfigurationDialogRun; 0x43d642 SetupEnterNameDialogRun; 0x43d526 SetupGameOptionsDialogRun; 0x43d7fc SetupPlanetTypeDialogRun; 0x43d8e4 SetupWorldCreationDialogRun; 0x43d93d SetupJoinNetworkGameDialogRun; 0x43d9b2 SetupStateTwelveHostNetworkGame; 0x43dd46 SetupStateThirteenJoinNetworkGame; 0x43ddcd SetupStateFourteenLoadGame; 0x43de0a SetupStateFifteenToSixteen; 0x43de10 SetupStateSixteenToSeventeen; 0x43de16 SetupStateSeventeenToGameStart; 0x410aff SetupStateNineteenMplayerLaunch |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | dialogs.json#opening.setup_flow; dialogs.json#message_box; strings.json; palette.csv |
| Tests |  |

## What it does

Runs the setup screens (main-routine call 22, F29.3): picks the first state by the launch word (MPLAYER 19; TEN: start the network with NetInitialize(0, 0x10), on failure a Netbios Error box and quit, else state 8 Game Options when TenCheckMaster says this computer hosts or 13 join, after loading the menu colors; otherwise state 1), then loops: each state 1-17 and 19 calls its routine, whose return value is the next state; state 0 returns 0 (quit) and state 18 returns 1 (start the game).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x43de1c-0x43de1f
# first state, by the launch word on the command line
if u32[0x4b4cac] != 0     # MPLAYER mode                         ; 0x43de20-0x43de27
    u32 state = 19     # ebx; Mplayer launch                     ; 0x43de29-0x43de2e
else if u32[0x47fabc] != 0     # TEN mode                        ; 0x43de30-0x43de37
    u32[0x47fab0] = 0     # connection kind                      ; 0x43de39-0x43de3b
    u32[0x47f3c8] = 0     # chosen network game number           ; 0x43de40-0x43de42
    i32 started = call through u32[0x5748e0](0, 0x10)     # NetInitialize of the network library; stdcall, no stack clean-up here ; 0x43de47-0x43de4b
    if started == 0                                              ; 0x43de51-0x43de53
        MessageBoxShow 0x45a5fc(u32[0x4a1a68] "Netbios Error", u32[0x4a1a64] "Couldn't initialize connection.", 4, 0, 0x481b6c)     # message box (title, text, buttons 4, advice 0, picture record) ; 0x43de55-0x43de6a
        return 0     # setup ends: quit                          ; 0x43de6f
        frame pop ebx; pop ebp; ret                              ; 0x43de71-0x43de73
    end
    i32 master = call through u32[0x57494c]()     # TenCheckMaster: not 0 when this computer hosts ; 0x43de74
    if master != 0                                               ; 0x43de7a-0x43de7c
        state = 8     # Game Options                             ; 0x43de7e-0x43de83
    else
        state = 13     # join the network game                   ; 0x43de85
    end
    call 0x45f2dc(0x4afc18, 0x4af718, 0x3b0)     # C runtime copy (memcpy): the menu colors to live palette entries 10 to 245 ; 0x43de8a-0x43de9e
    PaletteRebuildAndMainWindowInvalidate 0x439bc0()     # palette refresh and repaint ; 0x43dea1-0x43dea6
else
    state = 1     # to the start menu                            ; 0x43dea8
end
# the setup loop: each state's routine returns the next state
next_state: u32 index = state                                    ; 0x43dead
if index > 19 (unsigned), go to next_state     # the state is unchanged, so this test repeats for ever ; 0x43deaf-0x43deb2
switch index     # jump table 0x43debb, cases 0 to 19        ; 0x43deb4
case 0: return 0     # setup ends: quit                              ; 0x43dfe2
    frame pop ebx; pop ebp; ret                                  ; 0x43dfe4-0x43dfe6
case 1: state = SetupStateOneToStartMenu 0x43d135(); go to next_state ; 0x43df0b-0x43df12
case 2: state = SetupStateTwoStartMenu 0x43d264(); go to next_state  ; 0x43df14-0x43df1b
case 3: state = SetupGameStyleDialogRun 0x43d3c2(); go to next_state ; 0x43df1d-0x43df24
case 4: state = SetupStateFourMultiPlayerSetup 0x43d43f(); go to next_state ; 0x43df26-0x43df2d
case 5: state = SetupStateFiveEmailNotImplemented 0x43d4d3(); go to next_state ; 0x43df32-0x43df39
case 6: state = SetupModemConfigurationDialogRun 0x43d4e7(); go to next_state ; 0x43df3e-0x43df45
case 7: state = SetupEnterNameDialogRun 0x43d642(); go to next_state ; 0x43df4a-0x43df51
case 8: state = SetupGameOptionsDialogRun 0x43d526(); go to next_state ; 0x43df56-0x43df5d
case 9: state = SetupPlanetTypeDialogRun 0x43d7fc(); go to next_state ; 0x43df62-0x43df69
case 10: state = SetupWorldCreationDialogRun 0x43d8e4(); go to next_state ; 0x43df6e-0x43df75
case 11: state = SetupJoinNetworkGameDialogRun 0x43d93d(); go to next_state ; 0x43df7a-0x43df81
case 12: state = SetupStateTwelveHostNetworkGame 0x43d9b2(); go to next_state ; 0x43df86-0x43df8d
case 13: state = SetupStateThirteenJoinNetworkGame 0x43dd46(); go to next_state ; 0x43df92-0x43df99
case 14: state = SetupStateFourteenLoadGame 0x43ddcd(); go to next_state ; 0x43df9e-0x43dfa5
case 15: state = SetupStateFifteenToSixteen 0x43de0a(); go to next_state ; 0x43dfaa-0x43dfb1
case 16: state = SetupStateSixteenToSeventeen 0x43de10(); go to next_state ; 0x43dfb6-0x43dfbd
case 17: state = SetupStateSeventeenToGameStart 0x43de16(); go to next_state ; 0x43dfc2-0x43dfc9
case 18: return 1     # setup done: start the game                    ; 0x43dfda
    frame pop ebx; pop ebp; ret                                  ; 0x43dfdf-0x43dfe1
case 19: state = SetupStateNineteenMplayerLaunch 0x410aff(); go to next_state ; 0x43dfce-0x43dfd5
end
```
