# 0x458f68 EventLogDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x458f68 |
| Name | EventLogDialogProcedure |
| Range | 0x458f68-0x459007 159 sha256:dee62914dd2d59720c565074278c6a6d3e75675c28bb473e3d45d5546410f24a |
| System | 13 |
| File | 13_interface/0x458f68_EventLogDialogProcedure.md |
| Status | written |
| Build order | 7 |
| Tracker | 1948 |
| Rules | F37.7; UI U7.1 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (the Event Log dialog, template 10100); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_COMMAND: command id in the low 16 bits, notification code in the high 16 bits; WM_CTLCOLORSTATIC: the device context; WM_DRAWITEM and WM_MEASUREITEM: the control id); long_parameter:u32@[ebp+0x14] (WM_COMMAND and WM_CTLCOLORSTATIC: the control; WM_DRAWITEM: the draw-item record; WM_MEASUREITEM: the measure-item record) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND, WM_DRAWITEM, WM_MEASUREITEM and WM_COMMAND; the brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message (the dialog manager's default handling) |
| Reads | 0x4dd8e0:u32 background tile bitmap |
| Writes | none |
| Random | none |
| Calls | 0x458e5e EventLogDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x458e2c EventLogDialogCommand; 0x458efa EventLogDialogRowDraw; 0x458f4a EventLogDialogRowMeasure |
| Called by | ptr in 0x4371e8; export @ShowEventsDialog$qpvuiuil |
| Data | dialogs.json |
| Tests |  |

## What it does

Dialog procedure of the Event Log (10100, UI U7.1 .51403): WM_INITDIALOG runs EventLogDialogInitialize 0x458e5e, WM_ERASEBKGND paints the tiled background (0x43b1e0), WM_CTLCOLORSTATIC returns the label brush (0x43b177 with the tile bitmap 0x4dd8e0), WM_DRAWITEM and WM_MEASUREITEM go to the row draw 0x458efa and row measure 0x458f4a, and WM_COMMAND to EventLogDialogCommand 0x458e2c; every other message returns 0.

## How it is used

Passed to DialogBoxParamA by EventLogDialogOpen 0x4371e8 (at 0x43720c, template 10100, parameter 0) when this turn's log holds an entry (0x5720d8 not 0); exported as @ShowEventsDialog.

## Pseudocode

```
frame push ebp; mov ebp, esp                                  ; 0x458f68-0x458f69
u32 message = argument 2     # Windows message number         ; 0x458f6b
if message > 0x110 (signed)                                  ; 0x458f6e-0x458f73
    if message == 0x111     # WM_COMMAND (message - 0x111)    ; 0x458f86-0x458f8b
        EventLogDialogCommand 0x458e2c(argument 1, argument 3, argument 4)     # dialog, command id and notification code, control ; 0x458fc5-0x458fce
        return 1     # jumps to the frame exit               ; 0x458fd3-0x458fd8
    else if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x111 - 0x27); any other message above 0x110 jumps to return 0 below ; 0x458f8d-0x458f92
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0])     # device context, control, 0x4dd8e0 background tile bitmap; returns the brush; jumps to the frame exit ; 0x458fb2-0x458fc3
    end
else if message == 0x110     # WM_INITDIALOG                 ; 0x458f75
    EventLogDialogInitialize 0x458e5e(argument 1)            ; 0x458f94-0x458f97
    return 1     # jumps to the frame exit                   ; 0x458f9c-0x458fa1
else if message == 0x14     # WM_ERASEBKGND (message - 0x14) ; 0x458f77-0x458f7a
    DialogBackgroundErase 0x43b1e0(argument 1)               ; 0x458fa3-0x458fa6
    return 1     # jumps to the frame exit                   ; 0x458fab-0x458fb0
else if message == 0x2b     # WM_DRAWITEM (message - 0x14 - 0x17) ; 0x458f7c-0x458f7f
    EventLogDialogRowDraw 0x458efa(argument 1, argument 3, argument 4)     # dialog, control id, draw-item record ; 0x458fda-0x458fe3
    return 1     # jumps to the frame exit                   ; 0x458fe8-0x458fed
else if message == 0x2c     # WM_MEASUREITEM (message - 0x14 - 0x17 - 1); any other message jumps to return 0 below ; 0x458f81-0x458f84
    EventLogDialogRowMeasure 0x458f4a(argument 3, argument 4)     # control id, measure-item record ; 0x458fef-0x458ff5
    return 1     # jumps to the frame exit                   ; 0x458ffa-0x458fff
end
return 0     # the dialog manager's default handling         ; 0x459001
frame pop ebp; ret 0x10                                      ; 0x459003-0x459004
```
