# 0x4540fe MovieInDialogControlPlay
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4540fe |
| Name | MovieInDialogControlPlay |
| Range | 0x4540fe-0x45417a 124 sha256:670c8cb4f22ca0517bc0046162cf6a46fff656331c6e7786a432620015d9a4ec |
| System | 15 |
| File | 15_sound_video/0x4540fe_MovieInDialogControlPlay.md |
| Status | written |
| Build order | 6 |
| Tracker | 1859 |
| Rules | UI U11.4 |
| Arguments | stdcall ret 0x10; name:ptr@[ebp+8] (the movie file name: MISC\START.SMK, or a race movie from table 0x4af1b4); control:u32@[ebp+0xc] (the dialog's XenoVideo control to play in); dialog:u32@[ebp+0x10] (the dialog; not read); popup:u32@[ebp+0x14] (passed on to 0x453d2e; 0 from both callers) |
| Returns | i32@eax 1 when the movie opened in the control; 0 when Video Playback On is off, the main window is minimized, the control is 0, or the file is missing (0x453d2e then destroys the control) |
| Reads | 0x47facc:u32 Video Playback On; 0x48005c:u32 main window minimized; 0x4a75fc:u32 pop-up or dialog movie window (0 or -1: none) |
| Writes | 0x4a75fc:u32 pop-up or dialog movie window (the control); 0x57e994:u32 close at the end (0: the movie stays on its last frame) |
| Random | none |
| Calls | 0x4659c5; 0x4541c4 VideoWindowMovieClose; 0x453d2e VideoMovieOpen |
| Called by | 0x457b5c WorldBuildingProgressDialogProcedure; 0x45b95f RaceDialogSelectedRaceShow |
| Data | audio_video.json#tables.video_cells; audio_video.json#tables.video_rules |
| Tests |  |

## What it does

Plays a movie in a dialog's video control (UI U11.4): refused (0) while Video Playback On is off or the main window is minimized; another open pop-up or dialog movie window is destroyed, or, when it is the same control, its movie is closed; then the control becomes the movie window 0x4a75fc, the close flag 0x57e994 is cleared and the movie is opened in it with no caption (0x453d2e).

## How it is used

Called by the Approaching Gallius IV box (9850) initialization 0x457b5c with MISC\START.SMK in control 7 and by Select Your Race 0x45b95f with the chosen race's movie in control 17 (which then sets the repeat count to -1); neither calls it in the tutorial, and both remove the control or show the still when it returns 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x4540fe-0x454101
u32 control = argument 2     # the dialog control (class XenoVideo) to play in ; 0x454102
if u32[0x47facc] == 0 or u32[0x48005c] != 0     # 0x47facc Video Playback On off, or 0x48005c main window minimized ; 0x454105-0x454115
    return 0                                                     ; 0x454117-0x454119
end
if u32[0x4a75fc] != 0 and u32[0x4a75fc] != -1     # 0x4a75fc pop-up or dialog movie window: 0 or -1 is none ; 0x45411b-0x45412b
    if control != u32[0x4a75fc]                                  ; 0x45412d-0x454133
        DestroyWindow 0x4659c5(u32[0x4a75fc])     # another movie window: its WM_DESTROY (0x453b46) closes the movie and sets 0x4a75fc to -1 ; 0x454135-0x454140
    else
        VideoWindowMovieClose 0x4541c4(u32[0x4a75fc])     # the same control: close its movie and reuse it ; 0x454142-0x454148
    end
end
if control == 0                                                  ; 0x45414d-0x45414f
    return 0                                                     ; 0x454173
end
u32[0x4a75fc] = control                                          ; 0x454151
u32[0x57e994] = 0     # 0x57e994 close at the end: the movie stays on its last frame ; 0x454157-0x454159
i32 opened = VideoMovieOpen 0x453d2e(u32[0x4a75fc], argument 4, argument 1, 0)     # open movie argument 1 in the control, popup = argument 4 (0 from both callers), no caption; 1 when it opened, 0 when the file is missing (the control is destroyed) ; 0x45415e-0x45416c
return opened                                                    ; 0x454171
frame pop ebx; pop ebp; ret 0x10     # returns in eax            ; 0x454175-0x454177
```
