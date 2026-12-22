# 0x410e1a ResynchingMachinesDialogMplayerTimerStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410e1a |
| Name | ResynchingMachinesDialogMplayerTimerStart |
| Range | 0x410e1a-0x410e7f 101 sha256:019b814e8fe030e757fe833a61880f871f685d6cab632d49501eeda28ba5774e |
| System | 13 |
| File | 13_interface/0x410e1a_ResynchingMachinesDialogMplayerTimerStart.md |
| Status | written |
| Build order | 2 |
| Tracker | 441 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of the Re-synching Machines box, template 10400) |
| Returns | none |
| Reads | 0x47038b:text 'Quit Game' (address passed only); the window's style |
| Writes | 0x4700fc:u32 timer handle of the Re-synching Machines box (0 when SetTimer fails); the window's style (WS_SYSMENU cleared) |
| Random | none |
| Calls | 0x465935; 0x465a31; 0x465a37; 0x465a61; 0x4659ad; 0x465aaf; 0x410d28 ResynchingMachinesDialogMplayerTimerTick |
| Called by | 0x44214a ResynchingMachinesDialogProcedure |
| Data | dialogs.json#dialogs.10400; strings.json#tables.code_literals |
| Tests |  |

## What it does

Mplayer set-up of the Re-synching Machines box at opening: removes the system menu, starts the one-second timer 2 (handle kept in 0x4700fc), disables Cancel (2) when the timer started, renames it 'Quit Game' and runs the first count at once (0x410d28).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x410e1a-0x410e1d
ptr dialog = argument 1                                      ; 0x410e1e
u32 style = GetWindowLongA 0x465935(dialog, -16)     # -16: the window's style ; 0x410e21-0x410e24
SetWindowLongA 0x465a31(dialog, -16, style & 0xfff7ffff)     # clears 0x80000 WS_SYSMENU: no system menu, no close box ; 0x410e29-0x410e32
u32[0x4700fc] timer_handle = SetTimer 0x465a37(dialog, 2, 1000, 0)     # timer 2, every 1,000 milliseconds, as WM_TIMER messages; 0 when it cannot be made ; 0x410e37-0x410e46
if u32[0x4700fc] != 0                                        ; 0x410e4b-0x410e4d
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 2), 0)     # control 2, Cancel: disabled until the count runs out ; 0x410e4f-0x410e5a
end
SetWindowTextA 0x465aaf(GetDlgItem 0x465a61(dialog, 2), 0x47038b "Quit Game") ; 0x410e5f-0x410e6d
ResynchingMachinesDialogMplayerTimerTick 0x410d28(dialog, 0)     # the first count at once, with no repaint: the first box of a run opens at 30 seconds; the result is not read ; 0x410e72-0x410e75
frame pop ebx; pop ebp; ret 4                                ; 0x410e7a-0x410e7c
```
