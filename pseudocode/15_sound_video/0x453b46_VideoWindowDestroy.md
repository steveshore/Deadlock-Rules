# 0x453b46 VideoWindowDestroy
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x453b46 |
| Name | VideoWindowDestroy |
| Range | 0x453b46-0x453b84 62 sha256:5882fdf17b73e18e98acb6ec4a786f2bac5782754388d01d4a6eb03b44abb4f4 |
| System | 15 |
| File | 15_sound_video/0x453b46_VideoWindowDestroy.md |
| Status | written |
| Build order | 4 |
| Tracker | 1853 |
| Rules | UI U11 |
| Arguments | stdcall ret 4; window:u32@[ebp+8] (the video window being destroyed) |
| Returns | none |
| Reads | 0x4a75fc:u32 pop-up or dialog movie window; 0x4a75f8:u32 advisor box window |
| Writes | 0x4a75fc:u32 pop-up or dialog movie window (-1 when it is this window); 0x4a75f8:u32 advisor box window (-1 when it is this window and the movie window is not) |
| Random | none |
| Calls | 0x4541c4 VideoWindowMovieClose; 0x421115 OffScreenPictureWindowSurfaceFree |
| Called by | 0x453c2e VideoWindowProcedure |
| Data | audio_video.json#tables.video_rules |
| Tests |  |

## What it does

Handles WM_DESTROY of a video window: closes its movie (VideoWindowMovieClose 0x4541c4), frees its off-screen picture and drawing surface (0x421115), and sets the pop-up or dialog movie window 0x4a75fc, or else the advisor box window 0x4a75f8, to -1 when it is this window.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x453b46-0x453b49
u32 window = argument 1     # the video window being destroyed   ; 0x453b4a
VideoWindowMovieClose 0x4541c4(window)     # closes its movie when it is the movie window or the advisor box ; 0x453b4d-0x453b4e
OffScreenPictureWindowSurfaceFree 0x421115(window)     # frees the off-screen picture and drawing surface, clears window longs 8 and 0xc ; 0x453b53-0x453b54
if window == u32[0x4a75fc]     # 0x4a75fc pop-up or dialog movie window ; 0x453b59-0x453b5f
    u32[0x4a75fc] = -1     # no movie window                     ; 0x453b61-0x453b6b
else if window == u32[0x4a75f8]     # 0x4a75f8 advisor box window ; 0x453b6d-0x453b73
    u32[0x4a75f8] = -1     # no advisor box window               ; 0x453b75
end
frame pop ebx; pop ebp; ret 4                                    ; 0x453b7f-0x453b81
```
