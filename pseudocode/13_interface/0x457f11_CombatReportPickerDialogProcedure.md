# 0x457f11 CombatReportPickerDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x457f11 |
| Name | CombatReportPickerDialogProcedure |
| Range | 0x457f11-0x457f9c 139 sha256:ab6c8d463188b0c27949f8c6d34751b5a9022cdc9fe4028de706094547f3e26e |
| System | 13 |
| File | 13_interface/0x457f11_CombatReportPickerDialogProcedure.md |
| Status | written |
| Build order | 9 |
| Tracker | 1933 |
| Rules | F37.6 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window of the Combat Report picker, template 9875 retitled); message:u32@[ebp+0xc] (window message, compared whole); word_parameter:u32@[ebp+0x10] (WM_COMMAND: low 16 bits the control id; WM_CTLCOLORSTATIC: the device context; message 0x1a0a: the map window's mouse message, 0x201 to 0x206); long_parameter:u32@[ebp+0x14] (WM_CTLCOLORSTATIC: the control window; message 0x1a0a: the click point, x in the low 16 bits, y in the high 16 bits) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND, WM_COMMAND and message 0x1a0a; the brush from 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64) |
| Writes | none |
| Random | none |
| Calls | 0x457e6b CombatReportPickerInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x457ec2 CombatReportPickerCommand; 0x45efa5 CombatReportPickerMapClick |
| Called by | ptr in 0x4357dc; export @CombatReptDialog$qpvuiuil |
| Data | dialogs.json |
| Tests |  |

## What it does

Dialog procedure of the Combat Report picker (template 9875 titled Combat Reports, exported as CombatReptDialog; F37.6 .402156): WM_INITDIALOG runs CombatReportPickerInitialize 0x457e6b, WM_COMMAND CombatReportPickerCommand 0x457ec2, the map window's message 0x1a0a CombatReportPickerMapClick 0x45efa5, WM_ERASEBKGND tiles the background (0x43b1e0) and WM_CTLCOLORSTATIC returns the label brush of 0x43b177. It has no WM_CTLCOLORBTN case.

## How it is used

Passed to DialogBoxParamA by the Combat Report 0x4357dc (at 0x435851, owner the main window, parameter 0), which replays the battle found before the picker opened for the result 1 (View Combat), the picked territory's battle for 0x1a0a (a double click on the map) and nothing for any other result (Cancel's -1). None of its callees draws a random number.

## Pseudocode

```
frame push ebp; mov ebp, esp                                   ; 0x457f11-0x457f12
u32 message = argument 2     # read whole (the other picker procedures read its low 16 bits) ; 0x457f14
# the message is matched by compares and subtractions: 0x111, 0x14, 0x110, 0x138, 0x1a0a
if message > 0x111 (signed), go to above_command                 ; 0x457f17-0x457f1c
if message == 0x111, go to command     # WM_COMMAND              ; 0x457f1e
if message - 0x14 == 0, go to erase_background     # WM_ERASEBKGND ; 0x457f20-0x457f23
if message - 0x14 - 0xfc == 0, go to init_dialog     # 0x110 WM_INITDIALOG ; 0x457f25-0x457f2a
go to not_handled                                                ; 0x457f2c
above_command: if message - 0x138 == 0, go to static_color     # WM_CTLCOLORSTATIC ; 0x457f2e-0x457f33
if message - 0x138 - 0x18d2 == 0, go to map_click     # 0x1a0a, posted by the map window for each mouse button message ; 0x457f35-0x457f3a
go to not_handled                                                ; 0x457f3c

# WM_INITDIALOG: retitle template 9875, mark the watchable battle territories, pick the first and make the map window
init_dialog: CombatReportPickerInitialize 0x457e6b(argument 1 dialog) ; 0x457f3e-0x457f41
return 1                                                         ; 0x457f46-0x457f4b

# WM_ERASEBKGND: tile the background
erase_background: DialogBackgroundErase 0x43b1e0(argument 1 dialog) ; 0x457f4d-0x457f50
return 1                                                         ; 0x457f55-0x457f5a

# WM_CTLCOLORSTATIC: tile the control and give its brush
static_color: return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x457f5c-0x457f6d

# WM_COMMAND: View Combat (OK), Cancel and Advice
command: CombatReportPickerCommand 0x457ec2(argument 1 dialog, argument 3 word_parameter) ; 0x457f6f-0x457f75
return 1                                                         ; 0x457f7a-0x457f7f

# 0x1a0a: a mouse message of the map window (argument 3 the mouse message, argument 4 the click point)
map_click: CombatReportPickerMapClick 0x45efa5(argument 1 dialog, argument 3 mouse_message, argument 4 click_point) ; 0x457f81-0x457f8a
return 1                                                         ; 0x457f8f-0x457f94
not_handled: return 0                                            ; 0x457f96
frame pop ebp; ret 0x10                                          ; 0x457f98-0x457f99
```
