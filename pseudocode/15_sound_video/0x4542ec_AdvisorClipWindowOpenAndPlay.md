# 0x4542ec AdvisorClipWindowOpenAndPlay
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4542ec |
| Name | AdvisorClipWindowOpenAndPlay |
| Range | 0x4542ec-0x4543dc 240 sha256:c7e2b1d7d455fbc59a682aa4597e2e8e66a5a4c5633a294f5585e15d723d54c6 |
| System | 15 |
| File | 15_sound_video/0x4542ec_AdvisorClipWindowOpenAndPlay.md |
| Status | written |
| Build order | 6 |
| Tracker | 1867 |
| Rules | Assets: Videos |
| Arguments | stdcall ret 0x18; dialog:u32@[ebp+8] (the dialog with the advisor box); x:i32@[ebp+0xc]; y:i32@[ebp+0x10] (the box's top left in the dialog, from control 0x63); speaker:i32@[ebp+0x14] (-1 the local player's race, 0 to 6 a race, 7 Skirineen, 8 Oolan); name:ptr@[ebp+0x18] (the clip's file name with .SMK); argument 6@[ebp+0x1c] (not read; 0 from the caller) |
| Returns | i32@eax 1 when the clip opened in the advisor box window; 0 when a pop-up or dialog movie is open, the box is open for another dialog, Video Playback On is off while the main window is not minimized, the window could not be made, or 0x453d2e refused (window kept) or found no file (window destroyed) |
| Reads | 0x4a75f8:u32 advisor box window (0 or -1: none); 0x57e99c:u32 advisor box dialog; 0x47facc:u32 Video Playback On; 0x48005c:u32 main window minimized; 0x4dd8bc:u32 program handle; 0x4a763e empty text (the window title); 0x4a763f text 'XenoVideo' (the window class); 0x4a7667 text 'Couldn't create narrator window!' |
| Writes | 0x4a75f8:u32 advisor box window (the new window, or -1 when it could not be made); 0x57e99c:u32 advisor box dialog; 0x4a7610:u32 advisor box speaker (for the idle clips) |
| Random | none |
| Calls | 0x454219 MovieWindowIsOpen; 0x4541c4 VideoWindowMovieClose; 0x4659d1; 0x430287 DebugLogMessageWrite; 0x453d2e VideoMovieOpen |
| Called by | 0x454851 AdvisorClipPlayInDialog |
| Data | audio_video.json#tables.video_cells; audio_video.json#tables.video_rules |
| Tests |  |

## What it does

Opens the advisor box's video window and plays a clip in it (spec .276379): refused (0) while a pop-up or dialog movie is open or the box is open for another dialog; for the same dialog the box's movie is closed and its window reused. Unless Video Playback On is off with the main window not minimized, it makes a 148 x 148 child window of class XenoVideo at (x, y) in the dialog (control id 5002) when there is none, keeps the dialog and the speaker, and opens the clip in it (0x453d2e); a window that cannot be made writes 'Couldn't create narrator window!' to the debug file and sets the box window to -1.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x4542ec-0x4542ef
u32 dialog = argument 1     # the dialog that shows the advisor box ; 0x4542f0
if MovieWindowIsOpen 0x454219() != 0     # a pop-up or dialog movie window (0x4a75fc) is open ; 0x4542f3-0x4542fa
    return 0                                                     ; 0x4542fc-0x4542fe
end
if u32[0x4a75f8] != 0 and u32[0x4a75f8] != -1     # 0x4a75f8 advisor box window: 0 or -1 is none ; 0x454303-0x454313
    if dialog != u32[0x57e99c]     # 0x57e99c advisor box dialog: the box is open for another dialog ; 0x454315-0x45431b
        return 0                                                 ; 0x45432a-0x45432c
    end
    VideoWindowMovieClose 0x4541c4(u32[0x4a75f8])     # the same dialog: close its movie and reuse the window ; 0x45431d-0x454328
end
if u32[0x47facc] == 0 and u32[0x48005c] == 0     # Video Playback On off and the main window not minimized (minimized goes on to make the window) ; 0x454331-0x454341
    return 0                                                     ; 0x4543d5
end
if u32[0x4a75f8] == 0 or u32[0x4a75f8] == -1     # no advisor box window yet ; 0x454347-0x454357
    u32[0x4a75f8] = CreateWindowExA 0x4659d1(0, 0x4a763f "XenoVideo", 0x4a763e "", 0x50000000, argument 2, argument 3, 0x94, 0x94, dialog, 0x138a, u32[0x4dd8bc], 0)     # extended style 0; empty title; child and visible; x, y; 148 x 148; parent the dialog; control id 5002; 0x4dd8bc program handle ; 0x454359-0x45438d
end
if u32[0x4a75f8] == 0                                            ; 0x454392-0x454399
    DebugLogMessageWrite 0x430287(0x4a7667 "Couldn't create narrator window!")     # a line in the debug file ; 0x45439b-0x4543a0
    u32[0x4a75f8] = -1                                           ; 0x4543a5
    return 0                                                     ; 0x4543af-0x4543b1
end
u32[0x57e99c] = dialog                                           ; 0x4543b3
u32[0x4a7610] = argument 4     # 0x4a7610 advisor box speaker, for the idle clips ; 0x4543b9-0x4543bc
i32 opened = VideoMovieOpen 0x453d2e(u32[0x4a75f8], 0, argument 5, 0)     # open clip argument 5 in the box, popup 0, no caption; 1 when it opened, 0 when refused (the window kept) or the file is missing (the window destroyed) ; 0x4543c1-0x4543ce
return opened                                                    ; 0x4543d3
frame pop ebx; pop ebp; ret 0x18     # returns in eax            ; 0x4543d7-0x4543d9
```
