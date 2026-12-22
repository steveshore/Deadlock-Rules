# 0x43b971 HelpDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43b971 |
| Name | HelpDialogProcedure |
| Range | 0x43b971-0x43b9d9 104 sha256:a6b37755b83865539fb473556237eab13e2c640b6e94b1287c7bb3ed6fdddc41 |
| System | 13 |
| File | 13_interface/0x43b971_HelpDialogProcedure.md |
| Status | written |
| Build order | 10 |
| Tracker | 1276 |
| Rules | F37.3 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window of the Deadlock Help dialog 10300); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (wParam: device context for WM_CTLCOLORSTATIC; for WM_COMMAND the control id in the low 16 bits and the notification code in the high 16 bits); long_parameter:u32@[ebp+0x14] (lParam: the help entry to show first for WM_INITDIALOG; the static control's window for WM_CTLCOLORSTATIC) |
| Returns | i32@eax 1 for WM_ERASEBKGND, WM_INITDIALOG and WM_COMMAND; the brush from 0x43b177 for WM_CTLCOLORSTATIC; 0 for any other message |
| Reads | 0x4dd8e0:u32 background tile picture (bitmap handle) |
| Writes | none |
| Random | none |
| Calls | 0x43b795 HelpDialogInitialize; 0x43b7cf HelpDialogCommand; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose |
| Called by | ptr in 0x43b9d9; export @HelpDialog$qpvuiuil |
| Data | dialogs.json#dialogs.10300 |
| Tests |  |

## What it does

The Deadlock Help dialog procedure: it paints the background (0x43b1e0) and the labels' brush (0x43b177), hands WM_INITDIALOG with the entry to show first to HelpDialogInitialize 0x43b795 and every WM_COMMAND to HelpDialogCommand 0x43b7cf, and leaves every other message to Windows.

## How it is used

Passed as the procedure to DialogBoxParamA by HelpDialogOpenAtEntry 0x43b9d9, the only opener of dialog 10300, which gives the entry (root, topic or a topic's child) as the long parameter. Draw order: it draws nothing itself; the draws in the dialog come through its callees: 0x43b795 and 0x43b7cf show entries through 0x43b4d7 (one draw of 0x42a970 at 0x42a9e8 for an entry whose clip number is 1353).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43b971-0x43b972
u32 message = argument 2     # Windows message number            ; 0x43b974
if message == 0x14     # WM_ERASEBKGND                           ; 0x43b977-0x43b97a
{
    DialogBackgroundErase 0x43b1e0(argument 1 dialog)     # tiles the background picture over the part to repaint ; 0x43b9b1-0x43b9b4
    return 1     # jumps to the frame exit                       ; 0x43b9b9-0x43b9be
}
else if message == 0x110     # WM_INITDIALOG; the code subtracts 0xfc more ; 0x43b97c-0x43b981
{
    HelpDialogInitialize 0x43b795(argument 1 dialog, argument 4 long parameter: the help entry to show first) ; 0x43b98d-0x43b993
    return 1     # Windows gives the focus to the first control that takes it; jumps to the frame exit ; 0x43b998-0x43b99d
}
else if message == 0x111     # WM_COMMAND; the code subtracts 1 more ; 0x43b983-0x43b984
{
    HelpDialogCommand 0x43b7cf(argument 1 dialog, argument 3 word parameter: control id in the low 16 bits, notification code in the high 16 bits) ; 0x43b99f-0x43b9a5
    return 1     # jumps to the frame exit                       ; 0x43b9aa-0x43b9af
}
else if message == 0x138     # WM_CTLCOLORSTATIC; the code subtracts 0x27 more ; 0x43b986-0x43b989
{
    return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device context, argument 4 control window, u32[0x4dd8e0] background tile picture)     # the brush for the static control; jumps to the frame exit ; 0x43b9c0-0x43b9cc, 0x43b9d1
}
else
{
    go on to return 0     # any other message                    ; 0x43b98b
}
return 0     # not handled: Windows does its default work        ; 0x43b9d3
frame pop ebp; ret 0x10     # returns in eax                     ; 0x43b9d5-0x43b9d6
```
