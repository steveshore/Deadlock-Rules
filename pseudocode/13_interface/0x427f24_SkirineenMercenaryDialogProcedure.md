# 0x427f24 SkirineenMercenaryDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x427f24 |
| Name | SkirineenMercenaryDialogProcedure |
| Range | 0x427f24-0x427fc0 156 sha256:8c4afe88bf74ee9ceb6457e19b26f6a1a11f93295a7b92eee93a239ea9ff228e |
| System | 13 |
| File | 13_interface/0x427f24_SkirineenMercenaryDialogProcedure.md |
| Status | written |
| Build order | 25 |
| Tracker | 896 |
| Rules | UI U6.3 + F14.1 |
| Arguments | stdcall ret 0x10; dialog:u32@[ebp+8] (window of the Skirineen mercenary dialog, template 12700); message:u32@[ebp+0xc] (window message, all 32 bits compared); word_parameter:u32@[ebp+0x10] (WM_COMMAND: the command value; WM_DRAWITEM, WM_MEASUREITEM: the control id; WM_CTLCOLORSTATIC: the device context); long_parameter:u32@[ebp+0x14] (WM_DRAWITEM: the DRAWITEMSTRUCT; WM_MEASUREITEM: the MEASUREITEMSTRUCT; WM_CTLCOLORSTATIC: the control window; the lParam 13 of WM_INITDIALOG is not read) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND, WM_COMMAND, WM_DRAWITEM and WM_MEASUREITEM; the brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (passed to 0x43b177) |
| Writes | none |
| Random | none |
| Calls | 0x427c82 SkirineenMercenaryDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x427d5b SkirineenMercenaryDialogCommand; 0x447c5e BuildUnitDialogListRowMeasure; 0x427d05 SkirineenMercenaryDialogListRowDraw |
| Called by | ptr in 0x45dc70; export @BlackUnitDialog$qpvuiuil |
| Data | dialogs.json#dialogs.12700 |
| Tests |  |

## What it does

The dialog procedure of the black market's mercenary list (Purchase Arms, template 12700): WM_INITDIALOG goes to 0x427c82, WM_COMMAND to 0x427d5b, WM_DRAWITEM to the row drawing 0x427d05 and WM_MEASUREITEM to 0x447c5e (32 by 32 rows), each returning 1; WM_ERASEBKGND tiles the background and WM_CTLCOLORSTATIC returns the label brush of 0x43b177; every other message returns 0.

## How it is used

Passed to DialogBoxParamA by 0x45dc70 SkirineenMercenaryDialogOpen (template 12700, lParam 13, the black market dialog as parent), which Purchase Arms (control 13) of 0x45dd65 runs; the same template serves Build Unit with 0x447db0. Draw order (all through callees): WM_INITDIALOG (0x427c82), the rows, the background and the brush draw nothing; under WM_COMMAND (0x427d5b) Buy opens the landing dialog 0x427297, whose initialization 0x427181 draws once at 0x4271c6 and then, when that draw's remainder by 5 is 0, once in 0x42a970 (0x42a9e8, when the clip range is not empty), and whose OK 0x427211 draws once at 0x42722b and then the same 0x42a970 draw under the same condition; a landed unit is then sent and applied (0x44628f > 0x427fc0), which draws only through its map redraw 0x425168 in the world view (0x4280a5), as that routine's How it is used says; Advice opens help topic 9 entry 3, where the help dialog draws only for an entry whose clip number is 1353 (0x43b4d7). The network send 0x446945 draws nothing here: it applies received commands only while it waits for a computer player (0x446989), never for the local player.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x427f24-0x427f25
u32 message = argument 2     # the window message (all 32 bits are read) ; 0x427f27
# the message is matched by a compare with 0x110, then by subtractions: 0x14, 0x2b and 0x2c below it, 0x111 and 0x138 above it
if message > 0x110 (signed)                                      ; 0x427f2a-0x427f2f
{
    if message - 0x111 == 0     # WM_COMMAND                     ; 0x427f42-0x427f47
    {
        SkirineenMercenaryDialogCommand 0x427d5b(argument 1 dialog, argument 3 command_word)     # Buy, Cancel, Advice, the offer list ; 0x427f81-0x427f87
        return 1                                                 ; 0x427f8c-0x427f91
    }
    if message - 0x111 - 0x27 == 0     # 0x138 WM_CTLCOLORSTATIC  ; 0x427f49-0x427f4c
    {
        # tile the label and give its brush; argument 3 is the device context, argument 4 the control window
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x427f6e-0x427f7a, 0x427f7f
    }
}
else if message == 0x110     # WM_INITDIALOG                     ; 0x427f31
{
    # only the dialog window is passed on: the lParam 13 of the opener 0x45dc70 is not read
    SkirineenMercenaryDialogInitialize 0x427c82(argument 1 dialog)     # the colony's open offers, list 6 and the treasury ; 0x427f50-0x427f53
    return 1     # Windows gives the focus to the first tab stop    ; 0x427f58-0x427f5d
}
else if message - 0x14 == 0     # WM_ERASEBKGND                  ; 0x427f33-0x427f36
{
    DialogBackgroundErase 0x43b1e0(argument 1 dialog)     # tiles the background ; 0x427f5f-0x427f62
    return 1                                                     ; 0x427f67-0x427f6c
}
else if message - 0x14 - 0x17 == 0     # 0x2b WM_DRAWITEM          ; 0x427f38-0x427f3b
{
    # argument 3 is the control id, argument 4 the DRAWITEMSTRUCT
    SkirineenMercenaryDialogListRowDraw 0x427d05(argument 1 dialog, argument 3 control, argument 4 draw_item)     # a row of offer list 6: unit icon, type name and price ; 0x427fa5-0x427fae
    return 1                                                     ; 0x427fb3-0x427fb8
}
else if message - 0x14 - 0x17 - 1 == 0     # 0x2c WM_MEASUREITEM   ; 0x427f3d-0x427f3e
{
    # argument 3 is the control id, argument 4 the MEASUREITEMSTRUCT
    BuildUnitDialogListRowMeasure 0x447c5e(argument 3 control, argument 4 measure_item)     # rows of list 6 are 32 by 32 pixels ; 0x427f93-0x427f99
    return 1                                                     ; 0x427f9e-0x427fa3
}
return 0     # every other message                               ; 0x427f40, 0x427f4e, 0x427fba
frame pop ebp; ret 0x10     # the result is in eax                ; 0x427fbc-0x427fbd
```
