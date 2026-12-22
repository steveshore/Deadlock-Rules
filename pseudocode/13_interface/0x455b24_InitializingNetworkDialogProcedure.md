# 0x455b24 InitializingNetworkDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x455b24 |
| Name | InitializingNetworkDialogProcedure |
| Range | 0x455b24-0x455bb3 143 sha256:509ba791434005232e23e75f46bf107c2198b711208ac1ab4e8fe6703386cee5 |
| System | 13 |
| File | 13_interface/0x455b24_InitializingNetworkDialogProcedure.md |
| Status | written |
| Build order | 6 |
| Tracker | 1903 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (the Initializing Network box, template 10400, modeless); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_COMMAND: the command id in the low 16 bits; WM_CTLCOLORSTATIC: the device context); long_parameter:u32@[ebp+0x14] (WM_CTLCOLORSTATIC: the control window; WM_DRAWITEM: the draw-item record) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_COMMAND, WM_ERASEBKGND and WM_DRAWITEM; the brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for everything else |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64); 0x481afc:address frame record 2 of sprite group 014, the picture of the box (address passed on); long_parameter + 0x14 (u32 control window) and + 0x18 (u32 device context) of the draw-item record |
| Writes | none |
| Random | none |
| Calls | 0x455ace InitializingNetworkDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x455a8f InitializingNetworkDialogCommand; 0x43acea PaintingDrawInOwnerDrawnControl |
| Called by | ptr in 0x43d93d; ptr in 0x43d9b2; ptr in 0x43dd46; export @InitNetDialog$qpvuiuil |
| Data | dialogs.json; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

The dialog procedure of the modeless Initializing Network box (10400): initialization 0x455ace, commands 0x455a8f, background and label colors, and picture 0x481afc in its owner-drawn control.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x455b24-0x455b25
u32 message = argument 2     # Windows message number ; 0x455b27
if message > 0x110 (signed) ; 0x455b2a-0x455b2f
    if message == 0x111     # WM_COMMAND ; 0x455b3f-0x455b44
        InitializingNetworkDialogCommand 0x455a8f(argument 1 dialog, argument 3) ; 0x455b7e-0x455b84
        return 1     # jumps to the frame exit ; 0x455b89-0x455b8e
    else if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x111 - 0x27); any other message above 0x110 returns 0 below (the jump at 0x455b4b) ; 0x455b46-0x455b4b
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control_window, u32[0x4dd8e0] background_tile_bitmap)     # the brush ; 0x455b6b-0x455b7c
    end
else if message == 0x110     # WM_INITDIALOG ; 0x455b31
    InitializingNetworkDialogInitialize 0x455ace(argument 1 dialog) ; 0x455b4d-0x455b50
    return 1     # jumps to the frame exit ; 0x455b55-0x455b5a
else if message == 0x14     # WM_ERASEBKGND ; 0x455b33-0x455b36
    DialogBackgroundErase 0x43b1e0(argument 1 dialog) ; 0x455b5c-0x455b5f
    return 1     # jumps to the frame exit ; 0x455b64-0x455b69
else if message == 0x2b     # WM_DRAWITEM (message - 0x14 - 0x17): owner-drawn control 7, the only one; any other message returns 0 below (the jump at 0x455b3d) ; 0x455b38-0x455b3d
    PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14] control_window, u32[argument 4 + 0x18] device_context, 0x481afc)     # argument 4 is the draw-item record, read again for each field; 0x481afc: frame record 2 of sprite group 014 ; 0x455b90-0x455ba1
    return 1     # jumps to the frame exit ; 0x455ba6-0x455bab
end
return 0 ; 0x455bad
frame pop ebp; ret 0x10 ; 0x455baf-0x455bb0
```
