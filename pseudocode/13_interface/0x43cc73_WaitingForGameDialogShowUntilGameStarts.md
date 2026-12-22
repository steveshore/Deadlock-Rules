# 0x43cc73 WaitingForGameDialogShowUntilGameStarts
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43cc73 |
| Name | WaitingForGameDialogShowUntilGameStarts |
| Range | 0x43cc73-0x43ccf8 133 sha256:703dd7b9290bb182c56a9e4f8a1f41628ea2d9650804a2dbee2783af902e54ca |
| System | 13 |
| File | 13_interface/0x43cc73_WaitingForGameDialogShowUntilGameStarts.md |
| Status | written |
| Build order | 3 |
| Tracker | 1302 |
| Rules | UI U1.2 |
| Arguments | cdecl; none |
| Returns | none (eax is 0 at the end; no caller reads it) |
| Reads | 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; 0x4dd908:u32 waiting box handle (dialog 10400, modeless; 0 when none is open); 0x4b4cac:u32 MPLAYER mode; 0x47f3c8:u32 chosen network game number; 0x5748f8:ptr NetEnterGame (network library function); 0x574930:ptr network library ComService; 0x4dd91c:u32 exit flag; 0x4dd928:u32 network game flag |
| Writes | 0x4dd908:u32 waiting box handle (the new box, then 0) |
| Random | none |
| Calls | 0x465abb; indirect@0x43ccaf; 0x4411b8 WaitLoopMessagePump; indirect@0x43ccbc; indirect@0x43cccd; 0x4659c5 |
| Called by | 0x410aff SetupStateNineteenMplayerLaunch; 0x43dd46 SetupStateThirteenJoinNetworkGame |
| Data | dialogs.json |
| Tests |  |

## What it does

Opens the modeless Waiting for Game box (dialog 10400). Under Mplayer it first calls NetEnterGame with the chosen game until it succeeds; then, in every case, it runs the network service and the message pump until the network game flag 0x4dd928 is set, and destroys the box. The exit flag 0x4dd91c ends both waits.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi ; 0x43cc73-0x43cc77
ptr exit_flag_address = 0x4dd91c     # kept in ebx ; 0x43cc78
ptr communication_service_cell = 0x574930     # kept in esi; the cell holds the address of the network library's ComService ; 0x43cc7d
u32[0x4dd908] waiting_box = CreateDialogParamA 0x465abb(u32[0x4dd8bc] program_handle, 0x28a0, u32[0x4dd8c4] main_window, 0x4559b6, 0)     # dialog 10400 as the Waiting for Game box, procedure WaitingForGameDialogProcedure 0x4559b6; modeless ; 0x43cc82-0x43cc9f
if u32[0x4b4cac] mplayer_mode != 0     # started from Mplayer ; 0x43cca4-0x43ccad
    while call through u32[0x5748f8](u32[0x47f3c8] chosen_network_game) == 0 and u32[exit_flag_address] == 0     # NetEnterGame (it removes its argument itself) is called before every pass, the first included; nonzero is success; the exit flag is tested only after a failed call ; 0x43ccb6-0x43cccb
        call through u32[communication_service_cell]()     # ComService: one step of the network library ; 0x43ccaf
        WaitLoopMessagePump 0x4411b8()     # at most one window message; the result is not read ; 0x43ccb1
    end
end
while u32[0x4dd928] network_game_flag == 0 and u32[exit_flag_address] == 0     # tested before each pass ; 0x43ccd4-0x43cce0
    call through u32[communication_service_cell]()     # ComService ; 0x43cccd
    WaitLoopMessagePump 0x4411b8() ; 0x43cccf
end
DestroyWindow 0x4659c5(u32[0x4dd908] waiting_box) ; 0x43cce2-0x43cce8
u32[0x4dd908] waiting_box = 0 ; 0x43cced-0x43ccef
frame pop esi; pop ebx; pop ebp; ret ; 0x43ccf4-0x43ccf7
```
