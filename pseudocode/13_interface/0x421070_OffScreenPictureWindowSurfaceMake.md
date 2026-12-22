# 0x421070 OffScreenPictureWindowSurfaceMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x421070 |
| Name | OffScreenPictureWindowSurfaceMake |
| Range | 0x421070-0x421115 165 sha256:a4784158d2c64cb235993fa78cf82379edfe6697c8a6defd76d0a63513d23beb |
| System | 13 |
| File | 13_interface/0x421070_OffScreenPictureWindowSurfaceMake.md |
| Status | written |
| Build order | 4 |
| Tracker | 729 |
| Rules | UI U2 |
| Arguments | stdcall ret 8; window:ptr@[ebp+8]; size:u32@[ebp+0xc] (the WM_SIZE lParam: client width in the low 16 bits, height in the high 16 bits) |
| Returns | ptr@eax the new picture's device context; 0 when none was made |
| Reads | window long 8:ptr device context of the old picture, 0 none; window long 0xc:i32 its surface number |
| Writes | window long 8:ptr device context of the new picture; window long 0xc:i32 its surface number (both only when a picture was made); the surface records (through 0x439d6d and 0x439df7); the current surface becomes 1 (only when a picture was made) |
| Random | none |
| Calls | 0x465935; 0x439d6d ScreenSurfaceFree; 0x439fba ScreenSurfaceFreeNumberFind; 0x439df7 ScreenSurfaceMake; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x43a565 BoxFillByModeInClipBox; 0x465a31 |
| Called by | 0x4211f7 OffScreenPictureWindowProcedure; 0x4256bd MapAreaWindowSizeChanged; 0x44c31c ToolbarWindowSizeChanged; 0x453d2e VideoMovieOpen |
| Data | none |
| Tests |  |

## What it does

Remakes a window's off-screen picture for a new client size: frees the old one, makes a surface of the new width and height on a free surface number, fills it with color 0, makes surface 1 current and keeps the device context in window long 8 and the surface number in window long 0xc. It returns the device context, or 0 when the width or height is 0, no surface number is free or the surface cannot be made.

## How it is used

Called on WM_SIZE by the picture windows, the map area and the toolbar, and by VideoMovieOpen with the movie's scaled size.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi     # one local: height at [ebp - 4] ; 0x421070-0x421076
i32 surface_number = GetWindowLongA 0x465935(argument 1, 0xc)     # window long 0xc: the old surface number ; 0x421077-0x421081
ptr device_context = GetWindowLongA 0x465935(argument 1, 8)     # window long 8: the old picture's device context, 0 none ; 0x421083-0x42108d
i32 width = zx16(u16 argument 2)     # new client width      ; 0x42108f
i32 height = argument 2 >> 16 (unsigned)     # new client height, 0 to 65,535; the code's mask with 0xffff changes nothing ; 0x421093-0x4210a0
if device_context != 0                                       ; 0x4210a3-0x4210a5
    ScreenSurfaceFree 0x439d6d(surface_number)     # window longs 8 and 0xc are not cleared here ; 0x4210a7-0x4210a8
end
if width != 0 and height != 0                                ; 0x4210ad-0x4210b5
    surface_number = ScreenSurfaceFreeNumberFind 0x439fba()     # 1 to 9 ; 0x4210b7-0x4210bc
    if surface_number != -1     # -1: all nine are in use    ; 0x4210be-0x4210c1
        device_context = ScreenSurfaceMake 0x439df7(surface_number, width, height) ; 0x4210c3-0x4210cd
        if device_context != 0                               ; 0x4210cf-0x4210d1
            ScreenSurfaceSelectAsCurrent 0x439f66(surface_number) ; 0x4210d3-0x4210d4
            BoxFillByModeInClipBox 0x43a565(0, 0, width, height, 0, 1)     # mode 1, plain fill: the whole surface in color 0 ; 0x4210d9-0x4210e5
            ScreenSurfaceSelectAsCurrent 0x439f66(1)     # surface 1 current again, whatever was current before ; 0x4210ea-0x4210ec
            SetWindowLongA 0x465a31(argument 1, 8, device_context) ; 0x4210f1-0x4210f7
            SetWindowLongA 0x465a31(argument 1, 0xc, surface_number) ; 0x4210fc-0x421102
            return device_context     # jumps to the frame exit ; 0x421107-0x421109
        end
    end
end
return 0     # nothing made: after a free above, window longs 8 and 0xc still hold the freed picture's values ; 0x42110b
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8     ; 0x42110d-0x421112
```
