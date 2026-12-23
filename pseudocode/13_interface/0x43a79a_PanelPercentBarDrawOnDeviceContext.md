# 0x43a79a PanelPercentBarDrawOnDeviceContext
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43a79a |
| Name | PanelPercentBarDrawOnDeviceContext |
| Range | 0x43a79a-0x43a8e2 328 sha256:795726529b6129f20645fbe2d185352a90b3a9306876491df01a7f9ff15c8d0d |
| System | 13 |
| File | 13_interface/0x43a79a_PanelPercentBarDrawOnDeviceContext.md |
| Status | written |
| Build order | 2 |
| Tracker | 1255 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x14; device_context:ptr@[ebp+8] (a Windows device context); rectangle:ptr@[ebp+0xc] (+0 left, +4 top, +8 right, +0xc bottom, i32 each; changed); color:u32@[ebp+0x10] (Windows color 0x00BBGGRR of the filled part); percent:i32@[ebp+0x14] (filled share, 0 to 100; not checked); text:ptr@[ebp+0x18] (zero-ended label; 0 skips the white text only) |
| Returns | none (eax holds what the last DrawTextA returned) |
| Reads | rectangle + 0 left, + 4 top, + 8 right, + 0xc bottom (i32 each) |
| Writes | rectangle + 0 and + 4 (each 2 more), + 8 and + 0xc (each 2 less); the device context's pixels, clip region (the right part's region stays selected), background mode (transparent) and text color (black) |
| Random | none |
| Calls | 0x43ac05 PanelBevelDrawOnDeviceContext; 0x465b03; 0x465b69; 0x465b15; 0x4305b5 GraphicsObjectDelete; 0x465b63; 0x465b0f; 0x465b27; 0x465afd; 0x465a19; 0x465b3f |
| Called by | 0x410074 DownloadingSaveGameDialogProcedure; 0x456b03 BuildingProductionDialogBarWindowProcedure; 0x457b5c WorldBuildingProgressDialogProcedure; 0x45d30b PersonalSettingsDialogVolumeReadoutWindowProcedure; 0x45d7d8 GlobalProductionDialogBarPaint; 0x45e926 WorldCreationSliderPaint |
| Data | none |
| Tests |  |

## What it does

Draws a percent bar on a device context: two sunken one-pixel bevels inside the rectangle, then the inside filled in the given color up to the percent and light gray beyond, with the centered one-line text white over the filled part and black over the rest. Two pixel columns between the two parts are not painted, except at 100 percent, where the light gray part runs backward over them.

## How it is used

Every caller passes a rectangle that starts at 0, 0 (a client or draw-item rectangle), which the fixed fill start of 2, 2 needs.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi     # one local: filled_width [ebp-4] ; 0x43a79a-0x43a7a0
ptr rectangle = argument 2     # + 0 left, + 4 top, + 8 right, + 0xc bottom; every caller's starts at 0, 0 ; 0x43a7a1
ptr device_context = argument 1                              ; 0x43a7a4
i32 filled_width = ((i32[rectangle + 8] - 2) * argument 4) / 100     # argument 4 percent; right as given, before the bevels; signed product, lower 32 bits kept, then signed division rounded toward zero ; 0x43a7a7-0x43a7b8
PanelBevelDrawOnDeviceContext 0x43ac05(device_context, rectangle, 1)     # 1 sunken; outer ring ; 0x43a7bb-0x43a7bf
# the caller's rectangle is made one pixel smaller on each side
i32[rectangle + 0] = i32[rectangle + 0] + 1                  ; 0x43a7c4
i32[rectangle + 8] = i32[rectangle + 8] - 1                  ; 0x43a7c6
i32[rectangle + 4] = i32[rectangle + 4] + 1                  ; 0x43a7c9
i32[rectangle + 0xc] = i32[rectangle + 0xc] - 1              ; 0x43a7cc
PanelBevelDrawOnDeviceContext 0x43ac05(device_context, rectangle, 1)     # inner ring ; 0x43a7cf-0x43a7d3
i32[rectangle + 0] = i32[rectangle + 0] + 1                  ; 0x43a7d8
i32[rectangle + 8] = i32[rectangle + 8] - 1                  ; 0x43a7da
i32[rectangle + 4] = i32[rectangle + 4] + 1                  ; 0x43a7dd
i32[rectangle + 0xc] = i32[rectangle + 0xc] - 1              ; 0x43a7e0
# the rectangle keeps these changes: right and bottom below are the given ones less 2
SetBkMode 0x465b03(device_context, 1)     # 1 TRANSPARENT: the text leaves its background ; 0x43a7e3-0x43a7e6
# the filled part; the clip region is set before the fill, so fill and white text both reach only columns 2 to filled_width - 1
ptr region = CreateRectRgn 0x465b69(2, 2, filled_width, i32[rectangle + 0xc])     # left, top, right, bottom; right and bottom are outside ; 0x43a7eb-0x43a7fa
SelectClipRgn 0x465b15(device_context, region)               ; 0x43a7fc-0x43a7fe
GraphicsObjectDelete 0x4305b5(region)                        ; 0x43a803-0x43a804
ptr brush = CreateSolidBrush 0x465b63(argument 3)     # argument 3 color, 0x00BBGGRR ; 0x43a809-0x43a811
ptr previous_brush = SelectObject 0x465b0f(device_context, brush) ; 0x43a813-0x43a81a
PatBlt 0x465b27(device_context, 2, 2, filled_width, i32[rectangle + 0xc] - 2, 0xf00021)     # x, y, width, height; 0xf00021 PATCOPY: columns 2 to filled_width + 1, of which the clip region lets through only those up to filled_width - 1 ; 0x43a81c-0x43a830
brush = SelectObject 0x465b0f(device_context, previous_brush)     # the old brush back; returns the colored brush ; 0x43a835-0x43a83c
GraphicsObjectDelete 0x4305b5(brush)                         ; 0x43a83e-0x43a83f
if argument 5 != 0     # argument 5 text, 0 for none         ; 0x43a844-0x43a848
    SetTextColor 0x465afd(device_context, 0xffffff)     # white ; 0x43a84a-0x43a850
    DrawTextA 0x465a19(device_context, argument 5, -1, rectangle, 0x25)     # -1 zero-ended text; 0x25 = DT_CENTER 1 + DT_VCENTER 4 + DT_SINGLELINE 0x20 ; 0x43a855-0x43a85e
end
# the rest; columns filled_width and filled_width + 1 lie in neither clip region and keep what was there (at 100 percent the region runs backward and they are painted)
region = CreateRectRgn 0x465b69(filled_width + 2, 2, i32[rectangle + 8], i32[rectangle + 0xc])     # at 100 percent the left side passed is 2 more than the right side ; 0x43a863-0x43a877
SelectClipRgn 0x465b15(device_context, region)     # stays selected at the return ; 0x43a879-0x43a87b
GraphicsObjectDelete 0x4305b5(region)                        ; 0x43a880-0x43a881
previous_brush = SelectObject 0x465b0f(device_context, GetStockObject 0x465b3f(1))     # 1 LTGRAY_BRUSH ; 0x43a886-0x43a894
PatBlt 0x465b27(device_context, filled_width + 2, 2, i32[rectangle + 8] - (filled_width + 2), i32[rectangle + 0xc] - 2, 0xf00021)     # PATCOPY; at 100 percent the width passed is -2 ; 0x43a896-0x43a8b8
SelectObject 0x465b0f(device_context, previous_brush)        ; 0x43a8bd-0x43a8bf
SetTextColor 0x465afd(device_context, 0)     # black         ; 0x43a8c4-0x43a8c7
DrawTextA 0x465a19(device_context, argument 5, -1, rectangle, 0x25)     # the same text at the same place; called without the test for 0 made above ; 0x43a8cc-0x43a8d5
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 0x14  ; 0x43a8da-0x43a8df
```
