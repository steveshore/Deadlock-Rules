# 0x4537db VideoFrameDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4537db |
| Name | VideoFrameDraw |
| Range | 0x4537db-0x4539a6 459 sha256:f5dba3ef980221fd53c317f57dd2300ea196dbf4796266174a3706f09f8705b7 |
| System | 15 |
| File | 15_sound_video/0x4537db_VideoFrameDraw.md |
| Status | written |
| Build order | 4 |
| Tracker | 1849 |
| Rules | UI U11 |
| Arguments | stdcall ret 8; window:u32@[ebp+8] (the video window, class XenoVideo); movie:ptr@[ebp+0xc] (its Smacker handle, window long 0) |
| Returns | u32@eax 1 when the frame was drawn and its changed rectangles copied to the window, or when SmackDoFrame skipped it; 0 when window long 0xc is not an existing surface 1 to 9 or GetDC fails |
| Reads | 0x4a75d0:ptr SmackDoFrame (SMACKW32.DLL cell set by 0x45458f); 0x4a75d4:ptr SmackToBufferRect; 0x47fca0:ptr WinGStretchBlt (WING32.DLL slot); 0x47fae8:u32 Video Subtitles on; 0x4a75f8:u32 advisor box window; 0x4dcd84:ptr surface records, 28 bytes each, +0 pixels (0: no surface); 0x4dcd8c:i32 surface record +8 row step (negative: rows run upward); 0x47d924:u32 game palette handle; 0x4a7604:i32 movie scale (1, or 2 for an enlarged talking head); 0x57e990:u32 video device context; movie+0x4:u32 width; movie+0x8:u32 height; movie+0x374:u32 changed rectangle x, movie+0x378:u32 changed rectangle y, movie+0x37c:u32 changed rectangle width, movie+0x380:u32 changed rectangle height (the four set by SmackToBufferRect); window long 4 (caption), 8 (off-screen picture), 0xc (drawing surface number) |
| Writes | 0x57e990:u32 video device context (GetDC of the window) |
| Random | none |
| Calls | indirect@0x4537eb; 0x465935; 0x4536db VideoCaptionDraw; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x43a1b8 BoxOutlineDrawInClipBox; 0x46597d; 0x465b09; 0x465b21; indirect@0x453960; indirect@0x453970; 0x465a7f |
| Called by | 0x4539a6 VideoFrameStepAndMovieEnd |
| Data | audio_video.json#tables.video_rules |
| Tests |  |

## What it does

Decodes the movie's next frame (SmackDoFrame; a nonzero answer returns 1 with nothing drawn); fails (0) unless window long 0xc is an existing surface 1 to 9; draws the caption when Subtitles is on and the window has one (0x4536db), and a frame box round a movie narrower than 250 px that is not the advisor box (raised bevel, palette-11 outline 1 px in, sunken bevel 2 px in); then, with the game palette selected in the window's device context, copies each changed rectangle that SmackToBufferRect gives from the off-screen picture to the window, scaled by 0x4a7604, and returns 1.

## How it is used

Called by the frame step 0x4539a6 (at 0x4539ce) at every step of a playing movie; a 0 answer makes the step return 0, which ends the advance loop of 0x453aab.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x4537db-0x4537e3
ptr movie = argument 2     # the Smacker handle (window long 0)  ; 0x4537e4
ptr window = argument 1     # the video window (class XenoVideo) ; 0x4537e7
u16 frame_skipped = trunc16(call through u32[0x4a75d0](movie))     # SmackDoFrame; cdecl, one argument removed by pop ecx ; 0x4537ea-0x4537f1
if frame_skipped != 0     # nothing is drawn                     ; 0x4537f2-0x4537f5
    return 1                                                     ; 0x453998
end
ptr picture_context = GetWindowLongA 0x465935(window, 8)     # window long 8: the off-screen picture; kept in local_0x4 ; 0x4537fb-0x453803
i32 surface = GetWindowLongA 0x465935(window, 0xc)     # window long 0xc: the drawing surface number ; 0x453806-0x45380e
if surface == 0 or surface >= 10 (signed) or u32[0x4dcd84 + surface * 28] == 0     # surface records 0x4dcd84, 28 bytes each: +0 pixels (0: the surface does not exist) ; 0x453810-0x453828
    return 0                                                     ; 0x45382a-0x45382c
end
u32 rows_upward = 1                                              ; 0x453831
if i32[0x4dcd8c + surface * 28] >= 0 (signed)     # 0x4dcd8c is record +8, the row step: negative when the rows run upward in memory ; 0x453836-0x453845
    rows_upward = 0                                              ; 0x453847
end
local_0x8 = rows_upward     # kept for the copy loop             ; 0x453848
if u32[0x47fae8] != 0     # 0x47fae8 Video Subtitles on          ; 0x45384b-0x453852
    ptr caption = GetWindowLongA 0x465935(window, 4)     # window long 4: the caption text; kept in local_0xc ; 0x453854-0x45385c
    if caption != 0                                              ; 0x45385f-0x453861
        VideoCaptionDraw 0x4536db(caption, surface)     # afterwards surface 1 is selected ; 0x453863-0x453867
    end
end
if u32[movie + 4] < 250 (unsigned) and window != u32[0x4a75f8]     # movie width under 250 px, and not the advisor box window 0x4a75f8 ; 0x45386c-0x45387b
    ScreenSurfaceSelectAsCurrent 0x439f66(surface)     # selects the surface for drawing ; 0x45387d-0x45387e
    BoxOutlineDrawInClipBox 0x43a1b8(0, 0, u32[movie + 4], u32[movie + 8], 0, 2)     # rectangle outline (x, y, width, height, color or flag, mode): mode 2 bevel, flag 0 raised, round the whole frame ; 0x453883-0x453891
    BoxOutlineDrawInClipBox 0x43a1b8(1, 1, u32[movie + 4] - 2, u32[movie + 8] - 2, 0xb, 0)     # mode 0 outline in palette color 11, 1 px in ; 0x453896-0x4538ac
    BoxOutlineDrawInClipBox 0x43a1b8(2, 2, u32[movie + 4] - 4, u32[movie + 8] - 4, 1, 2)     # mode 2 bevel, flag 1 sunken, 2 px in ; 0x4538b1-0x4538c7
    ScreenSurfaceSelectAsCurrent 0x439f66(1)     # selects surface 1 again ; 0x4538cc-0x4538ce
end
u32[0x57e990] = GetDC 0x46597d(window)     # 0x57e990 video device context ; 0x4538d3-0x4538d9
if u32[0x57e990] == 0                                            ; 0x4538de-0x4538e0
    return 0                                                     ; 0x4538e2-0x4538e4
end
ptr old_palette = SelectPalette 0x465b09(u32[0x57e990], u32[0x47d924], 0)     # 0x47d924 game palette, in the foreground ; 0x4538e9-0x4538fc
RealizePalette 0x465b21(u32[0x57e990])                           ; 0x4538fe-0x453904
while movie != 0 and trunc16(call through u32[0x4a75d4](movie, zx16(u16 local_0x8))) != 0     # SmackToBufferRect: gives the next changed rectangle in movie + 0x374 (x), + 0x378 (y), + 0x37c (width), + 0x380 (height); cdecl, add esp 8; tested before each pass (the jump at 0x453909 enters at the test) ; 0x453909, 0x453966-0x45397c
    call through u32[0x47fca0](u32[0x57e990], i32[movie + 0x374] * i32[0x4a7604], i32[movie + 0x378] * i32[0x4a7604], i32[movie + 0x37c] * i32[0x4a7604], i32[movie + 0x380] * i32[0x4a7604], picture_context, u32[movie + 0x374], u32[movie + 0x378], u32[movie + 0x37c], u32[movie + 0x380])     # WinGStretchBlt: the rectangle of the picture to the window at the movie scale 0x4a7604 (1 or 2); each product signed, lower 32 bits kept ; 0x45390b-0x453960
end
SelectPalette 0x465b09(u32[0x57e990], old_palette, 0)            ; 0x45397e-0x453987
ReleaseDC 0x465a7f(window, u32[0x57e990])                        ; 0x45398c-0x453993
return 1                                                         ; 0x453998
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8    ; 0x45399d-0x4539a3
```
