# 0x45d73c PersonalSettingsDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45d73c |
| Name | PersonalSettingsDialogProcedure |
| Range | 0x45d73c-0x45d7d5 153 sha256:7d896a64bf9d26229c8865db7ecfbd99b8403f60441d83f7bf6ab94735807a0d |
| System | 13 |
| File | 13_interface/0x45d73c_PersonalSettingsDialogProcedure.md |
| Status | written |
| Build order | 11 |
| Tracker | 2026 |
| Rules | F37.10 |
| Arguments | stdcall ret 0x10; dialog:u32@[ebp+8] (window of the Personal Settings dialog 13100); message:u16@[ebp+0xc] (window message, only its low 16 bits read, as the export's signature @GameSettingsDialog$qpvusuil gives it); wParam:u32@[ebp+0x10] (WM_COMMAND: the command value, control id in the low 16 bits; WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the device context); lParam:u32@[ebp+0x14] (WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the control window; WM_DRAWITEM: pointer to the DRAWITEMSTRUCT) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND, WM_COMMAND (every control) and WM_DRAWITEM; the brush from 0x43b1b7 for WM_CTLCOLORBTN (0 for ids up to 9) and from 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64) |
| Writes | none (through callees: the working copy 0x57f610-0x57f638 of the ten settings and, on OK, the settings themselves, 0x45d3e9 and 0x45d51a) |
| Random | none |
| Calls | 0x45d3e9 PersonalSettingsDialogInitialize; 0x43b1b7 DialogButtonBackgroundBrushChoose; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x45d51a PersonalSettingsDialogCommand; 0x45d71a PersonalSettingsDialogPictureDraw |
| Called by | ptr in 0x435a47; export @GameSettingsDialog$qpvusuil |
| Data | dialogs.json |
| Tests |  |

## What it does

Dialog procedure of Personal Settings (13100, F37.10): WM_INITDIALOG fills the boxes from a working copy of the settings and centers the dialog (0x45d3e9), WM_ERASEBKGND tiles the background (0x43b1e0), WM_CTLCOLORBTN and WM_CTLCOLORSTATIC give the tiled brushes (0x43b1b7, 0x43b177), WM_DRAWITEM draws the advice picture of control 7 (0x45d71a), and WM_COMMAND runs OK, Cancel, Advice, the check boxes and the detail radio buttons (0x45d51a).

## How it is used

Passed to DialogBoxParamA by PersonalSettingsDialogOpen 0x435a47 (File: Personal Settings, command 150, Ctrl+O; initialization parameter 0) and exported as @GameSettingsDialog. Draw order (first generator, all through callees; this routine has no draw site): only WM_COMMAND OK (1) can draw, when the Settlement Detail changed while the settlement view shows a territory: 0x45d51a then runs 0x44b0d5 at the same territory (its draws in its order: the picture 0x44aed7, then the moving sprites 0x44ac60; no ambience draws, since the shown territory does not change) and then the redraw 0x425168 (in the settlement view the draws of 0x44ac60 again); every other message draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45d73c-0x45d73d
u32 message = zx16(u16 argument 2)     # only the low 16 bits of the message are read (the export's signature gives it as an unsigned 16-bit number) ; 0x45d73f
# the message is matched by compares and subtractions: 0x111, 0x14, 0x2b, 0x110, 0x135, 0x138
if message > 0x111 (signed), go to above_command                ; 0x45d743-0x45d748
if message == 0x111, go to command     # WM_COMMAND              ; 0x45d74a
if message - 0x14 == 0, go to erase_background     # WM_ERASEBKGND ; 0x45d74c-0x45d74f
if message - 0x14 - 0x17 == 0, go to draw_item     # 0x2b WM_DRAWITEM ; 0x45d751-0x45d754
if message - 0x2b - 0xe5 == 0, go to init_dialog     # 0x110 WM_INITDIALOG ; 0x45d756-0x45d75b
go to not_handled                                                ; 0x45d75d
above_command: if message - 0x135 == 0, go to button_color     # WM_CTLCOLORBTN ; 0x45d75f-0x45d764
if message - 0x135 - 3 == 0, go to static_color     # 0x138 WM_CTLCOLORSTATIC ; 0x45d766-0x45d769
go to not_handled                                                ; 0x45d76b

# WM_INITDIALOG: fill the dialog from the settings and center it
init_dialog: PersonalSettingsDialogInitialize 0x45d3e9(argument 1 dialog) ; 0x45d76d-0x45d770
return 1                                                         ; 0x45d775-0x45d77a

# WM_CTLCOLORBTN: the pattern brush for check and radio boxes (ids above 9), else 0
button_color: i32 button_brush = DialogButtonBackgroundBrushChoose 0x43b1b7(argument 3 device_context, argument 4 control) ; 0x45d77c-0x45d782
return button_brush                                              ; 0x45d787

# WM_ERASEBKGND: tile the background
erase_background: DialogBackgroundErase 0x43b1e0(argument 1 dialog) ; 0x45d789-0x45d78c
return 1                                                         ; 0x45d791-0x45d796

# WM_CTLCOLORSTATIC: tile the control and give its brush
static_color: i32 brush = DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x45d798-0x45d7a4
return brush                                                     ; 0x45d7a9

# WM_COMMAND: OK, Cancel, Advice, the check boxes and the detail radio buttons; 1 is returned for every control
command: PersonalSettingsDialogCommand 0x45d51a(argument 1 dialog, argument 3 command_word) ; 0x45d7ab-0x45d7b1
return 1                                                         ; 0x45d7b6-0x45d7bb

# WM_DRAWITEM: the advice picture of control 7 (argument 4 points to the DRAWITEMSTRUCT)
draw_item: PersonalSettingsDialogPictureDraw 0x45d71a(argument 1 dialog, argument 4 draw_item_record) ; 0x45d7bd-0x45d7c3
return 1                                                         ; 0x45d7c8-0x45d7cd

not_handled: return 0                                            ; 0x45d7cf
frame pop ebp; ret 0x10     # returns eax                        ; 0x45d7d1-0x45d7d2
```
