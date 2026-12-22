# 0x426593 SkirineenInformationPurchaseDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x426593 |
| Name | SkirineenInformationPurchaseDialogProcedure |
| Range | 0x426593-0x42661f 140 sha256:e2d9affbd16971958359f93109cafb6c9ae342c0afb316f1099bfdb44328c158 |
| System | 13 |
| File | 13_interface/0x426593_SkirineenInformationPurchaseDialogProcedure.md |
| Status | written |
| Build order | 9 |
| Tracker | 858 |
| Rules | UI U6.1 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window of the Skirineen spy report picker, template 9875); message:u16@[ebp+0xc] (Windows message number, only the low 16 bits read); word_parameter:u32@[ebp+0x10] (WM_COMMAND: the command word; WM_CTLCOLORSTATIC: the device context; 0x1A0A: the original mouse message); long_parameter:u32@[ebp+0x14] (WM_CTLCOLORSTATIC: the control window; 0x1A0A: the click point) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND, WM_COMMAND and the map mouse message 0x1A0A; the brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (bitmap resource 2, 128 x 64) (passed to 0x43b177) |
| Writes | none |
| Random | none |
| Calls | 0x4264ef SkirineenInformationPurchaseDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x42654e SkirineenInformationPurchaseDialogCommand; 0x426539 SkirineenInformationPurchaseDialogMapClick |
| Called by | ptr in 0x45dcb2; export @BlackInfoTerrDialog$qpvusuil |
| Data | dialogs.json#dialogs.9875 |
| Tests |  |

## What it does

Dialog procedure of the Skirineen spy report picker (template 9875): WM_INITDIALOG sets it up (0x4264ef), WM_COMMAND goes to 0x42654e (OK, Cancel, Advice) and the territory map's mouse message 0x1A0A to 0x426539. WM_ERASEBKGND tiles the background and WM_CTLCOLORSTATIC returns the label brush.

## How it is used

Opened as a modal dialog by 0x45dcb2 SkirineenInformationPurchaseDialogOpen; exported as @BlackInfoTerrDialog.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x426593-0x426594
u32 message = zx16(u16 argument 2)     # Windows message number, only its low 16 bits are read ; 0x426596
if message > 0x111 (signed)                                  ; 0x42659a-0x42659f
    if message == 0x138     # WM_CTLCOLORSTATIC              ; 0x4265b1-0x4265b6
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0] background_tile_bitmap)     # device context, control; returns the brush for the label's background ; 0x4265df-0x4265f0
    else if message == 0x1a0a     # the territory map window's mouse message (message - 0x138 - 0x18d2); any other message above 0x111 returns 0 below ; 0x4265b8-0x4265bf
        SkirineenInformationPurchaseDialogMapClick 0x426539(argument 1, argument 3, argument 4)     # dialog, the original mouse message, the click point ; 0x426604-0x42660d
        return 1                                             ; 0x426612-0x426617
    end
else if message == 0x111     # WM_COMMAND                    ; 0x4265a1
    SkirineenInformationPurchaseDialogCommand 0x42654e(argument 1, argument 3)     # dialog, command word: OK, Cancel or Advice ; 0x4265f2-0x4265f8
    return 1                                                 ; 0x4265fd-0x426602
else if message == 0x14     # WM_ERASEBKGND                  ; 0x4265a3-0x4265a6
    DialogBackgroundErase 0x43b1e0(argument 1)     # tiles the background ; 0x4265d0-0x4265d3
    return 1                                                 ; 0x4265d8-0x4265dd
else if message == 0x110     # WM_INITDIALOG (message - 0x14 - 0xfc); any other message returns 0 below ; 0x4265a8-0x4265af
    SkirineenInformationPurchaseDialogInitialize 0x4264ef(argument 1) ; 0x4265c1-0x4265c4
    return 1                                                 ; 0x4265c9-0x4265ce
end
return 0                                                     ; 0x426619
frame pop ebp; ret 0x10                                      ; 0x42661b-0x42661c
```
