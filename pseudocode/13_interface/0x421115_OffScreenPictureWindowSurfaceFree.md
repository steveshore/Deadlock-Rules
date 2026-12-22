# 0x421115 OffScreenPictureWindowSurfaceFree
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x421115 |
| Name | OffScreenPictureWindowSurfaceFree |
| Range | 0x421115-0x421153 62 sha256:446f36b55f3b87b29acafd64f29cd7d968ac3b8be55c1231943ebdf46023db2f |
| System | 13 |
| File | 13_interface/0x421115_OffScreenPictureWindowSurfaceFree.md |
| Status | written |
| Build order | 3 |
| Tracker | 730 |
| Rules | UI U2 |
| Arguments | stdcall ret 4; window:ptr@[ebp+8] |
| Returns | none |
| Reads | window long 8:ptr device context of the off-screen picture, 0 none; window long 0xc:i32 its surface number |
| Writes | window long 8 and window long 0xc (set to 0); the surface record (through 0x439d6d) |
| Random | none |
| Calls | 0x465935; 0x439d6d ScreenSurfaceFree; 0x465a31 |
| Called by | 0x4211f7 OffScreenPictureWindowProcedure; 0x4256a3 MapAreaWindowDestroy; 0x44c357 ToolbarWindowDestroy; 0x453b46 VideoWindowDestroy |
| Data | none |
| Tests |  |

## What it does

Frees a window's off-screen picture when it has one (window long 8 not 0): frees the surface whose number is in window long 0xc (0x439d6d) and sets both window longs to 0.

## How it is used

The WM_DESTROY step of the picture windows, the map area, the toolbar and the video window.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x421115-0x421119
ptr window = argument 1                                      ; 0x42111a
ptr device_context = GetWindowLongA 0x465935(window, 8)     # window long 8: the picture's device context, 0 none ; 0x42111d-0x421125
i32 surface_number = GetWindowLongA 0x465935(window, 0xc)     # window long 0xc ; 0x421127-0x42112a
if device_context != 0                                       ; 0x42112f-0x421131
    ScreenSurfaceFree 0x439d6d(surface_number)               ; 0x421133-0x421134
    SetWindowLongA 0x465a31(window, 0xc, 0)                  ; 0x421139-0x42113e
    SetWindowLongA 0x465a31(window, 8, 0)                    ; 0x421143-0x421148
end
frame pop esi; pop ebx; pop ebp; ret 4                       ; 0x42114d-0x421150
```
