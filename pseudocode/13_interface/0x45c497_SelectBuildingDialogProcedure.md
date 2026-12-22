# 0x45c497 SelectBuildingDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45c497 |
| Name | SelectBuildingDialogProcedure |
| Range | 0x45c497-0x45c58b 244 sha256:cad23bce4786f38b7c987eb2bd80c00a5dde62d79f56bebaec4fa339b5a12191 |
| System | 13 |
| File | 13_interface/0x45c497_SelectBuildingDialogProcedure.md |
| Status | written |
| Build order | 13 |
| Tracker | 2000 |
| Rules | UI U6.3; F37.12 (.417751) |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window of the Select Building dialog 12800); message:u32@[ebp+0xc] (window message, all 32 bits read); wParam:u32@[ebp+0x10] (WM_COMMAND: the command value, control id in the low 16 bits and notification code in the high 16 bits; WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the device context; WM_DRAWITEM and WM_MEASUREITEM: the control id); lParam:u32@[ebp+0x14] (WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the control window; WM_DRAWITEM: pointer to the DRAWITEMSTRUCT; WM_MEASUREITEM: pointer to the MEASUREITEMSTRUCT; WM_INITDIALOG: the DialogBoxParamA parameter, 0, not read) |
| Returns | i32@eax 1 for WM_INITDIALOG (0x110; also when the tutorial has just ended the dialog; Windows then gives the focus to the first control that takes it), WM_ERASEBKGND (0x14), WM_DRAWITEM (0x2b), WM_MEASUREITEM (0x2c) and WM_COMMAND (0x111); for WM_CTLCOLORBTN (0x135) the brush of 0x43b1b7 (the pattern brush for a check box, id above 9; 0 for any other button); for WM_CTLCOLORSTATIC (0x138) the hollow label brush that 0x45c32e returns; 0 for every other message |
| Reads | 0x499c20:u32 tutorial runs (0 or 1); 0x499c34:u32 current tutorial step |
| Writes | 0x499c38:u32 dialog open for the tutorial (set to 1, Select Building, at every opening while the tutorial runs, also when the dialog is then closed at once; cleared only when 0x45c074 closes the dialog) |
| Random | none |
| Calls | 0x45bfc7 SelectBuildingDialogListFill; 0x44d4b6 TutorialLastMessageShowAgain; 0x4659a7; 0x441339 DialogPlaceCenteredUpperThird; 0x43b1e0 DialogBackgroundErase; 0x45c074 SelectBuildingDialogCommand; 0x45c28d SelectBuildingDialogListRowDraw; 0x45c310 SelectBuildingDialogListRowMeasure; 0x45c32e SelectBuildingDialogNeedsColorSet; 0x43b1b7 DialogButtonBackgroundBrushChoose |
| Called by | ptr in 0x4360c6; export @SelectBuildingDialog$qpvuiuil |
| Data | dialogs.json |
| Tests |  |

## What it does

The dialog procedure of Select Building 12800 (exported as SelectBuildingDialog): WM_INITDIALOG fills the building list (0x45bfc7); while the tutorial runs it sets the open mark 0x499c38 = 1 and, at every step but 13 and 36, shows the current tutorial message again (0x44d4b6) and ends the dialog with 0 before it shows; in every case it then places the dialog a third down the screen (0x441339) and returns 1. WM_COMMAND goes to 0x45c074, WM_ERASEBKGND tiles the background (0x43b1e0), WM_CTLCOLORBTN and WM_CTLCOLORSTATIC give the check box brush (0x43b1b7) and the colored need lines (0x45c32e), and WM_DRAWITEM and WM_MEASUREITEM draw and size the list rows (0x45c28d, 0x45c310); every other message returns 0.

## How it is used

Passed to DialogBoxParamA (template 12800, parent the main window 0x4dd8c4, parameter 0) only by the Build button (Start Construction) 0x4360c6, and only while the settlement view is open (0x47fa9c = 1); the result goes straight to BuildingChosenPointerPictureAttach 0x436018: a building type 1 to 33 (Build or a double-click, 0x45c074) goes on the pointer, -1 (Cancel, a type the colony cannot build, an empty list, or a dialog that cannot be made) puts nothing there, and 0 (the tutorial's refusal here) is not tested and puts building type 0 on the pointer. Steps 13 and 36 of the tutorial wait for the open mark 1 (0x44d659, 0x44da52). Neither this routine nor any written callee draws a random number.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45c497-0x45c498
u32 message = u32 argument 2     # the window message, all 32 bits read ; 0x45c49a
# the message is matched by a compare with 0x110, then by subtractions: 0x14, 0x2b and 0x2c below it, 0x111, 0x135 and 0x138 above it
if message > 0x110 (signed)                                      ; 0x45c49d-0x45c4a2
    if message - 0x111 == 0     # WM_COMMAND                     ; 0x45c4c0-0x45c4c5
        # argument 3 is the command 16-bit value: the control id in the low 16 bits, the notification code in the high 16 bits
        SelectBuildingDialogCommand 0x45c074(argument 1 dialog, argument 3 command_word)     # list, Build, Cancel, Advice, Show All Buildings; Build, a double-click and Cancel end the dialog ; 0x45c535-0x45c53b
        return 1                                                 ; 0x45c540-0x45c545
    end
    if message - 0x111 - 0x24 == 0     # 0x135 WM_CTLCOLORBTN    ; 0x45c4c7-0x45c4ca
        # argument 3 is the device context, argument 4 the button window; a check box (id above 9, Show All Buildings) gets the pattern brush, any other button 0
        return DialogButtonBackgroundBrushChoose 0x43b1b7(argument 3 device_context, argument 4 control) ; 0x45c578-0x45c583
    end
    if message - 0x111 - 0x24 - 3 == 0     # 0x138 WM_CTLCOLORSTATIC ; 0x45c4d0-0x45c4d3
        # argument 3 is the device context, argument 4 the text window; colors the need lines red or yellow and returns the hollow label brush
        return SelectBuildingDialogNeedsColorSet 0x45c32e(argument 3 device_context, argument 4 control) ; 0x45c56b-0x45c576
    end
    return 0     # any other message above 0x110                 ; 0x45c4d9, 0x45c585
else if message == 0x110     # WM_INITDIALOG (the DialogBoxParamA parameter, argument 4, is 0 and not read) ; 0x45c4a4
    SelectBuildingDialogListFill 0x45bfc7(argument 1 dialog)     # building types 1 to 33 (only those the colony can build now unless Show All Buildings is ticked), row 0 selected and its details shown ; 0x45c4de-0x45c4e1
    if u32[0x499c20] tutorial_runs != 0                          ; 0x45c4e6-0x45c4ed
        # set at every opening in the tutorial, at any step, also when the dialog is closed at once below; only 0x45c074's closing of the dialog clears it
        u32[0x499c38] tutorial_dialog_open_mark = 1     # 1 = Select Building open: steps 13 and 36 wait for it ; 0x45c4ef
        u32 step = u32[0x499c34] current_tutorial_step           ; 0x45c4f9
        if step - 0xd != 0 and step - 0xd - 0x17 != 0     # neither step 13 nor step 36 (0xd + 0x17) ; 0x45c4fe-0x45c506
            TutorialLastMessageShowAgain 0x44d4b6()     # Oolan's Advice box, while this dialog is made but not yet shown ; 0x45c508
            EndDialog 0x4659a7(argument 1 dialog, 0)     # the dialog never shows; DialogBoxParamA returns 0, not -1 ; 0x45c50d-0x45c512
        end
    end
    DialogPlaceCenteredUpperThird 0x441339(argument 1 dialog)     # centered across, a third down the screen; runs after EndDialog too ; 0x45c517-0x45c51a
    return 1     # Windows then gives the focus to the first control that takes it ; 0x45c51f-0x45c524
else if message - 0x14 == 0     # WM_ERASEBKGND                  ; 0x45c4a6-0x45c4a9
    DialogBackgroundErase 0x43b1e0(argument 1 dialog)     # tiles the background ; 0x45c526-0x45c529
    return 1                                                     ; 0x45c52e-0x45c533
else if message - 0x14 - 0x17 == 0     # 0x2b WM_DRAWITEM         ; 0x45c4ab-0x45c4ae
    # argument 3 is the control id, argument 4 points to the DRAWITEMSTRUCT
    SelectBuildingDialogListRowDraw 0x45c28d(argument 3 control_id, argument 4 draw_item_record)     # the building's portrait and name ; 0x45c547-0x45c54d
    return 1                                                     ; 0x45c552-0x45c557
else if message - 0x14 - 0x17 - 1 == 0     # 0x2c WM_MEASUREITEM  ; 0x45c4b4-0x45c4b5
    # argument 3 is the control id, argument 4 points to the MEASUREITEMSTRUCT
    SelectBuildingDialogListRowMeasure 0x45c310(argument 3 control_id, argument 4 measure_item_record)     # list 6: rows 100 x 60 ; 0x45c559-0x45c55f
    return 1                                                     ; 0x45c564-0x45c569
end
return 0     # every other message below 0x110                   ; 0x45c4bb
frame pop ebp; ret 0x10                                          ; 0x45c587-0x45c588
```
