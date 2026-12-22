# 0x45e681 SetTaxRatesDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45e681 |
| Name | SetTaxRatesDialogProcedure |
| Range | 0x45e681-0x45e724 163 sha256:31ac0a5c1061aa7fb526be0763cde2fec6f10c7e99541a94baf936cb44e58891 |
| System | 13 |
| File | 13_interface/0x45e681_SetTaxRatesDialogProcedure.md |
| Status | written |
| Build order | 25 |
| Tracker | 2051 |
| Rules | F37.9; UI U6.3 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of the Set Tax Rates dialog 11000); message:u32@[ebp+0xc] (window message, all 32 bits read); wParam:u32@[ebp+0x10] (WM_COMMAND: the command value, control id in the low 16 bits; WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the device context); lParam:u32@[ebp+0x14] (WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the control window; WM_DRAWITEM: pointer to the DRAWITEMSTRUCT) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND, WM_COMMAND (every control) and WM_DRAWITEM; the brush from 0x43b1b7 for WM_CTLCOLORBTN (0 for ids up to 9) and from 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64); 0x481bec:frame record 17 of sprite group 014, 16 bytes (the address is passed to 0x43acea, which reads it); lParam + 0x14:ptr control window, + 0x18:ptr device context (DRAWITEMSTRUCT, WM_DRAWITEM only) |
| Writes | none |
| Random | none |
| Calls | 0x45e476 SetTaxRatesDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43b1b7 DialogButtonBackgroundBrushChoose; 0x45e517 SetTaxRatesDialogCommand; 0x43acea PaintingDrawInOwnerDrawnControl |
| Called by | ptr in 0x43364c; export @GlobalTaxDialog$qpvuiuil |
| Data | dialogs.json; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

Dialog procedure of Set Tax Rates (11000, spec F37.9, UI U6.3): WM_INITDIALOG saves the levels and fills the panels (0x45e476), WM_COMMAND goes to 0x45e517 (OK, Cancel, Advice, the rate radios, Prev. and Next), WM_DRAWITEM draws frame 17 of group 014 (the banknotes, record 0x481bec) into the owner-drawn control without testing its id (0x43acea; control 7 is the only one), WM_ERASEBKGND tiles the background (0x43b1e0), and WM_CTLCOLORBTN and WM_CTLCOLORSTATIC give the tiled brushes (0x43b1b7, 0x43b177); it returns 1 for the first four, the brush for the two color messages and 0 for every other message.

## How it is used

Passed to DialogBoxParamA by SetTaxRatesDialogOpen 0x43364c (template 11000 over the main window, initialization parameter 0; command 510, Alt+T, or the Set Tax Rates toolbar button); exported as @GlobalTaxDialog. Draw order: it draws nothing itself, and neither do its callees in play: the initialization 0x45e476 and the readouts 0x45e209 run by the commands reach 0x42a312 only as a forecast through 0x43f4b5 > 0x43f3b8, which skips its Art roll at 0x42a497 (spec .344005); OK's sends 0x445e95 and 0x445ed8 pump through 0x446945 only for a computer player, never for the local player passed here; 0x43acea, 0x43b177, 0x43b1b7 and 0x43b1e0 draw none; while Advice's Help box 0x43b9d9 is open its modal message loop lets the main window's timer run the copy check, one first-generator draw a tick from turn 20 (spec .496108), as 0x45e517 says.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45e681-0x45e682
u32 message = argument 2     # the window message; all 32 bits are read ; 0x45e684
# the message is matched by a compare with 0x111, then by subtractions: 0x14, 0x2b and 0x110 below it, 0x135 and 0x138 above it
if message > 0x111 (signed)                                      ; 0x45e687-0x45e68c
    if message - 0x135 == 0     # WM_CTLCOLORBTN                 ; 0x45e6a3-0x45e6a8
        # the pattern brush for the radios 10 to 12 and 513 to 518 (ids above 9), 0 for OK (1), Cancel (2) and Advice (9)
        return DialogButtonBackgroundBrushChoose 0x43b1b7(argument 3 device_context, argument 4 control) ; 0x45e6e2-0x45e6ed
    end
    if message - 0x135 - 3 == 0     # 0x138 WM_CTLCOLORSTATIC   ; 0x45e6aa-0x45e6ad
        # tile the control and give its brush
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x45e6cf-0x45e6e0
    end
else if message == 0x111     # WM_COMMAND                        ; 0x45e68e
    SetTaxRatesDialogCommand 0x45e517(argument 1 dialog, argument 3 command_word)     # OK, Cancel, Advice, the radios, Prev. and Next ; 0x45e6ef-0x45e6f5
    return 1     # for every control                             ; 0x45e6fa-0x45e6ff
else if message - 0x14 == 0     # WM_ERASEBKGND                  ; 0x45e690-0x45e693
    DialogBackgroundErase 0x43b1e0(argument 1 dialog)     # tiles the background ; 0x45e6c0-0x45e6c3
    return 1                                                     ; 0x45e6c8-0x45e6cd
else if message - 0x14 - 0x17 == 0     # 0x2b WM_DRAWITEM          ; 0x45e695-0x45e698
    # argument 4 points to the DRAWITEMSTRUCT; its control id is not tested (control 7, the picture, is the only owner-drawn control)
    ptr draw_item_record = argument 4                            ; 0x45e706, 0x45e70c
    # frame record 17 of sprite group 014 (0x481adc + 16 x 17), the banknotes picture
    PaintingDrawInOwnerDrawnControl 0x43acea(u32[draw_item_record + 0x14] control_window, u32[draw_item_record + 0x18] device_context, 0x481bec) ; 0x45e701, 0x45e709, 0x45e70f-0x45e712
    return 1                                                     ; 0x45e717-0x45e71c
else if message - 0x2b - 0xe5 == 0     # 0x110 WM_INITDIALOG      ; 0x45e69a-0x45e69f
    SetTaxRatesDialogInitialize 0x45e476(argument 1 dialog)     # saves the levels, shows the current territory, fills the readouts, centers the dialog ; 0x45e6b1-0x45e6b4
    return 1     # Windows gives the focus to the first tab stop     ; 0x45e6b9-0x45e6be
end
return 0     # every other message                               ; 0x45e6a1, 0x45e6af, 0x45e71e
frame pop ebp; ret 0x10     # returns eax                        ; 0x45e720-0x45e721
```
