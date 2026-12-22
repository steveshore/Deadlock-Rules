# 0x45a575 MessageBoxDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45a575 |
| Name | MessageBoxDialogProcedure |
| Range | 0x45a575-0x45a5fc 135 sha256:355806c4dea4245b99e983ceaa1a2d0d5dbb7b626a37d8744a9c6382bf054433 |
| System | 13 |
| File | 13_interface/0x45a575_MessageBoxDialogProcedure.md |
| Status | written |
| Build order | 7 |
| Tracker | 1966 |
| Rules | UI U8.1 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (a game message box, template 10400, 10401 or 10402); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_COMMAND: the control id in the low 16 bits; WM_CTLCOLORSTATIC: the device context); long_parameter:u32@[ebp+0x14] (WM_INITDIALOG: the message box record of 0x45a5fc; WM_CTLCOLORSTATIC: the control; WM_DRAWITEM: the draw-item record) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_COMMAND, WM_ERASEBKGND and WM_DRAWITEM; the brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for everything else |
| Reads | 0x4dd8e0:u32 background tile bitmap |
| Writes | none |
| Random | none |
| Calls | 0x45a40c MessageBoxInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x45a458 MessageBoxCommand; 0x45a4c8 MessageBoxPictureDraw |
| Called by | ptr in 0x45a5fc; export @MessageDialog$qpvuiuil |
| Data | dialogs.json#message_box; dialogs.json#dialogs.10400; dialogs.json#dialogs.10401; dialogs.json#dialogs.10402 |
| Tests |  |

## What it does

The dialog procedure of the game message boxes: passes the initialization to 0x45a40c, the commands to 0x45a458 and the picture to 0x45a4c8, tiles the background and gives the label brush.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45a575-0x45a576
u32 message = argument 2     # Windows message number; matched by compares and subtractions ; 0x45a578
if message > 0x110 (signed)                                      ; 0x45a57b-0x45a580
    if message == 0x111     # WM_COMMAND                         ; 0x45a590-0x45a595
        MessageBoxCommand 0x45a458(argument 1, argument 3)     # dialog, wParam ; 0x45a5d2-0x45a5d8
        return 1                                                 ; 0x45a5dd-0x45a5e2
    else if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x111 - 0x27) ; 0x45a597-0x45a59a
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0])     # device context, control, 0x4dd8e0 background tile bitmap; returns the brush ; 0x45a5bf-0x45a5d0
    end
    # any other message above 0x110 returns 0 below              ; 0x45a59c
else if message == 0x110     # WM_INITDIALOG                     ; 0x45a582
    MessageBoxInitialize 0x45a40c(argument 1, argument 4)     # dialog, the box record given to DialogBoxParamA ; 0x45a59e-0x45a5a4
    return 1                                                     ; 0x45a5a9-0x45a5ae
else if message == 0x14     # WM_ERASEBKGND                      ; 0x45a584-0x45a587
    DialogBackgroundErase 0x43b1e0(argument 1)                   ; 0x45a5b0-0x45a5b3
    return 1                                                     ; 0x45a5b8-0x45a5bd
else if message == 0x2b     # WM_DRAWITEM (message - 0x14 - 0x17); the control id is not tested ; 0x45a589-0x45a58c
    MessageBoxPictureDraw 0x45a4c8(argument 1, argument 4)     # dialog, draw-item record ; 0x45a5e4-0x45a5ea
    return 1                                                     ; 0x45a5ef-0x45a5f4
end
# any other message                                              ; 0x45a58e
return 0                                                         ; 0x45a5f6
frame pop ebp; ret 0x10                                          ; 0x45a5f8-0x45a5f9
```
