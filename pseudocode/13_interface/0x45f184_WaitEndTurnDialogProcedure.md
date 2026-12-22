# 0x45f184 WaitEndTurnDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45f184 |
| Name | WaitEndTurnDialogProcedure |
| Range | 0x45f184-0x45f2b7 307 sha256:799bef15e1e1310671ebdb0fe073ccb9940905fb810196b353288949a3a0b5a7 |
| System | 13 |
| File | 13_interface/0x45f184_WaitEndTurnDialogProcedure.md |
| Status | written |
| Build order | 24 |
| Tracker | 2434 |
| Rules | F37.1; F37.11; UI U6.2 + T1 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (the Waiting For Opponents box, template 10400, modeless); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_CTLCOLORSTATIC: the device context; WM_COMMAND: the command id in the low 16 bits, and the whole value is the EndDialog result for ids 1 and 2); long_parameter:u32@[ebp+0x14] (WM_CTLCOLORSTATIC: the control; WM_DRAWITEM: the draw-item record, + 0x14 the control's window, + 0x18 its device context) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND and WM_DRAWITEM; the brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for everything else (the dialog manager's default handling) |
| Reads | 0x4a12ec:ptr text "Continue Turn"; 0x4a12f0:ptr text "Your opponents are still not done with their turns. While you wait you can keep working on your colony. This turn is not over until everyone either presses their End Turn button or the timer runs out."; 0x4a12f4:ptr text "Waiting For Opponents"; 0x4a12f8:ptr text "Wait for Opponents Advice" (Advice box title); 0x4a12fc:ptr text of the Advice box ("You are waiting for all players to end their turns. ..."); 0x4dd8e0:u32 background tile bitmap; 0x4dd920:u32 local player; 0x481afc frame record 2 of sprite group 014 (list 0x481adc), the box's and the Advice box's picture (address passed on); draw-item record + 0x14 (u32 control window), + 0x18 (u32 device context) |
| Writes | 0x4dd908:u32 modeless box handle (set to 0 by Continue Turn); player record + 8 turn done and the network command 54 through SendTakeBackEndTurn 0x4453e2 |
| Random | none |
| Calls | 0x465a61; 0x4659c5; 0x465a55; 0x465aaf; 0x441339 DialogPlaceCenteredUpperThird; 0x43acea PaintingDrawInOwnerDrawnControl; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x4453e2 SendTakeBackEndTurn; 0x4659a7; 0x45a5fc MessageBoxShow |
| Called by | ptr in 0x4356eb; export @WaitEndTurnDialog$qpvuiuil |
| Data | dialogs.json#dialogs; strings.json#tables.string_pointers; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

Dialog procedure of the modeless Waiting For Opponents box (template 10400, spec F37.11 .412799): on opening it removes OK and Shut Down (ids 1 and 10), renames Cancel "Continue Turn", sets text 8 and the title and centers the box; it paints the tiled background, the picture of control 7 (frame record 2 of group 014) and the labels' brush. Ids 1 and 2 (Continue Turn, the close box) take the end of turn back (0x4453e2, command 54), clear the handle 0x4dd908 and end the box with the whole wParam; Advice (9) shows the "Wait for Opponents Advice" message box.

## How it is used

Created with CreateDialogParamA by EndTurnCommand 0x4356eb (address pushed at 0x43574c), which keeps the handle in 0x4dd908; the message pump 0x4411b8 passes the box its keys through that handle, and the turn's end destroys the box through the same handle (0x436420-0x436436). Exported as @WaitEndTurnDialog. Draw order: it draws nothing itself and its callees have no draws of their own; while the Advice message box 0x45a5fc is open, the main window's timer step GameTimerStep 0x444445 can run, with the draws its file gives in order (movie tick, music tick, received commands, then the copy check 0x42fe65 from turn 20); the network send 0x446945 does not wait here, as it is made for the local player (0x45f279, 0x446989).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                         ; 0x45f184-0x45f187
ptr dialog = argument 1     # the Waiting For Opponents box (template 10400, modeless) ; 0x45f188
u32 message = argument 2     # Windows message number         ; 0x45f18b
if message > 0x110 (signed)                                    ; 0x45f18e-0x45f193
    if message == 0x111, go to command     # WM_COMMAND (message - 0x111) ; 0x45f1ae-0x45f1b3
    if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x111 - 0x27) ; 0x45f1b9-0x45f1bc
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0])     # device context, control, 0x4dd8e0 background tile bitmap; returns the brush; jumps to the frame exit ; 0x45f253-0x45f264
    end
    return 0     # any other message above 0x110; jumps to the shared exit ; 0x45f1c2
else if message == 0x110     # WM_INITDIALOG                  ; 0x45f195
    DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 1))     # removes OK (id 1) ; 0x45f1c7-0x45f1d0
    DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 0xa))     # removes Shut Down (id 10) ; 0x45f1d5-0x45f1de
    DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 1))     # id 1 again: it is already gone, so GetDlgItem gives 0 and DestroyWindow fails, changing nothing ; 0x45f1e3-0x45f1ec
    SetDlgItemTextA 0x465a55(dialog, 2, u32[0x4a12ec])     # Cancel (id 2) renamed "Continue Turn" ; 0x45f1f1-0x45f1fa
    SetDlgItemTextA 0x465a55(dialog, 8, u32[0x4a12f0])     # text 8: "Your opponents are still not done with their turns. ..." ; 0x45f1ff-0x45f208
    SetWindowTextA 0x465aaf(dialog, u32[0x4a12f4])     # title "Waiting For Opponents" ; 0x45f20d-0x45f214
    DialogPlaceCenteredUpperThird 0x441339(dialog)             ; 0x45f219-0x45f21a
    return 1     # jumps to the frame exit                     ; 0x45f21f-0x45f224
else if message == 0x14     # WM_ERASEBKGND (message - 0x14)   ; 0x45f197-0x45f19a
    DialogBackgroundErase 0x43b1e0(dialog)                     ; 0x45f246-0x45f247
    return 1     # jumps to the frame exit                     ; 0x45f24c-0x45f251
else if message == 0x2b     # WM_DRAWITEM (message - 0x14 - 0x17); any owner-drawn control, no control id test (control 7 is the only one) ; 0x45f1a0-0x45f1a3
    # argument 4 is the draw-item record: + 0x14 the control's window, + 0x18 its device context
    PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14], u32[argument 4 + 0x18], 0x481afc)     # frame record 2 of sprite group 014 (list 0x481adc) ; 0x45f229-0x45f23a
    return 1     # jumps to the frame exit                     ; 0x45f23f-0x45f244
end
return 0     # any other message; jumps to the shared exit     ; 0x45f1a9

command: u16 command_id = u16 argument 3     # the command id, the low 16 bits of the wParam (the upper 16 bits of eax are 0 here) ; 0x45f266
if trunc16(command_id - 1) < 2 (unsigned)     # ids 1 and 2: Continue Turn (Cancel renamed, id 2), the close box (id 2); OK (id 1) was removed. The 32-bit decrement then a 16-bit subtraction of 2 that borrows ; 0x45f26a-0x45f26f
    SendTakeBackEndTurn 0x4453e2(u32[0x4dd920])     # command 54 for the 0x4dd920 local player: takes the end of turn back ; 0x45f279-0x45f27f
    u32[0x4dd908] = 0     # 0x4dd908 modeless box handle cleared ; 0x45f284-0x45f286
    EndDialog 0x4659a7(dialog, argument 3)     # the whole wParam is the result; on this modeless box Windows hides it but does not destroy it ; 0x45f28b-0x45f28f
    return 0     # jumps to the shared exit                    ; 0x45f294
else if trunc16(command_id - 9) == 0     # id 9, Advice (tested as (id - 3) - 6) ; 0x45f271-0x45f275
    MessageBoxShow 0x45a5fc(u32[0x4a12f8], u32[0x4a12fc], 4, 0, 0x481afc)     # title "Wait for Opponents Advice", text "You are waiting for all players to end their turns. ...", buttons 4 (OK), no help, picture frame record 2 of group 014; runs on into the shared exit ; 0x45f296-0x45f2ab
end
return 0     # any other id; shared exit                       ; 0x45f277, 0x45f2b0
frame pop ebx; pop ebp; ret 0x10                               ; 0x45f2b2-0x45f2b4
```
