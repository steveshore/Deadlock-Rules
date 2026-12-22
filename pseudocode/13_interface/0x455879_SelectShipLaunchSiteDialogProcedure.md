# 0x455879 SelectShipLaunchSiteDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x455879 |
| Name | SelectShipLaunchSiteDialogProcedure |
| Range | 0x455879-0x455908 143 sha256:39a8ace0ee0a3e9abe878c3ea41f2aef7c1b0e2e0537f448d38696c765cf6670 |
| System | 13 |
| File | 13_interface/0x455879_SelectShipLaunchSiteDialogProcedure.md |
| Status | written |
| Build order | 9 |
| Tracker | 1897 |
| Rules | B15 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of the Select Ship Launch Site dialog, template 9875); message:u16@[ebp+0xc] (window message, only the low 16 bits read); wParam:u32@[ebp+0x10] (WM_COMMAND: low 16 bits the control id; WM_CTLCOLORSTATIC: the device context; 0x1A0A: the original mouse message); lParam:u32@[ebp+0x14] (WM_INITDIALOG: the territory number of the Shipyard or Hydroport, building + 8 sign-extended by 0x457318; WM_CTLCOLORSTATIC: the control window; 0x1A0A: the click point) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND, WM_COMMAND and the map mouse message 0x1A0A; the brush from 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64) |
| Writes | none |
| Random | none |
| Calls | 0x4557b6 SelectShipLaunchSiteDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x455826 SelectShipLaunchSiteDialogCommand; 0x455811 SelectShipLaunchSiteDialogMapClick |
| Called by | ptr in 0x457318; export @EvShipTerritoryDialog$qpvusuil |
| Data | dialogs.json |
| Tests |  |

## What it does

Dialog procedure of Select Ship Launch Site (template 9875, exported as EvShipTerritoryDialog; B15): WM_INITDIALOG sets it up for the port's territory passed as the dialog parameter (0x4557b6), WM_COMMAND goes to 0x455826 (OK, Cancel, Advice), the territory map's mouse message 0x1A0A goes to 0x455811, WM_ERASEBKGND tiles the background and WM_CTLCOLORSTATIC returns the label brush of 0x43b177; every other message returns 0.

## How it is used

Passed to DialogBoxParamA at 0x45781a by the Building Production dialog's commands 0x457318 (with the building's territory, 16-bit value + 8); a result other than -1 becomes the building's launch ocean (B15). Neither this routine nor its callees draw a random number.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x455879-0x45587a
u32 message = zx16(u16[ebp + 0xc])     # argument 2, the window message; only its low 16 bits are read ; 0x45587c
# the message is matched by a compare with 0x111, then by subtractions: 0x14 and 0x110 below it, 0x138 and 0x1a0a above it
if message > 0x111 (signed)                                      ; 0x455880-0x455885
    if message - 0x138 == 0     # WM_CTLCOLORSTATIC              ; 0x455897-0x45589c
        # tile the control and give its brush; argument 3 is the device context, argument 4 the control window
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x4558c8-0x4558d9
    end
    if message - 0x138 - 0x18d2 == 0     # 0x1a0a: a mouse message of the territory map window, posted by 0x4211d7 ; 0x45589e-0x4558a3
        # argument 3 is the original mouse message, argument 4 the click point
        SelectShipLaunchSiteDialogMapClick 0x455811(argument 1 dialog, argument 3 mouse_message, argument 4 click_point) ; 0x4558ed-0x4558f6
        return 1                                                 ; 0x4558fb-0x455900
    end
else if message == 0x111     # WM_COMMAND                        ; 0x455887
    SelectShipLaunchSiteDialogCommand 0x455826(argument 1 dialog, argument 3 command)     # OK, Cancel, Advice ; 0x4558db-0x4558e1
    return 1                                                     ; 0x4558e6-0x4558eb
else if message - 0x14 == 0     # WM_ERASEBKGND                  ; 0x455889-0x45588c
    DialogBackgroundErase 0x43b1e0(argument 1 dialog)     # tiles the background ; 0x4558b9-0x4558bc
    return 1                                                     ; 0x4558c1-0x4558c6
else if message - 0x14 - 0xfc == 0     # 0x110 WM_INITDIALOG      ; 0x45588e-0x455893
    # argument 4 is the WM_INITDIALOG parameter: the Shipyard's or Hydroport's territory number (building + 8, from 0x457318)
    SelectShipLaunchSiteDialogInitialize 0x4557b6(argument 1 dialog, argument 4 territory_number)     # offers the allowed ocean neighbors, selects the first, makes the map ; 0x4558a7-0x4558ad
    return 1                                                     ; 0x4558b2-0x4558b7
end
return 0     # every other message                               ; 0x455895, 0x4558a5, 0x455902
frame pop ebp; ret 0x10                                          ; 0x455904-0x455905
```
