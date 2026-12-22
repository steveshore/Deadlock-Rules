# 0x43a8e2 ScreenPictureCopyToDeviceContext
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43a8e2 |
| Name | ScreenPictureCopyToDeviceContext |
| Range | 0x43a8e2-0x43a978 150 sha256:12acc7124e3f1a1f4132550c74e9fa368db0f4db4623f2b0276a89832b7813df |
| System | 14 |
| File | 14_graphics/0x43a8e2_ScreenPictureCopyToDeviceContext.md |
| Status | written |
| Build order | 4 |
| Tracker | 1256 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0x14; device_context:ptr@[ebp+8] (a Windows device context); point:ptr@[ebp+0xc] (+0 i32 x, +4 i32 y in the device context; callers pass a rectangle, its left and top); pixels:ptr@[ebp+0x10] (picture, one palette index a byte, rows of width bytes); width:i32@[ebp+0x14]; height:i32@[ebp+0x18] |
| Returns | none (eax is left as 0x439f66 returned it) |
| Reads | 0x47d924:ptr game palette handle; 0x47fc9c:ptr WinGBitBlt entry point (the stub 0x4409c9 when WING32.DLL or the entry is missing); point + 0:i32 x; point + 4:i32 y; the picture pixels (through 0x43a60f) |
| Writes | the device context's pixels in the rectangle x, y, width, height (WinGBitBlt); a temporary surface (made by 0x439df7, freed by 0x439d6d); the current surface becomes 1 (0x439f66) |
| Random | none |
| Calls | 0x439fba ScreenSurfaceFreeNumberFind; 0x439df7 ScreenSurfaceMake; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x43a60f ScreenPictureCopyInClipped; 0x465b09; 0x465b21; indirect@0x43a94c; 0x465b51; 0x439d6d ScreenSurfaceFree |
| Called by | 0x43a978 PanelPictureListItemDrawOnDeviceContext; 0x43acea PaintingDrawInOwnerDrawnControl; 0x43ade8 PanelPictureButtonDrawOnDeviceContext |
| Data | none |
| Tests |  |

## What it does

Puts a picture into a Windows device context: it makes a temporary surface of the picture's size on the first free surface number (0x439fba, then 0x439df7), copies the picture in opaque (mode 1), selects and realizes the game palette in the device context, WinGBitBlt's the surface to x, y of the device context, flushes GDI, puts the device context's previous palette back as background palette, frees the surface and makes surface 1 current.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi     # two locals: the surface's device context, the device context's previous palette ; 0x43a8e2-0x43a8ea
i32 width = argument 4                                           ; 0x43a8eb
ptr device_context = argument 1     # the Windows device context to draw into ; 0x43a8ee
i32 surface = ScreenSurfaceFreeNumberFind 0x439fba()     # 1 to 9, or -1 when every surface is in use (not checked) ; 0x43a8f1-0x43a8f6
ptr surface_device_context = ScreenSurfaceMake 0x439df7(surface, width, argument 5)     # argument 5 height; its device context (0 on a failure, not checked) ; 0x43a8f8-0x43a902
ScreenSurfaceSelectAsCurrent 0x439f66(surface)     # makes the surface current ; 0x43a905-0x43a906
ScreenPictureCopyInClipped 0x43a60f(argument 3, 0, 0, width, argument 5, width, 1)     # argument 3 pixels; at 0, 0, width x height, row length width, mode 1 opaque ; 0x43a90b-0x43a919
ptr previous_palette = SelectPalette 0x465b09(device_context, u32[0x47d924], 0)     # 0x47d924 game palette handle, as foreground palette ; 0x43a91e-0x43a92c
RealizePalette 0x465b21(device_context)                          ; 0x43a92f-0x43a930
ptr point = argument 2     # +0 x (left), +4 y (top) where the picture goes in the device context (callers pass a rectangle) ; 0x43a940, 0x43a946
# WinGBitBlt through the pointer 0x47fc9c (the stub 0x4409c9 when WING32.DLL or the entry is missing)
call through u32[0x47fc9c](device_context, i32[point + 0], i32[point + 4], width, argument 5, surface_device_context, 0, 0)     # WinGBitBlt(destination device context, x, y, width, height, source device context, source x 0, source y 0) ; 0x43a935-0x43a93f, 0x43a943, 0x43a949-0x43a94c
GdiFlush 0x465b51()                                              ; 0x43a952
SelectPalette 0x465b09(device_context, previous_palette, 1)     # the device context's previous palette back, as background palette ; 0x43a957-0x43a95d
ScreenSurfaceFree 0x439d6d(surface)                              ; 0x43a962-0x43a963
ScreenSurfaceSelectAsCurrent 0x439f66(1)     # surface 1 current again ; 0x43a968-0x43a96a
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0x14     # eax is left as 0x439f66 returned it ; 0x43a96f-0x43a975
```
