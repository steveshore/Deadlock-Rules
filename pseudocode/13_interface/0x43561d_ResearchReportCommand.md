# 0x43561d ResearchReportCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43561d |
| Name | ResearchReportCommand |
| Range | 0x43561d-0x4356eb 206 sha256:7a500658d6fbedef00ba4fed3c6776ebc4cb32b65ac604a01a5ae93a89e2ddc4 |
| System | 13 |
| File | 13_interface/0x43561d_ResearchReportCommand.md |
| Status | written |
| Build order | 10 |
| Tracker | 1126 |
| Rules | Assets: Videos + F37.5 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fa78:ptr local player record; local player + 0x3a (u8 technology being researched, 0 none), + 2 (i8 race); 0x478538:u32 never written, always 0 (not 0 would skip the keep-studying clip); 0x4a161c:ptr text 'Good News!'; 0x4a15c0:ptr text 'We have researched all of the technologies we can.  The planet will soon be ours!'; 0x4dd8bc:u32 program instance handle; 0x4dd8c4:u32 main window; clip record + 2 (ptr file name), + 6 (i16 transcript string number) of the clip 0x42a970 returns |
| Writes | none |
| Random | first generator x1 @0x435672 |
| Calls | 0x44ddb9 ResearchAutomaticPick; 0x45417a MovieAndAdvisorClipWindowsClose; 0x465ab5; 0x440696 FirstGeneratorNext; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x465917; 0x454402 MoviePopUpClipPlayAndWait; 0x45a5fc MessageBoxShow |
| Called by | 0x444b09 MainWindowCommand; ptr@0x480dd0; ptr@0x4811f0 |
| Data | dialogs.json#dialogs.10250; audio_video.json#tables.clip_picks; audio_video.json#tables.video_clips; strings.json#tables.string_pointers; strings.json#tables.clip_transcripts |
| Tests |  |

## What it does

The Research Report command: when nothing is being researched and the automatic choice 0x44ddb9 finds no technology, it shows the message box 'Good News!' (all technologies researched) and stops; else it closes any clip still playing, opens Assign Research Project (dialog 10250, procedure 0x45b091, long parameter 13: the research advisor's opening situation) and waits for it to close. Then, one time in 3 (a first-generator draw whose remainder by 3, unsigned, is 0), it plays a random clip of the local player's race advisor for situation 15 (keep studying) as a pop-up with its transcript, whatever the dialog's result.

## How it is used

Run by the menu command dispatcher 0x444b09 for command 540 (Reports > Research Report, F4, at 0x44504a) and by the Technology toolbar button, whose routine is held in record 6 of the world view button list (0x480dd0) and of the settlement view list (0x4811f0). Draw order: first the draws made while dialog 10250 is open (its procedure 0x45b091: the situation 13 pick at its initialization, one draw of 0x42a970 at 0x42a9e8; on a selection change the 1 in 10 draw at 0x45b048 and its situation 14 pick; the advisor box's idle picks 0x42aaa3, one draw at 0x42ab43 each for a race advisor; the help dialog's draws after Advice); then this routine's own draw (0x435672); then, only when its remainder by 3 is 0, the pick's draw (0x42a9e8). The pop-up 0x454402 makes no pick itself (the frame step 0x4539a6 picks idle clips only for the advisor box window); while the dialog and the pop-up run, the message pumps let the main window's timer run the copy check, one draw a tick from turn 20 (spec .496108).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x100; push ebx          ; 0x43561d-0x435626
# local_0x100 is caption: a 256-byte text buffer at [ebp - 0x100]
ptr player = u32[0x47fa78]     # 0x47fa78 local player record    ; 0x435627
if u8[player + 0x3a] == 0     # nothing being researched         ; 0x43562c-0x435630
{
    if ResearchAutomaticPick 0x44ddb9(u32[0x47fa78], 0) == 0     # no technology the automatic choice could take; its result is only tested, not stored ; 0x435632-0x435641
    {
        MessageBoxShow 0x45a5fc(u32[0x4a161c] "Good News!", u32[0x4a15c0] "We have researched all of the technologies we can.  The planet will soon be ours!", 4 (one button, template 10402), 0 (no help entry), 0x481b2c box picture record)     # in place of the dialog ; 0x4356cc-0x4356e1
        return     # jumps to the frame exit                     ; 0x4356e1
    }
}
MovieAndAdvisorClipWindowsClose 0x45417a()     # closes a pop-up or advisor clip still playing ; 0x435647
DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program instance handle, 0x280a (dialog 10250 Assign Research Project), u32[0x4dd8c4] main window, 0x45b091 its procedure, 0xd (the long parameter: advisor situation 13, research advisor opened))     # modal; returns when the dialog closes; the result is not read ; 0x43564c-0x435664
if u32[0x478538] != 0, return     # 0x478538 clips-off cell: no code writes it, so it is always 0 and the test never leaves ; 0x435669-0x435670
u32 draw = FirstGeneratorNext 0x440696()                         ; 0x435672
if draw mod 3 != 0, return     # unsigned division by 3, the remainder kept: one time in 3 the clip plays ; 0x435677-0x435682
ptr clip_record = VideoClipPickBySpeakerAndSituation 0x42a970(sx8(i8[u32[0x47fa78] + 2]) the local player's race, 0xf (situation 15, research advisor: keep studying), -1 (a random clip of the range)) ; 0x435684-0x435692
if clip_record == 0, return     # the range holds no clip        ; 0x435697-0x43569b
LoadStringA 0x465917(u32[0x4dd8bc], sx16(i16[clip_record + 6]) the clip's transcript string number, address of caption, 0x100 (at most 255 characters and the ending 0)) ; 0x43569d-0x4356b4
MoviePopUpClipPlayAndWait 0x454402(u32[clip_record + 2] the clip's file name, 1 pop-up, address of caption)     # plays the clip as a modal pop-up and returns when it closes; its result is not read ; 0x4356b9-0x4356c5
return     # jumps to the frame exit                             ; 0x4356ca
frame pop ebx; mov esp, ebp; pop ebp; ret                        ; 0x4356e6-0x4356ea
```
