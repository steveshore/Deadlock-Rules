# 0x440e56 SalesPitchDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x440e56 |
| Name | SalesPitchDialogProcedure |
| Range | 0x440e56-0x440f71 283 sha256:4543ebfe8f18592841092ea23c98727ed4c0b3fb2ff2def0462908e051c91223 |
| System | 13 |
| File | 13_interface/0x440e56_SalesPitchDialogProcedure.md |
| Status | written |
| Build order | 6 |
| Tracker | 1384 |
| Rules | UI U6.2 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (the Deadlock Sales Pitch box, template 18400); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_COMMAND: the command id, low 16 bits; WM_CTLCOLORSTATIC: the device context); long_parameter:u32@[ebp+0x14] (WM_INITDIALOG: 0 at startup, 1 at program exit; WM_CTLCOLORSTATIC: the control; WM_DRAWITEM: the draw-item record) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND and WM_DRAWITEM; the brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for everything else |
| Reads | 0x4dd8e0:u32 background tile bitmap; 0x4a1680:ptr startup text 14; 0x4a1684:ptr startup text 8; 0x4a1688:ptr startup text 5; 0x4a168c:ptr exit text 14; 0x4a1690:ptr exit text 8; 0x4a1694:ptr exit text 5; 0x4af718:u8 menu colors (236 entries of 4 bytes, copied by memcpy 0x45f2dc); 0x481b2c:frame record 5 of sprite group 014, the picture (the address is passed only); draw-item record + 0x14:u32 control window, + 0x18:u32 device context |
| Writes | 0x4afc18:u8 live palette entries 10 to 245 (0x3b0 bytes) |
| Random | none |
| Calls | 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43acea PaintingDrawInOwnerDrawnControl; 0x45f2dc; 0x439bc0 PaletteRebuildAndMainWindowInvalidate; 0x465a55; 0x441339 DialogPlaceCenteredUpperThird; 0x4659a7 |
| Called by | ptr in 0x440f71; export @SalesPitchDialog$qpvuiuil |
| Data | dialogs.json; palette.csv; sprite_groups.json; strings.json#tables.string_pointers |
| Tests |  |

## What it does

The dialog procedure of the Deadlock Sales Pitch: at opening it applies the menu colors, fills its three texts with the startup or the exit wording and places the box; it draws the picture 0x481b2c in its owner-drawn control, and OK closes the box.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx ; 0x440e56-0x440e59
ptr dialog = argument 1 ; 0x440e5a
u32 message = argument 2     # Windows message number ; 0x440e5d
if message > 0x110 (signed) ; 0x440e60-0x440e65
    if message == 0x111     # WM_COMMAND ; 0x440e78-0x440e7d
        if trunc16(u16 argument 3 - 1) == 0     # command id 1, OK ; 0x440f58-0x440f5f
            EndDialog 0x4659a7(dialog, argument 3)     # the whole 32-bit word parameter is the dialog's result ; 0x440f61-0x440f65
        end
        # then returns 0 below
    else if message == 0x138     # WM_CTLCOLORSTATIC ; 0x440e83-0x440e88
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0] background_tile_bitmap)     # device context, control; returns the brush ; 0x440e9d-0x440eae
    end
else if message == 0x110     # WM_INITDIALOG ; 0x440e67
    call 0x45f2dc(0x4afc18, 0x4af718, 0x3b0)     # C runtime copy: the menu colors to live palette entries 10 to 245; cdecl ; 0x440ed3-0x440ee7
    PaletteRebuildAndMainWindowInvalidate 0x439bc0() ; 0x440eea
    if argument 4 == 0     # opened at startup ; 0x440eef-0x440ef3
        SetDlgItemTextA 0x465a55(dialog, 14, u32[0x4a1680])     # "You are about to play the Demo version of Deadlock" ; 0x440ef5-0x440efe
        SetDlgItemTextA 0x465a55(dialog, 8, u32[0x4a1684])     # "If you enjoy this, you'll LOVE the full game." ; 0x440f03-0x440f0c
        SetDlgItemTextA 0x465a55(dialog, 5, u32[0x4a1688])     # "This demo has the following restrictions..." and the list ; 0x440f11-0x440f1f
    else
        # opened at program exit
        SetDlgItemTextA 0x465a55(dialog, 14, u32[0x4a168c])     # "You have been playing the Demo version of Deadlock" ; 0x440f21-0x440f2a
        SetDlgItemTextA 0x465a55(dialog, 8, u32[0x4a1690])     # "If you enjoyed this, you'll LOVE the full game!" ; 0x440f2f-0x440f38
        SetDlgItemTextA 0x465a55(dialog, 5, u32[0x4a1694])     # "In the full version (available in software stores) you will get..." and the list ; 0x440f3d-0x440f46
    end
    DialogPlaceCenteredUpperThird 0x441339(dialog) ; 0x440f4b-0x440f4c
    return 1 ; 0x440f51-0x440f56
else if message == 0x14     # WM_ERASEBKGND ; 0x440e69-0x440e6c
    DialogBackgroundErase 0x43b1e0(dialog) ; 0x440e8d-0x440e8e
    return 1 ; 0x440e93-0x440e98
else if message == 0x2b     # WM_DRAWITEM, for any owner-drawn control: the control id is not tested ; 0x440e6e-0x440e73
    # argument 4 is the draw-item record: + 0x14 control window, + 0x18 device context
    PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14], u32[argument 4 + 0x18], 0x481b2c)     # 0x481b2c: frame record 5 of sprite group 014, a 64 x 64 picture ; 0x440eb3-0x440ec4
    return 1 ; 0x440ec9-0x440ece
end
return 0     # every other message, and WM_COMMAND ; 0x440f6a
frame pop ebx; pop ebp; ret 0x10 ; 0x440f6c-0x440f6e
```
