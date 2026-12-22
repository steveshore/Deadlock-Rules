# 0x459805 SetupGameOptionsDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x459805 |
| Name | SetupGameOptionsDialogProcedure |
| Range | 0x459805-0x4598ab 166 sha256:2fdf4aa6155173ec6263aa61910bfb06403a030df04eeac007fa7a14fe502b92 |
| System | 13 |
| File | 13_interface/0x459805_SetupGameOptionsDialogProcedure.md |
| Status | written |
| Build order | 6 |
| Tracker | 1952 |
| Rules | UI U6.1 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (the setup Game Options box, template 9000); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_COMMAND: the control id in the low 16 bits; WM_CTLCOLORSTATIC and WM_CTLCOLORBTN: the device context); long_parameter:u32@[ebp+0x14] (WM_COMMAND: the control window; WM_CTLCOLORSTATIC and WM_CTLCOLORBTN: the control; WM_DRAWITEM: the draw-item record, + 0x14 control window, + 0x18 device context) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_COMMAND, WM_ERASEBKGND and WM_DRAWITEM; the brush of 0x43b177 for WM_CTLCOLORSTATIC; the brush of 0x43b1b7 or 0 for WM_CTLCOLORBTN; 0 for everything else |
| Reads | 0x4dd8e0:u32 background tile bitmap; 0x481b6c:frame record 9 of sprite group 014, 64 x 64 (the address is passed only) |
| Writes | none |
| Random | none |
| Calls | 0x459273 SetupGameOptionsDialogInitialize; 0x45957c SetupGameOptionsDialogCommand; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43b1e0 DialogBackgroundErase; 0x43b1b7 DialogButtonBackgroundBrushChoose; 0x43acea PaintingDrawInOwnerDrawnControl |
| Called by | ptr in 0x43d526; export @GameOptionsDialog$qpvuiuil |
| Data | dialogs.json#dialogs.9000; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

The dialog procedure of the setup Game Options (9000): passes the initialization to 0x459273 and the commands to 0x45957c, tiles the background, gives the brushes of labels and of check and radio boxes, and draws the Oolan picture (frame 9 of sprite group 014) in the owner-drawn control.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x459805-0x459806
u32 message = argument 2     # Windows message number; matched by compares and subtractions ; 0x459808
if message > 0x111 (signed)                                      ; 0x45980b-0x459810
    if message == 0x135     # WM_CTLCOLORBTN                     ; 0x459827-0x45982c
        return DialogButtonBackgroundBrushChoose 0x43b1b7(argument 3, argument 4)     # device context, button window; jumps to the frame exit ; 0x45987b-0x459886
    else if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x135 - 3) ; 0x45982e-0x459831
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0])     # device context, control, 0x4dd8e0 background tile bitmap; returns the brush ; 0x459859-0x45986a
    end
    # any other message above 0x111 returns 0 below              ; 0x459833
else if message == 0x111     # WM_COMMAND                        ; 0x459812
    SetupGameOptionsDialogCommand 0x45957c(argument 1, argument 3, argument 4)     # dialog, wParam, lParam ; 0x459844-0x45984d
    return 1                                                     ; 0x459852-0x459857
else if message == 0x14     # WM_ERASEBKGND                      ; 0x459814-0x459817
    DialogBackgroundErase 0x43b1e0(argument 1)                   ; 0x45986c-0x45986f
    return 1                                                     ; 0x459874-0x459879
else if message == 0x2b     # WM_DRAWITEM (message - 0x14 - 0x17); the control id is not tested ; 0x459819-0x45981c
    # argument 4 is the draw-item record: + 0x14 control window, + 0x18 device context; the picture is frame record 9 of sprite group 014, 64 x 64
    PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14], u32[argument 4 + 0x18], 0x481b6c) ; 0x459888-0x459899
    return 1                                                     ; 0x45989e-0x4598a3
else if message == 0x110     # WM_INITDIALOG (message - 0x14 - 0x17 - 0xe5) ; 0x45981e-0x459823
    SetupGameOptionsDialogInitialize 0x459273(argument 1)        ; 0x459835-0x459838
    return 1                                                     ; 0x45983d-0x459842
end
# any other message                                              ; 0x459825
return 0                                                         ; 0x4598a5
frame pop ebp; ret 0x10                                          ; 0x4598a7-0x4598a8
```
