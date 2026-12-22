# 0x459008 SetupCustomDifficultyDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x459008 |
| Name | SetupCustomDifficultyDialogProcedure |
| Range | 0x459008-0x45915c 340 sha256:958a40a13962fbc0fe7abef22ed45b14d9267a207e91b0b4a8e8a60fe5c29263 |
| System | 12 |
| File | 12_computer_players/0x459008_SetupCustomDifficultyDialogProcedure.md |
| Status | written |
| Build order | 6 |
| Tracker | 2433 |
| Rules | F33.4; UI U6.4 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of the Custom Difficulty Settings dialog 18200); message:u32@[ebp+0xc] (window message); wParam:u32@[ebp+0x10] (WM_COMMAND: low 16 bits the control id; WM_CTLCOLORSTATIC and WM_CTLCOLORBTN: the device context); lParam:u32@[ebp+0x14] (WM_CTLCOLORSTATIC and WM_CTLCOLORBTN: the control window; WM_DRAWITEM: pointer to the DRAWITEMSTRUCT) |
| Returns | i32@eax 1 for WM_ERASEBKGND and WM_DRAWITEM; the brush from 0x43b177 for WM_CTLCOLORSTATIC and from 0x43b1b7 for WM_CTLCOLORBTN; 0 for WM_INITDIALOG, WM_COMMAND and every other message |
| Reads | 0x47fb5c:u32 computer flags; 0x57ebd4:u32 computer flags kept for Cancel; 0x4a1054:u32 text "Oolan's Advice" (message box title); 0x4a1440:u32 text of the Custom Difficulty advice; 0x481b6c:address picture record passed to the message box 0x45a5fc and drawn by 0x43acea (the address is used as a number); 0x4dd8e0:u32 background tile bitmap (128 x 64); lParam+0x14:u32 DRAWITEMSTRUCT control window; lParam+0x18:u32 DRAWITEMSTRUCT device context |
| Writes | 0x57ebd4:u32 computer flags kept for Cancel (on WM_INITDIALOG); 0x47fb5c:u32 computer flags (bit box - 10 flipped on a click of boxes 10 to 21; put back from 0x57ebd4 on Cancel) |
| Random | none |
| Calls | 0x4659e3; 0x441339 DialogPlaceCenteredUpperThird; 0x4659a7; 0x45a5fc MessageBoxShow; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43b1e0 DialogBackgroundErase; 0x43b1b7 DialogButtonBackgroundBrushChoose; 0x43acea PaintingDrawInOwnerDrawnControl |
| Called by | ptr in 0x45957c; export @CustomAISettingsDialog$qpvuiuil |
| Data | dialogs.json; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Dialog procedure of Custom Difficulty Settings (18200, F33.4, UI U6.4): on opening keeps the computer flags 0x47fb5c in 0x57ebd4, ticks boxes 10 to 22 from bits 0 to 12 and places the dialog (0x441339); a click on box 10 to 21 flips bit box - 10 at once, OK ends the dialog with 1, Cancel puts the kept flags back and ends it with 2, Advice (9) shows Oolan's note (0x45a5fc). It also tiles the background (WM_ERASEBKGND, WM_CTLCOLORSTATIC), gives button brushes (WM_CTLCOLORBTN) and draws picture 0x481b6c (WM_DRAWITEM).

## How it is used

Passed to DialogBoxParamA by SetupGameOptionsDialogCommand 0x45957c (call 0x4597e3), which sets the skill 0x47fb58 to 5 (Custom) when the result is not 2 (Cancel).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x459008-0x45900b
u32 message = argument 2                                         ; 0x45900c
# the message is matched by compares and subtractions: 0x111, 0x14, 0x2b, 0x110, 0x135, 0x138
if message > 0x111 (signed), go to above_command                ; 0x45900f-0x459014
if message == 0x111, go to command     # WM_COMMAND             ; 0x459016
if message - 0x14 == 0, go to erase_background     # WM_ERASEBKGND ; 0x459018-0x45901b
if message - 0x14 - 0x17 == 0, go to draw_item     # 0x2b WM_DRAWITEM ; 0x459021-0x459024
if message - 0x14 - 0x17 - 0xe5 == 0, go to init_dialog     # 0x110 WM_INITDIALOG ; 0x45902a-0x45902f
go to not_handled                                                ; 0x459031
above_command: if message - 0x135 == 0, go to button_color     # WM_CTLCOLORBTN ; 0x459036-0x45903b
if message - 0x135 - 3 == 0, go to static_color     # 0x138 WM_CTLCOLORSTATIC ; 0x459041-0x459044
go to not_handled                                                ; 0x45904a

# WM_INITDIALOG: keep the flags the dialog opened with, tick boxes 10 to 22 from bits 0 to 12, place the dialog
init_dialog: u32[0x57ebd4] = u32[0x47fb5c]     # 0x57ebd4 computer flags kept for Cancel; 0x47fb5c computer flags ; 0x45904f-0x459054
i32 bit = 0                                                      ; 0x459059
while bit <= 12 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45905b
    u32 ticked = 1                                               ; 0x45905b
    if (1 << bit) & u32[0x47fb5c] == 0, ticked = 0     # the shift wraps ; 0x459060-0x459071
    CheckDlgButton 0x4659e3(argument 1 dialog, bit + 10 box, ticked) ; 0x459072-0x45907a
    bit = bit + 1                                                ; 0x45907f
end     # loop test: bit <= 12 (signed)                          ; 0x459080-0x459083
DialogPlaceCenteredUpperThird 0x441339(argument 1 dialog)     # places the dialog: centered across, a third of the way down the screen ; 0x459085-0x459088
go to not_handled     # returns 0                                ; 0x45908d

# WM_COMMAND: the control id is the low 16 bits of argument 3
command: u16 control = u16 argument 3                            ; 0x459092
if trunc16(control - 1) == 0, go to ok     # OK                  ; 0x459096-0x459099
if trunc16(control - 2) == 0, go to cancel     # Cancel          ; 0x45909b-0x45909e
if trunc16(control - 9) == 0, go to advice     # Advice          ; 0x4590a0-0x4590a4
# the code then takes 1 from all 32 bits (the high 16 bits are 0 and the low 16 bits are not 0 here, so nothing borrows) and 0xc from the low 16
if trunc16(control - 10) < 12 (unsigned), go to toggle     # check boxes 10 to 21 ; 0x4590a6-0x4590ab
go to not_handled                                                ; 0x4590ad
cancel: u32[0x47fb5c] = u32[0x57ebd4]     # puts back the flags the dialog opened with ; 0x4590b2-0x4590b7
EndDialog 0x4659a7(argument 1 dialog, 2)                         ; 0x4590bc-0x4590c1
go to not_handled                                                ; 0x4590c6
ok: EndDialog 0x4659a7(argument 1 dialog, 1)     # the flags keep the changes ; 0x4590cb-0x4590d0
go to not_handled                                                ; 0x4590d5
advice: MessageBoxShow 0x45a5fc(u32[0x4a1054] title "Oolan's Advice", u32[0x4a1440] text "You may specify which advantages and disadvantages the computer AI's will use. ...", 4, 0, 0x481b6c picture record)     # message box ; 0x4590d7-0x4590ec
go to not_handled                                                ; 0x4590f1
toggle: u32[0x47fb5c] = u32[0x47fb5c] ^ (1 << (zx16(u16 argument 3) - 10))     # flips bit (box - 10) at once; the shift wraps ; 0x4590f3-0x459101
go to not_handled                                                ; 0x459107

# WM_CTLCOLORSTATIC: tile the control and give its brush
static_color: return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x459109-0x45911a

# WM_ERASEBKGND: tile the background
erase_background: DialogBackgroundErase 0x43b1e0(argument 1 dialog) ; 0x45911c-0x45911f
return 1                                                         ; 0x459124-0x459129

# WM_CTLCOLORBTN: the brush for a button
button_color: return DialogButtonBackgroundBrushChoose 0x43b1b7(argument 3 device_context, argument 4 control) ; 0x45912b-0x459136

# WM_DRAWITEM: argument 4 points to the DRAWITEMSTRUCT; it is read again for each field
draw_item: PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14] control_window, u32[argument 4 + 0x18] device_context, 0x481b6c picture_record) ; 0x459138-0x459149
return 1                                                         ; 0x45914e-0x459153

not_handled: return 0                                            ; 0x459155
frame pop ebx; pop ebp; ret 0x10                                 ; 0x459157-0x459159
```
