# 0x453cbc MoviePopUpStartInOpenWindow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x453cbc |
| Name | MoviePopUpStartInOpenWindow |
| Range | 0x453cbc-0x453d2e 114 sha256:454708bd482ceb1028fa90759212e3bdd639f4df2562fb76c0f415a11aba816a |
| System | 15 |
| File | 15_sound_video/0x453cbc_MoviePopUpStartInOpenWindow.md |
| Status | written |
| Build order | 6 |
| Tracker | 1856 |
| Rules | UI U11 |
| Arguments | stdcall ret 0x10; name:ptr@[ebp+8] (the movie file name); popup:u32@[ebp+0xc] (passed on to 0x453d2e); close:u32@[ebp+0x10] (close the pop-up at the end of the movie, 0 or 1); caption:ptr@[ebp+0x14] (the caption text, 0: none) |
| Returns | i32@eax 0 when refused (Video Playback On off or the main window minimized), else the result of 0x453d2e (1 open, 0 refused or failed) |
| Reads | 0x47facc:u32 Video Playback On; 0x48005c:u32 main window minimized; 0x4a75fc:u32 pop-up or dialog movie window; 0x4a75cc:i32 movie repeat count |
| Writes | 0x4a75fc:u32 pop-up or dialog movie window (written back unchanged); 0x4a75cc:i32 movie repeat count (put back after the close cleared it); 0x57e994:u32 close at the end (the close argument) |
| Random | none |
| Calls | 0x4541c4 VideoWindowMovieClose; 0x453d2e VideoMovieOpen |
| Called by | 0x454013 MoviePopUpWindowOpenAndPlay |
| Data | audio_video.json#tables.video_rules |
| Tests |  |

## What it does

Starts a new movie in the pop-up movie window that is already open: refused (0) when Video Playback On is off or the main window is minimized; else closes the movie playing in 0x4a75fc (0x4541c4) while keeping the repeat count 0x4a75cc, sets the close flag 0x57e994 to the close argument and opens the new movie in the same window through 0x453d2e(window, popup, name, caption).

## How it is used

Called by the pop-up 0x454013 (at 0x45405b) instead of making a new window when 0x4a75fc already holds one (not 0 and not -1), with its arguments name, popup, close and caption.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x453cbc-0x453cc0
if u32[0x47facc] == 0 or u32[0x48005c] != 0     # 0x47facc Video Playback On off, or 0x48005c main window minimized ; 0x453cc1-0x453cd1
    i32 result = 0     # refused                                 ; 0x453cd3
    go to done                                                   ; 0x453cd5
end
u32 saved_window = u32[0x4a75fc]     # 0x4a75fc pop-up or dialog movie window ; 0x453cd7
u32 saved_repeat_count = u32[0x4a75cc]     # 0x4a75cc movie repeat count ; 0x453cdd
if u32[0x4a75fc] != 0 and u32[0x4a75fc] != -1                    ; 0x453ce3-0x453cf3
    VideoWindowMovieClose 0x4541c4(u32[0x4a75fc])     # closes the movie playing in the window; sets 0x57e994 and 0x4a75cc to 0 ; 0x453cf5-0x453cfb
end
u32[0x4a75fc] = saved_window     # unchanged: the close does not write it ; 0x453d00
u32[0x4a75cc] = saved_repeat_count     # the repeat count the close cleared is put back ; 0x453d06
u32[0x57e994] = argument 3     # 0x57e994 close at the end = the close argument ; 0x453d0c-0x453d0f
result = VideoMovieOpen 0x453d2e(u32[0x4a75fc], argument 2, argument 1, argument 4)     # the movie open (window, popup, name, caption): 1 opened, 0 refused or failed ; 0x453d14-0x453d23
done: return result     # in eax ; 0x453d28
frame pop esi; pop ebx; pop ebp; ret 0x10 ; 0x453d28-0x453d2b
```
