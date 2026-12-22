# 0x410fb2 WaitingForMorePlayersDialogMplayerTimerStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410fb2 |
| Name | WaitingForMorePlayersDialogMplayerTimerStart |
| Range | 0x410fb2-0x411033 129 sha256:395456ebeeb21ca150c56e482394e691662c602cc94d23721a207012c553fe2c |
| System | 13 |
| File | 13_interface/0x410fb2_WaitingForMorePlayersDialogMplayerTimerStart.md |
| Status | written |
| Build order | 2 |
| Tracker | 444 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of the Waiting for More Players box, template 10400) |
| Returns | none |
| Reads | 0x47038b:text 'Quit Game' (address passed only); the window's style |
| Writes | 0x470104:u32 timer handle of the Waiting for More Players box (0 when SetTimer fails); the window's style (WS_SYSMENU cleared) |
| Random | none |
| Calls | 0x465935; 0x465a31; 0x465a61; 0x4659c5; 0x465a37; 0x4659ad; 0x465aaf; 0x410e99 WaitingForMorePlayersDialogMplayerTimerTick |
| Called by | 0x45a6cc WaitingForMorePlayersDialogProcedure |
| Data | dialogs.json#dialogs.10400; strings.json#tables.code_literals |
| Tests |  |

## What it does

Mplayer set-up of the game master's Waiting for More Players box at opening: removes the system menu, OK (1) and Advice (9), starts the one-second timer 2 (handle kept in 0x470104), disables Cancel (2) when the timer started, renames it 'Quit Game' and runs the first count at once (0x410e99).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x410fb2-0x410fb5
ptr dialog = argument 1                                      ; 0x410fb6
u32 style = GetWindowLongA 0x465935(dialog, -16)     # -16: the window's style ; 0x410fb9-0x410fbc
SetWindowLongA 0x465a31(dialog, -16, style & 0xfff7ffff)     # clears 0x80000 WS_SYSMENU: no system menu, no close box ; 0x410fc1-0x410fca
DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 1))     # control 1, OK ; 0x410fcf-0x410fd8
DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 9))     # control 9, Advice ; 0x410fdd-0x410fe6
u32[0x470104] timer_handle = SetTimer 0x465a37(dialog, 2, 1000, 0)     # timer 2, every 1,000 milliseconds, as WM_TIMER messages; 0 when it cannot be made ; 0x410feb-0x410ffa
if u32[0x470104] != 0                                        ; 0x410fff-0x411001
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 2), 0)     # control 2, Cancel: disabled until the count runs out ; 0x411003-0x41100e
end
SetWindowTextA 0x465aaf(GetDlgItem 0x465a61(dialog, 2), 0x47038b "Quit Game") ; 0x411013-0x411021
WaitingForMorePlayersDialogMplayerTimerTick 0x410e99(dialog, 0)     # the first count at once, with no repaint: the first box of a run opens at 30 seconds; the result is not read ; 0x411026-0x411029
frame pop ebx; pop ebp; ret 4                                ; 0x41102e-0x411030
```
