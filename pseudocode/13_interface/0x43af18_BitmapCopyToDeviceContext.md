# 0x43af18 BitmapCopyToDeviceContext
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43af18 |
| Name | BitmapCopyToDeviceContext |
| Range | 0x43af18-0x43af60 72 sha256:f8937d98225956630b98ac2a94c87d235a62193bd57305336ebd8dc3dbe59bd4 |
| System | 13 |
| File | 13_interface/0x43af18_BitmapCopyToDeviceContext.md |
| Status | written |
| Build order | 0 |
| Tracker | 1261 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0x18; device_context:ptr@[ebp+8] (a Windows device context); bitmap:ptr@[ebp+0xc] (Windows bitmap handle); x:i32@[ebp+0x10] (left in the device context); y:i32@[ebp+0x14] (top in the device context); width:i32@[ebp+0x18]; height:i32@[ebp+0x1c] |
| Returns | none (eax holds what the last SelectObject returned) |
| Reads | 0x4dd8dc:ptr memory device context |
| Writes | the device context's pixels in the rectangle x, y, width, height |
| Random | none |
| Calls | 0x465b0f; 0x465af1 |
| Called by | 0x45da8e GlobalProductionDialogBuildingPictureDraw |
| Data | none |
| Tests |  |

## What it does

Copies a bitmap's width x height block from its (0, 0) to (x, y) of a device context, through the memory device context 0x4dd8dc, which gets its old bitmap back.

## How it is used

The building picture of Global Production, 80 x 60 at 0, 0 (0x45daf4).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x43af18-0x43af1b
ptr previous_bitmap = SelectObject 0x465b0f(u32[0x4dd8dc], argument 2)     # 0x4dd8dc memory device context; argument 2 bitmap ; 0x43af1c-0x43af2a
BitBlt 0x465af1(argument 1, argument 3, argument 4, argument 5, argument 6, u32[0x4dd8dc], 0, 0, 0xcc0020)     # device context, x, y, width, height; source at 0, 0; 0xcc0020 SRCCOPY ; 0x43af2c-0x43af4a
SelectObject 0x465b0f(u32[0x4dd8dc], previous_bitmap)        ; 0x43af4f-0x43af56
frame pop ebx; pop ebp; ret 0x18                             ; 0x43af5b-0x43af5d
```
