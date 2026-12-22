# 0x457aaa BuildingProductionDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x457aaa |
| Name | BuildingProductionDialogProcedure |
| Range | 0x457aaa-0x457b5b 177 sha256:32b6974ee4f8ca551b80d8d46edc207c72236fa4b909392220a04ff1c35f4e05 |
| System | 13 |
| File | 13_interface/0x457aaa_BuildingProductionDialogProcedure.md |
| Status | written |
| Build order | 25 |
| Tracker | 1928 |
| Rules | UI U6.3 + F37.9 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of Building Production 12500 or 12600); message:u32@[ebp+0xc] (window message); wParam:u32@[ebp+0x10] (WM_COMMAND: the command value, control id in the low 16 bits; WM_DRAWITEM and WM_MEASUREITEM: the control id; WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the device context); lParam:u32@[ebp+0x14] (WM_INITDIALOG: the building record the opener passed; WM_DRAWITEM: pointer to the draw-item record; WM_MEASUREITEM: pointer to the measure-item record; WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the control window) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND, WM_DRAWITEM, WM_MEASUREITEM and WM_COMMAND (every control); the brush from 0x43b1b7 for WM_CTLCOLORBTN (0 for ids up to 9) and from 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64) |
| Writes | none directly (its callees 0x4578e6 and 0x457318 change the dialog's cells, the tutorial cells and the building, as their cells say) |
| Random | none |
| Calls | 0x4578e6 BuildingProductionDialogInitialize; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43b1b7 DialogButtonBackgroundBrushChoose; 0x43b1e0 DialogBackgroundErase; 0x456cae BuildingProductionDialogDrawItem; 0x457318 BuildingProductionDialogCommand; 0x456f35 BuildingProductionDialogUnitQueueRowMeasure |
| Called by | ptr in 0x433f8f; export @BuildingProdDialog$qpvuiuil |
| Data | dialogs.json#dialogs.12500; dialogs.json#dialogs.12600 |
| Tests |  |

## What it does

Dialog procedure of Building Production (12500 with the Unit Queue, 12600 without; F37.9, B5, UI U6.3): WM_INITDIALOG keeps the building and its snapshot and fills the title, bars, boxes and Unit Queue (0x4578e6); WM_ERASEBKGND tiles the background (0x43b1e0); WM_DRAWITEM draws the portrait, the minus and plus buttons and the Unit Queue rows (0x456cae); WM_MEASUREITEM makes the Unit Queue rows 32 high (0x456f35); WM_CTLCOLORBTN and WM_CTLCOLORSTATIC give the tiled brushes (0x43b1b7, 0x43b177); WM_COMMAND runs every button and box (0x457318). It returns 1 for the handled messages but the brush for the two color messages, and 0 for every other message.

## How it is used

Passed to DialogBoxParamA (modal, the building record as parameter) by BuildingOrdersDialogOpen 0x433f8f for one of the local colony's buildings whose materials are all in: template 12500 (call at 0x433fea) when the type's bar 4 kind is not 0, else 12600 (call at 0x434003), owned by the main window from the settlement view's double-click or by the Statistics dialog from its list; exported as @BuildingProdDialog. The bars 38 to 42 are not painted here but by their own procedure 0x456b03. Draw order: this routine draws nothing itself, nor do 0x4578e6, 0x456cae, 0x456f35 and the background and color helpers; on WM_COMMAND, BuildingProductionDialogCommand 0x457318 draws as its How it is used says: on OK and Cancel, when the building's territory is the one the settlement view shows, SettlementViewSpritesCreate 0x44ac60 draws, for each road traffic mover it adds in drawing order, the mover's speed (0x451ee5) and then its first way (0x451dea), and then 0x421ac3(1) once for each random script entry (0x421d17) in sprite-list order (all first generator); after Add Unit.. and Delete Unit, ToolbarReadoutsRefresh 0x44c27b draws none (its colony summary path 0x43f4b5 > 0x43f3b8 > 0x42a312 is only a forecast, spec .344005), then MapAreaRedraw 0x425168 makes in the settlement view the same draws of 0x44ac60, in the isometric world view at most one first-generator draw of the music tick 0x44f5a3 (only when a track ends during the drawing), and none in the top-down world view; while the box or a box it opens is open its message loop lets the main window's timer run the copy check, one first-generator draw a tick from turn 20 (spec .496108).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x457aaa-0x457aab
u32 message = argument 2     # the window message                ; 0x457aad
# the code first compares the message with 0x110 (signed): above it, running subtractions test 0x111, 0x135 and 0x138; equal is WM_INITDIALOG; below it, running subtractions test 0x14, 0x2b and 0x2c
if message == 0x110     # WM_INITDIALOG (the compare; jg goes to the tests above 0x110, je here) ; 0x457ab0-0x457ab7
    # keep the building and its snapshot, fill the title, the bars, the boxes and the Unit Queue, place the dialog
    BuildingProductionDialogInitialize 0x4578e6(argument 1 dialog, argument 4 building)     # argument 4 is the WM_INITDIALOG parameter: the building record the opener passed ; 0x457ade-0x457ae4
    return 1                                                     ; 0x457ae9-0x457aee
else if message == 0x14     # WM_ERASEBKGND (message - 0x14 == 0) ; 0x457ab9-0x457abc
    # tile the background and draw the sunken edge
    DialogBackgroundErase 0x43b1e0(argument 1 dialog)            ; 0x457b10-0x457b13
    return 1                                                     ; 0x457b18-0x457b1d
else if message == 0x2b     # WM_DRAWITEM (message - 0x14 - 0x17 == 0) ; 0x457abe-0x457ac1
    # the portrait (7), the minus and plus buttons (53 to 57, 63 to 67) and the Unit Queue rows (6)
    BuildingProductionDialogDrawItem 0x456cae(argument 3 control_id, argument 4 draw_item_record) ; 0x457b1f-0x457b25
    return 1                                                     ; 0x457b2a-0x457b2f
else if message == 0x2c     # WM_MEASUREITEM (message - 0x2b - 1 == 0); a message below 0x110 that is none of these jumps to the return of 0 (0x457ac6) ; 0x457ac3-0x457ac6
    # the Unit Queue rows (6) are 32 high
    BuildingProductionDialogUnitQueueRowMeasure 0x456f35(argument 3 control_id, argument 4 measure_item_record) ; 0x457b43-0x457b49
    return 1                                                     ; 0x457b4e-0x457b53
else if message == 0x111     # WM_COMMAND (message - 0x111 == 0, reached by the jg at 0x457ab5) ; 0x457acb-0x457ad0
    # every button and box of the dialog; 1 is returned for every control
    BuildingProductionDialogCommand 0x457318(argument 1 dialog, argument 3 command_word)     # control id in the low 16 bits ; 0x457b31-0x457b37
    return 1                                                     ; 0x457b3c-0x457b41
else if message == 0x135     # WM_CTLCOLORBTN (message - 0x111 - 0x24 == 0) ; 0x457ad2-0x457ad5
    # a button with an id above 9 (among them the check boxes Shut Down 78, Circular Queue 13 and the locks 73 to 77) gets transparent text and the pattern brush; ids up to 9 get 0, the Windows default
    i32 button_brush = DialogButtonBackgroundBrushChoose 0x43b1b7(argument 3 device_context, argument 4 control) ; 0x457b03-0x457b09
    return button_brush                                          ; 0x457b0e
else if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x135 - 3 == 0); any other message above 0x110 jumps to the return of 0 (0x457adc) ; 0x457ad7-0x457adc
    # tile the label's own area and give its hollow brush
    i32 brush = DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x457af0-0x457afc
    return brush                                                 ; 0x457b01
else
    return 0     # not handled: Windows does the default        ; 0x457b55
end
frame pop ebp; ret 0x10     # returns eax                        ; 0x457b57-0x457b58
```
