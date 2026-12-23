# 0x453d2e VideoMovieOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x453d2e |
| Name | VideoMovieOpen |
| Range | 0x453d2e-0x454013 741 sha256:dba19cbf74f796d3facf7b16dd1274c029099ed77abe3226c3483f2ae7f30d48 |
| System | 15 |
| File | 15_sound_video/0x453d2e_VideoMovieOpen.md |
| Status | written |
| Build order | 5 |
| Tracker | 1857 |
| Rules | UI U11 .160143; UI U11 .277285 |
| Arguments | stdcall ret 0x10; window:u32@[ebp+8] (the video window: the pop-up or dialog movie window 0x4a75fc, a dialog's control, or the advisor box window 0x4a75f8); popup:u32@[ebp+0xc] (not 0: place the movie at the top right and allow the enlarged scale); name:ptr@[ebp+0x10] (the movie file name); caption:ptr@[ebp+0x14] (the caption text, 0: none) |
| Returns | i32@eax 1 when the movie is open; 0 when refused (Video Playback On off or the main window minimized; the window is kept) or when the open or the surface failed (the window is destroyed) |
| Reads | 0x4b4cac:u32 MPLAYER mode; 0x4a04a8:u32 voice chat started; 0x4b4cd8:ptr MPSStopRecorder of Mpsound.dll; 0x4b4cc4:ptr MPSCanPlaySoundNow of Mpsound.dll; 0x47facc:u32 Video Playback On; 0x48005c:u32 main window minimized; 0x4a75dc:ptr SmackOpen (SMACKW32.DLL slot set by 0x45458f); 0x4a75e0:ptr SmackToBuffer (SMACKW32.DLL slot); 0x4a7604:i32 movie scale; 0x4dd8fc:u32 screen font slot; 0x4dd8c4:u32 main window; 0x4a75f8:u32 advisor box window; 0x4dd8ec:i32 screen width; 0x4dd8f0:i32 screen height; 0x47fadc:u32 Use Enlarged Talking Heads; 0x577f8c:i32 toolbar height; 0x4dcd84:u32 surface table, 28-byte records by surface number (+0 the bits); 0x4dcd8c:i32 surface table +8 the row step (below 0 for a bottom-up surface); movie+4:i32 the movie's width; movie+8:i32 the movie's height; local_0x98 the window's rectangle (16 bytes); window long 0xc (drawing surface number) |
| Writes | 0x4a75c4:u32 set to 1 in voice chat (never read); 0x4a75f4:u32 movie opening (1, then 0 when open; never read); 0x4a7604:i32 movie scale (1, or 2 for an enlarged talking head); 0x57e890-0x57e990:u8 caption buffer (256 bytes, through 0x45f4c4); 0x57e98f:u8 the caption buffer's last byte (0); 0x4a7600:u32 palette-reload flag (1); local_0x88 the file path (136 bytes); window long 0 (the Smacker handle), window long 4 (0, then the caption buffer 0x57e890 when a caption is given) |
| Random | none |
| Calls | indirect@0x453d62; indirect@0x453d68; 0x465a31; 0x440878 GameFilePathWithCdFolderBuild; indirect@0x453dcc; 0x45f4c4; 0x44fa8b FontSelect; 0x44f726 TextWrapAtSpacesToWidth; 0x465a91; 0x465953; 0x465a2b; 0x421070 OffScreenPictureWindowSurfaceMake; 0x465935; indirect@0x453fc3; 0x4659c5; 0x45374c VideoMoviePaletteCopyAndRealize |
| Called by | 0x4539a6 VideoFrameStepAndMovieEnd; 0x453cbc MoviePopUpStartInOpenWindow; 0x454013 MoviePopUpWindowOpenAndPlay; 0x4540fe MovieInDialogControlPlay; 0x4542ec AdvisorClipWindowOpenAndPlay |
| Data | audio_video.json#tables.video_rules |
| Tests |  |

## What it does

Opens a movie in a video window: in network voice chat it first stops the voice recorder and waits until the voice library can play sound; it refuses (0) when Video Playback On is off or the main window is minimized; else it opens the file with SmackOpen (0x2400, -1), stores the handle and the caption (up to 255 characters, wrapped at the movie width - 25 in font 0), sets the scale 0x4a7604 (2 for a movie narrower than 150 px, not in the advisor box, on a screen wider than 1000 px with Use Enlarged Talking Heads on; else 1, 0x453e92-0x453ebd), moves and sizes the window (centered when its left is 0 and it is not a pop-up; else a pop-up or small movie goes to the top right, x = screen width - width - 12, + 10 when wider than 180, y = toolbar height + 12, only when its size changes), makes its surface, decodes the first frame into it and loads the movie palette, and returns 1. When the file or the surface fails the window is destroyed and it returns 0.

## How it is used

Every movie ends here: the pop-up window 0x454013 (new window) and 0x453cbc (the open one), the dialog movie 0x4540fe, the advisor box 0x4542ec and its next idle clip 0x4539a6; UI .277285.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x98; push ebx; push esi; push edi ; 0x453d2e-0x453d39
u32 window = argument 1     # the video window (class XenoVideo, or a dialog's control) ; 0x453d3a
ptr movie = 0     # the Smacker handle; still 0 at the open below, so the open always runs ; 0x453d3d
u32 failed = 0     # local_0x4                                   ; 0x453d3f-0x453d41
u32 preload = 0     # always 0: the 0x200 open flag below is never added ; 0x453d44
if u32[0x4b4cac] != 0 and u32[0x4a04a8] != 0     # 0x4b4cac MPLAYER mode, 0x4a04a8 voice chat started ; 0x453d46-0x453d56
    u32[0x4a75c4] = 1     # 0x4a75c4 written, never read         ; 0x453d58
    call through u32[0x4b4cd8]()     # MPSStopRecorder of Mpsound.dll ; 0x453d62
    while call through u32[0x4b4cc4]() == 0     # MPSCanPlaySoundNow of Mpsound.dll; tested at the end of each pass; the first pass always runs; no time limit ; 0x453d68-0x453d70
    end
end
u32[0x4a75f4] = 1     # 0x4a75f4 movie opening, written, never read ; 0x453d72
if u32[0x47facc] == 0 or u32[0x48005c] != 0     # 0x47facc Video Playback On off, or 0x48005c main window minimized ; 0x453d7c-0x453d8c
    i32 result = 0     # refused; the window is kept             ; 0x453d8e
    go to done                                                   ; 0x453d90
end
SetWindowLongA 0x465a31(window, 4, 0)     # window long 4, the caption: none yet ; 0x453d95-0x453d9a
GameFilePathWithCdFolderBuild 0x440878(argument 3, address of local_0x88, 0x7e)     # builds the file path from the name (argument 3) in the 136-byte local_0x88, at most 126 characters: the CD path 0x4dd938 first when the name does not open as it is and 0x47fa94 is set ; 0x453d9f-0x453dab
u32 open_flags = 0x2400     # the SmackOpen flags ; 0x453db0
if preload != 0, open_flags = open_flags | 0x200     # never: preload is 0 ; 0x453db5-0x453db9
if movie == 0     # always                                        ; 0x453dbe-0x453dc0
    movie = call through u32[0x4a75dc](address of local_0x88, open_flags, -1)     # SmackOpen (path, flags, extra buffer -1); cdecl, the 3 arguments removed by add esp; 0 when the file is missing ; 0x453dc2-0x453dd5
end
if movie != 0                                                    ; 0x453dd7-0x453dd9
    i32 width = i32[movie + 4]     # the movie's width in pixels ; 0x453ddf
    i32 height = i32[movie + 8]     # local_0x8: the movie's height in pixels ; 0x453de2-0x453de5
    u32[0x4a7604] = 1     # 0x4a7604 movie scale                 ; 0x453de8
    SetWindowLongA 0x465a31(window, 0, movie)     # window long 0: the Smacker handle ; 0x453df2-0x453df6
    if argument 4 != 0     # a caption is given                  ; 0x453dfb-0x453dff
        SetWindowLongA 0x465a31(window, 4, 0x57e890)     # window long 4: the caption buffer 0x57e890 ; 0x453e01-0x453e09
        call 0x45f4c4(0x57e890, argument 4, 0xff)     # copies the caption, up to 255 characters, zero-filled; cdecl ; 0x453e0e-0x453e20
        u8[0x57e98f] = 0     # the buffer's 256th byte: the text always ends ; 0x453e23
        FontSelect 0x44fa8b(0)     # selects font slot 0 (bitmap font 0) ; 0x453e2a-0x453e2c
        TextWrapAtSpacesToWidth 0x44f726(0x57e890, (width - 25) / i32[0x4a7604])     # wraps the caption at spaces to that pixel width; signed, rounds toward zero; the scale is 1 here ; 0x453e31-0x453e41
        FontSelect 0x44fa8b(u32[0x4dd8fc])     # 0x4dd8fc screen font slot: selected again ; 0x453e46-0x453e4c
    end
    GetWindowRect 0x465a91(window, address of local_0x98)     # local_0x98 the window's rectangle: left local_0x98, top local_0x94, right local_0x90, bottom local_0x8c ; 0x453e51-0x453e59
    MapWindowPoints 0x465953(0, u32[0x4dd8c4], address of local_0x98, 2)     # screen to the client coordinates of the main window 0x4dd8c4 ; 0x453e5e-0x453e6f
    if argument 2 != 0 or (width < 150 (signed) and window != u32[0x4a75f8])     # a pop-up, or a small movie not in the advisor box window 0x4a75f8 ; 0x453e74-0x453e8c
        if i32[0x4dd8ec] > 1000 (signed) and width < 150 (signed) and window != u32[0x4a75f8]     # 0x4dd8ec screen width ; 0x453e92-0x453eac
            i32 scale = 2                                        ; 0x453eae
            if u32[0x47fadc] == 0, scale = scale - 1     # 0x47fadc Use Enlarged Talking Heads off: 1 ; 0x453eb3-0x453ebc
            u32[0x4a7604] = scale                                ; 0x453ebd
        end
        width = width * i32[0x4a7604]     # signed, lower 32 bits kept ; 0x453ec2
        height = lower32(height * i32[0x4a7604])     # signed 64-bit product, lower 32 bits kept ; 0x453ec9-0x453ed2
        if i32[local_0x98] != 0 or argument 2 != 0     # the window's left is not 0, or a pop-up ; 0x453ed5-0x453ee2
            i32 corner_x = i32[0x4dd8ec] - width - 12            ; 0x453ee4-0x453eeb
            i32 corner_y = i32[0x577f8c] + 12     # 0x577f8c toolbar height ; 0x453eee-0x453ef4
            if width > 180 (signed), corner_x = corner_x + 10    ; 0x453ef7-0x453eff
            if width != i32[local_0x90] - i32[local_0x98] or height != i32[local_0x8c] - i32[local_0x94]     # moved only when its size changes ; 0x453f02-0x453f21
                SetWindowPos 0x465a2b(window, 0, corner_x, corner_y, width, height, 0x104)     # 0x104: no z-order change, no copy of the old contents ; 0x453f23-0x453f31
            end
        end
    end
    if i32[local_0x98] == 0 and argument 2 == 0     # the window's left is 0 and not a pop-up: centered ; 0x453f36-0x453f43
        i32 center_x = (i32[0x4dd8ec] - width) / 2     # sar then adding the sign: rounds toward zero ; 0x453f45-0x453f50
        i32 center_y = (i32[0x4dd8f0] - height) / 2     # 0x4dd8f0 screen height; rounds toward zero ; 0x453f53-0x453f60
        SetWindowPos 0x465a2b(window, 0, center_x, center_y, width, height, 0x104) ; 0x453f63-0x453f71
    end
    if OffScreenPictureWindowSurfaceMake 0x421070(window, (height << 16) | width) != 0     # makes the window's off-screen picture and drawing surface at the scaled size (window longs 8 and 0xc) ; 0x453f76-0x453f87
        u32 surface = GetWindowLongA 0x465935(window, 0xc)     # window long 0xc: the drawing surface number ; 0x453f89-0x453f8c
        if surface != 0                                          ; 0x453f91-0x453f93
            u32 reversed = (edx & 0xffff0000) | 1     # mov dx, 1 sets only the low 16 bits; the upper 16 bits are what GetWindowLongA left in edx ; 0x453f95
            if i32[0x4dcd8c + surface * 0x1c] >= 0 (signed), reversed = reversed - 1     # 0x4dcd84 surface table, 28-byte records, + 8 the row step: below 0 for a bottom-up surface ; 0x453f99-0x453faa
            call through u32[0x4a75e0](movie, 0, 0, width, height, u32[0x4dcd84 + surface * 0x1c], reversed)     # SmackToBuffer (handle, left, top, pitch, height, the surface's bits, flags; 1 asks for the rows upside down); cdecl, 7 arguments removed by add esp ; 0x453fab-0x453fc9
            u32[0x4a7600] = 1     # 0x4a7600 palette-reload flag: the first frame step reloads the palette ; 0x453fcc-0x453fd6
        end
    else
        failed = 1     # no surface                              ; 0x453fd8-0x453fdf
    end
else
    failed = 1     # SmackOpen failed: the file is missing       ; 0x453fe1
end
if failed != 0                                                   ; 0x453fe8-0x453fec
    DestroyWindow 0x4659c5(window)     # its WM_DESTROY (0x453b46) closes the movie and frees the picture ; 0x453fee-0x453fef
    result = 0                                                   ; 0x453ff4-0x453ff6
else
    VideoMoviePaletteCopyAndRealize 0x45374c(movie)              ; 0x453ff8-0x453ff9
    u32[0x4a75f4] = 0                                            ; 0x453ffe-0x454000
    result = 1     # the movie is open                           ; 0x454005
end
done: return result     # in eax ; 0x45400a
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x45400a-0x454010
```
