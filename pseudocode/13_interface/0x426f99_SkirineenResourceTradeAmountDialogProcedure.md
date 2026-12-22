# 0x426f99 SkirineenResourceTradeAmountDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x426f99 |
| Name | SkirineenResourceTradeAmountDialogProcedure |
| Range | 0x426f99-0x427018 127 sha256:7ac9c1d59c0b8d64370e04ed0fe2d5cf6e34505015918dd108a02a5829573ce8 |
| System | 13 |
| File | 13_interface/0x426f99_SkirineenResourceTradeAmountDialogProcedure.md |
| Status | written |
| Build order | 7 |
| Tracker | 870 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window of Trading Materials 13050); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_COMMAND: the command word; WM_DRAWITEM: the control id; WM_CTLCOLORSTATIC: the device context); long_parameter:u32@[ebp+0x14] (WM_INITDIALOG: the id of the Buy or Sell button; WM_DRAWITEM: the draw-item record; WM_CTLCOLORSTATIC: the control window) |
| Returns | i32@eax 1 for WM_ERASEBKGND and WM_DRAWITEM; the brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for WM_INITDIALOG (the focus is already set), WM_COMMAND and every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (bitmap resource 2, 128 x 64) (passed to 0x43b177) |
| Writes | none |
| Random | none |
| Calls | 0x426cb1 SkirineenResourceTradeAmountDialogInitialize; 0x426de8 SkirineenResourceTradeAmountDialogCommand; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x426f31 SkirineenResourceTradeAmountDialogDrawItem |
| Called by | ptr in 0x42697a; export @BlackTradeDialog$qpvuiuil |
| Data | dialogs.json#dialogs.13050 |
| Tests |  |

## What it does

Dialog procedure of Trading Materials 13050: WM_INITDIALOG goes to 0x426cb1, WM_COMMAND to 0x426de8, WM_DRAWITEM to 0x426f31, WM_ERASEBKGND tiles the background (0x43b1e0) and WM_CTLCOLORSTATIC returns the label brush (0x43b177).

## How it is used

Opened as a modal dialog by 0x42697a SkirineenResourceTradeDialogCommand (0x426ac2 Buy, 0x426b36 Sell), which takes its result as the amount asked; exported as @BlackTradeDialog.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x426f99-0x426f9a
u32 message = argument 2     # Windows message number        ; 0x426f9c
if message > 0x110 (signed)                                  ; 0x426f9f-0x426fa4
    if message == 0x111     # WM_COMMAND                     ; 0x426fb4-0x426fb9
        SkirineenResourceTradeAmountDialogCommand 0x426de8(argument 1, argument 3)     # dialog, command word; then returns 0 below ; 0x426fd1-0x426fdc
    else if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x111 - 0x27); any other message above 0x110 returns 0 below ; 0x426fbb-0x426fc0
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0] background_tile_bitmap)     # device context, control; returns the brush for the label's background ; 0x426fed-0x426ffe
    end
else if message == 0x110     # WM_INITDIALOG                 ; 0x426fa6
    SkirineenResourceTradeAmountDialogInitialize 0x426cb1(argument 1, argument 4)     # dialog, the id of the Buy or Sell button ; 0x426fc2-0x426fc8
    return 0     # the initialization has set the focus itself ; 0x426fcd-0x426fcf
else if message == 0x14     # WM_ERASEBKGND                  ; 0x426fa8-0x426fab
    DialogBackgroundErase 0x43b1e0(argument 1)     # tiles the background ; 0x426fde-0x426fe1
    return 1                                                 ; 0x426fe6-0x426feb
else if message == 0x2b     # WM_DRAWITEM (message - 0x14 - 0x17); any other message returns 0 below ; 0x426fad-0x426fb2
    SkirineenResourceTradeAmountDialogDrawItem 0x426f31(argument 3, argument 4)     # control id, draw-item record ; 0x427000-0x427006
    return 1                                                 ; 0x42700b-0x427010
end
return 0                                                     ; 0x427012
frame pop ebp; ret 0x10                                      ; 0x427014-0x427015
```
