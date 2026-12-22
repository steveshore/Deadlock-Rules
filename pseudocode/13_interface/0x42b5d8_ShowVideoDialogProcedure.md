# 0x42b5d8 ShowVideoDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42b5d8 |
| Name | ShowVideoDialogProcedure |
| Range | 0x42b5d8-0x42b765 397 sha256:2eb75e2e1d42b23685bd555b7b7f61258413748a3debf49e2e15ee23d7e6d071 |
| System | 13 |
| File | 13_interface/0x42b5d8_ShowVideoDialogProcedure.md |
| Status | written |
| Build order | 10 |
| Tracker | 964 |
| Rules | UI U6.2 + F37.8 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window of the Show Video dialog 10510); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (wParam: device context for WM_CTLCOLORSTATIC; for WM_COMMAND the control id in the low 16 bits); long_parameter:u32@[ebp+0x14] (lParam: the static control's window for WM_CTLCOLORSTATIC; else not read) |
| Returns | i32@eax 1 for WM_ERASEBKGND, WM_INITDIALOG and WM_COMMAND; the brush from 0x43b177 for WM_CTLCOLORSTATIC; 0 for any other message |
| Reads | 0x4bfdb4:u32 Show Video list window; 0x4a772a:i16 video clip table + 6 transcript string number (8-byte records from 0x4a7724, clips 0 to 1,463); 0x4a7726:ptr video clip table + 2 file name; 0x4dd8bc:u32 program instance handle; 0x4dd8e0:u32 background tile picture (bitmap handle); 0x478eff text 'Video #%d' |
| Writes | 0x4bfdb4:u32 Show Video list window (GetDlgItem of list 10511, set at WM_INITDIALOG) |
| Random | none |
| Calls | 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x465a61; 0x465a73; 0x465917; 0x4658ab; 0x465a85; 0x454402 MoviePopUpClipPlayAndWait; 0x4659a7 |
| Called by | ptr in 0x444a4a; export @ShowVideoDialog$qpvuiuil |
| Data | dialogs.json#dialogs.10510; audio_video.json#tables.video_clips; strings.json#tables.clip_transcripts; strings.json#tables.code_literals |
| Tests |  |

## What it does

The Show Video dialog procedure: at WM_INITDIALOG it fills list 10511 with all 1,464 clips of the clip table in table order, each row its transcript (string number at record +6) or 'Video #n' (n the clip number from 0) when the transcript is empty, with the clip number as the row's item data. Show Video (id 1) plays the selected row's clip as a modal pop-up with its transcript (0x454402) and does nothing with no row selected; Done (id 2, also Esc and the close box) ends the dialog; it paints the background and the labels' brush.

## How it is used

Opened only by the command code opener 0x444a4a for the code TOUCHE (result 4: DialogBoxParamA of 10510 at 0x444ad9 with the main window as parent), which does not read the result. Draw order: it draws nothing itself and its callees make no clip pick (0x454402 plays the named clip; the frame step 0x4539a6 picks idle clips only for the advisor box window); while a clip plays, the pop-up's message pump lets the main window's timer run the copy check, one first-generator draw a tick from turn 20 (spec .496108).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x200; push ebx          ; 0x42b5d8-0x42b5e1
# local_0x100 is row_text: a 256-byte text buffer at [ebp - 0x100]; local_0x200 is caption: a 256-byte text buffer at [ebp - 0x200]
u32 message = argument 2     # Windows message number            ; 0x42b5e2
if message == 0x14     # WM_ERASEBKGND                           ; 0x42b5e5-0x42b5e8
{
    DialogBackgroundErase 0x43b1e0(argument 1 dialog)     # tiles the background picture over the part to repaint ; 0x42b602-0x42b605
    return 1     # jumps to the frame exit                       ; 0x42b60a-0x42b60f
}
else if message == 0x110     # WM_INITDIALOG; the code subtracts 0xfc more ; 0x42b5ea-0x42b5ef
{
    u32[0x4bfdb4] = GetDlgItem 0x465a61(argument 1 dialog, 0x290f)     # 0x4bfdb4 Show Video list window: the list, control 10511 ; 0x42b62a-0x42b637
    SendMessageA 0x465a73(u32[0x4bfdb4], 0x184 LB_RESETCONTENT, 0, 0)     # empties the list ; 0x42b63c-0x42b64b
    i32 clip = 0                                                 ; 0x42b650
    while clip < 0x5b8 (signed)     # 1,464 clips, 0 to 1,463; tested at the end of each pass; the first pass always runs ; 0x42b6c3-0x42b6c9
    {
        LoadStringA 0x465917(u32[0x4dd8bc] program instance handle, sx16(i16[0x4a772a + clip * 8]) the clip's transcript string number (clip table + 6), address of row_text, 0x100 (at most 255 characters and the ending 0)) ; 0x42b652-0x42b66d
        if lstrlenA 0x4658ab(address of row_text) == 0     # no transcript: string number 0, or no such string ; 0x42b672-0x42b680
        {
            wsprintfA 0x465a85(address of row_text, 0x478eff "Video #%d", clip)     # cdecl: add esp, 0xc removes the arguments; the clip number counts from 0 ; 0x42b682-0x42b694
        }
        i32 row = SendMessageA 0x465a73(u32[0x4bfdb4], 0x180 LB_ADDSTRING, 0, address of row_text)     # the list is not sorted, so the row is the next one ; 0x42b697-0x42b6ab
        SendMessageA 0x465a73(u32[0x4bfdb4], 0x19a LB_SETITEMDATA, row, clip)     # the row keeps its clip number ; 0x42b6b0-0x42b6bd
        clip = clip + 1                                          ; 0x42b6c2
    }
    return 1     # Windows gives the focus to the first control that takes it; jumps to the frame exit ; 0x42b6cb-0x42b6d0
}
else if message == 0x111     # WM_COMMAND; the code subtracts 1 more ; 0x42b5f1-0x42b5f2
{
    u16 control = u16 argument 3     # low 16 bits of the wParam: the control id; the notification code is not looked at ; 0x42b6d5
    if control == 1     # Show Video, the default button (and Enter); the code subtracts 1 and tests for 0 in 16 bits ; 0x42b6d9-0x42b6dc
    {
        i32 selected_row = SendMessageA 0x465a73(u32[0x4bfdb4], 0x188 LB_GETCURSEL, 0, 0)     # -1 when no row is selected ; 0x42b6e5-0x42b6f4
        i32 chosen_clip = SendMessageA 0x465a73(u32[0x4bfdb4], 0x199 LB_GETITEMDATA, selected_row, 0)     # -1 (LB_ERR) for row -1 ; 0x42b6f9-0x42b70c
        if chosen_clip != -1                                     ; 0x42b70e-0x42b711
        {
            LoadStringA 0x465917(u32[0x4dd8bc], sx16(i16[0x4a772a + chosen_clip * 8]) the clip's transcript string number, address of caption, 0x100) ; 0x42b713-0x42b72e
            MoviePopUpClipPlayAndWait 0x454402(u32[0x4a7726 + chosen_clip * 8] the clip's file name (clip table + 2), 1 pop-up, address of caption)     # plays the clip as a modal pop-up with the transcript over it, and returns when it closes; its result is not read ; 0x42b733-0x42b743
        }
        go on to return 1                                        ; 0x42b748
    }
    else if control == 2     # Done, Esc or the close box; the code subtracts 1 more ; 0x42b6de-0x42b6e1
    {
        EndDialog 0x4659a7(argument 1 dialog, argument 3)     # the result is the whole wParam (2 in the low 16 bits); the opener 0x444a4a does not read it ; 0x42b74a-0x42b750
    }
    else
    {
        go on to return 1     # any other control, the list included ; 0x42b6e3
    }
    return 1                                                     ; 0x42b755-0x42b75a
}
else if message == 0x138     # WM_CTLCOLORSTATIC; the code subtracts 0x27 more ; 0x42b5f8-0x42b5fb
{
    return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device context, argument 4 control window, u32[0x4dd8e0] background tile picture)     # the brush for the static control; jumps to the frame exit ; 0x42b614-0x42b620, 0x42b625
}
else
{
    return 0     # any other message: not handled                  ; 0x42b5fd, 0x42b75c
}
frame pop ebx; mov esp, ebp; pop ebp; ret 0x10     # returns in eax ; 0x42b75e-0x42b762
```
