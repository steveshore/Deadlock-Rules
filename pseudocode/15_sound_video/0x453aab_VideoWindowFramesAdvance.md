# 0x453aab VideoWindowFramesAdvance
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x453aab |
| Name | VideoWindowFramesAdvance |
| Range | 0x453aab-0x453b1b 112 sha256:fe4c579807ddaa56f87db171e89ff013f470d724b3784cb6b01268e7bee73c32 |
| System | 15 |
| File | 15_sound_video/0x453aab_VideoWindowFramesAdvance.md |
| Status | written |
| Build order | 7 |
| Tracker | 1851 |
| Rules | UI U11 |
| Arguments | stdcall ret 4; window:u32@[ebp+8] (the advisor box 0x4a75f8 or the pop-up or dialog movie window 0x4a75fc; 0 and -1 mean none) |
| Returns | none |
| Reads | 0x48005c:u32 main window minimized; 0x4a75f0:u32 advance busy flag; 0x4a75e4:ptr SmackWait (SMACKW32.DLL cell set by 0x45458f); window long 0 (Smacker handle) |
| Writes | 0x4a75f0:u32 advance busy flag (1 while the frame steps run, then 0) |
| Random | none |
| Calls | 0x465935; 0x4539a6 VideoFrameStepAndMovieEnd; indirect@0x453b01 |
| Called by | 0x454266 VideoTick |
| Data | audio_video.json#tables.video_rules; audio_video.json#tables.video_cells |
| Tests |  |

## What it does

Unless the window is 0 or -1, the main window is minimized or an advance is already running (0x4a75f0), runs up to 6 frame steps (0x4539a6) on the window's movie while SmackWait says a frame is due, stopping early when a step returns 0; the busy flag is set for the duration.

## How it is used

Called by the media idle step 0x454266 for the advisor box when it is open, else for the pop-up or dialog movie window; that step runs from the main window's 66-millisecond timer and from the waiting loops (UI .277285).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x453aab-0x453ab0
u32 window = argument 1     # the video window: the advisor box 0x4a75f8 or the pop-up or dialog movie window 0x4a75fc ; 0x453ab1
if window == 0 or window == -1, go to done                       ; 0x453ab4-0x453abb
if u32[0x48005c] != 0, go to done     # 0x48005c main window minimized ; 0x453abd-0x453ac4
if u32[0x4a75f0] != 0, go to done     # 0x4a75f0 advance busy: a call made while one is running does nothing ; 0x453ac6-0x453acd
u32[0x4a75f0] = 1                                                ; 0x453acf
ptr movie = GetWindowLongA 0x465935(window, 0)     # window long 0: the Smacker handle ; 0x453ad9-0x453ae1
if movie != 0                                                    ; 0x453ae3-0x453ae5
    i32 steps = 0                                                ; 0x453ae7
    while steps < 6 (signed) and movie != 0 and trunc16(call through u32[0x4a75e4](movie)) == 0     # SmackWait 0 = a frame is due; cdecl, one argument removed by pop ecx; tested before each pass ; 0x453ae9, 0x453af7-0x453b0b
        if VideoFrameStepAndMovieEnd 0x4539a6(window, movie) == 0, break     # frame step; 0: stop advancing ; 0x453aeb-0x453af4
        steps = steps + 1                                        ; 0x453af6
    end
end
u32[0x4a75f0] = 0                                                ; 0x453b0d-0x453b0f
done: frame pop edi; pop esi; pop ebx; pop ebp; ret 4            ; 0x453b14-0x453b18
```
