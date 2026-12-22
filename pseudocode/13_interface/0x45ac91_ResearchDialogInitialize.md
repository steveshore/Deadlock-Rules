# 0x45ac91 ResearchDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45ac91 |
| Name | ResearchDialogInitialize |
| Range | 0x45ac91-0x45af0f 638 sha256:913bdaf1fc518cdadd8b680af8eaacefc204fdd9e7d36a1a516699f16fd999ea |
| System | 13 |
| File | 13_interface/0x45ac91_ResearchDialogInitialize.md |
| Status | written |
| Build order | 24 |
| Tracker | 1972 |
| Rules | F37.5 + F37.12 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the Assign Research Project dialog, template 10250, procedure 0x45b091); situation:i32@[ebp+0xc] (the WM_INITDIALOG lParam: the advisor clip situation, 13 from the Research Report 0x43561d, 17 from 0x4275ed, 0x436b07, 0x436c04 and 0x436c85) |
| Returns | none (eax holds what the last call left; the procedure 0x45b091 returns 1 itself) |
| Reads | 0x4dd920:u32 local player number; 0x47fa78:ptr local player record: + 0 (u8 player number, the shift count of the player's bit), + 2 (i8 race, the speaker), + 0x3a (i8 current research); 0x499c20:u32 tutorial runs; 0x498c0c: technology record 1 Nuclear Fusion (the address is used as a number: the first record of the list loop); technology + 2 (i16 visible-to-player bits, read sign-extended) of records 1 to 35 through 0x57f2b8; 0x498bf8:ptr technology table + 0x14 name text (indexed by technology x 40); 0x498be8:i16 technology table + 4 list index (indexed by the current research x 40); 0x57f2a4:u32 the dialog's technology; 0x57f2a8:u32 the technology list box; 0x57f2b0:i32 technology number of the list loop; 0x57f2b4:u32 the local player's bit; 0x57f2b8:ptr technology record pointer of the list loop (the address is used as a number); 0x4a1454:ptr text 'Research Report' (message box title); 0x4a1458:ptr text 'We have studied all the technologies that are known to us.  There is nothing more to study.' (message box text); 0x481c2c: picture record of that message box, sprite group 014 frame 21 (the address is used as a number); 0x4af183: text '' (an empty text, the 0 that ends ' ' at 0x4af182; the address is used as a number); summary + 0x10 (i32 research points per turn, from ColonySummaryBuild) |
| Writes | 0x57f29c:i32 the local colony's research points per turn at the opening (summary + 0x10; no reader found); 0x57f2a0:i32 research at the dialog's opening (read by the OK of 0x45af0f); 0x57f2a4:i32 the dialog's technology (the current research, or row 0's technology when there is none); 0x57f2a8:u32 the technology list box (control 6); 0x57f2ac:u32 the dialog's painting panel window (read by 0x45aae7); 0x57f2b0:i32 technology number of the list loop (36 at the end); 0x57f2b4:u32 the local player's bit (1 << player number); 0x57f2b8:ptr technology record pointer of the list loop; 0x499c38:u32 dialog open for the tutorial (5 research dialog, set in every game); technology + 4 (i16 list index: the list row, -1 when not listed) of records 1 to 35; through ColonySummaryBuild 0x43f4b5 the local player record + 0x3c (research points) and each owned territory's forecast and wanted levels (0x43f3b8); through SendResearchChoice 0x445e48 (nothing listed) the local player's research choice, none |
| Random | none |
| Calls | 0x43f4b5 ColonySummaryBuild; 0x465a61; 0x43b6f0 PicturePanelWindowMake; 0x465a91; 0x465953; 0x4546ad AdvisorClipStillPictureShow; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x454851 AdvisorClipPlayInDialog; 0x465a55; 0x465a73; 0x445e48 SendResearchChoice; 0x4659a7; 0x45a5fc MessageBoxShow; 0x45ac65 ResearchDialogSelectedTechnology; 0x45aae7 ResearchDialogTechnologyDetailsShow; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x45b091 ResearchDialogProcedure |
| Data | dialogs.json; technologies.csv; strings.json#tables.string_pointers; audio_video.json#tables.clip_picks; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

Sets up the Assign Research Project dialog (F37.5): it builds the local colony's summary (only to refresh its research points), keeps the research at opening, the list box and a new painting panel, marks the dialog open for the tutorial (5), shows the local race's advisor still in the tutorial or else plays a random clip of the lParam's situation (text 5 emptied when the range has none), then fills list 6 with every technology 1 to 35 the local player may research, keeping each one's row in technology + 4 (-1 when not listed). With nothing listed it sets research to none, ends the dialog with 0 and shows the 'Research Report' box but goes on; it selects the current research's row (row 0 when there is none or it is not listed), fills the panel for the current research (row 0's technology, or -1 with an empty list, when there is none) and places the dialog in the upper third of the screen.

## How it is used

Called by the dialog's procedure 0x45b091 for WM_INITDIALOG with the lParam the opener gave DialogBoxParamA: 13 from the Research Report 0x43561d, 17 from the Skirineen technology purchase 0x4275ed and the event message handlers 0x436b07 (messages 46 and 47), 0x436c04 (60) and 0x436c85 (65). Draw order: outside the tutorial one draw of the first generator in 0x42a970 (0x42a9e8, made when the clip range is not empty), before the list is filled; in the tutorial none; ColonySummaryBuild 0x43f4b5 > 0x43f3b8 > 0x42a312 here and in 0x45aae7 is only a forecast and draws nothing (spec .344005); its other callees draw nothing in this call (a clip that plays draws later, in the advisor window's idle loop).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x8c (locals: the rectangle at [ebp - 0x8c], the 0x78-byte colony summary at [ebp - 0x7c], the listed count at [ebp - 4]); push ebx; push esi; push edi ; 0x45ac91-0x45ac9c
ptr dialog = argument 1     # the Assign Research Project dialog (template 10250, procedure 0x45b091) ; 0x45ac9d
ptr record_slot = 0x57f2b8     # 0x57f2b8 technology record pointer of the list loop (the address is used as a number) ; 0x45aca0
ColonySummaryBuild 0x43f4b5(address of summary, u32[0x4dd920])     # 0x4dd920 local player number; also rewrites the player's research points (+ 0x3c) ; 0x45aca5, 0x45acab-0x45acaf
u32[0x57f29c] = i32[ebp - 0x6c]     # summary + 0x10, the local colony's research points per turn; 0x57f29c has no reader ; 0x45acb4-0x45acb7
u32[0x57f2a0] = sx8(i8[u32[0x47fa78] + 0x3a])     # 0x57f2a0 research at the dialog's opening; 0x47fa78 local player record, + 0x3a current research ; 0x45acbc-0x45acc5
u32[0x57f2a8] = GetDlgItem 0x465a61(dialog, 6)     # 0x57f2a8 the technology list box (control 6) ; 0x45acca-0x45acd2
u32[0x57f2a4] = sx8(i8[u32[0x47fa78] + 0x3a])     # 0x57f2a4 the dialog's technology: the current research for now ; 0x45acd7-0x45ace0
u32[0x499c38] = 5     # 0x499c38 dialog open for the tutorial: 5 research dialog (set in every game) ; 0x45ace5
u32[0x57f2ac] = PicturePanelWindowMake 0x43b6f0(dialog)     # 0x57f2ac the dialog's painting panel window ; 0x45acef-0x45acf5
if u32[0x499c20] != 0     # 0x499c20 tutorial runs: a still picture, no clip ; 0x45acfa-0x45ad01
    ptr advisor_box = GetDlgItem 0x465a61(dialog, 0x63)     # control 99, the advisor box frame ; 0x45ad03-0x45ad06
    GetWindowRect 0x465a91(advisor_box, address of rectangle)     # screen coordinates: left [ebp - 0x8c], top [ebp - 0x88], right [ebp - 0x84] ; 0x45ad0b-0x45ad13
    MapWindowPoints 0x465953(0, dialog, address of rectangle, 2)     # into the dialog's client area ; 0x45ad18-0x45ad24
    i32 x = rectangle.right - rectangle.left - 148     # 0xffffff6c is -148 ; 0x45ad29-0x45ad35
    x = x / 2     # signed, rounds toward zero (sar, then the carry added back when negative) ; 0x45ad3a-0x45ad3e
    x = x + rectangle.left     # the 148-pixel still centered across the box ; 0x45ad41
    i32 y = rectangle.top + 4                                 ; 0x45ad47-0x45ad4d
    AdvisorClipStillPictureShow 0x4546ad(dialog, x, y, sx8(i8[u32[0x47fa78] + 2]), 0)     # the local race's advisor still (mode 0); local player record + 2 race; then on past the clip ; 0x45ad50-0x45ad65
    # text box 5 is not set here and keeps the template's text
else
    ptr clip = VideoClipPickBySpeakerAndSituation 0x42a970(sx8(i8[u32[0x47fa78] + 2]), argument 2, -1)     # speaker = the local race; situation = the dialog's lParam (13 from the Research Report, 17 from the other openers); a random clip ; 0x45ad67-0x45ad76
    if clip != 0 and u32[0x499c20] == 0     # the tutorial test is always true here ; 0x45ad7b-0x45ad86
        AdvisorClipPlayInDialog 0x454851(dialog, sx8(i8[u32[0x47fa78] + 2]), clip)     # plays it in the advisor box, transcript in text box 5 ; 0x45ad88-0x45ad99
    else
        SetDlgItemTextA 0x465a55(dialog, 5, 0x4af183)     # 0x4af183 an empty text: text box 5 cleared ; 0x45ad9b-0x45ada3
    end
end
u32[0x57f2b4] = 1 << u8[u32[0x47fa78]]     # 0x57f2b4 the local player's bit; local player record + 0 player number (shift count taken modulo 32) ; 0x45ada8-0x45adb6
SendMessageA 0x465a73(u32[0x57f2a8], 0x184, 0, 0)     # LB_RESETCONTENT: the list emptied ; 0x45adbb-0x45adca
i32 listed_count = 0     # [ebp - 4] ; 0x45adcf-0x45add1
u32[0x57f2b0] = 1     # 0x57f2b0 technology number of the list loop ; 0x45add4
u32[record_slot] = 0x498c0c     # 0x498c0c technology record 1 Nuclear Fusion ; 0x45adde
while i32[0x57f2b0] < 0x24 (signed)     # technologies 1 to 35; tested before each pass (the first test is reached by the jump at 0x45ade4) ; 0x45ade4, 0x45ae48-0x45ae4f
    u16[u32[record_slot] + 4] = 0xffff     # technology + 4 list index: -1, not listed ; 0x45ade6-0x45ade8
    if (sx16(i16[u32[record_slot] + 2]) & u32[0x57f2b4]) != 0     # technology + 2 visible-to-player bits: the local player may research it ; 0x45adee-0x45adfa
        i32 list_index = SendMessageA 0x465a73(u32[0x57f2a8], 0x180, 0, u32[0x498bf8 + u32[0x57f2b0] * 40])     # LB_ADDSTRING of the technology's name (0x498bf8 technology table + 0x14 name text) ; 0x45adfc-0x45ae1d
        SendMessageA 0x465a73(u32[0x57f2a8], 0x19a, list_index, u32[0x57f2b0])     # LB_SETITEMDATA: the technology number with the item ; 0x45ae1f-0x45ae31
        u16[u32[record_slot] + 4] = trunc16(list_index)     # technology + 4 list index ; 0x45ae36-0x45ae38
        listed_count = listed_count + 1                       ; 0x45ae3c
    end
    u32[0x57f2b0] = u32[0x57f2b0] + 1                         ; 0x45ae3f
    u32[record_slot] = u32[record_slot] + 0x28     # the next 40-byte record ; 0x45ae45
end
if listed_count == 0     # nothing left to research ; 0x45ae51-0x45ae55
    SendResearchChoice 0x445e48(u32[0x4dd920], 0)     # research set to none ; 0x45ae57-0x45ae5f
    EndDialog 0x4659a7(dialog, 0)     # the dialog ends once this message returns; the steps below still run ; 0x45ae64-0x45ae67
    MessageBoxShow 0x45a5fc(u32[0x4a1454], u32[0x4a1458], 4, 0, 0x481c2c)     # 0x4a1454 title "Research Report"; 0x4a1458 text "We have studied all the technologies that are known to us.  There is nothing more to study."; OK button; 0x481c2c picture record ; 0x45ae6c-0x45ae81
end
if u32[0x57f2a4] != 0 and i16[0x498be8 + u32[0x57f2a4] * 40] != -1     # 0x498be8 technology table + 4 list index: the current research is listed ; 0x45ae86-0x45aea0
    SendMessageA 0x465a73(u32[0x57f2a8], 0x186, sx16(i16[0x498be8 + u32[0x57f2a4] * 40]), 0)     # LB_SETCURSEL: the current research selected ; 0x45aea2-0x45aec5
else
    SendMessageA 0x465a73(u32[0x57f2a8], 0x186, 0, 0)     # LB_SETCURSEL: the first row selected ; 0x45aec7-0x45aed6
end
if u32[0x57f2a4] == 0     # nothing being researched ; 0x45aedb-0x45aee2
    u32[0x57f2a4] = ResearchDialogSelectedTechnology 0x45ac65(u32[0x57f2a8])     # the first row's technology; -1 when the list is empty ; 0x45aee4-0x45aeef
end
ResearchDialogTechnologyDetailsShow 0x45aae7(dialog, u32[0x57f2a4])     # the panel (text 8 and the painting) for the dialog's technology ; 0x45aef4-0x45aefb
DialogPlaceCenteredUpperThird 0x441339(dialog)                ; 0x45af00-0x45af01
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8     # eax holds what the last call left; the procedure 0x45b091 returns 1 itself ; 0x45af06-0x45af0c
```
