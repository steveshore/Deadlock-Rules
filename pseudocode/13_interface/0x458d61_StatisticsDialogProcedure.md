# 0x458d61 StatisticsDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x458d61 |
| Name | StatisticsDialogProcedure |
| Range | 0x458d61-0x458e2b 202 sha256:e1ec66b0088dd0df5456667d4f680d7cd531314218d0402d4fb4f6f2ff7ff308 |
| System | 13 |
| File | 13_interface/0x458d61_StatisticsDialogProcedure.md |
| Status | written |
| Build order | 23 |
| Tracker | 1943 |
| Rules | F37.9 + UI U6.3 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (the Statistics dialog, template 13400); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_COMMAND: control id in the low 16 bits, notification code in the high 16 bits; WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the device context; WM_DRAWITEM and WM_MEASUREITEM: the control id; not read for any other message); long_parameter:u32@[ebp+0x14] (WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the control; WM_DRAWITEM: the draw-item record; WM_MEASUREITEM: the measure-item record; not read for any other message) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND, WM_DRAWITEM, WM_MEASUREITEM and WM_COMMAND; the brush of 0x43b1b7 (0 for a control id up to 9) for WM_CTLCOLORBTN; the light gray stock brush (GetStockObject 1, LTGRAY_BRUSH) for WM_CTLCOLORDLG; the hollow brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message (the dialog manager's default handling) |
| Reads | 0x4dd8e0:u32 background tile bitmap |
| Writes | none |
| Random | none |
| Calls | 0x45845d StatisticsDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b1b7 DialogButtonBackgroundBrushChoose; 0x465b3f; 0x43b177 DialogLabelBackgroundBrushChoose; 0x45858f StatisticsDialogCommand; 0x4586fe StatisticsDialogListRowDraw; 0x458d43 StatisticsDialogListRowMeasure |
| Called by | ptr in 0x435959; export @ColonyStatsDialog$qpvuiuil |
| Data | dialogs.json |
| Tests |  |

## What it does

Dialog procedure of Statistics (13400, F37.9, UI U6.3 .27417): WM_INITDIALOG runs StatisticsDialogInitialize 0x45845d, WM_ERASEBKGND paints the tiled background (0x43b1e0), WM_CTLCOLORBTN returns the check and radio box brush (0x43b1b7), WM_CTLCOLORDLG the light gray stock brush, WM_CTLCOLORSTATIC the label brush (0x43b177 with the tile bitmap 0x4dd8e0), WM_DRAWITEM and WM_MEASUREITEM go to the list row draw 0x4586fe and row measure 0x458d43, and WM_COMMAND to StatisticsDialogCommand 0x45858f with the dialog and wParam only; every other message returns 0.

## How it is used

Passed to DialogBoxParamA by StatisticsDialogOpen 0x435959 (at 0x435974, template 13400, parameter 0); exported as @ColonyStatsDialog. Draw order: the procedure draws no random number itself, and neither do 0x45845d (with 0x457fdd, 0x457f9c, 0x45803b and 0x441339), 0x43b1e0, 0x43b1b7, 0x43b177, 0x458d43 and GetStockObject; the row draw 0x4586fe reaches 0x42a312 only as a forecast (through 0x43f3b8, and 0x43f4b5 for a research row), which skips its only draw, the Art roll at 0x42a497 (skipped at 0x42a47c; spec .344005); the commands 0x45858f give their own draw order (the list entry open 0x4584b5 and the Advice message box); while the dialog is open its modal message loop lets the main window's timer run the copy check, one first-generator draw a tick from turn 20 (spec .496108).

## Pseudocode

```
frame push ebp; mov ebp, esp                                  ; 0x458d61-0x458d62
u32 message = argument 2     # Windows message number         ; 0x458d64
if message > 0x111 (signed)                                  ; 0x458d67-0x458d6c
    if message == 0x135     # WM_CTLCOLORBTN (message - 0x135) ; 0x458d91-0x458d96
        return DialogButtonBackgroundBrushChoose 0x43b1b7(argument 3 device context, argument 4 control)     # the pattern brush for a check or radio box (id above 9), else 0; jumps to the frame exit ; 0x458dc3-0x458dce
    else if message == 0x136     # WM_CTLCOLORDLG (message - 0x135 - 1) ; 0x458d98-0x458d99
        return GetStockObject 0x465b3f(1)     # LTGRAY_BRUSH, the light gray stock brush; jumps to the frame exit ; 0x458dd0-0x458dd7
    else if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x136 - 2); any other message above 0x111 jumps to return 0 below ; 0x458d9b-0x458da0
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device context, argument 4 control, u32[0x4dd8e0])     # 0x4dd8e0 background tile bitmap; returns the hollow brush; jumps to the frame exit ; 0x458dd9-0x458dea
    end
else if message == 0x111     # WM_COMMAND                    ; 0x458d6e
    StatisticsDialogCommand 0x45858f(argument 1 dialog, argument 3 word parameter)     # control id and notification code; the control (argument 4) is not passed ; 0x458dec-0x458df2
    return 1     # jumps to the frame exit                   ; 0x458df7-0x458dfc
else if message == 0x14     # WM_ERASEBKGND (message - 0x14) ; 0x458d70-0x458d73
    DialogBackgroundErase 0x43b1e0(argument 1 dialog)        ; 0x458db4-0x458db7
    return 1     # jumps to the frame exit                   ; 0x458dbc-0x458dc1
else if message == 0x2b     # WM_DRAWITEM (message - 0x14 - 0x17) ; 0x458d75-0x458d78
    StatisticsDialogListRowDraw 0x4586fe(argument 1 dialog, argument 3 control id, argument 4 draw-item record) ; 0x458dfe-0x458e07
    return 1     # jumps to the frame exit                   ; 0x458e0c-0x458e11
else if message == 0x2c     # WM_MEASUREITEM (message - 0x14 - 0x17 - 1) ; 0x458d7e-0x458d7f
    StatisticsDialogListRowMeasure 0x458d43(argument 3 control id, argument 4 measure-item record) ; 0x458e13-0x458e19
    return 1     # jumps to the frame exit                   ; 0x458e1e-0x458e23
else if message == 0x110     # WM_INITDIALOG (message - 0x14 - 0x17 - 1 - 0xe4); any other message jumps to return 0 below ; 0x458d85-0x458d8c
    StatisticsDialogInitialize 0x45845d(argument 1 dialog)   ; 0x458da5-0x458da8
    return 1     # jumps to the frame exit                   ; 0x458dad-0x458db2
end
return 0     # the dialog manager's default handling         ; 0x458e25
frame pop ebp; ret 0x10                                      ; 0x458e27-0x458e28
```
