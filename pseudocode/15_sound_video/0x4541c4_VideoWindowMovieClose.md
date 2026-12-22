# 0x4541c4 VideoWindowMovieClose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4541c4 |
| Name | VideoWindowMovieClose |
| Range | 0x4541c4-0x454219 85 sha256:57473a28b1d02f6da9e3fb89849dbca8b0da7868aad271d87e0a625ae124f3c4 |
| System | 15 |
| File | 15_sound_video/0x4541c4_VideoWindowMovieClose.md |
| Status | written |
| Build order | 0 |
| Tracker | 1861 |
| Rules | UI U11.4 |
| Arguments | stdcall ret 4; window:u32@[ebp+8] (a video window, class XenoVideo) |
| Returns | none |
| Reads | 0x4a75fc:u32 pop-up or dialog movie window; 0x4a75f8:u32 advisor box window; 0x4a75e8:ptr SmackClose (SMACKW32.DLL cell set by 0x45458f); window long 0 (Smacker handle) |
| Writes | 0x57e994:u32 close at the end (0); 0x4a75cc:u32 repeat count (0); window long 0 (0) |
| Random | none |
| Calls | 0x465935; indirect@0x4541f4; 0x465a31 |
| Called by | 0x4539a6 VideoFrameStepAndMovieEnd; 0x453b46 VideoWindowDestroy; 0x453cbc MoviePopUpStartInOpenWindow; 0x4540fe MovieInDialogControlPlay; 0x4542ec AdvisorClipWindowOpenAndPlay |
| Data | audio_video.json#tables.video_cells; audio_video.json#tables.video_rules |
| Tests |  |

## What it does

For a window that is the pop-up movie window 0x4a75fc or the advisor box window 0x4a75f8 (and not 0 or -1), closes its Smacker movie (window long 0) with SmackClose and clears that long when it holds one, then sets the close flag 0x57e994 and the repeat count 0x4a75cc to 0; for any other window it does nothing.

## How it is used

Called by the video window's WM_DESTROY handler 0x453b46, and before a new movie opens in an existing window: the advisor box idle step 0x4539a6, the open pop-up 0x453cbc, the dialog movie 0x4540fe and the advisor box 0x4542ec.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x4541c4-0x4541c8
u32 window = argument 1                                          ; 0x4541c9
if window == 0 or window == -1, go to done                       ; 0x4541cc-0x4541d3
if window != u32[0x4a75fc] and window != u32[0x4a75f8], go to done     # only the pop-up movie window 0x4a75fc or the advisor box window 0x4a75f8 ; 0x4541d5-0x4541e3
ptr movie = GetWindowLongA 0x465935(window, 0)     # window long 0: the Smacker handle ; 0x4541e5-0x4541ed
if movie != 0                                                    ; 0x4541ef-0x4541f1
    call through u32[0x4a75e8](movie)     # SmackClose; cdecl, one argument removed by pop ecx ; 0x4541f3-0x4541fa
    SetWindowLongA 0x465a31(window, 0, 0)     # window long 0 cleared ; 0x4541fb-0x454200
end
u32[0x57e994] = 0     # close at the end                         ; 0x454205-0x454207
u32[0x4a75cc] = 0     # repeat count                             ; 0x45420c-0x45420e
done: frame pop esi; pop ebx; pop ebp; ret 4                     ; 0x454213-0x454216
```
