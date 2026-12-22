# 0x42ff18 PanelXenoCustomWindowPaint
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42ff18 |
| Name | PanelXenoCustomWindowPaint |
| Range | 0x42ff18-0x4300a3 395 sha256:827e48f4e8c78dd97e10feed3fde92efd49b135d77cc5c05ce736f5479b20c78 |
| System | 13 |
| File | 13_interface/0x42ff18_PanelXenoCustomWindowPaint.md |
| Status | written |
| Build order | 2 |
| Tracker | 1020 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 4; window:ptr@[ebp+8] (a panel window of the class XenoCustom) |
| Returns | none (eax is left as EndPaint's result) |
| Reads | 0x4dd8e0:u32 background tile bitmap (bitmap resource 2, 128 x 64) |
| Writes | the 64-byte local paint record (ebp-0x40); the local client rectangle (ebp-0x50: left, top, right, bottom) |
| Random | none |
| Calls | 0x4659e9; 0x465989; 0x465935; 0x43afac BoxFillWithTiledBitmap; 0x43ac05 PanelBevelDrawOnDeviceContext; 0x465b3f; 0x465b0f; 0x465b2d; 0x465b33; 0x4659a1 |
| Called by | 0x4300a3 PanelXenoCustomWindowProcedure |
| Data | dialogs.json#custom_classes |
| Tests |  |

## What it does

Paints a XenoCustom panel: tiles its client area with the background bitmap, then draws the frame chosen by the low four bits of the window style. 7 is an outline with 4-pixel cut corners, 8 a raised bevel with a sunken bevel 4 pixels inside, 9 a sunken bevel with a raised bevel 1 pixel inside; any other value draws no frame.

## How it is used

The only XenoCustom controls are the three style-9 panels of Select Your Race 9800, so frames 7 and 8 never appear.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x50; push ebx; push esi; push edi ; 0x42ff18-0x42ff20
# local_0x40 is the 64-byte paint record of BeginPaint
# local_0x50 is the client rectangle, four i32 called below left (local_0x50), top (local_0x4c), right (local_0x48) and bottom (local_0x44)
ptr window = argument 1                                      ; 0x42ff21
ptr device_context = BeginPaint 0x4659e9(window, address of local_0x40) ; 0x42ff24-0x42ff2e
GetClientRect 0x465989(window, address of local_0x50)        ; 0x42ff30-0x42ff35
i32 frame_kind = GetWindowLongA 0x465935(window, -16) & 0xf     # -16 (GWL_STYLE): the window style; its low four bits choose the frame ; 0x42ff3a-0x42ff44
BoxFillWithTiledBitmap 0x43afac(device_context, u32[0x4dd8e0] background_tile_bitmap, address of local_0x50, 128, 64)     # the tiled background ; 0x42ff47-0x42ff59
if frame_kind == 7     # an outline with cut corners         ; 0x42ff5e-0x42ff61
    ptr black_pen = GetStockObject 0x465b3f(7)     # 7 = BLACK_PEN ; 0x42ffc3-0x42ffc5
    ptr previous_pen = SelectObject 0x465b0f(device_context, black_pen) ; 0x42ffca-0x42ffd1
    MoveToEx 0x465b2d(device_context, left + 4, top, 0)      ; 0x42ffd3-0x42ffe0
    LineTo 0x465b33(device_context, right - 5, top)     # top edge, black ; 0x42ffe5-0x42fff0
    LineTo 0x465b33(device_context, right - 1, top + 4)     # top-right corner cut, black ; 0x42fff5-0x430002
    ptr white_pen = GetStockObject 0x465b3f(6)     # 6 = WHITE_PEN ; 0x430007-0x430009
    SelectObject 0x465b0f(device_context, white_pen)         ; 0x43000e-0x430010
    LineTo 0x465b33(device_context, right - 1, bottom - 5)     # right edge, white ; 0x430015-0x430022
    LineTo 0x465b33(device_context, right - 5, bottom - 1)     # bottom-right corner cut, white ; 0x430027-0x430034
    LineTo 0x465b33(device_context, left + 4, bottom - 1)     # bottom edge, white ; 0x430039-0x430046
    black_pen = GetStockObject 0x465b3f(7)     # 7 = BLACK_PEN ; 0x43004b-0x43004d
    SelectObject 0x465b0f(device_context, black_pen)         ; 0x430052-0x430054
    LineTo 0x465b33(device_context, left, bottom - 5)     # bottom-left corner cut, black ; 0x430059-0x430064
    LineTo 0x465b33(device_context, left, top + 4)     # left edge, black ; 0x430069-0x430074
    LineTo 0x465b33(device_context, left + 4, top)     # top-left corner cut, black ; 0x430079-0x430084
    SelectObject 0x465b0f(device_context, previous_pen)      ; 0x430089-0x43008b
else if frame_kind == 8     # a raised bevel with a sunken one inside ; 0x42ff63-0x42ff64
    PanelBevelDrawOnDeviceContext 0x43ac05(device_context, address of local_0x50, 0)     # 0 = raised ; 0x42ff96-0x42ff9d
    left = left + 4                                          ; 0x42ffa2
    right = right - 4                                        ; 0x42ffa6
    top = top + 4                                            ; 0x42ffaa
    bottom = bottom - 4                                      ; 0x42ffae
    PanelBevelDrawOnDeviceContext 0x43ac05(device_context, address of local_0x50, 1)     # 1 = sunken ; 0x42ffb2-0x42ffbe
else if frame_kind == 9     # a sunken bevel with a raised one inside; any other value draws no frame ; 0x42ff66-0x42ff67
    PanelBevelDrawOnDeviceContext 0x43ac05(device_context, address of local_0x50, 1)     # 1 = sunken ; 0x42ff6d-0x42ff74
    left = left + 1                                          ; 0x42ff79
    right = right - 1                                        ; 0x42ff7c
    top = top + 1                                            ; 0x42ff7f
    bottom = bottom - 1                                      ; 0x42ff82
    PanelBevelDrawOnDeviceContext 0x43ac05(device_context, address of local_0x50, 0)     # 0 = raised ; 0x42ff85-0x42ff91
end
EndPaint 0x4659a1(window, address of local_0x40)             ; 0x430090-0x430095
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x43009a-0x4300a0
```
