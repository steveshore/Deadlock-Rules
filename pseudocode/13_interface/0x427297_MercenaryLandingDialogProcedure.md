# 0x427297 MercenaryLandingDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x427297 |
| Name | MercenaryLandingDialogProcedure |
| Range | 0x427297-0x427323 140 sha256:ca76d42de4ad1df78a08e930410c78ff34e02751e93fa03fc451e57fadd1f383 |
| System | 13 |
| File | 13_interface/0x427297_MercenaryLandingDialogProcedure.md |
| Status | written |
| Build order | 9 |
| Tracker | 876 |
| Rules | UI U4.5 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of the mercenary landing picker, template 9875); message:u16@[ebp+0xc] (window message, only the low 16 bits read); wParam:u32@[ebp+0x10] (WM_COMMAND: low 16 bits the control id; WM_CTLCOLORSTATIC: the device context; 0x1A0A: the original mouse message); lParam:u32@[ebp+0x14] (WM_CTLCOLORSTATIC: the control window; 0x1A0A: the click point) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND, WM_COMMAND and the map mouse message 0x1A0A; the brush from 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64) |
| Writes | none |
| Random | none |
| Calls | 0x427181 MercenaryLandingDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x427211 MercenaryLandingDialogCommand; 0x4271fc MercenaryLandingDialogMapClick |
| Called by | ptr in 0x427d5b; export @BlackUnitTerrDialog$qpvusuil |
| Data | dialogs.json |
| Tests |  |

## What it does

Dialog procedure of the mercenary landing picker (template 9875, exported as BlackUnitTerrDialog): WM_INITDIALOG sets it up (0x427181), WM_COMMAND goes to 0x427211 (OK, Cancel, Advice), the territory map's mouse message 0x1A0A goes to 0x4271fc, WM_ERASEBKGND tiles the background and WM_CTLCOLORSTATIC returns the label brush of 0x43b177; every other message returns 0.

## How it is used

Passed to DialogBoxParamA by the Buy of Purchase Arms, 0x427d5b SkirineenMercenaryDialogCommand, which lands the bought unit in the returned territory, or shows "Nowhere To Place Unit" for -1 and "Unit Purchase Cancelled" for -2. Draw order (all draws are the callees'; this routine draws nothing itself): on WM_INITDIALOG, 0x427181 draws once at 0x4271c6, then, only when that draw's remainder by 5 is 0, 0x42a970 draws once (when its clip range is not empty); on WM_COMMAND with OK, 0x427211 draws once at 0x42722b, then the same 0x42a970 draw under the same condition; Cancel, Advice, the map click, the background and the brush draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x427297-0x427298
u32 message = zx16(u16[ebp + 0xc])     # argument 2, the window message; only its low 16 bits are read ; 0x42729a
# the message is matched by a compare with 0x111, then by subtractions: 0x14 and 0x110 below it, 0x138 and 0x1a0a above it
if message > 0x111 (signed)                                      ; 0x42729e-0x4272a3
    if message - 0x138 == 0     # WM_CTLCOLORSTATIC              ; 0x4272b5-0x4272ba
        # tile the control and give its brush; argument 3 is the device context, argument 4 the control window
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x4272e3-0x4272f4
    end
    if message - 0x138 - 0x18d2 == 0     # 0x1a0a: a mouse message of the territory map window, posted by 0x4211d7 ; 0x4272bc-0x4272c1
        # argument 3 is the original mouse message, argument 4 the click point
        MercenaryLandingDialogMapClick 0x4271fc(argument 1 dialog, argument 3 mouse_message, argument 4 click_point) ; 0x427308-0x427311
        return 1                                                 ; 0x427316-0x42731b
    end
else if message == 0x111     # WM_COMMAND                        ; 0x4272a5
    MercenaryLandingDialogCommand 0x427211(argument 1 dialog, argument 3 command)     # OK, Cancel, Advice ; 0x4272f6-0x4272fc
    return 1                                                     ; 0x427301-0x427306
else if message - 0x14 == 0     # WM_ERASEBKGND                  ; 0x4272a7-0x4272aa
    DialogBackgroundErase 0x43b1e0(argument 1 dialog)     # tiles the background ; 0x4272d4-0x4272d7
    return 1                                                     ; 0x4272dc-0x4272e1
else if message - 0x14 - 0xfc == 0     # 0x110 WM_INITDIALOG      ; 0x4272ac-0x4272b1
    MercenaryLandingDialogInitialize 0x427181(argument 1 dialog)     # marks the allowed territories and makes the map (or ends the dialog with -1), then draws for a clip ; 0x4272c5-0x4272c8
    return 1                                                     ; 0x4272cd-0x4272d2
end
return 0     # every other message                               ; 0x4272b3, 0x4272c3, 0x42731d
frame pop ebp; ret 0x10                                          ; 0x42731f-0x427320
```
