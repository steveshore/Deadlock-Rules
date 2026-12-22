# 0x45374c VideoMoviePaletteCopyAndRealize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45374c |
| Name | VideoMoviePaletteCopyAndRealize |
| Range | 0x45374c-0x4537db 143 sha256:f36b1a590e65bf98c84f6228e606c44440f2ba0d85d3d85f7214fd446d71f636 |
| System | 15 |
| File | 15_sound_video/0x45374c_VideoMoviePaletteCopyAndRealize.md |
| Status | written |
| Build order | 3 |
| Tracker | 1848 |
| Rules | UI U11 |
| Arguments | stdcall ret 4; smack:ptr@[ebp+8] (the movie's Smacker handle) |
| Returns | none |
| Reads | 0x4a7608:i32 first movie palette entry (80 in the file; set by 0x45424f); 0x4a760c:i32 movie palette entry count (64 in the file); 0x57e990:u32 video device context; smack+0x6c:u8 the movie's palette, 256 red, green, blue triples of 6 bits |
| Writes | 0x4afbf0:u8 live palette table, 4-byte entries blue, green, red (entries first to first + count - 1); 0x57e990:u32 video device context (GetDC of the active window); 0x4a7600:u32 palette-reload flag = 0; smack+0x68:u32 the movie's palette-changed flag = 0 |
| Random | none |
| Calls | 0x46598f; 0x46597d; 0x439bac PaletteRebuildAndRealizeInDeviceContext; 0x465a7f |
| Called by | 0x4539a6 VideoFrameStepAndMovieEnd; 0x453d2e VideoMovieOpen |
| Data | none |
| Tests |  |

## What it does

Copies the movie palette entries first (0x4a7608) to first + count (0x4a760c) - 1 from the Smacker handle's palette (+0x6c) into the live palette table 0x4afbf0, each 6-bit component x 4 (low 8 bits kept), then rebuilds and realizes the game palette (0x439bac) in the device context of the active window (GetDC; of the whole screen when no window is active) and releases it, and clears the reload flag 0x4a7600 and the movie's palette-changed flag (+0x68).

## How it is used

Called by the frame step 0x4539a6 (at 0x4539c7) when 0x4a7600 or the movie's palette-changed flag is set, and by the movie start 0x453d2e (at 0x453ff9) once the movie is open; UI .160143.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x45374c-0x453750
ptr smack = argument 1     # the movie's Smacker handle          ; 0x453751
ptr color_table = 0x4afbf0     # 0x4afbf0 live palette table: 256 four-byte entries (blue, green, red, unused) ; 0x453754
ptr movie_palette = smack + 0x6c     # the movie's palette: 256 three-byte entries (red, green, blue), 6 bits each ; 0x453759
i32 entry = i32[0x4a7608]     # 0x4a7608 first movie palette entry; to the loop test ; 0x45375c-0x453761
while entry < i32[0x4a7608] + i32[0x4a760c] (signed)     # 0x4a760c movie palette entry count ; 0x45378c-0x45379a
    u8[color_table + entry * 4 + 2] = trunc8(zx8(u8[movie_palette + entry * 3]) * 4)     # red; the low 8 bits kept ; 0x453763-0x45376c
    u8[color_table + entry * 4 + 1] = trunc8(zx8(u8[movie_palette + entry * 3 + 1]) * 4)     # green ; 0x453770-0x45377a
    u8[color_table + entry * 4] = trunc8(zx8(u8[movie_palette + entry * 3 + 2]) * 4)     # blue ; 0x45377e-0x453788
    entry = entry + 1                                            ; 0x45378b
end
ptr active_window = GetActiveWindow 0x46598f()                   ; 0x45379c-0x4537a1
u32[0x57e990] = GetDC 0x46597d(active_window)     # 0x57e990 video device context (GetDC of 0 gives the screen's) ; 0x4537a3-0x4537a9
if u32[0x57e990] != 0                                            ; 0x4537ae-0x4537b0
    PaletteRebuildAndRealizeInDeviceContext 0x439bac(u32[0x57e990])     # makes the game palette again from the table and realizes it in the context ; 0x4537b2-0x4537b8
    ReleaseDC 0x465a7f(active_window, u32[0x57e990])             ; 0x4537bd-0x4537c4
end
u32[0x4a7600] = 0     # 0x4a7600 palette-reload flag (set by WM_ACTIVATE of a video window) ; 0x4537c9-0x4537cb
u32[smack + 0x68] = 0     # the movie's own palette-changed flag ; 0x4537d0-0x4537d2
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x4537d5-0x4537d8
```
