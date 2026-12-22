# 0x43d569 SetupEnterNameDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43d569 |
| Name | SetupEnterNameDialogProcedure |
| Range | 0x43d569-0x43d642 217 sha256:aa63c7b26757735767c72945311d42a9dc5ccb294b93421892a1ce227ce994e9 |
| System | 1 |
| File | 01_setup_world/0x43d569_SetupEnterNameDialogProcedure.md |
| Status | written |
| Build order | 3 |
| Tracker | 1317 |
| Rules | F29.3 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of the Enter Name dialog 8980); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (wParam: device context for WM_CTLCOLORSTATIC; for WM_COMMAND the low 16 bits are the control id and the whole value is passed to EndDialog); long_parameter:u32@[ebp+0x14] (lParam: the static control's window for WM_CTLCOLORSTATIC) |
| Returns | i32@eax 1 for WM_ERASEBKGND; the brush from 0x43b177 for WM_CTLCOLORSTATIC; 0 for WM_INITDIALOG (the focus was set here), WM_COMMAND and any other message |
| Reads | 0x4a1620-0x4a1660:u8 network game name (64-byte text buffer, "Game 1" at first; shown in edit box 14); 0x4a1a5c:ptr text "Please name this game." (shown in control 8); 0x4dd8e0:u32 background tile picture (bitmap handle, 128 x 64) |
| Writes | 0x4a1620-0x4a1660:u8 network game name (filled from edit box 14 on OK, at most 63 characters and the ending 0) |
| Random | none |
| Calls | 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x465a55; 0x465a61; 0x465a1f; 0x4659f5; 0x4659ef; 0x441339 DialogPlaceCenteredUpperThird; 0x465971; 0x4659a7 |
| Called by | ptr in 0x43d642; export @GameNameDialog$qpvuiuil |
| Data | strings.json#tables.string_pointers; dialogs.json |
| Tests |  |

## What it does

Dialog procedure of Enter Name (8980): paints the tiled background (WM_ERASEBKGND, WM_CTLCOLORSTATIC); on opening shows the kept network game name in edit box 14 with all of it selected and the prompt "Please name this game." in control 8, and places the dialog; OK copies the edit box back into the name buffer (up to 63 characters) and ends the dialog with the whole wParam, Cancel ends it and keeps the old name.

## How it is used

Passed to DialogBoxParamA by SetupEnterNameDialogRun 0x43d642 (setup state 7); the name buffer is the session name the host state 12 gives NetMasterGame (0x43dc89).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x43d569-0x43d56c
ptr dialog = argument 1     # window of the Enter Name dialog 8980 ; 0x43d56d
u32 message = argument 2                                         ; 0x43d570
if message == 0x14     # WM_ERASEBKGND                           ; 0x43d573-0x43d576
{
    DialogBackgroundErase 0x43b1e0(dialog)     # tiles the background picture over the part to repaint ; 0x43d590-0x43d591
    return 1     # jumps to the frame exit                       ; 0x43d596-0x43d59b
}
else if message == 0x110     # WM_INITDIALOG; the code subtracts 0xfc more ; 0x43d578-0x43d57d
{
    SetDlgItemTextA 0x465a55(dialog, 14, 0x4a1620 network game name)     # the name edit box shows the name kept so far, "Game 1" at first ; 0x43d5b6-0x43d5be
    SetDlgItemTextA 0x465a55(dialog, 8, u32[0x4a1a5c] text "Please name this game.") ; 0x43d5c3-0x43d5cc
    SetFocus 0x465a1f(GetDlgItem 0x465a61(dialog, 14))           ; 0x43d5d1-0x43d5da
    SendDlgItemMessageA 0x4659f5(dialog, 14, 0xb1 EM_SETSEL, 0, -1)     # selects the whole name ; 0x43d5df-0x43d5eb
    SetActiveWindow 0x4659ef(GetDlgItem 0x465a61(dialog, 14))    ; 0x43d5f0-0x43d5f9
    DialogPlaceCenteredUpperThird 0x441339(dialog)     # places the dialog: centered across, a third of the way down the screen ; 0x43d5fe-0x43d5ff
    return 0     # the focus was set here; jumps to the frame exit ; 0x43d604-0x43d606
}
else if message == 0x111     # WM_COMMAND; the code subtracts 1 more ; 0x43d57f-0x43d580
{
    u16 control = trunc16(argument 3)     # low 16 bits of the wParam: the control id ; 0x43d608
    if control == 1     # OK; the code subtracts 1 and tests for 0  ; 0x43d60c-0x43d60f
    {
        GetDlgItemTextA 0x465971(dialog, 14, 0x4a1620 network game name, 0x3f (at most 63 characters and the ending 0)) ; 0x43d618-0x43d622
        EndDialog 0x4659a7(dialog, argument 3)     # the whole wParam is the dialog's result ; 0x43d627-0x43d62b
        go on to return 0                                        ; 0x43d630
    }
    else if control == 2     # Cancel: the name is kept as it was ; 0x43d611-0x43d614
    {
        EndDialog 0x4659a7(dialog, argument 3)                   ; 0x43d632-0x43d636
    }
    else
    {
        go on to return 0     # any other control                ; 0x43d616
    }
}
else if message == 0x138     # WM_CTLCOLORSTATIC; the code subtracts 0x27 more ; 0x43d586-0x43d589
{
    return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device context, argument 4 control window, u32[0x4dd8e0] background tile picture)     # the brush for the static control; jumps to the frame exit ; 0x43d5a0-0x43d5ac, 0x43d5b1
}
else
{
    go on to return 0     # any other message                    ; 0x43d58b
}
return 0     # not handled                                       ; 0x43d63b
frame pop ebx; pop ebp; ret 0x10                                 ; 0x43d63d-0x43d63f
```
