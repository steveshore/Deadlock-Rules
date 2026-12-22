# 0x439d6d ScreenSurfaceFree
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x439d6d |
| Name | ScreenSurfaceFree |
| Range | 0x439d6d-0x439df7 138 sha256:8dd6e405f1d285de84d2402e4711059d7aa4f7dad7d0fba0cf27dc354cbb4556 |
| System | 14 |
| File | 14_graphics/0x439d6d_ScreenSurfaceFree.md |
| Status | written |
| Build order | 2 |
| Tracker | 1239 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 4; surface:i32@[ebp+8] (surface number 0 to 9) |
| Returns | none |
| Reads | 0x4dcd9c:u32 surface record +0x18 device context (surface records of 28 bytes from 0x4dcd84, indexed by surface number); 0x4d2d80:i32 current surface number |
| Writes | 0x4dcd84-0x4dce9c:u8 surface records, 10 of 28 bytes (the given surface's 28 bytes cleared); 0x4d2d74:i32 current surface width; 0x4d2d78:i32 current surface height; 0x4d2d6c:ptr current surface pixels; 0x4d2d80:i32 current surface number; 0x4dce9c-0x4dceac:i32 drawing clip box left, top, right, bottom; 0x4d1e58:i32 column clip box left; 0x4d1e5c:i32 column clip box top; 0x4d1e60:i32 column clip box right; 0x4d1e64:i32 column clip box bottom (the last eight only when the surface is the current one) |
| Random | none |
| Calls | 0x439ce0 ScreenSurfaceBitmapAndDeviceContextFree; 0x45f34c |
| Called by | 0x421070 OffScreenPictureWindowSurfaceMake; 0x421115 OffScreenPictureWindowSurfaceFree; 0x439df7 ScreenSurfaceMake; 0x43a8e2 ScreenPictureCopyToDeviceContext |
| Data | none |
| Tests |  |

## What it does

When the surface has a device context, frees its bitmap and device context (0x439ce0) and clears its 28-byte record; when it is also the current surface, sets the current surface's width, height, pixels and number to 0 and clears the drawing clip box 0x4dce9c and the column clip box 0x4d1e58-0x4d1e64. A surface with no device context is left as it is.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                         ; 0x439d6d-0x439d70
i32 surface = argument 1                                        ; 0x439d71
if u32[0x4dcd9c + surface * 28] != 0     # 0x4dcd9c surface record +0x18 device context: the surface is made; surface * 28 as ((surface << 3) - surface) * 4 ; 0x439d74-0x439d83
{
    ScreenSurfaceBitmapAndDeviceContextFree 0x439ce0(surface)   ; 0x439d85-0x439d86
    call 0x45f34c(0x4dcd84 + surface * 0x1c, 0, 0x1c)     # memset: clear the 28-byte surface record (0x4dcd84 surface records) ; 0x439d8b-0x439d9e
    if surface == u32[0x4d2d80]     # 0x4d2d80 current surface number ; 0x439da1-0x439da7
    {
        u32[0x4d2d74] = 0     # current surface width ; 0x439da9-0x439dab
        u32[0x4d2d78] = 0     # current surface height ; 0x439db0-0x439db2
        u32[0x4d2d6c] = 0     # current surface pixels ; 0x439db7-0x439db9
        u32[0x4d2d80] = 0     # current surface number ; 0x439dbe-0x439dc0
        call 0x45f34c(0x4dce9c, 0, 0x10)     # memset: drawing clip box left, top, right, bottom (0x4dce9c-0x4dceac) to 0 ; 0x439dc5-0x439dd3
        u32[0x4d1e58] = 0     # column clip box left ; 0x439dd6-0x439dd8
        u32[0x4d1e5c] = 0     # column clip box top ; 0x439ddd-0x439ddf
        u32[0x4d1e60] = 0     # column clip box right ; 0x439de4-0x439de6
        u32[0x4d1e64] = 0     # column clip box bottom ; 0x439deb-0x439ded
    }
}
frame pop ebx; pop ebp; ret 4                                   ; 0x439df2-0x439df4
```
