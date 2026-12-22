# 0x45b091 ResearchDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45b091 |
| Name | ResearchDialogProcedure |
| Range | 0x45b091-0x45b0f9 104 sha256:8160271757afce76aecf22c78e82ef9300b16bee249aa09c1b1ac1a263de283c |
| System | 13 |
| File | 13_interface/0x45b091_ResearchDialogProcedure.md |
| Status | written |
| Build order | 25 |
| Tracker | 1974 |
| Rules | Assets: Videos; F37.5 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of Assign Research Project, template 10250); message:u32@[ebp+0xc] (window message); wParam:u32@[ebp+0x10] (WM_COMMAND: the command value, control id in the low 16 bits; WM_CTLCOLORSTATIC: the device context); lParam:u32@[ebp+0x14] (WM_INITDIALOG: the advisor clip situation the opener passed, 13 or 17; WM_CTLCOLORSTATIC: the control window) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND and WM_COMMAND (every control); the brush from 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64) |
| Writes | none directly (its callees 0x45ac91 and 0x45af0f change the dialog's cells, the tutorial cells and the local player's research, as their cells say) |
| Random | none |
| Calls | 0x45ac91 ResearchDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x45af0f ResearchDialogCommand |
| Called by | ptr in 0x4275ed; ptr in 0x43561d; ptr in 0x436b07; ptr in 0x436c04; ptr in 0x436c85; export @NewResearchDialog$qpvuiuil |
| Data | dialogs.json#dialogs.10250 |
| Tests |  |

## What it does

Dialog procedure of Assign Research Project (10250, F37.5, UI U6.2): WM_INITDIALOG fills the technology list and the panel, plays the advisor clip of the parameter's situation (or shows the advisor still in the tutorial) and places the dialog, or sets research to none and ends it when nothing is listed (0x45ac91); WM_ERASEBKGND tiles the background (0x43b1e0); WM_CTLCOLORSTATIC tiles the label and returns its brush (0x43b177); WM_COMMAND runs OK, Cancel, Advice and the list's notifications (0x45af0f). It returns 1 for those messages but the brush for WM_CTLCOLORSTATIC, and 0 for every other message.

## How it is used

Passed to DialogBoxParamA (modal, template 10250) by ResearchReportCommand 0x43561d (call at 0x435664; owned by the main window; parameter 13; the Research Report, F4 or the Technology toolbar button), by SkirineenTechnologyPurchaseApply 0x4275ed (call at 0x42767d; owned by the main window; parameter 17; only when the local player bought the technology being researched and another is open), and by the event message handlers 0x436b07 (messages 46 and 47, call at 0x436bb3), 0x436c04 (message 60, at 0x436c52) and 0x436c85 (message 65, at 0x436cd3), each owned by the Events box with parameter 17; exported as @NewResearchDialog. Draw order (this routine draws nothing itself; every draw named is of the first generator): on WM_INITDIALOG, outside the tutorial, the clip pick of VideoClipPickBySpeakerAndSituation 0x42a970 (0x42a9e8, when the situation's clip range is not empty); on WM_COMMAND from list 6, the draw of 0x45af0f at 0x45b048 (every notification, also in the tutorial), then, when it is a multiple of 10 and no tutorial runs, the pick 0x42a9e8 for situation 14; on Advice, after the help dialog 0x43b9d9 closes (which draws only as its own cells say), the pick 0x42a9e8 for situation 0; OK and Cancel draw nothing, nor does the colony summary of 0x45ac91 and 0x45aae7 (only a forecast, spec .344005); a clip that plays draws later, in the advisor window's idle loop (0x4539a6 > AdvisorClipPickIdleName 0x42aaa3, at 0x42aafe and 0x42ab43), not in these calls; while the dialog is open its message loop lets the main window's timer run the copy check, one first-generator draw a tick from turn 20 (spec .496108).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45b091-0x45b092
u32 message = argument 2     # the window message                ; 0x45b094
# the message is matched by running subtractions: 0x14, then 0xfc more (0x110), then 1 more (0x111), then 0x27 more (0x138)
if message == 0x14     # WM_ERASEBKGND (message - 0x14 == 0)     ; 0x45b097-0x45b09a
    # tile the background and draw the sunken edge
    DialogBackgroundErase 0x43b1e0(argument 1 dialog)            ; 0x45b0bf-0x45b0c2
    return 1                                                     ; 0x45b0c7-0x45b0cc
else if message == 0x110     # WM_INITDIALOG (message - 0x14 - 0xfc == 0) ; 0x45b09c-0x45b0a1
    # fill the technology list and the panel, play or show the advisor, place the dialog
    ResearchDialogInitialize 0x45ac91(argument 1 dialog, argument 4 situation)     # argument 4 is the WM_INITDIALOG parameter: the advisor clip situation, 13 or 17 ; 0x45b0ad-0x45b0b3
    return 1     # also after the initialization ended the dialog for an empty list ; 0x45b0b8-0x45b0bd
else if message == 0x111     # WM_COMMAND (message - 0x110 - 1 == 0) ; 0x45b0a3-0x45b0a4
    # OK, Cancel, Advice and the list's notifications; 1 is returned for every control
    ResearchDialogCommand 0x45af0f(argument 1 dialog, argument 3 command_word)     # control id in the low 16 bits ; 0x45b0e1-0x45b0e7
    return 1                                                     ; 0x45b0ec-0x45b0f1
else if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x111 - 0x27 == 0); any other message jumps to the return of 0 (0x45b0ab) ; 0x45b0a6-0x45b0ab
    # tile the label's own area and give its hollow brush
    i32 brush = DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x45b0ce-0x45b0da
    return brush                                                 ; 0x45b0df
else
    return 0     # not handled: Windows does the default        ; 0x45b0f3
end
frame pop ebp; ret 0x10     # returns eax                        ; 0x45b0f5-0x45b0f6
```
