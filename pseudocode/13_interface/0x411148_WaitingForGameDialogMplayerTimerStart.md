# 0x411148 WaitingForGameDialogMplayerTimerStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x411148 |
| Name | WaitingForGameDialogMplayerTimerStart |
| Range | 0x411148-0x4111ad 101 sha256:c8a26305df3b8314bd98c2b5e3be43aacbec8a1b45dbd7ad6f7da310d97fe41c |
| System | 13 |
| File | 13_interface/0x411148_WaitingForGameDialogMplayerTimerStart.md |
| Status | written |
| Build order | 2 |
| Tracker | 447 |
| Rules | UI U1.2 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of the Waiting for Game box, template 10400) |
| Returns | none |
| Reads | 0x47038b:text 'Quit Game' (address passed only); the window's style |
| Writes | 0x47010c:u32 timer handle of the Waiting for Game box (0 when SetTimer fails); the window's style (WS_SYSMENU cleared) |
| Random | none |
| Calls | 0x465935; 0x465a31; 0x465a37; 0x465a61; 0x4659ad; 0x465aaf; 0x41104d WaitingForGameDialogMplayerTimerTick |
| Called by | 0x455908 WaitingForGameDialogInitialize |
| Data | dialogs.json#dialogs.10400; strings.json#tables.code_literals |
| Tests |  |

## What it does

Mplayer set-up of the Waiting for Game box at opening: removes the system menu, starts the one-second timer 2 (handle kept in 0x47010c), disables Cancel (2) when the timer started, renames it 'Quit Game' and runs the first count at once (0x41104d).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x411148-0x41114b
ptr dialog = argument 1                                      ; 0x41114c
u32 style = GetWindowLongA 0x465935(dialog, -16)     # -16: the window's style ; 0x41114f-0x411152
SetWindowLongA 0x465a31(dialog, -16, style & 0xfff7ffff)     # clears 0x80000 WS_SYSMENU: no system menu, no close box ; 0x411157-0x411160
u32[0x47010c] timer_handle = SetTimer 0x465a37(dialog, 2, 1000, 0)     # timer 2, every 1,000 milliseconds, as WM_TIMER messages; 0 when it cannot be made ; 0x411165-0x411174
if u32[0x47010c] != 0                                        ; 0x411179-0x41117b
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 2), 0)     # control 2, Cancel: disabled until the count runs out ; 0x41117d-0x411188
end
SetWindowTextA 0x465aaf(GetDlgItem 0x465a61(dialog, 2), 0x47038b "Quit Game") ; 0x41118d-0x41119b
WaitingForGameDialogMplayerTimerTick 0x41104d(dialog, 0)     # the first count at once, with no repaint: the first box of a run opens at 30 seconds; the result is not read ; 0x4111a0-0x4111a3
frame pop ebx; pop ebp; ret 4                                ; 0x4111a8-0x4111aa
```
