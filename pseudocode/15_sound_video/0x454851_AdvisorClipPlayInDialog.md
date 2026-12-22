# 0x454851 AdvisorClipPlayInDialog
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454851 |
| Name | AdvisorClipPlayInDialog |
| Range | 0x454851-0x454944 243 sha256:d965832162f33b7573ab062d34650bf6b47ef3d0e2838801609cf8e9c28d25af |
| System | 15 |
| File | 15_sound_video/0x454851_AdvisorClipPlayInDialog.md |
| Status | written |
| Build order | 7 |
| Tracker | 1874 |
| Rules | Assets: Videos + .276379 |
| Arguments | stdcall ret 0xc; dialog:u32@[ebp+8] dialog with an advisor box (control 99); speaker:i32@[ebp+0xc] 0 to 6 race advisor, 7 Skirineen, 8 Oolan; clip:ptr@[ebp+0x10] clip record of the clip table 0x4a7724 (from 0x42a970) |
| Returns | none |
| Reads | clip+0x2:ptr clip file name; clip+0x6:i16 transcript string number; 0x478538:u32 never written, always 0; 0x4dd8bc:u32 program handle; 0x4a7638 text '%s.SMK' |
| Writes | none |
| Random | none |
| Calls | 0x461e8c; 0x465a61; 0x465a91; 0x465953; 0x465917; 0x465a55; 0x46592f; 0x4542ec AdvisorClipWindowOpenAndPlay; 0x4546ad AdvisorClipStillPictureShow |
| Called by | 0x427181 MercenaryLandingDialogInitialize; 0x427211 MercenaryLandingDialogCommand; 0x42777d SkirineenTechnologyDialogInitialize; 0x427824 SkirineenTechnologyDialogCommand; 0x42abf6 DiplomacyCustomMessageDialogProcedure; 0x4364c0 EventMessageDialogEntryShow; 0x4366e5 EventMessageDialogProcedure; 0x43694d AdvisorQuestionDialogProcedure; 0x436b07 EventMessageHandlerTechnologyResults; 0x436c04 EventMessageHandlerArtifactTechnology; 0x436c85 EventMessageHandlerDefectorTechnology; 0x43b4d7 HelpDialogEntryShow; 0x44d2cf TutorialMessageDialogProcedure; 0x45ac91 ResearchDialogInitialize; 0x45af0f ResearchDialogCommand; 0x45dd65 SkirineenMarketDialogCommand; 0x45dec3 SkirineenMarketDialogInitialize |
| Data | audio_video.json#tables.video_clips; strings.json#tables.clip_transcripts |
| Tests |  |

## What it does

Centers a 148-pixel picture across the dialog's advisor box (control 99) at its top + 4, puts the clip's transcript into text box 5 and moves that box under the picture (148 wide, from top + 156, the box height less 164), then plays the clip '<name>.SMK' in the advisor video window there (0x4542ec); when that returns 0 it shows the speaker's still picture instead (AdvisorClipStillPictureShow 0x4546ad, mode 0).

## How it is used

It draws no random number itself; once the clip plays, the advisor window's idle loop (0x4539a6) draws later, when the clip ends, not in this call.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x254; push ebx, esi, edi     ; 0x454851-0x45485c
u32 dialog = argument 1                                          ; 0x45485d
ptr clip = argument 3     # clip record of the clip table 0x4a7724 (8 bytes: + 2 file name pointer, + 6 transcript string) ; 0x454860
call 0x461e8c(address of file_name (local_0x44, 64 bytes), 0x4a7638 "%s.SMK", u32[clip + 2])     # C runtime sprintf: the clip's file name with '.SMK' added ; 0x454863-0x454874
GetWindowRect 0x465a91(GetDlgItem 0x465a61(dialog, 0x63), address of box)     # control 99, the advisor box frame; box is local_0x54 left, local_0x50 top, local_0x4c right, local_0x48 bottom, in screen coordinates ; 0x454877-0x454884
MapWindowPoints 0x465953(0, dialog, address of box, 2)     # screen to the dialog's client coordinates ; 0x454889-0x454892
i32 box_width = box.right - box.left                              ; 0x454897-0x45489a
i32 box_height = box.bottom - box.top     # kept in local_0x4    ; 0x45489d-0x4548a3
i32 x = (box_width - 148) / 2     # signed; sar, then the dropped bit added back to a negative result: rounds toward zero ; 0x4548a6-0x4548b0
x = x + box.left     # the 148-pixel picture centered across the box ; 0x4548b3
i32 y = box.top + 4                                               ; 0x4548b6-0x4548b9
LoadStringA 0x465917(u32[0x4dd8bc], sx16(i16[clip + 6]), address of transcript (local_0x254, 512 bytes), 0x1ff)     # program handle; the clip's transcript, at most 511 bytes; the result is not tested ; 0x4548bc-0x4548d6
SetDlgItemTextA 0x465a55(dialog, 5, address of transcript)     # control 5, the transcript text box ; 0x4548db-0x4548e5
MoveWindow 0x46592f(GetDlgItem 0x465a61(dialog, 5), x, y + 152, 148, box_height - 164, 1)     # the text box under the picture, repainted ; 0x4548ea-0x45490b
if u32[0x478538] == 0     # 0x478538 never written, always 0      ; 0x454910-0x454917
    if AdvisorClipWindowOpenAndPlay 0x4542ec(dialog, x, y, argument 2, address of file_name, 0) != 0, go to done     # argument 2 speaker 0 to 8; opens the advisor video window and plays the clip; 0 when it does not play ; 0x454919-0x45492c
end
AdvisorClipStillPictureShow 0x4546ad(dialog, x, y, argument 2, 0)     # the speaker's still picture, mode 0 ; 0x45492e-0x454936
done: frame pop edi, esi, ebx; mov esp, ebp; pop ebp; ret 0xc    ; 0x45493b-0x454941
```
