# 0x43ac05 PanelBevelDrawOnDeviceContext
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43ac05 |
| Name | PanelBevelDrawOnDeviceContext |
| Range | 0x43ac05-0x43acea 229 sha256:d663b419a0e9972222254caf0e790a00e606a05d9b7a5e0190d34c7c4468f66a |
| System | 13 |
| File | 13_interface/0x43ac05_PanelBevelDrawOnDeviceContext.md |
| Status | written |
| Build order | 1 |
| Tracker | 1258 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0xc; device_context:ptr@[ebp+8] (a Windows device context); rectangle:ptr@[ebp+0xc] (+0 left, +4 top, +8 right, +0xc bottom, i32 each; right and bottom are outside); sunken:u32@[ebp+0x10] (0 raised, any other value sunken) |
| Returns | none (eax holds the result of the pen's deletion) |
| Reads | rectangle + 0 left, + 4 top, + 8 right, + 0xc bottom (i32 each) |
| Writes | the device context's pixels and current pen position (left at the bottom-left pixel) |
| Random | none |
| Calls | 0x465b6f; 0x465b3f; 0x465b0f; 0x465b2d; 0x465b33; 0x4305b5 GraphicsObjectDelete |
| Called by | 0x42ff18 PanelXenoCustomWindowPaint; 0x43a79a PanelPercentBarDrawOnDeviceContext; 0x43acea PaintingDrawInOwnerDrawnControl; 0x43ade8 PanelPictureButtonDrawOnDeviceContext; 0x43b1e0 DialogBackgroundErase; 0x45da8e GlobalProductionDialogBuildingPictureDraw |
| Data | none |
| Tests |  |

## What it does

Draws a one-pixel bevel on the inner edge of a rectangle on a device context, with no fill: sunken has dark gray (75, 75, 75) left and top edges and white right and bottom ones, raised the reverse. The created gray pen is deleted and the old pen and brush are put back.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi     # locals: previous_brush [ebp-4], previous_pen [ebp-8], top_left_pen [ebp-0xc] ; 0x43ac05-0x43ac0d
ptr rectangle = argument 2     # + 0 left, + 4 top, + 8 right, + 0xc bottom (right and bottom are outside) ; 0x43ac0e
ptr device_context = argument 1                              ; 0x43ac11
if argument 3 != 0     # sunken                              ; 0x43ac14-0x43ac18
    ptr top_left_pen = CreatePen 0x465b6f(0, 0, 0x4b4b4b)     # PS_SOLID, width 0 (one pixel), dark gray (75, 75, 75) ; 0x43ac1a-0x43ac28
    ptr bottom_right_pen = GetStockObject 0x465b3f(6)     # 6 WHITE_PEN; then past the else branch ; 0x43ac2b-0x43ac34
else
    # raised
    top_left_pen = GetStockObject 0x465b3f(6)     # 6 WHITE_PEN ; 0x43ac36-0x43ac3d
    bottom_right_pen = CreatePen 0x465b6f(0, 0, 0x4b4b4b)     # PS_SOLID, dark gray (75, 75, 75) ; 0x43ac40-0x43ac4e
end
ptr previous_brush = SelectObject 0x465b0f(device_context, GetStockObject 0x465b3f(5))     # 5 NULL_BRUSH (hollow) ; 0x43ac50-0x43ac5e
ptr previous_pen = SelectObject 0x465b0f(device_context, top_left_pen) ; 0x43ac61-0x43ac6a
MoveToEx 0x465b2d(device_context, i32[rectangle + 0], i32[rectangle + 0xc] - 1, 0)     # bottom-left pixel; the old position is not asked for ; 0x43ac6d-0x43ac77
# LineTo leaves out its end pixel, so the bottom-left pixel is in the first pen and the top-right one in the second
LineTo 0x465b33(device_context, i32[rectangle + 0], i32[rectangle + 4])     # left edge, upward ; 0x43ac7c-0x43ac82
LineTo 0x465b33(device_context, i32[rectangle + 8] - 1, i32[rectangle + 4])     # top edge ; 0x43ac87-0x43ac90
SelectObject 0x465b0f(device_context, bottom_right_pen)      ; 0x43ac95-0x43ac97
LineTo 0x465b33(device_context, i32[rectangle + 8] - 1, i32[rectangle + 0xc] - 1)     # right edge, downward ; 0x43ac9c-0x43aca7
LineTo 0x465b33(device_context, i32[rectangle + 0], i32[rectangle + 0xc] - 1)     # bottom edge, leftward ; 0x43acac-0x43acb4
SelectObject 0x465b0f(device_context, previous_brush)        ; 0x43acb9-0x43acbd
SelectObject 0x465b0f(device_context, previous_pen)          ; 0x43acc2-0x43acc6
# only the created gray pen is deleted
if argument 3 != 0                                           ; 0x43accb-0x43accf
    GraphicsObjectDelete 0x4305b5(top_left_pen)     # then past the else branch ; 0x43acd1-0x43acd9
else
    GraphicsObjectDelete 0x4305b5(bottom_right_pen)          ; 0x43acdb-0x43acdc
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x43ace1-0x43ace7
```
