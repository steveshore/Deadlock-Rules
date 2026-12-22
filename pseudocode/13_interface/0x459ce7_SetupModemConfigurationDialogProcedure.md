# 0x459ce7 SetupModemConfigurationDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x459ce7 |
| Name | SetupModemConfigurationDialogProcedure |
| Range | 0x459ce7-0x459d68 129 sha256:011c68b6f5d25d2f443aa08af1fb5974896d405f7d28fcac5a9fe757ad548b48 |
| System | 13 |
| File | 13_interface/0x459ce7_SetupModemConfigurationDialogProcedure.md |
| Status | written |
| Build order | 3 |
| Tracker | 1958 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (Modem/Serial Link Configuration, template 9100); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_COMMAND: the control id in the low 16 bits; WM_CTLCOLORSTATIC and WM_CTLCOLORBTN: the device context); long_parameter:u32@[ebp+0x14] (WM_CTLCOLORSTATIC and WM_CTLCOLORBTN: the control) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_COMMAND and WM_ERASEBKGND; the brush of 0x43b177 for WM_CTLCOLORSTATIC; the brush of 0x43b1b7 or 0 for WM_CTLCOLORBTN; 0 for everything else |
| Reads | 0x4dd8e0:u32 background tile bitmap |
| Writes | none |
| Random | none |
| Calls | 0x459a6f SetupModemConfigurationDialogInitialize; 0x43b1b7 DialogButtonBackgroundBrushChoose; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x459aca SetupModemConfigurationDialogCommand |
| Called by | ptr in 0x43d4e7; export @InitModemDialog$qpvuiuil |
| Data | dialogs.json#dialogs.9100 |
| Tests |  |

## What it does

The dialog procedure of Modem/Serial Link Configuration (9100): passes the initialization to 0x459a6f and the commands to 0x459aca, tiles the background, and gives the brushes of labels and of check and radio boxes.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x459ce7-0x459ce8
u32 message = argument 2     # Windows message number; matched by compares and subtractions ; 0x459cea
if message > 0x111 (signed)                                      ; 0x459ced-0x459cf2
    if message == 0x135     # WM_CTLCOLORBTN                     ; 0x459d04-0x459d09
        return DialogButtonBackgroundBrushChoose 0x43b1b7(argument 3, argument 4)     # device context, button window; jumps to the frame exit ; 0x459d21-0x459d2c
    else if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x135 - 3) ; 0x459d0b-0x459d0e
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0])     # device context, control, 0x4dd8e0 background tile bitmap; returns the brush ; 0x459d3d-0x459d4e
    end
    # any other message above 0x111 returns 0 below              ; 0x459d10
else if message == 0x111     # WM_COMMAND                        ; 0x459cf4
    SetupModemConfigurationDialogCommand 0x459aca(argument 1, argument 3)     # dialog, wParam ; 0x459d50-0x459d56
    return 1                                                     ; 0x459d5b-0x459d60
else if message == 0x14     # WM_ERASEBKGND                      ; 0x459cf6-0x459cf9
    DialogBackgroundErase 0x43b1e0(argument 1)                   ; 0x459d2e-0x459d31
    return 1                                                     ; 0x459d36-0x459d3b
else if message == 0x110     # WM_INITDIALOG (message - 0x14 - 0xfc) ; 0x459cfb-0x459d00
    SetupModemConfigurationDialogInitialize 0x459a6f(argument 1) ; 0x459d12-0x459d15
    return 1                                                     ; 0x459d1a-0x459d1f
end
# any other message                                              ; 0x459d02
return 0                                                         ; 0x459d62
frame pop ebp; ret 0x10                                          ; 0x459d64-0x459d65
```
