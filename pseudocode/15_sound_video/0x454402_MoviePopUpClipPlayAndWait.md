# 0x454402 MoviePopUpClipPlayAndWait
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454402 |
| Name | MoviePopUpClipPlayAndWait |
| Range | 0x454402-0x454473 113 sha256:5a86aaa35f207302db0ff637aa2d41c8e4d48e97dc64f2f9454265942b366db8 |
| System | 15 |
| File | 15_sound_video/0x454402_MoviePopUpClipPlayAndWait.md |
| Status | written |
| Build order | 9 |
| Tracker | 1869 |
| Rules | Assets: Videos |
| Arguments | stdcall ret 0xc; name:ptr@[ebp+8] (clip file name without '.SMK', at most 59 characters for the 64-byte buffer); popup:u32@[ebp+0xc] (passed on to 0x454013, which drops it when it makes a new window; 1 from the clip callers, 0 from the introduction and the end movie); caption:ptr@[ebp+0x10] (transcript drawn over the frames, or 0) |
| Returns | u32@eax 1 when the pop-up opened (returned after it closed, a key press or left click ended the wait, or the program is quitting); 0 when it did not open |
| Reads | 0x4dd91c:u32 exit flag (set by a quit message); 0x47fa8c:u32 wait-for-key flag; 0x4a7638 text '%s.SMK' |
| Writes | 0x47fa8c:u32 wait-for-key flag (1; left at 1 when the pop-up does not open or its clip plays to its own end) |
| Random | none |
| Calls | 0x461e8c; 0x454013 MoviePopUpWindowOpenAndPlay; 0x454266 VideoTick; 0x4411b8 WaitLoopMessagePump; 0x454219 MovieWindowIsOpen |
| Called by | 0x42b445 SkirineenVisitCheckAndSchedule; 0x42b532 OrdersStartGreetingOrSkirineenVisit; 0x42b5d8 ShowVideoDialogProcedure; 0x43561d ResearchReportCommand; 0x4359ac SkirineenMarketOpenByPlayer; 0x435a8b HelpButtonCommand; 0x43cb4e StartupIntroductionAndSettingsFileLoad; 0x454473 MovieVictoryOrDefeatPlay |
| Data | audio_video.json#tables.video_rules |
| Tests |  |

## What it does

Makes '<name>.SMK', sets the wait-for-key flag and opens the clip as a modal pop-up (0x454013 with place -1 and close at the end 1). While the program is not quitting, the flag is set and the pop-up window is open (0x454219), it advances the movie (0x454266) and runs the message pump once (0x4411b8), then returns 1; it returns 0 at once when the pop-up does not open.

## How it is used

Called with a clip record's file name and transcript by the turn-1 greeting 0x42b532, the Skirineen and Oolan clips (0x42b445, 0x435a8b, 0x4359ac), the research keep-studying clip 0x43561d, Show Video 0x42b5d8 and the end movie 0x454473; the introduction 0x43cb4e passes INTRO1 and INTRO2 with no caption. Its loop dispatches messages, so the main window's 66-millisecond timer, with the copy check's first-generator draw from turn 20 (spec .496108), keeps running while the clip plays.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x40 (64 bytes of locals) ; 0x454402-0x454405
# local movie_name: 64 bytes at [ebp-0x40]
call 0x461e8c(movie_name, 0x4a7638, argument 1)     # C runtime sprintf (cdecl): '%s.SMK' with the clip's file name ; 0x454408-0x454419
u32[0x47fa8c] = 1     # 0x47fa8c wait-for-key flag: a key press or left click closes the pop-up ; 0x45441c
# place -1 (a new window is centered, and its popup is then 0), popup argument 2, close at the end 1, caption argument 3
if MoviePopUpWindowOpenAndPlay 0x454013(movie_name, -1, argument 2, 1, argument 3) == 0 ; 0x454426-0x45443b
{
    return 0     # the pop-up did not open; 0x47fa8c stays 1 ; 0x45446b
}
while u32[0x4dd91c] == 0 and u32[0x47fa8c] != 0 and MovieWindowIsOpen 0x454219() != 0     # 0x4dd91c exit flag; 0x47fa8c wait-for-key flag; 0x454219: the pop-up or dialog movie window is open; the jump at 0x45443d enters the loop at this test ; 0x45443d, 0x454449-0x454462
{
    VideoTick 0x454266()     # media idle step: advances the playing movie's frames ; 0x45443f
    WaitLoopMessagePump 0x4411b8()     # message pump: handles at most one queued message ; 0x454444
}
return 1     # the pop-up opened; returned after it closed, a key or click ended the wait, or the program is quitting ; 0x454464-0x454469
frame mov esp, ebp; pop ebp; ret 0xc ; 0x45446d-0x454470
```
