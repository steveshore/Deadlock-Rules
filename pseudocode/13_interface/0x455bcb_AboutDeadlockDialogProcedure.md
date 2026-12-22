# 0x455bcb AboutDeadlockDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x455bcb |
| Name | AboutDeadlockDialogProcedure |
| Range | 0x455bcb-0x455c5a 143 sha256:3001734b0c304f496ab17e2847e144d48f9381b69e5f6e85a535b0cdc46987c4 |
| System | 13 |
| File | 13_interface/0x455bcb_AboutDeadlockDialogProcedure.md |
| Status | written |
| Build order | 6 |
| Tracker | 1905 |
| Rules | UI U6.2 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (About Deadlock, template 10000); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_COMMAND: the command id in the low 16 bits; WM_CTLCOLORSTATIC: the device context); long_parameter:u32@[ebp+0x14] (WM_CTLCOLORSTATIC: the control window; WM_DRAWITEM: the draw-item record) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_COMMAND, WM_ERASEBKGND and WM_DRAWITEM; the brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for everything else |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64); 0x481c0c:address frame record 19 of sprite group 014, the picture of the dialog (address passed on); long_parameter + 0x14 (u32 control window) and + 0x18 (u32 device context) of the draw-item record |
| Writes | none |
| Random | none |
| Calls | 0x441339 DialogPlaceCenteredUpperThird; 0x455bb4 AboutDeadlockDialogCommand; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43acea PaintingDrawInOwnerDrawnControl |
| Called by | ptr in 0x435a69; export @AboutDialog$qpvuiuil |
| Data | dialogs.json; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

The dialog procedure of About Deadlock (10000): it centers the box at opening, passes commands to 0x455bb4 (OK closes), paints the background and label colors, and draws picture 0x481c0c in its owner-drawn control.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x455bcb-0x455bcc
u32 message = argument 2     # Windows message number ; 0x455bce
if message > 0x110 (signed) ; 0x455bd1-0x455bd6
    if message == 0x111     # WM_COMMAND ; 0x455be6-0x455beb
        AboutDeadlockDialogCommand 0x455bb4(argument 1 dialog, argument 3) ; 0x455c03-0x455c09
        return 1     # jumps to the frame exit ; 0x455c0e-0x455c13
    else if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x111 - 0x27); any other message above 0x110 returns 0 below (the jump at 0x455bf2) ; 0x455bed-0x455bf2
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control_window, u32[0x4dd8e0] background_tile_bitmap)     # the brush ; 0x455c24-0x455c35
    end
else if message == 0x110     # WM_INITDIALOG ; 0x455bd8
    DialogPlaceCenteredUpperThird 0x441339(argument 1 dialog) ; 0x455bf4-0x455bf7
    return 1     # jumps to the frame exit ; 0x455bfc-0x455c01
else if message == 0x14     # WM_ERASEBKGND ; 0x455bda-0x455bdd
    DialogBackgroundErase 0x43b1e0(argument 1 dialog) ; 0x455c15-0x455c18
    return 1     # jumps to the frame exit ; 0x455c1d-0x455c22
else if message == 0x2b     # WM_DRAWITEM (message - 0x14 - 0x17): owner-drawn control 7, the only one; any other message returns 0 below (the jump at 0x455be4) ; 0x455bdf-0x455be4
    PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14] control_window, u32[argument 4 + 0x18] device_context, 0x481c0c)     # argument 4 is the draw-item record, read again for each field; 0x481c0c: frame record 19 of sprite group 014 ; 0x455c37-0x455c48
    return 1     # jumps to the frame exit ; 0x455c4d-0x455c52
end
return 0 ; 0x455c54
frame pop ebp; ret 0x10 ; 0x455c56-0x455c57
```
