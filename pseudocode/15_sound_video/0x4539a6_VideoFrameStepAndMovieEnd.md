# 0x4539a6 VideoFrameStepAndMovieEnd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4539a6 |
| Name | VideoFrameStepAndMovieEnd |
| Range | 0x4539a6-0x453aab 261 sha256:202bdd6b1c172b00b0405e514c50ee761648b03b16e4d371caa0f877def05ffd |
| System | 15 |
| File | 15_sound_video/0x4539a6_VideoFrameStepAndMovieEnd.md |
| Status | written |
| Build order | 6 |
| Tracker | 1850 |
| Rules | Assets: Videos |
| Arguments | stdcall ret 8; window:u32@[ebp+8] (the video window that plays the movie: the advisor box window 0x4a75f8 or the pop-up or dialog movie window 0x4a75fc); smack:ptr@[ebp+0xc] (the movie's Smacker handle, window long 0) |
| Returns | i32@eax 1 when the movie moved on to its next frame, so the caller may step again; 0 when the frame could not be drawn (0x4537db gave 0) or at the last frame (repeat, idle clip, close or stay) |
| Reads | 0x4a7600:u32 palette-reload flag (set by WM_ACTIVATE of a video window); smack+0x68:u32 the movie's palette-changed flag; smack+0xc:u32 the movie's frame count; smack+0x370:u32 the movie's current frame number; 0x4a75d8:ptr SmackNextFrame (SMACKW32.DLL cell set by 0x45458f); 0x4a75cc:u32 repeat count (-1 repeats without end); 0x4a75f8:u32 advisor box window; 0x4a7610:u32 advisor box speaker; 0x57e994:u32 close at the end; 0x4a7638 text '%s.SMK' |
| Writes | 0x4a75cc:u32 repeat count (1 less at each repeat unless -1); 0x57e994:u32 close at the end (1 again after the close); local_0x140 the idle clip's file name (64 bytes); local_0x100 its path (256 bytes) |
| Random | none |
| Calls | 0x45374c VideoMoviePaletteCopyAndRealize; 0x4537db VideoFrameDraw; indirect@0x4539eb; indirect@0x453a15; 0x42aaa3 AdvisorClipPickIdleName; 0x461e8c; 0x440878 GameFilePathWithCdFolderBuild; 0x4541c4 VideoWindowMovieClose; 0x453d2e VideoMovieOpen; 0x45417a MovieAndAdvisorClipWindowsClose |
| Called by | 0x453aab VideoWindowFramesAdvance |
| Data | audio_video.json#tables.video_cells; audio_video.json#tables.video_rules |
| Tests |  |

## What it does

One frame step of a playing movie: reloads the movie palette when asked (0x45374c), draws the current frame (0x4537db; 0 ends the step) and, before the last frame, moves to the next frame and returns 1. At the last frame it plays the movie again while the repeat count 0x4a75cc is not 0 (counted down unless -1); else the advisor box window turns to an idle clip of its speaker (AdvisorClipPickIdleName, '%s.SMK', the old movie closed and the new one opened in the same window); else, when the close flag 0x57e994 is set, the pop-up and the advisor box close; else the movie stays on its last frame.

## How it is used

Called only by the frame advance 0x453aab, up to 6 times a step while SmackWait says a frame is due; the step comes from 0x454266 (the main window's 66-millisecond timer, the modal pop-up loop, the world-build steps). Draw order: this routine draws nothing itself; at the last frame of an advisor box movie with no repeat count left, AdvisorClipPickIdleName 0x42aaa3 draws from the first generator, for Oolan twice (the LOOP test 0x42aafe, then the clip 0x42ab43) and once for every other speaker (0x42ab43); 0x4537db, 0x440878, 0x4541c4, 0x453d2e and 0x45417a draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x140; push ebx; push esi ; 0x4539a6-0x4539b0
ptr smack = argument 2     # the movie's Smacker handle          ; 0x4539b1
u32 window = argument 1     # the video window that plays it     ; 0x4539b4
if u32[0x4a7600] != 0 or u32[smack + 0x68] != 0     # 0x4a7600 palette-reload flag; +0x68 the movie's palette-changed flag ; 0x4539b7-0x4539c4
    VideoMoviePaletteCopyAndRealize 0x45374c(smack)              ; 0x4539c6-0x4539c7
end
i32 drawn = VideoFrameDraw 0x4537db(window, smack)     # decode and draw the current frame; 0 when it could not draw ; 0x4539cc-0x4539ce
if drawn == 0                                                    ; 0x4539d3-0x4539d5
    return 0                                                     ; 0x4539d7-0x4539d9
end
if u32[smack + 0xc] - 1 > u32[smack + 0x370] (unsigned)     # +0xc frame count, +0x370 current frame number: not yet the last frame ; 0x4539de-0x4539e8
    call through u32[0x4a75d8](smack)     # SmackNextFrame; the pop ecx removes its argument ; 0x4539ea-0x4539f1
    return 1     # another frame may follow in this step         ; 0x4539f2-0x4539f7
end
# the last frame
if u32[0x4a75cc] != 0     # 0x4a75cc repeat count                ; 0x4539fc-0x453a03
    if u32[0x4a75cc] != -1     # -1 repeats until the window closes ; 0x453a05-0x453a0c
        u32[0x4a75cc] = u32[0x4a75cc] - 1                        ; 0x453a0e
    end
    call through u32[0x4a75d8](smack)     # SmackNextFrame: back to the first frame; the pop ecx removes its argument ; 0x453a14-0x453a1b
    return 0     # no further frame in this step                ; 0x453a1c
end
if window == u32[0x4a75f8]     # 0x4a75f8 advisor box window: turn to an idle clip ; 0x453a21-0x453a27
    ptr idle_name = AdvisorClipPickIdleName 0x42aaa3(u32[0x4a7610])     # 0x4a7610 advisor box speaker; one or two first generator draws ; 0x453a29-0x453a2f
    call 0x461e8c(address of local_0x140, 0x4a7638 "%s.SMK", idle_name)     # C runtime sprintf: the file name into the 64-byte buffer local_0x140 ; 0x453a34-0x453a46
    GameFilePathWithCdFolderBuild 0x440878(address of local_0x140, address of local_0x100, 0xff)     # the path into the 256-byte buffer local_0x100: the name as is when it opens, else the CD folder 0x4dd938 before it when 0x47fa94 is set; stdcall ret 0xc ; 0x453a49-0x453a5c
    VideoWindowMovieClose 0x4541c4(window)     # close the clip that ended ; 0x453a61-0x453a62
    if u8 local_0x100 != 0     # the path is never empty: 0x440878 always appends the name ; 0x453a67-0x453a6e
        VideoMovieOpen 0x453d2e(window, 0, address of local_0x100, 0)     # open the idle clip in the same window, no caption; a missing file destroys the window ; 0x453a70-0x453a7c
    end
    return 0                                                     ; 0x453a81-0x453a83
end
if u32[0x57e994] != 0     # 0x57e994 close at the end (pop-ups made with close 1) ; 0x453a85-0x453a8c
    MovieAndAdvisorClipWindowsClose 0x45417a()     # its WM_DESTROY sets 0x57e994 to 0 ; 0x453a8e
    u32[0x57e994] = 1     # set again after the close            ; 0x453a93
    return 0                                                     ; 0x453a9d-0x453a9f
end
return 0     # the movie stays on its last frame               ; 0x453aa1
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8     # returns in eax ; 0x453aa3-0x453aa8
```
