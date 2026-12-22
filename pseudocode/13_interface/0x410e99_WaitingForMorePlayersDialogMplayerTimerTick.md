# 0x410e99 WaitingForMorePlayersDialogMplayerTimerTick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410e99 |
| Name | WaitingForMorePlayersDialogMplayerTimerTick |
| Range | 0x410e99-0x410fb2 281 sha256:77934104a4d0a0441fd4c44f69d7a6450c72ff75d7270d94b6f727711c6686c8 |
| System | 13 |
| File | 13_interface/0x410e99_WaitingForMorePlayersDialogMplayerTimerTick.md |
| Status | written |
| Build order | 1 |
| Tracker | 443 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of the Waiting for More Players box, template 10400); repaint:u32@[ebp+0xc] (not 0: repaint text 8 at once; the timer passes 1, the opening 0) |
| Returns | i32@eax 1 on the step that brought the count to 0, else 0 |
| Reads | 0x470104:u32 timer handle of the Waiting for More Players box, 0 when its countdown does not run; 0x470108:i32 seconds left of the Waiting for More Players box (31 in the file, never set again); 0x574970:ptr NetGetNumPlayers (DLNET function); 0x4a1354:ptr text 'Deadlock is waiting for %d players.\n\nOnly you have joined so far.'; 0x4703aa:text 'It has taken an unusually long amount of time to initiate the Deadlock game. ...' (address passed only); 0x470242:text 'Mplayer Game Notification' (address passed only); 0x481b0c:frame record 3 of sprite group 014, the message box picture (address passed only) |
| Writes | 0x470104:u32 timer handle (0 when the count reaches 0); 0x470108:i32 seconds left (- 1 on each step while the timer runs); local text buffers |
| Random | none |
| Calls | 0x465a61; 0x4659ad; 0x465941; indirect@0x410edd; 0x461e8c; indirect@0x410f01; 0x45f37c; 0x465a55; 0x465a13; 0x45a5fc MessageBoxShow |
| Called by | 0x410fb2 WaitingForMorePlayersDialogMplayerTimerStart; 0x45a6cc WaitingForMorePlayersDialogProcedure |
| Data | dialogs.json#dialogs.10400; strings.json#tables.string_pointers; strings.json#tables.code_literals |
| Tests |  |

## What it does

One step of the Mplayer countdown of the game master's Waiting for More Players box: while timer 2 runs it counts 0x470108 down by one and sets text 8 to 'Deadlock is waiting for P players. Only you have joined so far.' (P = NetGetNumPlayers - 1) followed by 'Waiting for N seconds'; at 0 it enables Quit Game, stops the timer, leaves the second part out and returns 1. Whenever the count is 0 after the step it shows the 'Mplayer Game Notification' box about the slow start.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x140; push ebx; push esi     # text: 256 bytes at [ebp - 0x100]; countdown_text: 64 bytes at [ebp - 0x140] ; 0x410e99-0x410ea3
ptr dialog = argument 1                                      ; 0x410ea4
i32 count_ran_out = 0                                        ; 0x410ea7
if u32[0x470104] timer_handle != 0     # timer 2 is running  ; 0x410ea9-0x410eb0
    i32[0x470108] seconds_left = i32[0x470108] - 1           ; 0x410eb6
    if i32[0x470108] == 0                                    ; 0x410ebc
        EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 2), 1)     # control 2, Cancel renamed Quit Game: enabled ; 0x410ebe-0x410ec9
        KillTimer 0x465941(dialog, 2)                        ; 0x410ece-0x410ed1
        u32[0x470104] timer_handle = 0                       ; 0x410ed6-0x410ed8
        i32 other_players = (call through u32[0x574970] NetGetNumPlayers()) - 1     # DLNET function, no argument ; 0x410edd-0x410ee3
        call 0x461e8c(address of text, u32[0x4a1354] "Deadlock is waiting for %d players.\n\nOnly you have joined so far.", other_players)     # C runtime sprintf; cdecl, the caller removes 12 bytes ; 0x410ee4-0x410ef7
        count_ran_out = 1     # then jumps to the setting of text 8 ; 0x410efa-0x410eff
    else
        i32 other_players = (call through u32[0x574970] NetGetNumPlayers()) - 1 ; 0x410f01-0x410f07
        call 0x461e8c(address of text, u32[0x4a1354], other_players)     # sprintf: the same text ; 0x410f08-0x410f1b
        ptr unit_word = 0x470384 "second"                    ; 0x410f2e
        if i32[0x470108] > 1 (signed), unit_word = 0x47037c "seconds"     # so "second" at 1 and at every negative count ; 0x410f1e-0x410f2c
        call 0x461e8c(address of countdown_text, 0x470395 "\n\n\nWaiting for %d %s", i32[0x470108], unit_word)     # sprintf; the caller removes 16 bytes ; 0x410f33-0x410f4b
        call 0x45f37c(address of text, address of countdown_text)     # C runtime strcat: the countdown goes under the text; the caller removes 8 bytes ; 0x410f4e-0x410f61
    end
    SetDlgItemTextA 0x465a55(dialog, 8, address of text)     # control 8, the box's text ; 0x410f64-0x410f6e
end
if argument 2 != 0     # repaint now                         ; 0x410f73-0x410f77
    UpdateWindow 0x465a13(GetDlgItem 0x465a61(dialog, 8))    ; 0x410f79-0x410f82
end
if i32[0x470108] == 0     # tested whether or not the timer runs: with no timer (SetTimer failed) and a count left at 0 by an earlier box, the notification shows at opening ; 0x410f87-0x410f8e
    MessageBoxShow 0x45a5fc(0x470242 "Mplayer Game Notification", 0x4703aa "It has taken an unusually long amount of time to initiate the Deadlock game. ... one of the other players' computers. ... click 'Cancel' to return to your game room.", 4 (OK), 0 (no help), 0x481b0c (frame record 3 of sprite group 014)) ; 0x410f90-0x410fa3
end
return count_ran_out                                         ; 0x410fa8
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8         ; 0x410faa-0x410faf
```
