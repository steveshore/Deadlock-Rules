# 0x43b4d7 HelpDialogEntryShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43b4d7 |
| Name | HelpDialogEntryShow |
| Range | 0x43b4d7-0x43b6f0 537 sha256:48b7eaccdd6a423c5847ee461d48aa9e8511b238727d95a3d50a4a9ab8b4d0e1 |
| System | 13 |
| File | 13_interface/0x43b4d7_HelpDialogEntryShow.md |
| Status | written |
| Build order | 8 |
| Tracker | 1272 |
| Rules | F37.3 |
| Arguments | stdcall ret 8; entry:ptr@[ebp+8] (help entry record, 28 bytes, of the help tree from the root 0x47f124); selected_row:i32@[ebp+0xc] (row of list 6 to select when the entry has children, and the index passed to the picture panel: 0, or the place of the child left when Overview shows the parent) |
| Returns | none |
| Reads | 0x4dcebc:u32 help dialog window (Deadlock Help 10300, set at initialization 0x43b795); 0x4dceb8:u32 help dialog list 6 window (set at initialization 0x43b795); 0x4dd8bc:u32 program handle; 0x4a7724:address video clip table (8-byte records by clip number; the address is used as a number); entry + 0x2 (i16 side-panel text string number), + 0x4 (i16 body text string number), + 0x6 (i16 Oolan clip number), + 0xc (u8 button flags: 0x10 Previous, 0x8 Next, 0x2 Detail, 0x4 Overview), + 0xe (ptr children, 28-byte records), + 0x16 (i16 number of children); child + 0 (i16 name string number) |
| Writes | 0x4dcec4:ptr help entry shown; local text buffer (1,024 bytes on the stack) by LoadStringA; the dialog's list 6 and texts 8 and 14, the visibility of list 6 and text 14 and the enabled state of buttons 20 to 23 |
| Random | none |
| Calls | 0x465a61; 0x465a4f; 0x465a73; 0x465917; 0x465a55; 0x43b40e HelpDialogPicturePanelDraw; 0x4659ad; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x454851 AdvisorClipPlayInDialog; 0x465929 |
| Called by | 0x43b795 HelpDialogInitialize; 0x43b7cf HelpDialogCommand |
| Data | strings.json#tables.help_tree; strings.json#tables.string_resources; audio_video.json#tables.video_clips; audio_video.json#tables.clip_ranges; dialogs.json |
| Tests |  |

## What it does

Shows one help entry in the Deadlock Help dialog (10300, F37.3) and keeps it as the entry shown (0x4dcec4): an entry with children gets list 6 (text 14 hidden) filled with the children's names and row selected_row selected; one without gets text 14 (list 6 hidden) with its side-panel text. Then it redraws the picture panel (0x43b40e), puts the body text in text 8, enables Previous, Next, Detail and Overview by the entry's flags, plays Oolan's clip for the entry in the dialog's advisor box (a random NOPEN clip, situation 2, when the clip number is 1353, else that clip itself) and invalidates the dialog.

## How it is used

Called by the dialog's initialization 0x43b795 with the entry 0x43b9d9 HelpDialogOpenAtEntry passed (row 0) and by its command step 0x43b7cf for Previous (20) and Next (21) (the parent's child before or after, wrapping, row 0), Detail (22, or a double click; the list's selected child, row 0) and Overview (23; the parent, with the row of the entry left). Draw order: it draws nothing itself; the one draw is the first generator's in 0x42a970 (0x42a9e8), made only when the entry's clip number is 1353 (the root and the Help Button entry); 0x43b40e and 0x454851 draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x400; push ebx; push esi; push edi ; 0x43b4d7-0x43b4e2
ptr entry = argument 1     # help entry record, 28 bytes        ; 0x43b4e3
ptr help_window_cell = 0x4dcebc     # 0x4dcebc help dialog window (Deadlock Help 10300) ; 0x43b4e6
u32[0x4dcec4] = entry     # 0x4dcec4 help entry shown          ; 0x43b4eb
if u32[entry + 0xe] != 0     # + 0xe children: show list 6 with their names ; 0x43b4f1-0x43b4f5
    ShowWindow 0x465a4f(GetDlgItem 0x465a61(u32[help_window_cell], 14), 0)     # hide text 14 (side-panel text); SW_HIDE ; 0x43b4fb-0x43b507
    ShowWindow 0x465a4f(GetDlgItem 0x465a61(u32[help_window_cell], 6), 5)     # show list 6; SW_SHOW ; 0x43b50c-0x43b518
    SendMessageA 0x465a73(u32[0x4dceb8], 0x184, 0, 0)     # 0x4dceb8 help dialog list 6 window; LB_RESETCONTENT ; 0x43b51d-0x43b52c
    i32 child = 0                                                ; 0x43b531
    while child < sx16(i16[entry + 0x16]) (signed)     # + 0x16 number of children; tested before each pass ; 0x43b533, 0x43b582-0x43b588
        ptr child_record = child * 0x1c + u32[entry + 0xe]     # 28-byte child records; signed product, lower 32 bits kept ; 0x43b535-0x43b538
        LoadStringA 0x465917(u32[0x4dd8bc], sx16(i16[child_record + 0]), address of local_0x400, 0x3ff)     # 0x4dd8bc program handle; + 0 the child's name string; 1,024-byte buffer on the stack ; 0x43b53b-0x43b551
        i32 row = SendMessageA 0x465a73(u32[0x4dceb8], 0x180, 0, address of local_0x400)     # LB_ADDSTRING ; 0x43b556-0x43b56a
        SendMessageA 0x465a73(u32[0x4dceb8], 0x19a, row, child)     # LB_SETITEMDATA: the row keeps the child number (nothing reads it back) ; 0x43b56f-0x43b57c
        child = child + 1                                        ; 0x43b581
    end
    SendMessageA 0x465a73(u32[0x4dceb8], 0x186, argument 2, 0)     # LB_SETCURSEL: select row argument 2; then past the else branch ; 0x43b58a-0x43b59f
else
    ShowWindow 0x465a4f(GetDlgItem 0x465a61(u32[help_window_cell], 6), 0)     # no children: hide list 6 ; 0x43b5a1-0x43b5ad
    ShowWindow 0x465a4f(GetDlgItem 0x465a61(u32[help_window_cell], 14), 5)     # show text 14 ; 0x43b5b2-0x43b5be
    if u16[entry + 0x2] != 0     # + 2 side-panel text string number (every entry in the exe has one) ; 0x43b5c3-0x43b5c8
        LoadStringA 0x465917(u32[0x4dd8bc], sx16(i16[entry + 0x2]), address of local_0x400, 0x3ff) ; 0x43b5ca-0x43b5e1
        SetDlgItemTextA 0x465a55(u32[help_window_cell], 14, address of local_0x400) ; 0x43b5e6-0x43b5f1
    end
end
HelpDialogPicturePanelDraw 0x43b40e(entry, argument 2)          ; 0x43b5f6-0x43b5fa
LoadStringA 0x465917(u32[0x4dd8bc], sx16(i16[entry + 0x4]), address of local_0x400, 0x3ff)     # + 4 body text string number ; 0x43b5ff-0x43b616
SetDlgItemTextA 0x465a55(u32[help_window_cell], 8, address of local_0x400)     # text 8 ; 0x43b61b-0x43b626
u32 enable = 1                                                   ; 0x43b62b
if (u8[entry + 0xc] & 0x10) == 0, enable = enable - 1     # + 0xc button flags: 0x10 Previous ; 0x43b630-0x43b636
EnableWindow 0x4659ad(GetDlgItem 0x465a61(u32[help_window_cell], 20), enable)     # << Previous (20) ; 0x43b637-0x43b642
enable = 1                                                       ; 0x43b647
if (u8[entry + 0xc] & 8) == 0, enable = enable - 1     # 0x8 Next ; 0x43b64c-0x43b652
EnableWindow 0x4659ad(GetDlgItem 0x465a61(u32[help_window_cell], 21), enable)     # Next >> (21) ; 0x43b653-0x43b65e
enable = 1                                                       ; 0x43b663
if (u8[entry + 0xc] & 2) == 0, enable = enable - 1     # 0x2 Detail ; 0x43b668-0x43b66e
EnableWindow 0x4659ad(GetDlgItem 0x465a61(u32[help_window_cell], 22), enable)     # Detail... (22) ; 0x43b66f-0x43b67a
enable = 1                                                       ; 0x43b67f
if (u8[entry + 0xc] & 4) == 0, enable = enable - 1     # 0x4 Overview ; 0x43b684-0x43b68a
EnableWindow 0x4659ad(GetDlgItem 0x465a61(u32[help_window_cell], 23), enable)     # Overview... (23) ; 0x43b68b-0x43b696
if u16[entry + 0x6] != 0     # + 6 Oolan clip number (every entry in the exe has one) ; 0x43b69b-0x43b6a0
    if u16[entry + 0x6] == 0x549     # 1353, the first NOPEN clip: play a random NOPEN clip ; 0x43b6a2-0x43b6a8
        ptr clip = VideoClipPickBySpeakerAndSituation 0x42a970(8, 2, -1)     # Oolan, situation 2 (NOPEN), random variant: one first-generator draw ; 0x43b6aa-0x43b6b0
        if clip != 0                                             ; 0x43b6b5-0x43b6b7
            AdvisorClipPlayInDialog 0x454851(u32[help_window_cell], 8, clip)     # then past the else branch ; 0x43b6b9-0x43b6c3
        end
    else
        ptr clip_record = sx16(i16[entry + 0x6]) * 8 + 0x4a7724     # 0x4a7724 video clip table, 8-byte records, by clip number; no range test ; 0x43b6c5-0x43b6cc
        AdvisorClipPlayInDialog 0x454851(u32[help_window_cell], 8, clip_record)     # Oolan (speaker 8) ; 0x43b6d2-0x43b6d7
    end
end
InvalidateRect 0x465929(u32[help_window_cell], 0, 0)     # whole client area, no erase ; 0x43b6dc-0x43b6e2
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x43b6e7-0x43b6ed
```
