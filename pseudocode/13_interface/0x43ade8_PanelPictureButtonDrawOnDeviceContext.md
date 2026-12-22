# 0x43ade8 PanelPictureButtonDrawOnDeviceContext
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43ade8 |
| Name | PanelPictureButtonDrawOnDeviceContext |
| Range | 0x43ade8-0x43af18 304 sha256:44d9ac65a1fc7839d10a10e81d08f16fa9cfd82fd0dafdea02145b973beab9d0 |
| System | 13 |
| File | 13_interface/0x43ade8_PanelPictureButtonDrawOnDeviceContext.md |
| Status | written |
| Build order | 5 |
| Tracker | 1260 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x10; draw_item:ptr@[ebp+8] (Windows draw-item record: +0x10 state, +0x18 device context, +0x1c item rectangle); pixels:ptr@[ebp+0xc] (picture, one palette index a byte; 0 for none); picture_width:i32@[ebp+0x10] (changed in place); picture_height:i32@[ebp+0x14] (changed in place) |
| Returns | none (eax holds what the last SelectObject returned) |
| Reads | draw_item + 0x10 (u32 state, bit 0 selected), + 0x18 (ptr device context), + 0x1c to + 0x28 (i32 left, top, right, bottom) |
| Writes | draw_item + 0x1c and + 0x20 (each 1 more), + 0x24 and + 0x28 (each 1 less); the device context's pixels |
| Random | none |
| Calls | 0x465b3f; 0x465b0f; 0x465b1b; 0x43a8e2 ScreenPictureCopyToDeviceContext; 0x43ac05 PanelBevelDrawOnDeviceContext |
| Called by | 0x426f31 SkirineenResourceTradeAmountDialogDrawItem; 0x456cae BuildingProductionDialogDrawItem |
| Data | none |
| Tests |  |

## What it does

Draws an owner-drawn picture button: the item rectangle light gray with a black outline, the picture centered with at least 2 pixels of margin (0x43a8e2), and a bevel 1 pixel in, sunken while the item is selected (pressed). The copied width is at most the item's width less 4; the copied height is the smaller of that copied width and the item's height less 4, not of the picture's height.

## How it is used

The amount arrows 53 (picture 0x4844ac) and 63 (0x4844bc) of Trading Materials 13050 (0x426f31) and the minus buttons 53-57 (0x4844ac) and plus buttons 63-67 (0x4844bc) of Building Production 12500/12600 (0x456cae).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x20; push ebx; push esi; push edi     # eight locals ; 0x43ade8-0x43adf0
ptr draw_item = argument 1     # draw-item record: + 0x10 state (bit 0 selected), + 0x18 device context, + 0x1c item rectangle (left, top, right, bottom) ; 0x43adf1
ptr device_context = u32[draw_item + 0x18]                   ; 0x43adf4
i32 left = i32[draw_item + 0x1c]                             ; 0x43adf7
i32 top = i32[draw_item + 0x20]                              ; 0x43adfa-0x43adfd
i32 right = i32[draw_item + 0x24]                            ; 0x43ae00-0x43ae03
i32 bottom = i32[draw_item + 0x28]                           ; 0x43ae06-0x43ae09
ptr previous_brush = SelectObject 0x465b0f(device_context, GetStockObject 0x465b3f(1))     # 1 LTGRAY_BRUSH ; 0x43ae0c-0x43ae1a
ptr previous_pen = SelectObject 0x465b0f(device_context, GetStockObject 0x465b3f(7))     # 7 BLACK_PEN ; 0x43ae1d-0x43ae2b
Rectangle 0x465b1b(device_context, left, top, right, bottom)     # light gray with a black outline ; 0x43ae2e-0x43ae39
# argument 3 is picture_width and argument 4 picture_height (both changed in place)
if argument 2 != 0     # argument 2 picture pixels, 0 for none ; 0x43ae3e-0x43ae42
    i32 item_width = right - left                            ; 0x43ae48-0x43ae4b
    i32 item_height = bottom - top                           ; 0x43ae4d-0x43ae50
    i32 left_margin = (item_width - picture_width) / 2     # signed, rounds toward zero ; 0x43ae53-0x43ae5c
    i32 top_margin = (item_height - picture_height) / 2     # signed, rounds toward zero ; 0x43ae5f-0x43ae6b
    if left_margin < 2 (signed), left_margin = 2             ; 0x43ae6e-0x43ae73
    if top_margin < 2 (signed), top_margin = 2               ; 0x43ae78-0x43ae7e
    picture_width = the smaller of picture_width and item_width - 4 (signed)     # this is also the row length of the copy, so a picture cut in width would show skewed ; 0x43ae85-0x43ae9d
    picture_height = the smaller of picture_width and item_height - 4 (signed)     # from picture_width as just set, not from the height given ; 0x43aea0-0x43aeb8
    i32[draw_item + 0x1c] = i32[draw_item + 0x1c] + left_margin ; 0x43aebb
    i32[draw_item + 0x20] = i32[draw_item + 0x20] + top_margin ; 0x43aebe-0x43aec1
    ScreenPictureCopyToDeviceContext 0x43a8e2(device_context, draw_item + 0x1c, argument 2, picture_width, picture_height)     # at the moved top-left; opaque ; 0x43aec4-0x43aed2
    i32[draw_item + 0x1c] = i32[draw_item + 0x1c] - left_margin     # put back ; 0x43aed7
    i32[draw_item + 0x20] = i32[draw_item + 0x20] - top_margin ; 0x43aeda-0x43aedd
end
# the record's item rectangle is made one pixel smaller on each side and stays so
i32[draw_item + 0x20] = i32[draw_item + 0x20] + 1            ; 0x43aee0
i32[draw_item + 0x1c] = i32[draw_item + 0x1c] + 1            ; 0x43aee3
i32[draw_item + 0x24] = i32[draw_item + 0x24] - 1            ; 0x43aee6
i32[draw_item + 0x28] = i32[draw_item + 0x28] - 1            ; 0x43aee9
PanelBevelDrawOnDeviceContext 0x43ac05(device_context, draw_item + 0x1c, u32[draw_item + 0x10] & 1)     # sunken while selected (pressed), else raised ; 0x43aeec-0x43aef8
SelectObject 0x465b0f(device_context, previous_pen)          ; 0x43aefd-0x43af01
SelectObject 0x465b0f(device_context, previous_brush)        ; 0x43af06-0x43af0a
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x43af0f-0x43af15
```
