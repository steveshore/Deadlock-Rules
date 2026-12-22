# 0x454013 MoviePopUpWindowOpenAndPlay
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454013 |
| Name | MoviePopUpWindowOpenAndPlay |
| Range | 0x454013-0x4540fe 235 sha256:edca0a22333af860d69fabc328f0145e90f99ba61b6dd30d2a547c44b515e51c |
| System | 15 |
| File | 15_sound_video/0x454013_MoviePopUpWindowOpenAndPlay.md |
| Status | written |
| Build order | 7 |
| Tracker | 1858 |
| Rules | UI U11.4 |
| Arguments | stdcall ret 0x14; name:ptr@[ebp+8] (movie file name with '.SMK'); place:i32@[ebp+0xc] (-1: a new window at (0, 0), centered by the movie open, with popup 0; any other value: at (screen width - 180, speed bar height + 10); not read when a window is already open); popup:u32@[ebp+0x10] (passed to the movie open 0x453d2e, which places a pop-up at the top right); close_at_end:u32@[ebp+0x14] (1: the pop-up closes after its last frame; stored in 0x57e994); caption:ptr@[ebp+0x18] (text drawn over the frames, or 0) |
| Returns | u32@eax the result of the movie open (0x453d2e, or 0x453cbc when a window is already open): not 0 when the movie plays; 0 when refused (Video Playback On off, main window minimized, advisor box open), when the window could not be made, or when the movie did not open |
| Reads | 0x47facc:u32 Video Playback on; 0x48005c:u32 main window minimized; 0x4a75fc:u32 pop-up or dialog movie window (0 or -1: none); 0x4dd8ec:u32 screen width (at most 1,280); 0x577f8c:u32 speed bar height (0x20 or 0x28); 0x4dd8c4:u32 main window; 0x4dd8bc:u32 program handle; 0x4a763e text '' (window title); 0x4a763f text 'XenoVideo' (window class); 0x4a7649 text 'Couldn't create video window!' |
| Writes | 0x4a75fc:u32 pop-up or dialog movie window (the new window, or -1 when it could not be made); 0x57e994:u32 close at the end (only when a new window is made; 0x453cbc sets it for an open window) |
| Random | none |
| Calls | 0x454234 AdvisorClipWindowIsOpen; 0x453cbc MoviePopUpStartInOpenWindow; 0x4659d1; 0x430287 DebugLogMessageWrite; 0x453d2e VideoMovieOpen |
| Called by | 0x42ad8b VideoDiplomacyClipShow; 0x454402 MoviePopUpClipPlayAndWait; 0x45c6c7 LandingDialogPickingPlayerShow |
| Data | audio_video.json#tables.video_rules |
| Tests |  |

## What it does

Opens a movie as a pop-up: refused (0) while Video Playback On is off, the main window is minimized or the advisor box is open; when a pop-up or dialog movie window is already open the movie goes into it (0x453cbc); else it stores the close-at-the-end flag, makes a 10 x 10 XenoVideo child window of the main window (id 5001) at (0, 0) for place -1 (with popup 0) or at the top right, and opens the movie in it (0x453d2e). When the window cannot be made it writes 'Couldn't create video window!' as a debug line, sets the window to -1 and returns 0.

## How it is used

Called by the diplomacy clip 0x42ad8b (place 0, popup 1, close 1, the transcript as caption), the modal clip pop-up 0x454402 (place -1, close 1) and the landing-site race movie 0x45c6c7 (place 0, popup 1, close 0, no caption).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x454013-0x454018
u32 close_at_end = argument 4     # 1: close the pop-up after its last frame ; 0x454019
u32 popup = argument 3     # passed to the movie open as its popup argument ; 0x45401c
if u32[0x47facc] == 0 or u32[0x48005c] != 0 or AdvisorClipWindowIsOpen 0x454234() != 0     # 0x47facc Video Playback on; 0x48005c main window minimized; the advisor box is open ; 0x45401f-0x454038
{
    return 0     # refused ; 0x45403a-0x45403c
}
if u32[0x4a75fc] != 0 and u32[0x4a75fc] != -1     # 0x4a75fc pop-up or dialog movie window: one is open ; 0x454041-0x454051
{
    # the open window is reused; the place argument is not read and the popup argument goes on unchanged
    return MoviePopUpStartInOpenWindow 0x453cbc(argument 1, popup, close_at_end, argument 5)     # name, popup, close at the end, caption ; 0x454053-0x454060
}
u32[0x57e994] = close_at_end     # 0x57e994 close at the end ; 0x454065
if argument 2 == -1     # place -1: a window at (0, 0), centered later by the movie open ; 0x45406b-0x45406f
{
    i32 window_y = 0     # esi ; 0x454071-0x454073
    i32 window_x = 0     # ebx ; 0x454075
    popup = 0     # the caller's popup is dropped ; 0x454077-0x454079
}
else
{
    window_x = u32[0x4dd8ec] - 180     # 0x4dd8ec screen width; top right ; 0x45407b-0x454081
    window_y = u32[0x577f8c] + 10     # 0x577f8c speed bar height ; 0x454087-0x45408d
}
# CreateWindowExA(extended style 0, class 'XenoVideo' 0x4a763f, title '' 0x4a763e, style 0x50000000 child and visible, window_x, window_y, width 10, height 10, parent the main window, id 0x1389 (5001), program handle, no creation data)
u32[0x4a75fc] = CreateWindowExA 0x4659d1(0, 0x4a763f, 0x4a763e, 0x50000000, window_x, window_y, 10, 10, u32[0x4dd8c4], 0x1389, u32[0x4dd8bc], 0)     # 0x4dd8c4 main window; 0x4dd8bc program handle ; 0x454090-0x4540bf
if u32[0x4a75fc] == 0 ; 0x4540c4-0x4540cb
{
    DebugLogMessageWrite 0x430287(0x4a7649)     # debug line "Couldn't create video window!" ; 0x4540cd-0x4540d2
    u32[0x4a75fc] = -1     # no pop-up window ; 0x4540d7
    return 0 ; 0x4540e1-0x4540e3
}
return VideoMovieOpen 0x453d2e(u32[0x4a75fc], popup, argument 1, argument 5)     # movie open: window, popup, name, caption; 0 when refused or the file is missing ; 0x4540e5-0x4540f2
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x14 ; 0x4540f7-0x4540fb
```
