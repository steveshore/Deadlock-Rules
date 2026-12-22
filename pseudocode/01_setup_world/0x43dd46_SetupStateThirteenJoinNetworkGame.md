# 0x43dd46 SetupStateThirteenJoinNetworkGame
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43dd46 |
| Name | SetupStateThirteenJoinNetworkGame |
| Range | 0x43dd46-0x43ddcd 135 sha256:d1d7dad2b18ea495aff2add8d99911b0c1ad6e2cf34decea873dd0f1f3880e32 |
| System | 1 |
| File | 01_setup_world/0x43dd46_SetupStateThirteenJoinNetworkGame.md |
| Status | written |
| Build order | 4 |
| Tracker | 1324 |
| Rules | F29.3 |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax the next setup state: 4 Multi-Player Setup when no game was chosen (0x47f3c8 = -1); else, after the wait, 0 (quit) when the exit flag is set, or 15 start the game |
| Reads | 0x47f3c8:u32 chosen network game number (-1 none; set by Join a Network Game 0x459d68, 0 at the TEN start 0x43de42); 0x4b4cac:u32 MPLAYER mode; 0x47fabc:u32 TEN mode; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; 0x4dd908:u32 waiting box handle (dialog 10400); 0x5748f8:ptr NetEnterGame (DLNET import slot filled at run time); 0x4dd91c:u32 exit flag |
| Writes | 0x4dd908:u32 waiting box handle (dialog 10400; set to the Initializing Network box without MPLAYER and TEN, then 0 without MPLAYER) |
| Random | none |
| Calls | 0x465abb; indirect@0x43dd8c; 0x4659c5; 0x43cc73 WaitingForGameDialogShowUntilGameStarts |
| Called by | 0x43de1c SetupStateMachineRun |
| Data | dialogs.json |
| Tests |  |

## What it does

Setup state 13, joining a network game (spec F29.3 .422007, .423684): with no game chosen it returns to Multi-Player Setup. Otherwise, without MPLAYER, it enters the chosen game through NetEnterGame (showing the Initializing Network box meanwhile unless TEN is set) and clears the box handle; then it waits in the Waiting for Game box (0x43cc73) and starts the game (15), or quits (0) when the program was closed.

## How it is used

Reached from Join a Network Game (state 11, 0x43d93d) on OK, and as the first state of a TEN launch that does not host; the host state 12 (0x43d9b2) also refers to it.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43dd46-0x43dd47
if u32[0x47f3c8] chosen_network_game == -1     # no game was chosen ; 0x43dd49-0x43dd50
{
    return 4     # Multi-Player Setup                            ; 0x43ddc6
    frame pop ebp; ret                                           ; 0x43ddcb-0x43ddcc
}
if u32[0x4b4cac] mplayer_mode == 0     # with MPLAYER this part is skipped: the wait 0x43cc73 enters the game itself ; 0x43dd52-0x43dd59
{
    if u32[0x47fabc] ten_mode == 0                               ; 0x43dd5b-0x43dd62
    {
        u32[0x4dd908] waiting_box_handle = CreateDialogParamA 0x465abb(u32[0x4dd8bc] program handle, 0x28a0 (dialog 10400, the Initializing Network box), u32[0x4dd8c4] main window, 0x455b24 (dialog procedure), 0)     # opened without waiting ; 0x43dd64-0x43dd81
    }
    call through u32[0x5748f8] NetEnterGame(u32[0x47f3c8])     # joins the chosen game; the result is not read; the routine removes its argument itself (the frame has no stack restore) ; 0x43dd86-0x43dd8c
    if u32[0x47fabc] ten_mode == 0                               ; 0x43dd92-0x43dd99
    {
        DestroyWindow 0x4659c5(u32[0x4dd908])     # closes the Initializing Network box ; 0x43dd9b-0x43dda1
    }
    u32[0x4dd908] = 0     # also with TEN, where no box was opened here ; 0x43dda6-0x43dda8
}
WaitingForGameDialogShowUntilGameStarts 0x43cc73()     # Waiting for Game box: waits until the game arrives or the program is closed; its result is not read ; 0x43ddad
if u32[0x4dd91c] exit_flag != 0                                  ; 0x43ddb2-0x43ddb9
{
    return 0     # quit                                          ; 0x43ddbb
    frame pop ebp; ret                                           ; 0x43ddbd-0x43ddbe
}
return 15     # start the game                                   ; 0x43ddbf
frame pop ebp; ret                                               ; 0x43ddc4-0x43ddc5
```
