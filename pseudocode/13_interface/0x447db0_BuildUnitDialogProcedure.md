# 0x447db0 BuildUnitDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x447db0 |
| Name | BuildUnitDialogProcedure |
| Range | 0x447db0-0x447e5e 174 sha256:ca21dfb87c0f09d5b23ab22027e9b19b86c52e9a168064c16c189d4b022fd1f7 |
| System | 13 |
| File | 13_interface/0x447db0_BuildUnitDialogProcedure.md |
| Status | written |
| Build order | 13 |
| Tracker | 1589 |
| Rules | B8; UI U6.3 + F37.4 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window of the Build Unit dialog 12700 in its unit-queue use); message:u32@[ebp+0xc] (window message, all 32 bits read); wParam:u32@[ebp+0x10] (WM_COMMAND: the command value, control id in the low 16 bits and notification code in the high 16 bits; WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the device context; WM_DRAWITEM and WM_MEASUREITEM: the control id); lParam:u32@[ebp+0x14] (WM_INITDIALOG: the building record passed to DialogBoxParamA, 0x57eb40 of the Building Production screen; WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the control window; WM_DRAWITEM: pointer to the DRAWITEMSTRUCT; WM_MEASUREITEM: pointer to the MEASUREITEMSTRUCT) |
| Returns | i32@eax 1 for WM_INITDIALOG (0x110; Windows then gives the focus to the first control that takes it), WM_ERASEBKGND (0x14), WM_DRAWITEM (0x2b), WM_MEASUREITEM (0x2c) and WM_COMMAND (0x111); for WM_CTLCOLORBTN (0x135) the brush of 0x43b1b7 (the pattern brush for a check box, id above 9; 0 for any other button); for WM_CTLCOLORSTATIC (0x138) the hollow label brush that 0x447c7c returns; 0 for every other message |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x447ae4 BuildUnitDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b1b7 DialogButtonBackgroundBrushChoose; 0x447c7c BuildUnitDialogNeedsColorSet; 0x447aff BuildUnitDialogCommand; 0x447c5e BuildUnitDialogListRowMeasure; 0x447c37 BuildUnitDialogListRowDraw |
| Called by | ptr in 0x457318; export @QueueUnitDialog$qpvuiuil |
| Data | dialogs.json |
| Tests |  |

## What it does

The dialog procedure of Build Unit 12700 as the unit queue's unit picker (exported as QueueUnitDialog): WM_INITDIALOG fills the unit type list for the building passed as the parameter and places the dialog (0x447ae4), WM_COMMAND goes to 0x447aff (list, OK, Cancel, Advice, Show All Units), WM_ERASEBKGND tiles the background (0x43b1e0), WM_CTLCOLORBTN and WM_CTLCOLORSTATIC give the check box brush (0x43b1b7) and the colored need lines (0x447c7c), and WM_DRAWITEM and WM_MEASUREITEM draw and size the list rows (0x447c37, 0x447c5e); every other message returns 0. It has no tutorial test of its own.

## How it is used

Passed to DialogBoxParamA (template 12700, parent the Building Production dialog, parameter the building 0x57eb40) only by Add Unit.. of Building Production 12500, 0x457318 (case 11, call at 0x4575e0), which opens it only outside the tutorial or at step 19 (else it shows the tutorial message again, 0x45757e-0x457596), and only for a building with labor left 0 (+0x14), flags +0x2 bit 0x2 set and the dialog's running bit 0x57e9d0 not 0, else it shows 'You may not queue units in a building which is either shut down or under construction.' (0x4576a2). The dialog's result is the unit type picked: 1 to 24 is queued (in the tutorial the step's action-done flag 0x499c30 is set first; then, when the building's fourth queue place +0x26 is taken, 'Only four units may be queued in a building at one time...' is shown and nothing is queued; otherwise SendQueueUnit 0x445b6b(territory 0x57eb3c, local player, building, type), the queue list is filled again (0x456f53), the view refreshed (0x44c27b, MapAreaRedraw 0x425168) and the unit bar raised to 50 when below it (0x45692e, B8)); any other result (-1 for Cancel or no selection, 0 when the dialog cannot be made) does nothing. The black market's Purchase Arms opens the same template with its own procedure 0x427f24. Neither this routine nor any written callee draws a random number.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x447db0-0x447db1
u32 message = u32 argument 2     # the window message, all 32 bits read ; 0x447db3
# the message is matched by a compare with 0x110, then by subtractions: 0x14, 0x2b and 0x2c below it, 0x111, 0x135 and 0x138 above it
if message > 0x110 (signed)                                      ; 0x447db6-0x447dbb
    if message - 0x111 == 0     # WM_COMMAND                     ; 0x447dd1-0x447dd6
        # argument 3 is the command 16-bit value: the control id in the low 16 bits, the notification code in the high 16 bits
        BuildUnitDialogCommand 0x447aff(argument 1 dialog, argument 3 command_word)     # list, OK, Cancel, Advice, Show All Units; OK, a double-click and Cancel end the dialog ; 0x447e22-0x447e28
        return 1                                                 ; 0x447e2d-0x447e32
    end
    if message - 0x111 - 0x24 == 0     # 0x135 WM_CTLCOLORBTN    ; 0x447dd8-0x447ddb
        # argument 3 is the device context, argument 4 the button window; a check box (id above 9, Show All Units) gets the pattern brush, any other button 0
        return DialogButtonBackgroundBrushChoose 0x43b1b7(argument 3 device_context, argument 4 control) ; 0x447e05-0x447e10
    end
    if message - 0x111 - 0x24 - 3 == 0     # 0x138 WM_CTLCOLORSTATIC ; 0x447ddd-0x447de0
        # argument 3 is the device context, argument 4 the text window; colors the need lines red or yellow and returns the hollow label brush
        return BuildUnitDialogNeedsColorSet 0x447c7c(argument 1 dialog, argument 3 device_context, argument 4 control) ; 0x447e12-0x447e20
    end
    return 0     # any other message above 0x110                 ; 0x447de2, 0x447e58
else if message == 0x110     # WM_INITDIALOG                     ; 0x447dbd
    # argument 4 is the DialogBoxParamA parameter: the building record of the Building Production screen (0x57eb40)
    BuildUnitDialogInitialize 0x447ae4(argument 1 dialog, argument 4 building)     # fills the unit type list for the building and places the dialog a third down the screen ; 0x447de4-0x447dea
    return 1     # Windows then gives the focus to the first control that takes it ; 0x447def-0x447df4
else if message - 0x14 == 0     # WM_ERASEBKGND                  ; 0x447dbf-0x447dc2
    DialogBackgroundErase 0x43b1e0(argument 1 dialog)     # tiles the background ; 0x447df6-0x447df9
    return 1                                                     ; 0x447dfe-0x447e03
else if message - 0x14 - 0x17 == 0     # 0x2b WM_DRAWITEM         ; 0x447dc4-0x447dc7
    # argument 3 is the control id, argument 4 points to the DRAWITEMSTRUCT
    BuildUnitDialogListRowDraw 0x447c37(argument 3 control_id, argument 4 draw_item_record)     # list 6: the unit type's icon and name ; 0x447e46-0x447e4c
    return 1                                                     ; 0x447e51-0x447e56
else if message - 0x14 - 0x17 - 1 == 0     # 0x2c WM_MEASUREITEM  ; 0x447dc9-0x447dca
    # argument 3 is the control id, argument 4 points to the MEASUREITEMSTRUCT
    BuildUnitDialogListRowMeasure 0x447c5e(argument 3 control_id, argument 4 measure_item_record)     # list 6: rows 32 x 32 ; 0x447e34-0x447e3a
    return 1                                                     ; 0x447e3f-0x447e44
end
return 0     # every other message below 0x110                   ; 0x447dcc
frame pop ebp; ret 0x10                                          ; 0x447e5a-0x447e5b
```
