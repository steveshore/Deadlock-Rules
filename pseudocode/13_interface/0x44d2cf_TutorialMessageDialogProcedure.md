# 0x44d2cf TutorialMessageDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44d2cf |
| Name | TutorialMessageDialogProcedure |
| Range | 0x44d2cf-0x44d44d 382 sha256:8957ca978159b4a798a6ef523ad6414b92951530d2c7d72929dadb8f0179159d |
| System | 13 |
| File | 13_interface/0x44d2cf_TutorialMessageDialogProcedure.md |
| Status | written |
| Build order | 8 |
| Tracker | 1708 |
| Rules | F37.12 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of dialog 10200 Oolan's Advice); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (wParam: WM_COMMAND: low 16 bits the control id; WM_CTLCOLORSTATIC: the device context); long_parameter:u32@[ebp+0x14] (lParam: WM_INITDIALOG: the tutorial step-table record number 0 to 51; WM_CTLCOLORSTATIC: the static control's window) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND and every WM_COMMAND; the brush from 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x57e0c8:u32 tutorial dialog record number (the record shown in the open box); 0x499c3c:i16 tutorial step-table record +0 times shown (10-byte records, 52 of them); 0x499c3e:i16 record +2 picture group (-1 no picture); 0x499c40:i16 record +4 picture frame; 0x499c42:i16 record +6 advisor clip; 0x499c44:i16 record +8 text string number; 0x4a7724:address video clip table, 8-byte records (only its address is used, to make the clip record address); 0x499e50:address empty text (the address is used as a number); 0x4dd8bc:u32 program handle; 0x4dd8e0:u32 background tile bitmap (128 x 64) |
| Writes | 0x57e0c8:u32 tutorial dialog record number; 0x499c3c:i16 tutorial step-table record +0 times shown (plus 1 at each opening) |
| Random | none |
| Calls | 0x454851 AdvisorClipPlayInDialog; 0x465a55; 0x465917; 0x44d167 MessagePictureWindowMake; 0x441339 DialogPlaceCenteredUpperThird; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x4659a7; 0x44d0f5 TutorialEnd |
| Called by | ptr in 0x44d44d; export @TutorialDialog$qpvuiuil |
| Data | dialogs.json#dialogs.10200; strings.json#tables.tutorial_texts; audio_video.json#tables.video_clips |
| Tests |  |

## What it does

Dialog procedure of the tutorial's Oolan's Advice box (template 10200, exported as TutorialDialog): at opening it keeps the step-table record number (0x57e0c8), plays the record's clip as Oolan (0x454851, speaker 8), puts the record's text string (at most 511 bytes) in text 8, shows the record's picture beside it unless the group is -1 (0x44d167), places the box and adds 1 to the record's times shown; Continue (1) ends the box, End Tutorial (2, also Esc and the close box) ends the tutorial (0x44d0f5) and then the box, both with the whole wParam, and Repeat (10) plays the clip again; it also tiles the background and the label colors.

## How it is used

Passed to DialogBoxParamA (template 10200) only by TutorialMessageShow 0x44d44d, with the record number as lParam; that caller ignores the result. No random draw: 0x454851 draws nothing in this call.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x200; push ebx        ; 0x44d2cf-0x44d2d8
# local_0x200 is advice_text: a 512-byte text buffer at [ebp - 0x200]
# step-table record r (0x499c3c + 10 x r): + 0 i16 times shown, + 2 i16 picture group, + 4 i16 picture frame, + 6 i16 clip, + 8 i16 text string
ptr dialog = argument 1     # window of dialog 10200 Oolan's Advice ; 0x44d2d9
u32 message = argument 2                                         ; 0x44d2dc
# the message is matched by subtractions: 0x14, then 0xfc more (0x110), 1 more (0x111), 0x27 more (0x138)
if message == 0x14, go to erase_background     # WM_ERASEBKGND   ; 0x44d2df-0x44d2e2
if message == 0x110, go to init_dialog     # WM_INITDIALOG       ; 0x44d2e8-0x44d2ed
if message == 0x111, go to command     # WM_COMMAND              ; 0x44d2ef-0x44d2f0
if message == 0x138, go to static_color     # WM_CTLCOLORSTATIC  ; 0x44d2f6-0x44d2f9
go to not_handled                                                ; 0x44d2ff

# WM_INITDIALOG: argument 4 is the step-table record number from TutorialMessageShow 0x44d44d
init_dialog: u32[0x57e0c8] tutorial_dialog_record = argument 4     # kept for Repeat ; 0x44d304-0x44d307
i32 record = u32[0x57e0c8]                                       ; 0x44d30c
ptr clip = 0x4a7724 + sx16(i16[0x499c42 + record * 10]) * 8     # the record's clip (+ 6): its 8-byte record in the video clip table ; 0x44d311-0x44d31f
if clip != 0     # always true: the sum is a table address, never 0 ; 0x44d325-0x44d327
{
    AdvisorClipPlayInDialog 0x454851(dialog, 8, clip)     # speaker 8, Oolan: the clip's transcript into text box 5 and the clip played in the advisor box; then jumps over the else block ; 0x44d329-0x44d332
}
else
{
    SetDlgItemTextA 0x465a55(dialog, 14, 0x499e50 "")     # never runs; the template has no control 14 ; 0x44d334-0x44d33c
}
LoadStringA 0x465917(u32[0x4dd8bc] program_handle, sx16(i16[0x499c44 + u32[0x57e0c8] * 10]), address of advice_text, 0x1ff)     # the record's text string (+ 8), at most 511 bytes; the result is not tested ; 0x44d341-0x44d364
SetDlgItemTextA 0x465a55(dialog, 8, address of advice_text)     # text 8, the advice ; 0x44d369-0x44d373
i32 group = sx16(i16[0x499c3e + u32[0x57e0c8] * 10])     # the record's picture group (+ 2) ; 0x44d378-0x44d380
if group != -1     # -1: no picture                              ; 0x44d388-0x44d38b
{
    MessagePictureWindowMake 0x44d167(dialog, group, sx16(i16[0x499c40 + u32[0x57e0c8] * 10]))     # the picture of that group and frame (+ 4) at the top left of frame 43; text 8 moved beside it ; 0x44d38d-0x44d3a1
}
DialogPlaceCenteredUpperThird 0x441339(dialog)     # centered across, a third of the way down the screen ; 0x44d3a6-0x44d3a7
i16[0x499c3c + u32[0x57e0c8] * 10] = trunc16(i16[0x499c3c + u32[0x57e0c8] * 10] + 1)     # times shown (+ 0) of the record ; 0x44d3ac-0x44d3b4
return 1     # jumps to the frame exit                           ; 0x44d3bc-0x44d3c1

# WM_ERASEBKGND: tile the background
erase_background: DialogBackgroundErase 0x43b1e0(dialog)         ; 0x44d3c6-0x44d3c7
return 1     # jumps to the frame exit                           ; 0x44d3cc-0x44d3d1

# WM_CTLCOLORSTATIC: tile the control and give its brush
static_color: i32 brush = DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x44d3d3-0x44d3df
return brush     # jumps to the frame exit                       ; 0x44d3e4

# WM_COMMAND: the low 16 bits of argument 3 are the control id; the notification code is not looked at
command: u16 control = trunc16(argument 3)                       ; 0x44d3e6
if control == 1     # Continue; the code decrements and tests for 0 ; 0x44d3ea-0x44d3ed
{
    EndDialog 0x4659a7(dialog, argument 3)                       ; 0x44d3fc-0x44d405
}
else if control == 2     # End Tutorial, also Esc and the close box; the code decrements once more ; 0x44d3ef-0x44d3f2
{
    TutorialEnd 0x44d0f5()                                       ; 0x44d407
    EndDialog 0x4659a7(dialog, argument 3)                       ; 0x44d40c-0x44d415
}
else if control == 10     # Repeat; the code subtracts 8 more  ; 0x44d3f4-0x44d3f8
{
    ptr again = 0x4a7724 + sx16(i16[0x499c42 + u32[0x57e0c8] * 10]) * 8     # the same clip again ; 0x44d417-0x44d42a
    if again != 0     # always true, as above                    ; 0x44d430-0x44d432
    {
        AdvisorClipPlayInDialog 0x454851(dialog, 8, again)       ; 0x44d434-0x44d438
    }
}
else
{
    go on to return 1     # any other id                         ; 0x44d3fa
}
return 1     # for every command; jumps to the frame exit        ; 0x44d43d-0x44d442
not_handled: return 0                                            ; 0x44d444
frame pop ebx; mov esp, ebp; pop ebp; ret 0x10                   ; 0x44d446-0x44d44a
```
