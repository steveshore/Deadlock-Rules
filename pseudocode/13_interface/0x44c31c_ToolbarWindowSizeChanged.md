# 0x44c31c ToolbarWindowSizeChanged
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c31c |
| Name | ToolbarWindowSizeChanged |
| Range | 0x44c31c-0x44c357 59 sha256:c7531ff930cb82d65e634ed109414a95c79fb366cdfa0641853e67b748aa1aa7 |
| System | 13 |
| File | 13_interface/0x44c31c_ToolbarWindowSizeChanged.md |
| Status | written |
| Build order | 5 |
| Tracker | 1675 |
| Rules | UI U2 |
| Arguments | stdcall ret 8; window:ptr@[ebp+8] (the toolbar window); size:u32@[ebp+0xc] (WM_SIZE long parameter: client width in the lower 16 bits, height in the upper 16 bits) |
| Returns | none |
| Reads | none |
| Writes | 0x4dd8c8:ptr toolbar window handle; 0x577f98:u32 toolbar client width (right of the rectangle 0x577f90); 0x577f9c:u32 toolbar client height (bottom of that rectangle) |
| Random | none |
| Calls | 0x421070 OffScreenPictureWindowSurfaceMake; 0x44bf9e ToolbarLayoutAndDraw |
| Called by | 0x44c61f ToolbarWindowProcedure |
| Data | none |
| Tests |  |

## What it does

The toolbar window's WM_SIZE step: makes an off-screen picture the size of the client area (0x421070), keeps the window handle and the client width and height, and lays out and draws the toolbar again.

## How it is used

Run by the toolbar procedure 0x44c61f also while the program is busy.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x44c31c-0x44c320
u32 size = argument 2     # WM_SIZE long parameter: the new client width in the lower 16 bits, the height in the upper 16 bits ; 0x44c321
ptr window = argument 1                                          ; 0x44c324
OffScreenPictureWindowSurfaceMake 0x421070(window, size)     # a new off-screen picture of the client area's size ; 0x44c327-0x44c329
u32[0x4dd8c8] = window     # toolbar window handle               ; 0x44c32e
u32[0x577f98] = zx16(trunc16(size))     # client width: right of the toolbar client rectangle 0x577f90 ; 0x44c334-0x44c337
u32[0x577f9c] = size >> 16 (unsigned)     # client height: bottom of that rectangle ; 0x44c33c-0x44c347
ToolbarLayoutAndDraw 0x44bf9e()                                  ; 0x44c34c
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x44c351-0x44c354
```
