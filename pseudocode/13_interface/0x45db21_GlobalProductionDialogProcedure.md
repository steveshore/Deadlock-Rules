# 0x45db21 GlobalProductionDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45db21 |
| Name | GlobalProductionDialogProcedure |
| Range | 0x45db21-0x45dbb6 149 sha256:2d8d1dbb71623b7af96f6399fb7502f9ac8f8648ffc5f4beb40d2845b133af8d |
| System | 13 |
| File | 13_interface/0x45db21_GlobalProductionDialogProcedure.md |
| Status | written |
| Build order | 3 |
| Tracker | 2034 |
| Rules | F37.9; UI U6.3 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of the Global Production dialog 13700); message:u32@[ebp+0xc] (window message); wParam:u32@[ebp+0x10] (WM_COMMAND: the command value, control id in the low 16 bits; WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the device context); lParam:u32@[ebp+0x14] (WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the control window; WM_DRAWITEM: pointer to the DRAWITEMSTRUCT) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND, WM_COMMAND (every control) and WM_DRAWITEM; the brush from 0x43b1b7 for WM_CTLCOLORBTN (0 for ids up to 9) and from 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64) |
| Writes | none |
| Random | none |
| Calls | 0x45d955 GlobalProductionDialogInitialize; 0x43b1b7 DialogButtonBackgroundBrushChoose; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x45da70 GlobalProductionDialogCommand; 0x45da8e GlobalProductionDialogBuildingPictureDraw |
| Called by | ptr in 0x43366e; export @SetProductionDialog$qpvuiuil |
| Data | dialogs.json |
| Tests |  |

## What it does

Dialog procedure of Global Production (13700, F37.9, UI U6.3): WM_INITDIALOG sets up the six building groups and their bars and centers the dialog (0x45d955), WM_ERASEBKGND tiles the background (0x43b1e0), WM_CTLCOLORBTN and WM_CTLCOLORSTATIC give the tiled brushes (0x43b1b7, 0x43b177), WM_DRAWITEM draws a building picture (0x45da8e), and WM_COMMAND ends the dialog for OK (1) and Cancel (2) (0x45da70); the bar values are never stored or applied.

## How it is used

Passed to DialogBoxParamA by GlobalProductionDialogOpen 0x43366e (command 351, which nothing sends, so the dialog never opens in play; exported as @SetProductionDialog). The bars paint and take clicks through their own procedure 0x45d8fc.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45db21-0x45db22
u32 message = argument 2                                         ; 0x45db24
# the message is matched by compares and subtractions: 0x111, 0x14, 0x2b, 0x110, 0x135, 0x138
if message > 0x111 (signed), go to above_command                ; 0x45db27-0x45db2c
if message == 0x111, go to command     # WM_COMMAND              ; 0x45db2e
if message - 0x14 == 0, go to erase_background     # WM_ERASEBKGND ; 0x45db30-0x45db33
if message - 0x14 - 0x17 == 0, go to draw_item     # 0x2b WM_DRAWITEM ; 0x45db35-0x45db38
if message - 0x2b - 0xe5 == 0, go to init_dialog     # 0x110 WM_INITDIALOG ; 0x45db3a-0x45db3f
go to not_handled                                                ; 0x45db41
above_command: if message - 0x135 == 0, go to button_color     # WM_CTLCOLORBTN ; 0x45db43-0x45db48
if message - 0x135 - 3 == 0, go to static_color     # 0x138 WM_CTLCOLORSTATIC ; 0x45db4a-0x45db4d
go to not_handled                                                ; 0x45db4f

# WM_INITDIALOG: set up the building groups and bars, center the dialog
init_dialog: GlobalProductionDialogInitialize 0x45d955(argument 1 dialog) ; 0x45db51-0x45db54
return 1                                                         ; 0x45db59-0x45db5e

# WM_CTLCOLORBTN: the pattern brush for check and radio boxes (ids above 9), else 0
button_color: i32 button_brush = DialogButtonBackgroundBrushChoose 0x43b1b7(argument 3 device_context, argument 4 control) ; 0x45db60-0x45db66
return button_brush                                              ; 0x45db6b

# WM_ERASEBKGND: tile the background
erase_background: DialogBackgroundErase 0x43b1e0(argument 1 dialog) ; 0x45db6d-0x45db70
return 1                                                         ; 0x45db75-0x45db7a

# WM_CTLCOLORSTATIC: tile the control and give its brush
static_color: i32 brush = DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x45db7c-0x45db88
return brush                                                     ; 0x45db8d

# WM_COMMAND: OK (1) and Cancel (2) end the dialog; 1 is returned for every control
command: GlobalProductionDialogCommand 0x45da70(argument 1 dialog, argument 3 command_word) ; 0x45db8f-0x45db95
return 1                                                         ; 0x45db9a-0x45db9f

# WM_DRAWITEM: a building picture (controls 10 to 15; argument 4 points to the DRAWITEMSTRUCT)
draw_item: GlobalProductionDialogBuildingPictureDraw 0x45da8e(argument 4 draw_item_record) ; 0x45dba1-0x45dba4
return 1                                                         ; 0x45dba9-0x45dbae

not_handled: return 0                                            ; 0x45dbb0
frame pop ebp; ret 0x10     # returns eax                        ; 0x45dbb2-0x45dbb3
```
