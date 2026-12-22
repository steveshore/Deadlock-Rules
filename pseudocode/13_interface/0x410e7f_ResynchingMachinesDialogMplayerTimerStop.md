# 0x410e7f ResynchingMachinesDialogMplayerTimerStop
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410e7f |
| Name | ResynchingMachinesDialogMplayerTimerStop |
| Range | 0x410e7f-0x410e99 26 sha256:bebdfd9f640bf554cfa6d7a8b01467a2a024cedec4e3b7dd8699d74a25a1b038 |
| System | 13 |
| File | 13_interface/0x410e7f_ResynchingMachinesDialogMplayerTimerStop.md |
| Status | written |
| Build order | 0 |
| Tracker | 442 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of the Re-synching Machines box, template 10400) |
| Returns | none |
| Reads | 0x4700fc:u32 timer handle of the Re-synching Machines box, 0 when its countdown does not run |
| Writes | none (the handle is left as it is) |
| Random | none |
| Calls | 0x465941 |
| Called by | 0x44214a ResynchingMachinesDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Stops the one-second countdown timer 2 of the Re-synching Machines box when its handle 0x4700fc is not 0; the handle is left as it is.

## How it is used

Called under Mplayer on every command of the box, Advice included (but not when Quit Game is answered with staying), and when the box is destroyed.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x410e7f-0x410e80
if u32[0x4700fc] timer_handle != 0                              ; 0x410e82-0x410e89
    KillTimer 0x465941(argument 1, 2)     # timer 2 of the box; the handle cell is not cleared ; 0x410e8b-0x410e90
end
frame pop ebp; ret 4                                         ; 0x410e95-0x410e96
```
