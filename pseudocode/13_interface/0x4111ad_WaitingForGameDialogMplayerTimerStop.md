# 0x4111ad WaitingForGameDialogMplayerTimerStop
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4111ad |
| Name | WaitingForGameDialogMplayerTimerStop |
| Range | 0x4111ad-0x4111c7 26 sha256:e625b8a6dcbf8aae9545c5e2e709873645727148c4d75948c12c38a1b6cc5520 |
| System | 13 |
| File | 13_interface/0x4111ad_WaitingForGameDialogMplayerTimerStop.md |
| Status | written |
| Build order | 0 |
| Tracker | 448 |
| Rules | UI U1.2 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of the Waiting for Game box, template 10400) |
| Returns | none |
| Reads | 0x47010c:u32 timer handle of the Waiting for Game box, 0 when its countdown does not run |
| Writes | none (the handle is left as it is) |
| Random | none |
| Calls | 0x465941 |
| Called by | 0x4559b6 WaitingForGameDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Stops the one-second countdown timer 2 of the Waiting for Game box when its handle 0x47010c is not 0; the handle is left as it is.

## How it is used

Called under Mplayer on any timer message other than timer 2 and when the box is destroyed.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x4111ad-0x4111ae
if u32[0x47010c] timer_handle != 0                              ; 0x4111b0-0x4111b7
    KillTimer 0x465941(argument 1, 2)     # timer 2 of the box; the handle cell is not cleared ; 0x4111b9-0x4111be
end
frame pop ebp; ret 4                                         ; 0x4111c3-0x4111c4
```
