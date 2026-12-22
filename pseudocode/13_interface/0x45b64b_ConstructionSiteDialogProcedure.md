# 0x45b64b ConstructionSiteDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45b64b |
| Name | ConstructionSiteDialogProcedure |
| Range | 0x45b64b-0x45b6d5 138 sha256:c8fcef7d85bb5725308e220e3351e7564b70b9d35052db8c77c340517065b865 |
| System | 13 |
| File | 13_interface/0x45b64b_ConstructionSiteDialogProcedure.md |
| Status | written |
| Build order | 25 |
| Tracker | 1979 |
| Rules | F37.9; UI U6.2 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of the construction-site box, template 10400); message:u32@[ebp+0xc] (window message); wParam:u32@[ebp+0x10] (WM_COMMAND: the command value, control id in the low 16 bits; WM_DRAWITEM: the control id; WM_CTLCOLORSTATIC: the device context); lParam:u32@[ebp+0x14] (WM_INITDIALOG: the building record the opener passed; WM_DRAWITEM: pointer to the draw-item record; WM_CTLCOLORSTATIC: the control window) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND, WM_DRAWITEM and WM_COMMAND (every control); the brush from 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64) |
| Writes | none directly (its callees 0x45b4b0 and 0x45b3d0 change the box's cells and the building's switched-on bit, as their cells say) |
| Random | none |
| Calls | 0x45b4b0 ConstructionSiteDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x45b3d0 ConstructionSiteDialogCommand; 0x45b442 ConstructionSiteDialogBuildingPortraitDraw |
| Called by | ptr in 0x433f8f; export @NotPaidDialog$qpvuiuil |
| Data | dialogs.json#dialogs.10400 |
| Tests |  |

## What it does

Dialog procedure of the construction-site box (template 10400, F37.9, UI U6.2): WM_INITDIALOG keeps the building and its territory, lists the materials collected and needed, relabels the buttons, sets Shut Down and centers the box, or ends it with 0 for no building (0x45b4b0); WM_ERASEBKGND tiles the background (0x43b1e0); WM_DRAWITEM draws the building's portrait in control 7 (0x45b442); WM_CTLCOLORSTATIC tiles the label and returns its brush (0x43b177); WM_COMMAND closes the box, shows Advice or flips Shut Down (0x45b3d0). It returns 1 for those messages but the brush for WM_CTLCOLORSTATIC, and 0 for every other message.

## How it is used

Passed to DialogBoxParamA (modal, template 10400, call at 0x43402c, the building record as parameter) by BuildingOrdersDialogOpen 0x433f8f for one of the local colony's buildings whose materials are not all in (building + 0x2 bit 0x2 clear), owned by the main window from the settlement view's double-click or by the Statistics dialog from its list; exported as @NotPaidDialog. Draw order: it draws no random number, nor do its callees 0x45b4b0, 0x45b442, 0x45b3d0, 0x43b1e0 and 0x43b177 (the apply of SendBuildingSettings 0x445d30, 0x428525 > 0x4281d3, draws none; its send, SendCommand 0x446945, draws nothing: it waits and applies received commands only for a computer player, 0x446989, never for the local player here); while the box is open its message loop lets the main window's timer run the copy check, one first-generator draw a tick from turn 20 (spec .496108).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45b64b-0x45b64c
u32 message = argument 2     # the window message                ; 0x45b64e
# the code first compares the message with 0x110 (signed): above it, running subtractions test 0x111 and 0x138; equal is WM_INITDIALOG; below it, running subtractions test 0x14 and 0x2b
if message == 0x110     # WM_INITDIALOG (the compare; jg goes to the tests above 0x110, je here) ; 0x45b651-0x45b658
    # keep the building and its territory, fill the materials text, set the buttons and Shut Down, center the box (or close it with 0 for no building)
    ConstructionSiteDialogInitialize 0x45b4b0(argument 1 dialog, argument 4 building)     # argument 4 is the WM_INITDIALOG parameter: the building record the opener passed ; 0x45b674-0x45b67a
    return 1     # Windows then gives the focus to the first tab stop ; 0x45b67f-0x45b684
else if message == 0x14     # WM_ERASEBKGND (message - 0x14 == 0) ; 0x45b65a-0x45b65d
    # tile the background and draw the sunken edge
    DialogBackgroundErase 0x43b1e0(argument 1 dialog)            ; 0x45b686-0x45b689
    return 1                                                     ; 0x45b68e-0x45b693
else if message == 0x2b     # WM_DRAWITEM (message - 0x14 - 0x17 == 0); a message below 0x110 that is none of these jumps to the return of 0 (0x45b664) ; 0x45b65f-0x45b664
    # the building's portrait in control 7
    ConstructionSiteDialogBuildingPortraitDraw 0x45b442(argument 1 dialog, argument 3 control_id, argument 4 draw_item_record) ; 0x45b6ba-0x45b6c3
    return 1                                                     ; 0x45b6c8-0x45b6cd
else if message == 0x111     # WM_COMMAND (message - 0x111 == 0, reached by the jg at 0x45b656) ; 0x45b666-0x45b66b
    # OK (the relabeled Cancel, 2), Esc, Advice (9) and Shut Down (10); 1 is returned for every control
    ConstructionSiteDialogCommand 0x45b3d0(argument 1 dialog, argument 3 command_word)     # control id in the low 16 bits ; 0x45b6a8-0x45b6ae
    return 1                                                     ; 0x45b6b3-0x45b6b8
else if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x111 - 0x27 == 0); any other message above 0x110 jumps to the return of 0 (0x45b672) ; 0x45b66d-0x45b672
    # tile the label's own area and give its hollow brush
    i32 brush = DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x45b695-0x45b6a1
    return brush                                                 ; 0x45b6a6
else
    return 0     # not handled: Windows does the default        ; 0x45b6cf
end
frame pop ebp; ret 0x10     # returns eax                        ; 0x45b6d1-0x45b6d2
```
