# 0x45bbe9 RaceDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45bbe9 |
| Name | RaceDialogProcedure |
| Range | 0x45bbe9-0x45bc7c 147 sha256:d1bc9e05b2c7e965cb67008c2e4335e9d7ef988837aa9502c18ff3d2d8898abf |
| System | 13 |
| File | 13_interface/0x45bbe9_RaceDialogProcedure.md |
| Status | written |
| Build order | 25 |
| Tracker | 1991 |
| Rules | UI U6.1 + T4 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of the Select Your Race dialog 9800); message:u32@[ebp+0xc] (window message, all 32 bits read); wParam:u32@[ebp+0x10] (WM_COMMAND: the command value, control id in the low 16 bits; WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the device context; WM_TIMER: the timer id, not read); lParam:u32@[ebp+0x14] (WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the control window) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND, WM_COMMAND (every control) and WM_TIMER; the brush from 0x43b1b7 for WM_CTLCOLORBTN (0 for ids up to 9) and from 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64) |
| Writes | none |
| Random | none |
| Calls | 0x45ba81 RaceDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x45bb67 RaceDialogCommand; 0x45b9d9 RaceDialogTimerTick; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43b1b7 DialogButtonBackgroundBrushChoose |
| Called by | ptr in 0x45bcef; export @SelectRaceDialog$qpvuiuil |
| Data | dialogs.json |
| Tests |  |

## What it does

Dialog procedure of Select Your Race (9800, spec T4 .149529, UI U6.1): WM_INITDIALOG sets the dialog up (0x45ba81), WM_TIMER runs one tick of its 500-millisecond timer (0x45b9d9), WM_COMMAND goes to 0x45bb67 (race buttons 10 to 16, Advice, OK), WM_ERASEBKGND tiles the background (0x43b1e0), and WM_CTLCOLORBTN and WM_CTLCOLORSTATIC give the tiled brushes (0x43b1b7, 0x43b177); it returns 1 for the first four, the brush for the two color messages and 0 for every other message.

## How it is used

Passed to DialogBoxParamA by RaceDialogRun 0x45bcef (template 9800 over the main window, initialization parameter 0), once in the new-game set-up; exported as @SelectRaceDialog. Draw order (all draws are the callees'; this routine draws nothing itself): on WM_INITDIALOG 0x45ba81 runs the network synchronization 0x44252a first (through 0x4423ce, in a network game the host draws one RandomShort 0x44066c at 0x44243a), then, unless the quit flag is set, in a network game RandomBelowLimit(player count) at 0x45bb12 for the first picker, then always RandomBelowLimit(7) at 0x45bb33 for the selected race; on WM_TIMER a computer colony's tick of 0x45b9d9 makes two second-generator draws, FreeRaceRandomPick 0x45b76c at 0x45ba29 (the colony's race), then the next picker's preselected race inside RaceDialogPickerAdvance 0x45b8cb (0x45b91e) only when the round is not over, while a human picker's tick and the closing tick draw nothing; on WM_COMMAND, OK sends through SendRaceChoice 0x44685c (its send 0x446945 draws nothing for a human picker, 0x446989) and applies the pick with RaceChoiceApply 0x45bc7c, which for a human picker makes one second-generator draw through 0x45b8cb (0x45b76c at 0x45b91e, RandomBelowLimit(7) at 0x45b783) when the round is not over; the race buttons and Advice draw nothing, though while Advice's modal help is open the dialog's timer ticks still reach 0x45b9d9; the background and the brushes draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45bbe9-0x45bbea
u32 message = argument 2     # the window message; all 32 bits are read ; 0x45bbec
# the message is matched by a compare with 0x113, then by subtractions: 0x14, 0x110 and 0x111 below it, 0x135 and 0x138 above it
if message > 0x113 (signed)                                      ; 0x45bbef-0x45bbf4
    if message - 0x135 == 0     # WM_CTLCOLORBTN                 ; 0x45bc09-0x45bc0e
        # the pattern brush for the race radio buttons 10 to 16 (ids above 9), 0 for OK (1) and Advice (9)
        return DialogButtonBackgroundBrushChoose 0x43b1b7(argument 3 device_context, argument 4 control) ; 0x45bc69-0x45bc74
    end
    if message - 0x135 - 3 == 0     # 0x138 WM_CTLCOLORSTATIC   ; 0x45bc10-0x45bc13
        # tile the control and give its brush
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x45bc56-0x45bc67
    end
else if message == 0x113     # WM_TIMER (the 500-millisecond timer; its id in argument 3 is not read) ; 0x45bbf6
    RaceDialogTimerTick 0x45b9d9(argument 1 dialog)     # a computer colony picks, a human pick is waited for, or the round ends the dialog with 1 ; 0x45bc47-0x45bc4a
    return 1                                                     ; 0x45bc4f-0x45bc54
else if message - 0x14 == 0     # WM_ERASEBKGND                  ; 0x45bbf8-0x45bbfb
    DialogBackgroundErase 0x43b1e0(argument 1 dialog)     # tiles the background ; 0x45bc26-0x45bc29
    return 1                                                     ; 0x45bc2e-0x45bc33
else if message - 0x14 - 0xfc == 0     # 0x110 WM_INITDIALOG      ; 0x45bbfd-0x45bc02
    RaceDialogInitialize 0x45ba81(argument 1 dialog)     # starts the timer, draws the first picker and the selected race, places the dialog ; 0x45bc17-0x45bc1a
    return 1     # Windows gives the focus to the first tab stop     ; 0x45bc1f-0x45bc24
else if message - 0x110 - 1 == 0     # 0x111 WM_COMMAND           ; 0x45bc04-0x45bc05
    RaceDialogCommand 0x45bb67(argument 1 dialog, argument 3 command_word)     # race buttons 10 to 16, Advice (9), OK (1) ; 0x45bc35-0x45bc3b
    return 1     # for every control                             ; 0x45bc40-0x45bc45
end
return 0     # every other message                               ; 0x45bc07, 0x45bc15, 0x45bc76
frame pop ebp; ret 0x10     # returns eax                        ; 0x45bc78-0x45bc79
```
