# 0x43d3c2 SetupGameStyleDialogRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43d3c2 |
| Name | SetupGameStyleDialogRun |
| Range | 0x43d3c2-0x43d43f 125 sha256:b5f0c4cd1d007c9598cb92fc41e18b24a37c16daa43761608426b50d2edec624 |
| System | 1 |
| File | 01_setup_world/0x43d3c2_SetupGameStyleDialogRun.md |
| Status | written |
| Build order | 0 |
| Tracker | 1312 |
| Rules | F29.3; UI U6.6; UI U1.2 |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax the next setup state: 4 with PLAYONTEN; else by the button of dialog 8950: Single Player (10) 8 Game Options, Multi-player (11) 4 Multi-Player Setup, E-mail (12) 5 Not Implemented, Cancel or any other result 2 the start menu |
| Reads | 0x47fac0:u32 PLAYONTEN mode; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | 0x47fab0:u32 connection kind (set to -1, no network); 0x47faac:u32 join chosen (set to 0); 0x47fab8:u32 host player (set to 0) |
| Random | none |
| Calls | 0x465ab5 |
| Called by | 0x43de1c SetupStateMachineRun |
| Data | dialogs.json |
| Tests |  |

## What it does

Setup state 3 (spec F29.3): resets the connection settings, then with PLAYONTEN returns 4 at once; otherwise opens the Game Style dialog (8950, procedure 0x43d323) and maps its button to the next state.

## How it is used

Only state 5 (0x43d4d3, Not Implemented) returns 3, and state 5 is reached only from this dialog, so no launch ever reaches state 3.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43d3c2-0x43d3c3
i32[0x47fab0] connection kind = -1     # no network           ; 0x43d3c5
u32[0x47faac] join chosen = 0                                    ; 0x43d3cf-0x43d3d1
u32[0x47fab8] host player = 0                                    ; 0x43d3d6-0x43d3d8
if u32[0x47fac0] PLAYONTEN mode != 0                             ; 0x43d3dd-0x43d3e4
    return 4     # Multi-Player Setup, before the dialog is opened ; 0x43d3e6
    frame pop ebp; ret                                           ; 0x43d3eb-0x43d3ec
end
i32 result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program handle, 0x22f6 (dialog 8950 Game Style), u32[0x4dd8c4] main window, 0x43d323 (dialog procedure), 0) ; 0x43d3ed-0x43d405
if result == 2     # Cancel                                       ; 0x43d40a-0x43d40d
    return 2     # the start menu                                ; 0x43d431
    frame pop ebp; ret                                           ; 0x43d436-0x43d437
end
if result == 10     # Single Player                               ; 0x43d40f-0x43d412
    return 8     # Game Options                                  ; 0x43d41c
    frame pop ebp; ret                                           ; 0x43d421-0x43d422
end
if result == 11     # Multi-player                                ; 0x43d414-0x43d415
    return 4     # Multi-Player Setup                            ; 0x43d423
    frame pop ebp; ret                                           ; 0x43d428-0x43d429
end
if result == 12     # E-mail                                      ; 0x43d417-0x43d418
    return 5     # "Not Implemented." (0x43d4d3)                 ; 0x43d42a
    frame pop ebp; ret                                           ; 0x43d42f-0x43d430
end
jump to the default result below     # any other result, -1 included when the dialog cannot be made ; 0x43d41a
return 2     # the start menu                                    ; 0x43d438
frame pop ebp; ret                                               ; 0x43d43d-0x43d43e
```
