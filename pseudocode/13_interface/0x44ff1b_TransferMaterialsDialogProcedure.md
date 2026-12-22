# 0x44ff1b TransferMaterialsDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44ff1b |
| Name | TransferMaterialsDialogProcedure |
| Range | 0x44ff1b-0x44ffaa 143 sha256:c5818c7b56a51c0894025b1c47dccfd20e10f40b82e21f4723ad51fb64ecab7d |
| System | 13 |
| File | 13_interface/0x44ff1b_TransferMaterialsDialogProcedure.md |
| Status | written |
| Build order | 6 |
| Tracker | 1775 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (the Transfer Materials box, template 14100); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_CTLCOLORSTATIC: the device context; WM_COMMAND: the command id, low 16 bits); long_parameter:u32@[ebp+0x14] (WM_INITDIALOG: the target territory number; WM_CTLCOLORSTATIC: the control; WM_DRAWITEM: the draw-item record) |
| Returns | i32@eax 1 for WM_COMMAND, WM_ERASEBKGND and WM_DRAWITEM; the brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for WM_INITDIALOG (the focus is already set) and every other message |
| Reads | 0x4dd8e0:ptr background tile bitmap; 0x481bbc:frame record 14 of sprite group 014, the dialog's picture (the address is passed only); draw-item record + 0x14 (u32 the control's window), + 0x18 (u32 device context) |
| Writes | none |
| Random | none |
| Calls | 0x44fd5f TransferMaterialsDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x44fc4d TransferMaterialsDialogCommand; 0x43acea PaintingDrawInOwnerDrawnControl |
| Called by | ptr in 0x434904; export @TransferDialog$qpvuiuil |
| Data | dialogs.json; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

Dialog procedure of Transfer Materials (14100): runs the initialization 0x44fd5f with the target territory number, passes commands to 0x44fc4d, paints the background and label colors, and draws picture 0x481bbc in its owner-drawn control.

## How it is used

Opened by StockpileDropOnWorldMapTerritory 0x434904 with DialogBoxParamA. Exported as @TransferDialog.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44ff1b-0x44ff1c
u32 message = argument 2     # Windows message number            ; 0x44ff1e
if message > 0x110 (signed)                                      ; 0x44ff21-0x44ff26
    if message == 0x111     # WM_COMMAND                         ; 0x44ff36-0x44ff3b
        TransferMaterialsDialogCommand 0x44fc4d(argument 1, argument 3)     # dialog, command ; 0x44ff75-0x44ff7b
        return 1     # for every command, also one the callee ignores; jumps to the frame exit ; 0x44ff80-0x44ff85
    else if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x111 - 0x27); any other message above 0x110 returns 0 below ; 0x44ff3d-0x44ff42
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0])     # device context, control, background tile bitmap; returns the brush; jumps to the frame exit ; 0x44ff62-0x44ff73
    end
else if message == 0x110     # WM_INITDIALOG                     ; 0x44ff28
    TransferMaterialsDialogInitialize 0x44fd5f(argument 1, argument 4)     # dialog, target territory number ; 0x44ff44-0x44ff4a
    return 0     # the initialization has set the focus itself; jumps to the frame exit ; 0x44ff4f-0x44ff51
else if message == 0x14     # WM_ERASEBKGND                      ; 0x44ff2a-0x44ff2d
    DialogBackgroundErase 0x43b1e0(argument 1)                   ; 0x44ff53-0x44ff56
    return 1     # jumps to the frame exit                       ; 0x44ff5b-0x44ff60
else if message == 0x2b     # WM_DRAWITEM (message - 0x14 - 0x17); any other message returns 0 below ; 0x44ff2f-0x44ff34
    // argument 4 is the draw-item record: + 0x14 the control's window, + 0x18 its device context; the control id is not tested
    PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14], u32[argument 4 + 0x18], 0x481bbc)     # frame record 14 of sprite group 014 (list 0x481adc) ; 0x44ff87-0x44ff98
    return 1     # jumps to the frame exit                       ; 0x44ff9d-0x44ffa2
end
return 0                                                         ; 0x44ffa4
frame pop ebp; ret 0x10                                          ; 0x44ffa6-0x44ffa7
```
