# 0x45ca9b LandingDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45ca9b |
| Name | LandingDialogProcedure |
| Range | 0x45ca9b-0x45cb34 153 sha256:1cef46ad08ae67d7458481a57d00f95681804537cd9c853b0249cf2c326c0491 |
| System | 13 |
| File | 13_interface/0x45ca9b_LandingDialogProcedure.md |
| Status | written |
| Build order | 25 |
| Tracker | 2010 |
| Rules | F29.1; UI U6.1 + T4 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of the Select Your Landing Site dialog 9875); message:u16@[ebp+0xc] (window message, only the low 16 bits read); wParam:u32@[ebp+0x10] (WM_COMMAND: the command value, control id in the low 16 bits; WM_CTLCOLORSTATIC: the device context; 0x1A0A: the original mouse message; WM_TIMER: the timer id, not read); lParam:u32@[ebp+0x14] (WM_CTLCOLORSTATIC: the control window; 0x1A0A: the click point) |
| Returns | i32@eax for WM_INITDIALOG the result of 0x45c91e (1 when the local player picks first, else 0); 1 for WM_ERASEBKGND, WM_COMMAND (every control), WM_TIMER and the map mouse message 0x1A0A; the brush from 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message, WM_CTLCOLORBTN included |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64) |
| Writes | none |
| Random | none |
| Calls | 0x45c91e LandingDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x45ca25 LandingDialogCommand; 0x45c8e5 LandingDialogMapClick; 0x45c808 LandingTimerTick |
| Called by | ptr in 0x45cd1c; export @SelectTerritoryDialog$qpvusuil |
| Data | dialogs.json |
| Tests |  |

## What it does

Dialog procedure of Select Your Landing Site (9875, spec F29.1, UI U6.1): WM_INITDIALOG prepares the first pick and returns 0x45c91e's result, WM_TIMER runs one tick of its one-second timer (0x45c808), WM_COMMAND goes to 0x45ca25 (OK, Cancel, Advice), the territory map's mouse message 0x1A0A goes to 0x45c8e5, WM_ERASEBKGND tiles the background (0x43b1e0) and WM_CTLCOLORSTATIC returns the label brush of 0x43b177; every other message returns 0.

## How it is used

Passed to DialogBoxParamA by the landing stage LandingStageRun 0x45cd1c (template 9875 over the main window); exported as @SelectTerritoryDialog. The other pickers that reuse template 9875 have their own procedures (0x426593, 0x427297, 0x455879). Draw order (all draws are the callees'; this routine draws nothing itself): on WM_INITDIALOG 0x45c91e makes one second-generator draw (SelectInit, RandomBelowLimit(player count) at 0x45c9c7) in a single-player game only, none in a network game; the timer tick 0x45c808 draws nothing (a computer pick draws no random number, spec .228350); the commands 0x45ca25 draw nothing (OK's send 0x44681e pumps through 0x446945 only for a computer player, never for the local player here; the help dialog 0x43b9d9 draws nothing); the map click 0x45c8e5, the background and the brush draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45ca9b-0x45ca9c
u32 message = zx16(u16[ebp + 0xc])     # argument 2, the window message; only its low 16 bits are read ; 0x45ca9e
# the message is matched by a compare with 0x113, then by subtractions: 0x14, 0x110 and 0x111 below it, 0x138 and 0x1a0a above it
if message > 0x113 (signed)                                      ; 0x45caa2-0x45caa7
    if message - 0x138 == 0     # WM_CTLCOLORSTATIC              ; 0x45cabc-0x45cac1
        # tile the control and give its brush
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x45cae5-0x45caf6
    end
    if message - 0x138 - 0x18d2 == 0     # 0x1a0a: a mouse message of the territory map window, posted by 0x4211d7 ; 0x45cac3-0x45cac8
        # argument 3 is the original mouse message, argument 4 the click point
        LandingDialogMapClick 0x45c8e5(argument 1 dialog, argument 3 mouse_message, argument 4 click_point) ; 0x45cb0a-0x45cb13
        return 1                                                 ; 0x45cb18-0x45cb1d
    end
else if message == 0x113     # WM_TIMER (the one-second timer; its id in argument 3 is not read) ; 0x45caa9
    LandingTimerTick 0x45c808(argument 1 dialog)     # a computer colony picks, a human pick is waited for, or the last pick ends the dialog with 1 ; 0x45cb1f-0x45cb22
    return 1                                                     ; 0x45cb27-0x45cb2c
else if message - 0x14 == 0     # WM_ERASEBKGND                  ; 0x45caab-0x45caae
    DialogBackgroundErase 0x43b1e0(argument 1 dialog)     # tiles the background ; 0x45cad6-0x45cad9
    return 1                                                     ; 0x45cade-0x45cae3
else if message - 0x14 - 0xfc == 0     # 0x110 WM_INITDIALOG      ; 0x45cab0-0x45cab5
    # its result is returned: 1 when the local player picks first (Windows then gives the focus to the first tab stop), else 0
    return LandingDialogInitialize 0x45c91e(argument 1 dialog)     # prepares the first pick, makes the map, starts the timer, draws the first picker ; 0x45cacc-0x45cad4
else if message - 0x110 - 1 == 0     # 0x111 WM_COMMAND           ; 0x45cab7-0x45cab8
    LandingDialogCommand 0x45ca25(argument 1 dialog, argument 3 command_word)     # OK (1), Cancel (2), Advice (9) ; 0x45caf8-0x45cafe
    return 1     # for every control                             ; 0x45cb03-0x45cb08
end
return 0     # every other message, WM_CTLCOLORBTN included      ; 0x45caba, 0x45caca, 0x45cb2e
frame pop ebp; ret 0x10     # returns eax                        ; 0x45cb30-0x45cb31
```
