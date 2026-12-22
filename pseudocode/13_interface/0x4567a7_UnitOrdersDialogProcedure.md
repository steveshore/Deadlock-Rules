# 0x4567a7 UnitOrdersDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4567a7 |
| Name | UnitOrdersDialogProcedure |
| Range | 0x4567a7-0x45680f 104 sha256:b91763091760481cc150b361f852f91fb787970bcca2b02d33adb37b15d5421d |
| System | 13 |
| File | 13_interface/0x4567a7_UnitOrdersDialogProcedure.md |
| Status | written |
| Build order | 25 |
| Tracker | 1914 |
| Rules | F37.13 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of the Unit Orders dialog 12900); message:u32@[ebp+0xc] (window message); wParam:u32@[ebp+0x10] (WM_COMMAND: the command value, control id in the low 16 bits; WM_CTLCOLORSTATIC: the device context); lParam:u32@[ebp+0x14] (WM_INITDIALOG: the unit record the opener passed; WM_CTLCOLORSTATIC: the control window) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND and WM_COMMAND (every control); the brush from 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64) |
| Writes | none directly (its callees 0x4564a2 and 0x456535 change the dialog's cells, the tutorial cells and the unit, as their cells say) |
| Random | none |
| Calls | 0x4564a2 UnitOrdersDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x456535 UnitOrdersDialogCommand |
| Called by | ptr in 0x434fc5; ptr in 0x4584b5; export @ArmyOrdersDialog$qpvuiuil |
| Data | dialogs.json#dialogs.12900 |
| Tests |  |

## What it does

Dialog procedure of Unit Orders (12900, F37.13, UI U6.3): WM_INITDIALOG keeps the unit, sets the group orders flag when Alt is held, fills the controls and centers the box, or closes it at once in the tutorial at any step but 26 (0x4564a2); WM_ERASEBKGND tiles the background (0x43b1e0); WM_CTLCOLORSTATIC tiles the label and returns its brush (0x43b177); WM_COMMAND runs OK, Cancel and Advice (0x456535). It returns 1 for those messages but the brush for WM_CTLCOLORSTATIC, and 0 for every other message.

## How it is used

Passed to DialogBoxParamA (modal, template 12900, owned by the main window, the unit record as parameter) by the world view's double-click on a unit WorldMapViewPointerDoubleClick 0x434fc5 (call at 0x4350c2) and by the Statistics list's double-click on one of the local colony's units StatisticsDialogListEntryOpen 0x4584b5 (call at 0x458571); exported as @ArmyOrdersDialog. Draw order: it draws no random number, and neither do its callees 0x4564a2, 0x456535, 0x43b1e0 and 0x43b177; only in a network game the send wait of SendUnitOrdersAndName 0x4463e1 (on OK) may apply a received command (0x446b9e), whose draws are that command's; while the box is open its message loop lets the main window's timer run the copy check, one first-generator draw a tick from turn 20 (spec .496108).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4567a7-0x4567a8
u32 message = argument 2     # the window message                ; 0x4567aa
# the message is matched by running subtractions: 0x14, then 0xfc more (0x110), then 1 more (0x111), then 0x27 more (0x138)
if message == 0x14     # WM_ERASEBKGND (message - 0x14 == 0)     ; 0x4567ad-0x4567b0
    # tile the background and draw the sunken edge
    DialogBackgroundErase 0x43b1e0(argument 1 dialog)            ; 0x4567d5-0x4567d8
    return 1                                                     ; 0x4567dd-0x4567e2
else if message == 0x110     # WM_INITDIALOG (message - 0x14 - 0xfc == 0) ; 0x4567b2-0x4567b7
    # keep the unit, set the group orders flag, fill the controls, center the box (or close it at once in the tutorial at a step other than 26)
    UnitOrdersDialogInitialize 0x4564a2(argument 1 dialog, argument 4 unit)     # argument 4 is the WM_INITDIALOG parameter: the unit record the opener passed ; 0x4567c3-0x4567c9
    return 1     # Windows then gives the focus to the first tab stop ; 0x4567ce-0x4567d3
else if message == 0x111     # WM_COMMAND (message - 0x110 - 1 == 0) ; 0x4567b9-0x4567ba
    # OK, Cancel and Advice; 1 is returned for every control
    UnitOrdersDialogCommand 0x456535(argument 1 dialog, argument 3 command_word)     # control id in the low 16 bits ; 0x4567f7-0x4567fd
    return 1                                                     ; 0x456802-0x456807
else if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x111 - 0x27 == 0); any other message jumps to the return of 0 (0x4567c1) ; 0x4567bc-0x4567c1
    # tile the label's own area and give its hollow brush
    i32 brush = DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x4567e4-0x4567f0
    return brush                                                 ; 0x4567f5
else
    return 0     # not handled: Windows does the default        ; 0x456809
end
frame pop ebp; ret 0x10     # returns eax                        ; 0x45680b-0x45680c
```
