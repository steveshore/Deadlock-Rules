# 0x426b88 SkirineenResourceTradeDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x426b88 |
| Name | SkirineenResourceTradeDialogProcedure |
| Range | 0x426b88-0x426c33 171 sha256:41945d047aea9d392ea69670ca78af62864714ed5ca5174cf0108fe405adafb7 |
| System | 13 |
| File | 13_interface/0x426b88_SkirineenResourceTradeDialogProcedure.md |
| Status | written |
| Build order | 25 |
| Tracker | 865 |
| Rules | UI U6.3 + .79735 |
| Arguments | stdcall ret 0x10; dialog:u32@[ebp+8] (window of the Black Market Resources dialog 13900); message:u32@[ebp+0xc] (window message, all 32 bits compared); word_parameter:u32@[ebp+0x10] (WM_COMMAND: the command value; WM_CTLCOLORSTATIC: the device context); long_parameter:u32@[ebp+0x14] (WM_DRAWITEM: the DRAWITEMSTRUCT; WM_CTLCOLORSTATIC: the control window) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND and WM_DRAWITEM; the brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for WM_COMMAND and every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (passed to 0x43b177); 0x4af024:u32 resource icon frame number by icon control, 10 entries for controls 38 to 47 (2, 1, 0, 9, 7, 4, 3, 5, 8, 6), indexed by control id - 38; 0x48276c frame records of sprite group 8, resource icons, 16 bytes each (the address is used as a number); draw_item + 0x4 (u32 control id), + 0x1c, + 0x20, + 0x24, + 0x28 (u32 item rectangle left, top, right, bottom) |
| Writes | none |
| Random | none |
| Calls | 0x42670a SkirineenResourceTradeDialogInitialize; 0x42697a SkirineenResourceTradeDialogCommand; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43a978 PanelPictureListItemDrawOnDeviceContext |
| Called by | ptr in 0x45dc4f; export @BlackResourceDialog$qpvuiuil |
| Data | dialogs.json#dialogs.13900; sprite_groups.json#groups |
| Tests |  |

## What it does

The dialog procedure of Black Market Resources 13900: WM_INITDIALOG goes to 0x42670a and returns 1, WM_COMMAND to 0x42697a and returns 0, WM_ERASEBKGND tiles the background (0x43b1e0), WM_CTLCOLORSTATIC returns the label brush of 0x43b177 with the tile bitmap 0x4dd8e0, and WM_DRAWITEM draws the resource icon of the control (frame u32[0x4af024 + 4 x (control id - 38)] of the icon records 0x48276c) at the control's own size with no fill and no text (0x43a978); every other message returns 0.

## How it is used

Passed to DialogBoxParamA by 0x45dc4f SkirineenResourceTradeDialogOpen (template 13900, lParam 0, the black market dialog as parent), which Purchase Resources (control 10) of the black market's command routine 0x45dd65 runs. Draw order: it draws nothing itself, nor do its initialization 0x42670a, the icons, the background and the brush; under WM_COMMAND (0x42697a) OK sends command 41 for each traded resource (0x446234) and applies it at once on this machine (0x426620), whose map redraw 0x425168 draws as its How it is used says (in the isometric world view the music tick 0x44f5a3, at most one per tick; in the settlement view each road traffic mover's speed 0x451ee5 then its first way 0x451dea, then 0x421ac3 once per random script entry 0x421d17); Buy and Sell open the amount dialog 13050 (0x426f99), which draws nothing; Advice opens help topic 9, where the help dialog draws (0x42a970 at 0x42a9e8) only for an entry whose clip number is 1353 (0x43b4d7). The network send 0x446945 draws nothing here: it applies received commands only while it waits for a computer player (0x446989), never for the local player.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x426b88-0x426b89
u32 message = argument 2     # the window message (all 32 bits are read) ; 0x426b8b
# the message is matched by a compare with 0x110, then by subtractions: 0x14 and 0x2b below it, 0x111 and 0x138 above it
if message > 0x110 (signed)                                      ; 0x426b8e-0x426b93
{
    if message - 0x111 == 0     # WM_COMMAND                     ; 0x426ba6-0x426bab
    {
        SkirineenResourceTradeDialogCommand 0x42697a(argument 1 dialog, argument 3 command_word)     # OK, Cancel, Advice, Buy 53 to 62, Sell 63 to 72 ; 0x426bc3-0x426bc9
        return 0     # jumps to the shared return 0: this dialog's WM_COMMAND, unlike its other handled messages, returns 0 ; 0x426bce
    }
    if message - 0x111 - 0x27 == 0     # 0x138 WM_CTLCOLORSTATIC  ; 0x426bad-0x426bb0
    {
        # tile the label and give its brush; argument 3 is the device context, argument 4 the control window
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x426bdf-0x426beb, 0x426bf0
    }
}
else if message == 0x110     # WM_INITDIALOG                     ; 0x426b95
{
    SkirineenResourceTradeDialogInitialize 0x42670a(argument 1 dialog)     # copies the current territory's stocks and the credits, or refuses a territory that is not the colony's own ; 0x426bb4-0x426bb7
    return 1     # Windows gives the focus to the first tab stop    ; 0x426bbc-0x426bc1
}
else if message - 0x14 == 0     # WM_ERASEBKGND                  ; 0x426b97-0x426b9a
{
    DialogBackgroundErase 0x43b1e0(argument 1 dialog)     # tiles the background ; 0x426bd0-0x426bd3
    return 1                                                     ; 0x426bd8-0x426bdd
}
else if message - 0x14 - 0x17 == 0     # 0x2b WM_DRAWITEM: one of the resource icons 38 to 47 ; 0x426b9c-0x426b9f
{
    ptr draw_item = argument 4     # the DRAWITEMSTRUCT; the control id is not tested ; 0x426bf2
    i32 height = u32[draw_item + 0x28] - u32[draw_item + 0x20]     # item rectangle bottom - top ; 0x426bf7-0x426bfa
    i32 width = u32[draw_item + 0x24] - u32[draw_item + 0x1c]     # item rectangle right - left ; 0x426bfe-0x426c01
    u32 frame = u32[0x4af024 + (u32[draw_item + 0x4] - 0x26) * 4]     # 0x4af024 resource icon frame by control: control id - 38 gives 2, 1, 0, 9, 7, 4, 3, 5, 8, 6 for controls 38 to 47 ; 0x426c07-0x426c0d
    ptr icon_record = 0x48276c + (frame << 4)     # 0x48276c frame records of sprite group 8, resource icons, 16 bytes each ; 0x426c14-0x426c17
    # state -1: no selection fill; no text; the picture is drawn at the control's own size; text format 0
    PanelPictureListItemDrawOnDeviceContext 0x43a978(draw_item, -1, icon_record, 0, width, height, 0) ; 0x426bf5, 0x426bfd, 0x426c04-0x426c05, 0x426c1d-0x426c21
    return 1                                                     ; 0x426c26-0x426c2b
}
return 0     # every other message                               ; 0x426ba1, 0x426bb2, 0x426c2d
frame pop ebp; ret 0x10     # the result is in eax                ; 0x426c2f-0x426c30
```
