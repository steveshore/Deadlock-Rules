# 0x45d1d0 SendMessageDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45d1d0 |
| Name | SendMessageDialogProcedure |
| Range | 0x45d1d0-0x45d273 163 sha256:653de8dbf3bdc8f1cb3442fec6cb1c3850002491940003358d5d1316ad8759c5 |
| System | 13 |
| File | 13_interface/0x45d1d0_SendMessageDialogProcedure.md |
| Status | written |
| Build order | 24 |
| Tracker | 2020 |
| Rules | F37.9; UI U6.3 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of the Send Message dialog 13600); message:u32@[ebp+0xc] (window message); wParam:u32@[ebp+0x10] (WM_COMMAND: the command value, control id in the low 16 bits; WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the device context); lParam:u32@[ebp+0x14] (WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the control window; WM_DRAWITEM: pointer to the DRAWITEMSTRUCT, + 0x14 the control window, + 0x18 its device context) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND, WM_COMMAND (every control) and WM_DRAWITEM; the brush from 0x43b1b7 for WM_CTLCOLORBTN (0 for ids up to 9) and from 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64); 0x481b8c: picture record, group 014 frame 11 (its address is passed to 0x43acea; not read here); the DRAWITEMSTRUCT at lParam + 0x14 (control window), + 0x18 (device context) |
| Writes | none |
| Random | none |
| Calls | 0x45cfc0 SendMessageDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b1b7 DialogButtonBackgroundBrushChoose; 0x43b177 DialogLabelBackgroundBrushChoose; 0x45d02e SendMessageDialogCommand; 0x43acea PaintingDrawInOwnerDrawnControl |
| Called by | ptr in 0x43597b; export @SendChatDialog$qpvuiuil |
| Data | dialogs.json#dialogs.13600; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

Dialog procedure of Send Message (13600, F37.9, UI U6.3): WM_INITDIALOG restores the last type and recipients, names and ticks the recipient boxes, fills the edit and centers the dialog (0x45cfc0), WM_ERASEBKGND tiles the background (0x43b1e0), WM_CTLCOLORBTN and WM_CTLCOLORSTATIC give the tiled brushes (0x43b1b7, 0x43b177), WM_DRAWITEM draws group 014 frame 11 (record 0x481b8c, a crowd of green-skinned figures) into the picture control 7 (0x43acea), and WM_COMMAND runs the commands 0x45d02e.

## How it is used

Passed to DialogBoxParamA by SendMessageDialogOpen 0x43597b (command 804, F6, and the Send Chat Message toolbar button); exported as @SendChatDialog. Draw order: it draws nothing itself; through its commands 0x45d02e, Send with a Random type makes one first-generator draw in the clip pick 0x42aa11 (0x42aa78), and the help opened by Advice draws from the first generator in 0x42a970 (0x42a9e8) only when the player steps to the help root or the Help Button entry; the initialization 0x45cfc0, the painting routines and the queue 0x42b204 draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x45d1d0-0x45d1d1
u32 message = argument 2                                     ; 0x45d1d3
# the message is matched by compares and subtractions: 0x111, 0x14, 0x2b, 0x110, 0x135, 0x138
if message > 0x111 (signed), go to above_command             ; 0x45d1d6-0x45d1db
if message == 0x111, go to command     # WM_COMMAND          ; 0x45d1dd
if message - 0x14 == 0, go to erase_background     # WM_ERASEBKGND ; 0x45d1df-0x45d1e2
if message - 0x14 - 0x17 == 0, go to draw_item     # 0x2b WM_DRAWITEM ; 0x45d1e4-0x45d1e7
if message - 0x2b - 0xe5 == 0, go to init_dialog     # 0x110 WM_INITDIALOG ; 0x45d1e9-0x45d1ee
go to not_handled                                            ; 0x45d1f0
above_command: if message - 0x135 == 0, go to button_color     # WM_CTLCOLORBTN ; 0x45d1f2-0x45d1f7
if message - 0x135 - 3 == 0, go to static_color     # 0x138 WM_CTLCOLORSTATIC ; 0x45d1f9-0x45d1fc
go to not_handled                                            ; 0x45d1fe

# WM_INITDIALOG: restore the last type and recipients, name and tick the boxes, fill the edit, center the dialog
init_dialog: SendMessageDialogInitialize 0x45cfc0(argument 1 dialog) ; 0x45d200-0x45d203
return 1                                                     ; 0x45d208-0x45d20d

# WM_ERASEBKGND: tile the background
erase_background: DialogBackgroundErase 0x43b1e0(argument 1 dialog) ; 0x45d20f-0x45d212
return 1                                                     ; 0x45d217-0x45d21c

# WM_CTLCOLORBTN: the pattern brush for check and radio boxes (ids above 9), else 0
button_color: i32 button_brush = DialogButtonBackgroundBrushChoose 0x43b1b7(argument 3 device_context, argument 4 control) ; 0x45d21e-0x45d224
return button_brush                                          ; 0x45d229

# WM_CTLCOLORSTATIC: tile the control and give its brush
static_color: i32 brush = DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x45d22b-0x45d237
return brush                                                 ; 0x45d23c

# WM_COMMAND: the dialog's commands, and 1 is returned for every control
command: SendMessageDialogCommand 0x45d02e(argument 1 dialog, argument 3 command_word) ; 0x45d23e-0x45d244
return 1                                                     ; 0x45d249-0x45d24e

# WM_DRAWITEM: the picture control 7 (the only owner-drawn control), group 014 frame 11 (record 0x481b8c), argument 4 points to the DRAWITEMSTRUCT
draw_item: PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14] control_window, u32[argument 4 + 0x18] device_context, 0x481b8c) ; 0x45d250-0x45d261
return 1                                                     ; 0x45d266-0x45d26b

not_handled: return 0                                        ; 0x45d26d
frame pop ebp; ret 0x10     # returns eax                    ; 0x45d26f-0x45d270
```
