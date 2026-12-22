# 0x444894 CommandCodeInputDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x444894 |
| Name | CommandCodeInputDialogProcedure |
| Range | 0x444894-0x444a4a 438 sha256:c741cc1498dd5058a44b46a0f6ba415907cf4f000f14223f68ffea146b34bba4 |
| System | 13 |
| File | 13_interface/0x444894_CommandCodeInputDialogProcedure.md |
| Status | written |
| Build order | 3 |
| Tracker | 1477 |
| Rules | F37.8; UI U6.6 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of the Command Code Input dialog 8800); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (wParam: device context for WM_CTLCOLORSTATIC; for WM_COMMAND its low 16 bits are the control id); long_parameter:u32@[ebp+0x14] (lParam: the static control's window for WM_CTLCOLORSTATIC) |
| Returns | i32@eax 1 for WM_ERASEBKGND; the brush from 0x43b177 for WM_CTLCOLORSTATIC; 0 for WM_INITDIALOG (the focus was set here), WM_COMMAND and any other message |
| Reads | 0x4dd8e0:u32 background tile picture (bitmap handle, 128 x 64); 0x480060-0x480087:u8 the five command code texts, one after the other ('MAKE IT SO' at 0x480060, 'GHOTI' at 0x48006b, 'FRODO' at 0x480071, 'TOUCHE' at 0x480077, 'SAGE RAT' at 0x48007e) |
| Writes | none |
| Random | none |
| Calls | 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x465a61; 0x465a1f; 0x4659f5; 0x441339 DialogPlaceCenteredUpperThird; 0x465971; 0x4631f4 TextToUpperCase; 0x4659a7 |
| Called by | ptr in 0x444a4a; export @GetCommandDialog$qpvuiuil |
| Data | menus_keys.json#command_codes; dialogs.json#dialogs.8800; strings.json#tables.code_literals |
| Tests |  |

## What it does

The Command Code Input dialog procedure: it paints the background and the labels, gives the code edit box (control 14) the focus with its text selected and places the dialog; OK reads at most 62 characters, upper-cases a to z and ends the dialog with 1 to 5 for the first of MAKE IT SO, GHOTI, FRODO, TOUCHE and SAGE RAT that the whole text equals, else with -1; id 2 (Esc, the close box) ends it with -1.

## How it is used

Opened only by the command 961 opener 0x444a4a (DialogBoxParamA, template 8800), which runs the code's action for results 1 to 5 and does nothing for -1.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x40; push ebx           ; 0x444894-0x44489a
# local_0x40 is command_text: a 64-byte text buffer at [ebp - 0x40]
ptr dialog = argument 1     # window of the Command Code Input dialog 8800 ; 0x44489b
u32 message = argument 2                                         ; 0x44489e
if message == 0x14     # WM_ERASEBKGND                           ; 0x4448a1-0x4448a4
{
    DialogBackgroundErase 0x43b1e0(dialog)     # tiles the background picture over the part to repaint ; 0x4448ba-0x4448bb
    return 1     # jumps to the frame exit                       ; 0x4448c0-0x4448c5
}
else if message == 0x110     # WM_INITDIALOG; the code subtracts 0xfc more ; 0x4448a6-0x4448ab
{
    SetFocus 0x465a1f(GetDlgItem 0x465a61(dialog, 14))     # the code edit box ; 0x4448e0-0x4448e9
    SendDlgItemMessageA 0x4659f5(dialog, 14, 0xb1 EM_SETSEL, 0, -1)     # selects the whole text of the edit box ; 0x4448ee-0x4448fa
    DialogPlaceCenteredUpperThird 0x441339(dialog)     # places the dialog: centered across, a third of the way down the screen ; 0x4448ff-0x444900
    go on to return 0     # the focus was set here               ; 0x444905
}
else if message == 0x111     # WM_COMMAND; the code subtracts 1 more ; 0x4448ad-0x4448ae
{
    u16 control = u16 argument 3     # low 16 bits of the wParam: the control id; the notification code is not looked at ; 0x44490a
    if control == 1     # OK; the code subtracts 1 and tests for 0 ; 0x44490e-0x444911
    {
        GetDlgItemTextA 0x465971(dialog, 14, address of command_text, 0x3f (at most 62 characters and the ending 0)) ; 0x444921-0x44492a
        TextToUpperCase 0x4631f4(address of command_text)     # a to z become A to Z; cdecl, pop ecx removes the argument ; 0x44492f-0x444938
        # compare the text with "MAKE IT SO" (result 1), character by character up to the ending 0
        ptr typed = address of command_text                      ; 0x444939
        ptr code = 0x480060 "MAKE IT SO"                         ; 0x44493c
        # u8 character: the character being compared (register cl)
        while character != 0     # tested at the end of each pass; the first pass always runs; two characters per pass ; 0x444959-0x44495b
        {
            character = u8[typed]                                ; 0x444941
            if character != u8[code], go to try_ghoti            ; 0x444943-0x444945
            if character == 0, break     # equal up to the ending 0 ; 0x444947-0x444949
            character = u8[typed + 1]                            ; 0x44494b
            if character != u8[code + 1], go to try_ghoti        ; 0x44494e-0x444951
            typed = typed + 2                                    ; 0x444953
            code = code + 2                                      ; 0x444956
        }
        if character != 0, go to try_ghoti     # the jump tests the flags of the last character test; never taken, as both ways out of the loop end on a zero character ; 0x44495d
        EndDialog 0x4659a7(dialog, 1)     # "MAKE IT SO"         ; 0x44495f-0x444962
        go on to return 0                                        ; 0x444967
        # compare the text with "GHOTI" (result 2), character by character up to the ending 0
        try_ghoti: typed = address of command_text               ; 0x44496c
        code = 0x48006b "GHOTI"                                  ; 0x44496f
        while character != 0     # tested at the end of each pass; the first pass always runs; two characters per pass ; 0x44498c-0x44498e
        {
            character = u8[typed]                                ; 0x444974
            if character != u8[code], go to try_frodo            ; 0x444976-0x444978
            if character == 0, break     # equal up to the ending 0 ; 0x44497a-0x44497c
            character = u8[typed + 1]                            ; 0x44497e
            if character != u8[code + 1], go to try_frodo        ; 0x444981-0x444984
            typed = typed + 2                                    ; 0x444986
            code = code + 2                                      ; 0x444989
        }
        if character != 0, go to try_frodo     # the jump tests the flags of the last character test; never taken, as both ways out of the loop end on a zero character ; 0x444990
        EndDialog 0x4659a7(dialog, 2)     # "GHOTI"              ; 0x444992-0x444995
        go on to return 0                                        ; 0x44499a
        # compare the text with "FRODO" (result 3), character by character up to the ending 0
        try_frodo: typed = address of command_text               ; 0x44499f
        code = 0x480071 "FRODO"                                  ; 0x4449a2
        while character != 0     # tested at the end of each pass; the first pass always runs; two characters per pass ; 0x4449bf-0x4449c1
        {
            character = u8[typed]                                ; 0x4449a7
            if character != u8[code], go to try_touche           ; 0x4449a9-0x4449ab
            if character == 0, break     # equal up to the ending 0 ; 0x4449ad-0x4449af
            character = u8[typed + 1]                            ; 0x4449b1
            if character != u8[code + 1], go to try_touche       ; 0x4449b4-0x4449b7
            typed = typed + 2                                    ; 0x4449b9
            code = code + 2                                      ; 0x4449bc
        }
        if character != 0, go to try_touche     # the jump tests the flags of the last character test; never taken, as both ways out of the loop end on a zero character ; 0x4449c3
        EndDialog 0x4659a7(dialog, 3)     # "FRODO"              ; 0x4449c5-0x4449c8
        go on to return 0                                        ; 0x4449cd
        # compare the text with "TOUCHE" (result 4), character by character up to the ending 0
        try_touche: typed = address of command_text              ; 0x4449cf
        code = 0x480077 "TOUCHE"                                 ; 0x4449d2
        while character != 0     # tested at the end of each pass; the first pass always runs; two characters per pass ; 0x4449ef-0x4449f1
        {
            character = u8[typed]                                ; 0x4449d7
            if character != u8[code], go to try_sage_rat         ; 0x4449d9-0x4449db
            if character == 0, break     # equal up to the ending 0 ; 0x4449dd-0x4449df
            character = u8[typed + 1]                            ; 0x4449e1
            if character != u8[code + 1], go to try_sage_rat     ; 0x4449e4-0x4449e7
            typed = typed + 2                                    ; 0x4449e9
            code = code + 2                                      ; 0x4449ec
        }
        if character != 0, go to try_sage_rat     # the jump tests the flags of the last character test; never taken, as both ways out of the loop end on a zero character ; 0x4449f3
        EndDialog 0x4659a7(dialog, 4)     # "TOUCHE"             ; 0x4449f5-0x4449f8
        go on to return 0                                        ; 0x4449fd
        # compare the text with "SAGE RAT" (result 5), character by character up to the ending 0
        try_sage_rat: typed = address of command_text            ; 0x4449ff
        code = 0x48007e "SAGE RAT"                               ; 0x444a02
        while character != 0     # tested at the end of each pass; the first pass always runs; two characters per pass ; 0x444a1f-0x444a21
        {
            character = u8[typed]                                ; 0x444a07
            if character != u8[code], go to no_code              ; 0x444a09-0x444a0b
            if character == 0, break     # equal up to the ending 0 ; 0x444a0d-0x444a0f
            character = u8[typed + 1]                            ; 0x444a11
            if character != u8[code + 1], go to no_code          ; 0x444a14-0x444a17
            typed = typed + 2                                    ; 0x444a19
            code = code + 2                                      ; 0x444a1c
        }
        if character != 0, go to no_code     # the jump tests the flags of the last character test; never taken, as both ways out of the loop end on a zero character ; 0x444a23
        EndDialog 0x4659a7(dialog, 5)     # "SAGE RAT"           ; 0x444a25-0x444a28
        go on to return 0                                        ; 0x444a2d
        no_code: EndDialog 0x4659a7(dialog, -1)     # no code is equal: the opener 0x444a4a does nothing ; 0x444a2f-0x444a32
        go on to return 0                                        ; 0x444a37
    }
    else if control == 2     # Cancel id: Esc or the close box; the code subtracts 1 more ; 0x444913-0x444916
    {
        EndDialog 0x4659a7(dialog, -1)                           ; 0x444a39-0x444a3c
    }
    else
    {
        go on to return 0     # any other control                ; 0x44491c
    }
}
else if message == 0x138     # WM_CTLCOLORSTATIC; the code subtracts 0x27 more ; 0x4448b0-0x4448b3
{
    return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device context, argument 4 control window, u32[0x4dd8e0] background tile picture)     # the brush for the static control; jumps to the frame exit ; 0x4448ca-0x4448d6, 0x4448db
}
else
{
    go on to return 0     # any other message                    ; 0x4448b5
}
return 0     # every message but WM_ERASEBKGND and WM_CTLCOLORSTATIC ; 0x444a41
frame pop ebx; mov esp, ebp; pop ebp; ret 0x10                   ; 0x444a43-0x444a47
```
