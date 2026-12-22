# 0x453b84 VideoWindowPaint
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x453b84 |
| Name | VideoWindowPaint |
| Range | 0x453b84-0x453c2e 170 sha256:e29801c06ca653ce8b87618a1c329a22ea1b5118529a09cf8c62bc88e3702ec5 |
| System | 15 |
| File | 15_sound_video/0x453b84_VideoWindowPaint.md |
| Status | written |
| Build order | 2 |
| Tracker | 1854 |
| Rules | UI U11 |
| Arguments | stdcall ret 4; window:ptr@[ebp+8] (the video window, class XenoVideo) |
| Returns | none |
| Reads | 0x47d924:u32 game palette handle; 0x47fca0:ptr WinGStretchBlt (WING32.DLL slot, stub 0x4409c9 when missing); 0x4d2d74:i32 current surface width; 0x4d2d78:i32 current surface height; 0x4a7604:i32 movie scale (1, or 2 for an enlarged talking head); local_0x44 PAINTSTRUCT (64 bytes); window long 8 (off-screen picture), window long 0xc (drawing surface number) |
| Writes | none |
| Random | none |
| Calls | 0x4659e9; 0x465935; 0x465b09; 0x465b21; 0x439f66 ScreenSurfaceSelectAsCurrent; indirect@0x453c03; 0x4659a1 |
| Called by | 0x453c2e VideoWindowProcedure |
| Data | none |
| Tests |  |

## What it does

Paints a video window (WM_PAINT): between BeginPaint and EndPaint, when the window has an off-screen picture (window long 8), selects and realizes the game palette 0x47d924, and when it also has a drawing surface (window long 0xc not 0), selects that surface and stretches the picture's top-left (surface width / scale) x (surface height / scale) over the surface's whole size at (0, 0) through WinGStretchBlt 0x47fca0, then selects surface 1 and the old palette again.

## How it is used

The WM_PAINT case of the video window procedure 0x453c2e (UI .160143), for both the movie window 0x4a75fc and the advisor box 0x4a75f8.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x44; push ebx; push esi; push edi ; 0x453b84-0x453b8c
ptr window = argument 1     # the video window being painted     ; 0x453b8d
ptr paint_context = BeginPaint 0x4659e9(window, address of local_0x44)     # local_0x44: the 64-byte PAINTSTRUCT ; 0x453b90-0x453b9a
ptr picture_context = GetWindowLongA 0x465935(window, 8)     # window long 8: the off-screen picture ; 0x453b9c-0x453ba4
if picture_context != 0                                          ; 0x453ba6-0x453ba8
    ptr old_palette = SelectPalette 0x465b09(paint_context, u32[0x47d924], 0)     # 0x47d924 game palette, in the foreground; old palette kept in local_0x4 ; 0x453baa-0x453bb8
    RealizePalette 0x465b21(paint_context)                       ; 0x453bbb-0x453bbc
    u32 surface = GetWindowLongA 0x465935(window, 0xc)     # window long 0xc: the drawing surface number ; 0x453bc1-0x453bc4
    if surface != 0                                              ; 0x453bc9-0x453bcb
        ScreenSurfaceSelectAsCurrent 0x439f66(surface)     # selects the surface: its width 0x4d2d74 and height 0x4d2d78 ; 0x453bcd-0x453bce
        i32 source_height = i32[0x4d2d78] / i32[0x4a7604]     # 0x4d2d78 surface height, 0x4a7604 movie scale; signed, rounds toward zero ; 0x453bd3-0x453bdf
        i32 source_width = i32[0x4d2d74] / i32[0x4a7604]     # 0x4d2d74 surface width; signed, rounds toward zero ; 0x453be0-0x453bec
        call through u32[0x47fca0](paint_context, 0, 0, i32[0x4d2d74], i32[0x4d2d78], picture_context, 0, 0, source_width, source_height)     # WinGStretchBlt: the picture's top-left width / scale x height / scale stretched over the whole surface size ; 0x453bed-0x453c03
        ScreenSurfaceSelectAsCurrent 0x439f66(1)     # selects surface 1 again ; 0x453c09-0x453c0b
    end
    SelectPalette 0x465b09(paint_context, old_palette, 0)        ; 0x453c10-0x453c16
end
EndPaint 0x4659a1(window, address of local_0x44)                 ; 0x453c1b-0x453c20
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x453c25-0x453c2b
```
