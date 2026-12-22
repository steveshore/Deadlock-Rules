# 0x43694d AdvisorQuestionDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43694d |
| Name | AdvisorQuestionDialogProcedure |
| Range | 0x43694d-0x436aa8 347 sha256:ba10cb97e42264e3c9a77780f805e1ccd047928ea74a0acf20371602bd2fd532 |
| System | 13 |
| File | 13_interface/0x43694d_AdvisorQuestionDialogProcedure.md |
| Status | written |
| Build order | 8 |
| Tracker | 1161 |
| Rules | Assets: Videos |
| Arguments | stdcall ret 0x10; dialog:u32@[ebp+8] (the Oolan's Advice window, dialog 10200); message:u32@[ebp+0xc] (Windows message); word_parameter:u32@[ebp+0x10] (WM_COMMAND: lower 16 bits the control id; WM_CTLCOLORSTATIC: the control's device context); long_parameter:u32@[ebp+0x14] (WM_INITDIALOG: the question record; WM_CTLCOLORSTATIC: the control window) |
| Returns | i32@eax 1 for WM_ERASEBKGND, WM_INITDIALOG and WM_COMMAND; the hollow brush from 0x43b177 for WM_CTLCOLORSTATIC (0x138); 0 for any other message |
| Reads | question record (26 bytes, from the caller's copy of 0x47a728, 0x47fcc0 or 0x47fcda) +0x0:i32 speaker (race 0 to 6), +0x4:i32 situation, +0x8:ptr title, +0xc:ptr text, +0x10:i16 picture frame of group 14 (-1 none), +0x12:ptr label of button 10 (0 removes the button), +0x16:ptr label of button 2; clip+0x6:i16 transcript string number; 0x4dd8bc:u32 program handle; 0x4dd8e0:u32 background tile bitmap |
| Writes | local transcript buffer (512 bytes on the stack, at most 0x1ff characters by LoadStringA); the dialog's title, buttons 1 and 10 (removed or relabeled), button 2's label, texts 5 and 8, a picture window of group 14 (not kept) |
| Random | none |
| Calls | 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x465a61; 0x4659c5; 0x465aaf; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x454851 AdvisorClipPlayInDialog; 0x465917; 0x465a55; 0x44d167 MessagePictureWindowMake; 0x4412dd DialogDefaultButtonSet; 0x441339 DialogPlaceCenteredUpperThird; 0x4659a7 |
| Called by | ptr in 0x435c8f; ptr in 0x441d98; ptr in 0x442929; export @SpecialEventDialog$qpvuiuil |
| Data | dialogs.json; audio_video.json#tables.clip_picks; audio_video.json#tables.video_clips; strings.json#tables.clip_transcripts |
| Tests |  |

## What it does

The dialog procedure of Oolan's Advice (10200) used as an advisor question box: at initialization it removes button 1, labels button 10 from the record (or removes it when the label is 0) and button 2, plays a random clip of the record's speaker and situation in the advisor box (and puts its transcript into text 5 again), sets the title and text 8, adds the group 14 picture unless the frame is -1, makes button 10 the default and places the box centered a third of the way down; buttons 1 and 10 close it with 1, button 2 with 2.

## How it is used

Opened with DialogBoxParamA (template 10200, parent 0x4dd8c4) by the Surrender command 0x435c8f (record 0x47a728: the local advisor, situation 25, 'Surrender Now or Die!', OK and Cancel; result 2 stops it), by the removal of a colony 0x441d98 (record 0x47fcc0: the local advisor, situation 27, 'Opponent Surrenders', only button 2 labeled OK) and four times by the surrender prompt 0x442929 (record 0x47fcda: 'Surrender' situation 22 with Yes and No, then 'Accepting Surrender' 23, 'We have lost the planet!' 30 and 'Refusing Surrender' 24 with OK and Cancel). Draw order: the routine draws nothing itself; its initialization calls 0x42a970 with variant -1, one draw of the first generator (0x42a9e8) when the situation's range is not empty; the advisor window's idle loop draws later, not in this call.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x200; push ebx; push esi; push edi     # local_0x200: 512-byte transcript buffer ; 0x43694d-0x436958
u32 dialog = argument 1     # the Oolan's Advice window (dialog 10200) ; 0x436959
u32 message = argument 2     # Windows message ; 0x43695c
if message == 0x14     # WM_ERASEBKGND ; 0x43695f-0x436962
    DialogBackgroundErase 0x43b1e0(dialog)                       ; 0x43697c-0x43697d
    return 1                                                     ; 0x436982-0x436987
else if message == 0x110     # WM_INITDIALOG ; 0x436964-0x436969
    ptr question = argument 4     # the 26-byte question record: +0 speaker, +4 situation, +8 title, +0xc text, +0x10 picture frame, +0x12 label of button 10, +0x16 label of button 2 ; 0x4369a2
    DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 1))     # button 1 (Continue) is removed in every box ; 0x4369a5-0x4369ae
    if u32[question + 0x12] != 0                                 ; 0x4369b3-0x4369b7
        SetWindowTextA 0x465aaf(GetDlgItem 0x465a61(dialog, 10), u32[question + 0x12])     # button 10 gets the record's first label (OK or Yes) ; 0x4369b9-0x4369ca
    else
        DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 10))     # no first label: button 10 is removed ; 0x4369cc-0x4369d5
    end
    SetWindowTextA 0x465aaf(GetDlgItem 0x465a61(dialog, 2), u32[question + 0x16])     # button 2 gets the second label (Cancel, No or OK) ; 0x4369da-0x4369e6
    ptr clip = VideoClipPickBySpeakerAndSituation 0x42a970(u32[question + 0], u32[question + 4], -1)     # a random clip of the speaker's situation: one draw in 0x42a970 ; 0x4369eb-0x4369f7
    if clip != 0                                                 ; 0x4369f9-0x4369fb
        AdvisorClipPlayInDialog 0x454851(dialog, u32[question + 0], clip)     # plays it in the advisor box (control 99) and puts the transcript into text 5 ; 0x4369fd-0x436a01
        LoadStringA 0x465917(u32[0x4dd8bc], sx16(i16[clip + 6]), address of local_0x200, 0x1ff)     # 0x4dd8bc program handle; clip + 6 transcript string number ; 0x436a06-0x436a1d
        SetDlgItemTextA 0x465a55(dialog, 5, address of local_0x200)     # the transcript into text 5 a second time ; 0x436a22-0x436a2c
    end
    SetWindowTextA 0x465aaf(dialog, u32[question + 8])     # the title ; 0x436a31-0x436a35
    SetDlgItemTextA 0x465a55(dialog, 8, u32[question + 0xc])     # the text ; 0x436a3a-0x436a40
    if u16[question + 0x10] != 0xffff                            ; 0x436a45-0x436a4a
        MessagePictureWindowMake 0x44d167(dialog, 14, sx16(i16[question + 0x10]))     # frame of sprite group 14; the window is not kept ; 0x436a4c-0x436a54
    end
    DialogDefaultButtonSet 0x4412dd(dialog, 10)     # also when button 10 was removed above ; 0x436a59-0x436a5c
    DialogPlaceCenteredUpperThird 0x441339(dialog)               ; 0x436a61-0x436a62
    return 1                                                     ; 0x436a67-0x436a6c
else if message == 0x111     # WM_COMMAND ; 0x43696b-0x43696c
    u16 control = trunc16(argument 3)     # the lower 16 bits: the control id ; 0x436a6e
    if control == 1 or control == 10     # Continue (removed) or button 10 ; 0x436a72-0x436a75, 0x436a7c-0x436a80
        EndDialog 0x4659a7(dialog, 1)                            ; 0x436a84-0x436a8c
    else if control == 2     # button 2, also Esc and the close box ; 0x436a77-0x436a7a
        EndDialog 0x4659a7(dialog, 2)                            ; 0x436a8e-0x436a91
    end
    return 1     # any other id jumps here at 0x436a82 ; 0x436a82, 0x436a96-0x436a9b
else if message == 0x138     # WM_CTLCOLORSTATIC ; 0x436972-0x436975
    return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0])     # 0x4dd8e0 background tile bitmap; returns the hollow brush ; 0x43698c-0x43699d
end
return 0     # any other message ; 0x436977, 0x436a9d
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10   ; 0x436a9f-0x436aa5
```
