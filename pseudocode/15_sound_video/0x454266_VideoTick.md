# 0x454266 VideoTick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454266 |
| Name | VideoTick |
| Range | 0x454266-0x4542a7 65 sha256:eacda96ce8e78d202aee465042e1376da531878ffa4043c4698acf8cbba62cb1 |
| System | 15 |
| File | 15_sound_video/0x454266_VideoTick.md |
| Status | written |
| Build order | 8 |
| Tracker | 1865 |
| Rules |  |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4a75f8:u32 advisor box window (0 or -1: none); 0x4a75fc:u32 pop-up or dialog movie window (0 or -1: none) |
| Writes | none |
| Random | none |
| Calls | 0x453aab VideoWindowFramesAdvance |
| Called by | 0x439737 WorldBuild; 0x43e0b1 WorldPictureGroundPatchesMake; 0x43e296 WorldPictureHeightMapMake; 0x43e5b1 WorldPictureRiversMake; 0x43ea14 WorldPictureShadesMake; 0x442c7a; 0x444445 GameTimerStep; 0x454402 MoviePopUpClipPlayAndWait; 0x457b5c WorldBuildingProgressDialogProcedure |
| Data | audio_video.json#tables.video_cells |
| Tests |  |

## What it does

Advances the playing movie (0x453aab): the advisor box window's when it is open, else the pop-up or dialog movie window's when that is open; a pop-up or dialog movie is not advanced while an advisor box window exists.

## How it is used

Called from the main window's 66-millisecond timer (0x444445), each pass of the modal pop-up's loop (0x454402), the world-build and world-picture steps (0x439737, 0x43e0b1, 0x43e296, 0x43e5b1, 0x43ea14) and the 9850 box's initialization 0x457b5c; 0x442c7a has no caller. Draw order: it draws nothing itself; through 0x453aab and the frame step 0x4539a6, AdvisorClipPickIdleName 0x42aaa3 draws from the first generator (Oolan 0x42aafe then 0x42ab43, others 0x42ab43) when an advisor box movie reaches its last frame with no repeat count left.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x454266-0x454267
if u32[0x4a75f8] != 0 and u32[0x4a75f8] != -1     # 0x4a75f8 advisor box window: 0 or -1 is none ; 0x454269-0x454279
    VideoWindowFramesAdvance 0x453aab(u32[0x4a75f8])     # advance the advisor box movie ; 0x45427b-0x454281
    frame pop ebp; ret     # the pop-up or dialog movie is not advanced in this call ; 0x454286-0x454287
end
if u32[0x4a75fc] != 0 and u32[0x4a75fc] != -1     # 0x4a75fc pop-up or dialog movie window ; 0x454288-0x454298
    VideoWindowFramesAdvance 0x453aab(u32[0x4a75fc])     # advance the pop-up or dialog movie ; 0x45429a-0x4542a0
end
frame pop ebp; ret                                               ; 0x4542a5-0x4542a6
```
