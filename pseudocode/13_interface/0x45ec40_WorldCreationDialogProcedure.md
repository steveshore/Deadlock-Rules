# 0x45ec40 WorldCreationDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45ec40 |
| Name | WorldCreationDialogProcedure |
| Range | 0x45ec40-0x45ed0e 206 sha256:5cf3dd52ce0455484836d97e9e40bba57a16168ed297d515a6fd6a53f9a72291 |
| System | 13 |
| File | 13_interface/0x45ec40_WorldCreationDialogProcedure.md |
| Status | written |
| Build order | 6 |
| Tracker | 2059 |
| Rules | Planet paintings |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of the World Creation dialog 9750); message:u32@[ebp+0xc] (window message); wParam:u32@[ebp+0x10] (WM_COMMAND: low 16 bits the control id; WM_CTLCOLOR messages: the device context); lParam:u32@[ebp+0x14] (WM_CTLCOLOR messages: the control window; WM_DRAWITEM: pointer to the DRAWITEMSTRUCT) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND, WM_COMMAND and WM_DRAWITEM; the brush from 0x43b1b7 for WM_CTLCOLORBTN and from 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x47fa80:u32 Small Sprites flag; 0x57f80c:u32 Terrain Color chosen in the World Creation dialog, 0 to 4 (not checked); 0x4af448-0x4af45c:u32 planet paintings list of each Terrain Color (0x484a8c Earth like, 0x484b4c Tropical, 0x484aec Martian, 0x484bac Icy, 0x484c0c Dry; 16-byte records); 0x4dd8e0:u32 background tile bitmap (128 x 64); lParam+0x14:u32 DRAWITEMSTRUCT control window; lParam+0x18:u32 DRAWITEMSTRUCT device context |
| Writes | none |
| Random | none |
| Calls | 0x45ead6 WorldCreationDialogInitialize; 0x43b1b7 DialogButtonBackgroundBrushChoose; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43b1e0 DialogBackgroundErase; 0x45eb74 WorldCreationDialogCommand; 0x43acea PaintingDrawInOwnerDrawnControl |
| Called by | ptr in 0x43d8e4; export @WorldSizeDialog$qpvuiuil |
| Data | dialogs.json |
| Tests |  |

## What it does

Dialog procedure of World Creation (9750, exported as WorldSizeDialog; F18.1, Planet paintings .270416): WM_INITDIALOG fills the dialog (0x45ead6), WM_COMMAND goes to 0x45eb74 (OK, Cancel, Advice, radios 11 to 15), WM_CTLCOLORBTN and WM_CTLCOLORSTATIC return the brushes of 0x43b1b7 and 0x43b177, WM_ERASEBKGND tiles the background, and WM_DRAWITEM draws painting 2 (painting 0 with Small Sprites) of the chosen Terrain Color's list (table 0x4af448) in control 7.

## How it is used

Passed to DialogBoxParamA by SetupWorldCreationDialogRun 0x43d8e4 (setup state 10, reached from Planet Type's Custom).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45ec40-0x45ec41
u32 message = argument 2                                         ; 0x45ec43
# the message is matched by compares and subtractions: 0x111, 0x14, 0x2b, 0x110, 0x135, 0x138
if message > 0x111 (signed), go to above_command                ; 0x45ec46-0x45ec4b
if message == 0x111, go to command     # WM_COMMAND             ; 0x45ec4d
if message - 0x14 == 0, go to erase_background     # WM_ERASEBKGND ; 0x45ec4f-0x45ec52
if message - 0x14 - 0x17 == 0, go to draw_item     # 0x2b WM_DRAWITEM ; 0x45ec54-0x45ec57
if message - 0x2b - 0xe5 == 0, go to init_dialog     # 0x110 WM_INITDIALOG ; 0x45ec59-0x45ec5e
go to not_handled                                                ; 0x45ec60
above_command: if message - 0x135 == 0, go to button_color     # WM_CTLCOLORBTN ; 0x45ec65-0x45ec6a
if message - 0x135 - 3 == 0, go to static_color     # 0x138 WM_CTLCOLORSTATIC ; 0x45ec6c-0x45ec6f
go to not_handled                                                ; 0x45ec71

# WM_INITDIALOG: fill the dialog from the world settings
init_dialog: WorldCreationDialogInitialize 0x45ead6(argument 1 dialog) ; 0x45ec76-0x45ec79
return 1                                                         ; 0x45ec7e-0x45ec83

# WM_CTLCOLORBTN: the brush of a button
button_color: return DialogButtonBackgroundBrushChoose 0x43b1b7(argument 3 device_context, argument 4 control) ; 0x45ec88-0x45ec93

# WM_CTLCOLORSTATIC: tile the control and give its brush
static_color: return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x45ec95-0x45eca6

# WM_ERASEBKGND: tile the background
erase_background: DialogBackgroundErase 0x43b1e0(argument 1 dialog) ; 0x45eca8-0x45ecab
return 1                                                         ; 0x45ecb0-0x45ecb5

# WM_COMMAND: OK, Cancel, Advice and the Terrain Color radios
command: WorldCreationDialogCommand 0x45eb74(argument 1 dialog, argument 3 wParam) ; 0x45ecb7-0x45ecbd
return 1                                                         ; 0x45ecc2-0x45ecc7

# WM_DRAWITEM: the painting of the chosen Terrain Color in control 7 (argument 4 points to the DRAWITEMSTRUCT), the color is not checked
draw_item: if u32[0x47fa80] small_sprites == 0                   ; 0x45ecc9-0x45ecd0
    ptr picture_record = u32[0x4af448 + u32[0x57f80c] terrain_color * 4] + 0x20     # painting 2 of the color's list (16-byte records); then jumps to the draw ; 0x45ecd2-0x45ece1
else
    picture_record = u32[0x4af448 + u32[0x57f80c] terrain_color * 4]     # painting 0 of the color's list ; 0x45ece3-0x45ece8
end
PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14] control_window, u32[argument 4 + 0x18] device_context, picture_record)     # argument 4 is read again for each field ; 0x45ecef-0x45ecfc
return 1                                                         ; 0x45ed01-0x45ed06
not_handled: return 0                                            ; 0x45ed08
frame pop ebp; ret 0x10                                          ; 0x45ed0a-0x45ed0b
```
