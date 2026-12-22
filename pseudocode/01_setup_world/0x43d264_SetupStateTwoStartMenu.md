# 0x43d264 SetupStateTwoStartMenu
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43d264 |
| Name | SetupStateTwoStartMenu |
| Range | 0x43d264-0x43d323 191 sha256:e79cf92453a60bcb19ebf41b3667930ba6038537fe7f0b3ed570edc31d5bac6a |
| System | 1 |
| File | 01_setup_world/0x43d264_SetupStateTwoStartMenu.md |
| Status | written |
| Build order | 7 |
| Tracker | 1310 |
| Rules | F29.3 |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax the next setup state: 4 with PLAYONTEN; else by the result of dialog 8900: 11 (the hidden, disabled button) 4 Multi-Player Setup, 12 Load Game 14, 13 New Game 8 Game Options, 14 Quick Start 15, 15 Tutorial 15, any other result (Exit Game, -1 when the dialog cannot be made) 0 quit |
| Reads | 0x4af718:u32 menu colors (236 entries of 4 bytes, copied by memcpy; the address is passed); 0x47fac0:u32 PLAYONTEN mode; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | 0x47fab0:u32 connection kind (set to -1, no network); 0x47faac:u32 join chosen (set to 0); 0x47fab8:u32 host player (set to 0); 0x4afc18:u32 live palette entries 10 to 245 (0x3b0 bytes written by memcpy 0x45f2dc; the address is passed) |
| Random | none |
| Calls | 0x44d0f5 TutorialEnd; 0x45f2dc; 0x439bc0 PaletteRebuildAndMainWindowInvalidate; 0x465ab5; 0x44d018 SetupTutorialFixedGameApply; 0x43d13b SetupQuickStartLimitsAndPresetApply |
| Called by | 0x43de1c SetupStateMachineRun |
| Data | dialogs.json; palette.csv |
| Tests |  |

## What it does

Setup state 2 (spec F29.3): resets the connection settings, ends any tutorial (0x44d0f5) and puts the menu colors back into the palette (0x45f2dc, 0x439bc0); then with PLAYONTEN returns 4 at once, otherwise opens the start menu (dialog 8900, procedure 0x45e01e) and maps its result to the next state, running the Quick Start limits (0x43d13b) or the tutorial's setup (0x44d018(1)) first for those two buttons.

## How it is used

With PLAYONTEN it alternates with state 4 (0x43d43f) and no setup screen appears.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43d264-0x43d265
i32[0x47fab0] connection kind = -1     # no network           ; 0x43d267
u32[0x47faac] join chosen = 0                                    ; 0x43d271-0x43d273
u32[0x47fab8] host player = 0                                    ; 0x43d278-0x43d27a
TutorialEnd 0x44d0f5()     # ends any tutorial ; 0x43d27f
call 0x45f2dc(0x4afc18 live palette entries 10 to 245, 0x4af718 menu colors, 0x3b0)     # memcpy of 236 entries of 4 bytes; cdecl, caller removes 12 bytes ; 0x43d284-0x43d298
PaletteRebuildAndMainWindowInvalidate 0x439bc0()     # puts the palette into effect and redraws the main window ; 0x43d29b
if u32[0x47fac0] PLAYONTEN mode != 0                             ; 0x43d2a0-0x43d2a7
    return 4     # Multi-Player Setup, before the dialog is opened ; 0x43d2a9
    frame pop ebp; ret                                           ; 0x43d2ae-0x43d2af
end
i32 result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program handle, 0x22c4 (dialog 8900 start menu), u32[0x4dd8c4] main window, 0x45e01e (dialog procedure), 0) ; 0x43d2b0-0x43d2c8
u32 case_index = result - 11     # wraps: a result below 11 gives a large unsigned number ; 0x43d2cd
if case_index > 4 (unsigned)     # any result but 11 to 15: Exit Game, -1 when the dialog cannot be made ; 0x43d2d0-0x43d2d3
    return 0     # quit                                          ; 0x43d31f
    frame pop ebp; ret                                           ; 0x43d321-0x43d322
end
switch on result through jump table 0x43d2dc, indexed by result - 11     # cases from d.sh func ; 0x43d2d5
# table 0x43d2dc, 20 bytes (jump)
    case 11: return 4     # the hidden, disabled button: Multi-Player Setup ; 0x43d318
        frame pop ebp; ret                                       ; 0x43d31d-0x43d31e
    case 12: return 14     # Load Game                           ; 0x43d2f0
        frame pop ebp; ret                                       ; 0x43d2f5-0x43d2f6
    case 13: return 8     # New Game: Game Options               ; 0x43d311
        frame pop ebp; ret                                       ; 0x43d316-0x43d317
    case 14: SetupQuickStartLimitsAndPresetApply 0x43d13b()     # Quick Start ; 0x43d305
        return 15     # on to the game start                     ; 0x43d30a
        frame pop ebp; ret                                       ; 0x43d30f-0x43d310
    case 15: SetupTutorialFixedGameApply 0x44d018(1)     # Tutorial: the tutorial's setup ; 0x43d2f7-0x43d2f9
        return 15     # on to the game start                     ; 0x43d2fe
        frame pop ebp; ret                                       ; 0x43d303-0x43d304
end
```
