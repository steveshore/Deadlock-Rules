# 0x411033 WaitingForMorePlayersDialogMplayerTimerStop
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x411033 |
| Name | WaitingForMorePlayersDialogMplayerTimerStop |
| Range | 0x411033-0x41104d 26 sha256:89c498677dd54d580861dd73bd542a075eca48dc0161e98201a4009db411dbd4 |
| System | 13 |
| File | 13_interface/0x411033_WaitingForMorePlayersDialogMplayerTimerStop.md |
| Status | written |
| Build order | 0 |
| Tracker | 445 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of the Waiting for More Players box, template 10400) |
| Returns | none |
| Reads | 0x470104:u32 timer handle of the Waiting for More Players box, 0 when its countdown does not run |
| Writes | none (the handle is left as it is) |
| Random | none |
| Calls | 0x465941 |
| Called by | 0x45a6cc WaitingForMorePlayersDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Stops the one-second countdown timer 2 of the Waiting for More Players box when its handle 0x470104 is not 0; the handle is left as it is.

## How it is used

Called under Mplayer when the box closes.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x411033-0x411034
if u32[0x470104] timer_handle != 0                              ; 0x411036-0x41103d
    KillTimer 0x465941(argument 1, 2)     # timer 2 of the box; the handle cell is not cleared ; 0x41103f-0x411044
end
frame pop ebp; ret 4                                         ; 0x411049-0x41104a
```
