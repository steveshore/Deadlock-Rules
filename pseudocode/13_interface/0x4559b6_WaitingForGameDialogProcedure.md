# 0x4559b6 WaitingForGameDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4559b6 |
| Name | WaitingForGameDialogProcedure |
| Range | 0x4559b6-0x455a8f 217 sha256:e1ad8abeade6952fa8b629adf4416c7d3cca0236ac9a8ca68f91aa3518860389 |
| System | 13 |
| File | 13_interface/0x4559b6_WaitingForGameDialogProcedure.md |
| Status | written |
| Build order | 6 |
| Tracker | 1900 |
| Rules | UI U1.2 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (the Waiting for Game box, template 10400, modeless); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_COMMAND: the command id in the low 16 bits; WM_CTLCOLORSTATIC: the device context; WM_TIMER: the timer id); long_parameter:u32@[ebp+0x14] (WM_CTLCOLORSTATIC: the control window; WM_DRAWITEM: the draw-item record) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_COMMAND, WM_ERASEBKGND and WM_DRAWITEM; the brush of 0x43b177 for WM_CTLCOLORSTATIC; under Mplayer the result of 0x41104d for timer 2 and 1 for WM_DESTROY and any other timer; 0 for everything else |
| Reads | 0x4b4cac:u32 MPLAYER mode; 0x4dd8e0:u32 background tile bitmap (128 x 64); 0x481afc:address frame record 2 of sprite group 014, the picture of the box (address passed on); long_parameter + 0x14 (u32 control window) and + 0x18 (u32 device context) of the draw-item record |
| Writes | none |
| Random | none |
| Calls | 0x455908 WaitingForGameDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x45595f WaitingForGameDialogCommand; 0x43acea PaintingDrawInOwnerDrawnControl; 0x41104d WaitingForGameDialogMplayerTimerTick; 0x4111ad WaitingForGameDialogMplayerTimerStop |
| Called by | ptr in 0x43cc73; export @SlaveWaitDialog$qpvuiuil |
| Data | dialogs.json; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

The dialog procedure of the modeless Waiting for Game box (10400): initialization, commands, background and label colors, and picture 0x481afc in its owner-drawn control. Under Mplayer timer 2 runs the countdown step 0x41104d, and any other timer message or the box's destruction stops the timer (0x4111ad).

## How it is used

Opened by 0x43cc73 on a joining computer and, in a game launched from Mplayer, on every computer that is not the game master (UI U1.2); exported as @SlaveWaitDialog.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x4559b6-0x4559b7
u32 message = argument 2     # Windows message number ; 0x4559b9
if message > 0x110 (signed) ; 0x4559bc-0x4559c1
    if message == 0x111     # WM_COMMAND ; 0x4559dd-0x4559e2
        WaitingForGameDialogCommand 0x45595f(argument 1 dialog, argument 3) ; 0x455a27-0x455a2d
        return 1     # jumps to the frame exit ; 0x455a32-0x455a37
    else if message == 0x113     # WM_TIMER (message - 0x111 - 2) ; 0x4559e4-0x4559e7
        if u32[0x4b4cac] mplayer_mode != 0 and argument 3 == 2     # timer id 2, the one-second countdown ; 0x455a56-0x455a63
            return WaitingForGameDialogMplayerTimerTick 0x41104d(argument 1 dialog, 1)     # 1 on the step that stops the timer, else 0; second argument 1: repaint text 8 ; 0x455a65-0x455a6f
        end
        # any other timer message goes on at the timer stop below
    else if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x113 - 0x25) ; 0x4559e9-0x4559ec
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control_window, u32[0x4dd8e0] background_tile_bitmap)     # the brush ; 0x455a14-0x455a25
    else
        return 0     # any other message above 0x110 ; 0x4559ee, 0x455a89
    end
else if message == 0x110     # WM_INITDIALOG ; 0x4559c3
    WaitingForGameDialogInitialize 0x455908(argument 1 dialog) ; 0x4559f3-0x4559f6
    return 1     # jumps to the frame exit ; 0x4559fb-0x455a00
else if message == 2     # WM_DESTROY: goes on at the timer stop below ; 0x4559c5-0x4559c8
    # nothing more here
else if message == 0x14     # WM_ERASEBKGND (message - 2 - 0x12) ; 0x4559ce-0x4559d1
    DialogBackgroundErase 0x43b1e0(argument 1 dialog) ; 0x455a05-0x455a08
    return 1     # jumps to the frame exit ; 0x455a0d-0x455a12
else if message == 0x2b     # WM_DRAWITEM (message - 0x14 - 0x17): owner-drawn control 7, the only one; the id is not tested ; 0x4559d3-0x4559d6
    PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14] control_window, u32[argument 4 + 0x18] device_context, 0x481afc)     # argument 4 is the draw-item record, read again for each field; 0x481afc: frame record 2 of sprite group 014 ; 0x455a39-0x455a4a
    return 1     # jumps to the frame exit ; 0x455a4f-0x455a54
else
    return 0     # any other message below 0x110 ; 0x4559d8, 0x455a89
end
# WM_DESTROY and every timer message that is not the countdown's
if u32[0x4b4cac] mplayer_mode != 0 ; 0x455a71-0x455a78
    WaitingForGameDialogMplayerTimerStop 0x4111ad(argument 1 dialog) ; 0x455a7a-0x455a7d
    return 1     # jumps to the frame exit ; 0x455a82-0x455a87
end
return 0 ; 0x455a89
frame pop ebp; ret 0x10 ; 0x455a8b-0x455a8c
```
