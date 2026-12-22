# 0x43d43f SetupStateFourMultiPlayerSetup
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43d43f |
| Name | SetupStateFourMultiPlayerSetup |
| Range | 0x43d43f-0x43d4d3 148 sha256:372d736756623742d4436d60f58cd4ad7b2d4720e4ebfa732e3605271a958a39 |
| System | 1 |
| File | 01_setup_world/0x43d43f_SetupStateFourMultiPlayerSetup.md |
| Status | written |
| Build order | 7 |
| Tracker | 1313 |
| Rules | F29.3; UI U1.2; UI U6.5 |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax the next setup state: 2 with PLAYONTEN (after the Play on TEN command); else by the result of dialog 8975: OK (1) with connection kind 0 (Network) 7 Enter Name, or 11 Join a Network Game when join was chosen, with connection kind 1 (Modem) 6 the modem configuration, with any other connection kind 0 quit; Play on Mplayer (16) 0 quit; Cancel (2) or any other result 2 the start menu |
| Reads | 0x5748e4:u32 NetShutdown address (called through); 0x47fac0:u32 PLAYONTEN mode; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; 0x47fab0:i32 connection kind (-1 none, 0 Network, 1 Modem); 0x47faac:u32 join chosen |
| Writes | 0x47faa4:u32 Play on Mplayer chosen (set to 1; the exit then skips 0x440f71) |
| Random | none |
| Calls | indirect@0x43d442; 0x45b0fc SetupMultiPlayerDialogProcedure; 0x465ab5 |
| Called by | 0x43de1c SetupStateMachineRun |
| Data | dialogs.json |
| Tests |  |

## What it does

Setup state 4 (spec F29.3, UI U6.5): shuts the network library down (NetShutdown through 0x5748e4); with PLAYONTEN it calls the Multi-Player Setup procedure 0x45b0fc directly with WM_COMMAND 15 (Play on TEN) and returns 2, otherwise it opens Multi-Player Setup (dialog 8975, procedure 0x45b0fc) and maps OK by the connection kind and join choice, Play on Mplayer (16) to quit with 0x47faa4 set, and anything else to the start menu.

## How it is used

Reached only when the start menu returns 11 (its hidden, disabled button) or, with PLAYONTEN, from state 2, so in play only the PLAYONTEN path runs (UI U1.2).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43d43f-0x43d440
call through u32[0x5748e4] NetShutdown address()     # the network library's NetShutdown; no argument pushed ; 0x43d442
if u32[0x47fac0] PLAYONTEN mode != 0                             ; 0x43d448-0x43d44f
    SetupMultiPlayerDialogProcedure 0x45b0fc(u32[0x4dd8c4] main window, 0x111 (WM_COMMAND), 15 (Play on TEN), 0)     # the Multi-Player Setup procedure called directly, with no dialog ; 0x43d451-0x43d460
    return 2     # the start menu                                ; 0x43d465
    frame pop ebp; ret                                           ; 0x43d46a-0x43d46b
end
i32 result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program handle, 0x230f (dialog 8975 Multi-Player Setup), u32[0x4dd8c4] main window, 0x45b0fc (dialog procedure), 0) ; 0x43d46c-0x43d484
if result == 1     # OK                                          ; 0x43d489-0x43d48a
    i32 kind = i32[0x47fab0] connection kind                     ; 0x43d496
    if kind == 0 (unsigned kind - 1 borrows)     # Network (LAN) ; 0x43d49b-0x43d49e
        i32 next_state = 7     # Enter Name (start a new game)  ; 0x43d4a4
        if u32[0x47faac] join chosen == 0                        ; 0x43d4a9-0x43d4b0
            return next_state                                    ; 0x43d4d2
            frame pop ebp; ret     # returns next_state, 7       ; 0x43d4d1-0x43d4d2
        end
        next_state = next_state + 4     # 11, Join a Network Game ; 0x43d4b2
        return next_state                                        ; 0x43d4b6
        frame pop ebp; ret     # returns next_state              ; 0x43d4b5-0x43d4b6
    end
    if kind == 1     # Modem / Serial Link                       ; 0x43d4a0
        return 6     # the modem configuration                   ; 0x43d4b7
        frame pop ebp; ret                                       ; 0x43d4bc-0x43d4bd
    end
    go to play_on_mplayer     # any other connection kind, -1 included ; 0x43d4a2
end
if result == 2, go to start_menu     # Cancel                   ; 0x43d48c-0x43d48d
if result != 16, go to start_menu     # any other result, -1 included when the dialog cannot be made ; 0x43d48f-0x43d494
play_on_mplayer: u32[0x47faa4] Play on Mplayer chosen = 1     # Play on Mplayer: quit ; 0x43d4be
return 0     # quit                                              ; 0x43d4c8
frame pop ebp; ret                                               ; 0x43d4ca-0x43d4cb
start_menu: return 2     # the start menu                        ; 0x43d4cc
frame pop ebp; ret                                               ; 0x43d4d1-0x43d4d2
```
