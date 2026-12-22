# 0x435a8b HelpButtonCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x435a8b |
| Name | HelpButtonCommand |
| Range | 0x435a8b-0x435b07 124 sha256:da417997a507ace751352904f428187864e4ffd83b66b7dc0d62583f95aaeaec |
| System | 13 |
| File | 13_interface/0x435a8b_HelpButtonCommand.md |
| Status | written |
| Build order | 10 |
| Tracker | 1138 |
| Rules | Assets: Videos + F37.6 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x478538:u32 never written, always 0 (not 0 would skip the farewell clip); 0x4dd8bc:u32 program instance handle; 0x4dd8c4:u32 main window; clip record + 2 (ptr file name), + 6 (i16 transcript string number) of the clip 0x42a970 returns |
| Writes | none |
| Random | first generator x1 @0x435ab2 |
| Calls | 0x45417a MovieAndAdvisorClipWindowsClose; 0x43b9d9 HelpDialogOpenAtEntry; 0x440696 FirstGeneratorNext; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x465917; 0x454402 MoviePopUpClipPlayAndWait |
| Called by | ptr@0x481040; ptr@0x481490 |
| Data | dialogs.json#dialogs.10300; audio_video.json#tables.clip_picks; audio_video.json#tables.video_clips; strings.json#tables.clip_transcripts; strings.json#tables.help_tree |
| Tests |  |

## What it does

The Help toolbar button: closes any clip still playing, opens the Deadlock Help dialog (10300) at its root, On-Line Help System (0x43b9d9 with topic -1), and waits for it to close. Then, one time in 3 (a first-generator draw whose remainder by 3, unsigned, is 0), it plays a random NEXIT clip of Oolan (speaker 8, situation 3, advice session farewell) as a pop-up with its transcript.

## How it is used

Held only by the Help button's records of the toolbar button lists: record 19 of the world view list (0x481040) and record 20 of the settlement view list (0x481490); the menu item Help > Contents (F1, command 900) opens the same root directly (0x444e5c) with no farewell clip. Draw order: first the help dialog's draws (through 0x43b4d7 HelpDialogEntryShow: the 0x42a970 draw at 0x42a9e8 for each entry shown whose clip number is 1353, the root included, so one as the dialog opens; Oolan's idle picks in its advisor box, 0x42aaa3, two draws each, 0x42aafe then 0x42ab43); then this routine's own draw (0x435ab2); then, only when its remainder by 3 is 0, the pick's draw (0x42a9e8). The pop-up 0x454402 makes no pick itself; while the dialog and the pop-up run, the message pumps let the main window's timer run the copy check, one draw a tick from turn 20 (spec .496108).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x100; push ebx          ; 0x435a8b-0x435a94
# local_0x100 is caption: a 256-byte text buffer at [ebp - 0x100]
MovieAndAdvisorClipWindowsClose 0x45417a()     # closes a pop-up or advisor clip still playing ; 0x435a95
HelpDialogOpenAtEntry 0x43b9d9(u32[0x4dd8c4] main window, -1 (the root, On-Line Help System), -1 (not read for the root))     # modal Deadlock Help dialog 10300; returns when it closes; the result is not read ; 0x435a9a-0x435aa4
if u32[0x478538] != 0, return     # 0x478538 clips-off cell: no code writes it, so it is always 0 and the test never leaves ; 0x435aa9-0x435ab0
u32 draw = FirstGeneratorNext 0x440696()                         ; 0x435ab2
if draw mod 3 != 0, return     # unsigned division by 3, the remainder kept: one time in 3 the clip plays ; 0x435ab7-0x435ac2
ptr clip_record = VideoClipPickBySpeakerAndSituation 0x42a970(8 Oolan, 3 (situation 3, NEXIT: advice session farewell), -1 (a random clip of the range)) ; 0x435ac4-0x435aca
if clip_record == 0, return     # the range holds no clip        ; 0x435acf-0x435ad3
LoadStringA 0x465917(u32[0x4dd8bc] program instance handle, sx16(i16[clip_record + 6]) the clip's transcript string number, address of caption, 0x100 (at most 255 characters and the ending 0)) ; 0x435ad5-0x435aec
MoviePopUpClipPlayAndWait 0x454402(u32[clip_record + 2] the clip's file name, 1 pop-up, address of caption)     # plays the clip as a modal pop-up and returns when it closes; its result is not read ; 0x435af1-0x435afd
frame pop ebx; mov esp, ebp; pop ebp; ret                        ; 0x435b02-0x435b06
```
