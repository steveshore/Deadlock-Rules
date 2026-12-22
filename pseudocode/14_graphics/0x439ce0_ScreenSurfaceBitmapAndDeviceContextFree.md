# 0x439ce0 ScreenSurfaceBitmapAndDeviceContextFree
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x439ce0 |
| Name | ScreenSurfaceBitmapAndDeviceContextFree |
| Range | 0x439ce0-0x439d1e 62 sha256:0995041a62f275c19d415069c2ed63a8a764deccaa6ef05c3b91ad86c3d8f6e1 |
| System | 14 |
| File | 14_graphics/0x439ce0_ScreenSurfaceBitmapAndDeviceContextFree.md |
| Status | written |
| Build order | 1 |
| Tracker | 1237 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 4; surface:i32@[ebp+8] (surface number 0 to 9) |
| Returns | none (eax is left as the surface number when the surface has no device context, else as DeleteDC's result; 0x439d6d does not use it) |
| Reads | 0x4dcd9c:u32 surface record +0x18 device context (surface records of 28 bytes from 0x4dcd84, indexed by surface number); 0x4dcd98:u32 surface record +0x14 the device context's previous bitmap (indexed by surface number) |
| Writes | none (the surface's WinG bitmap and device context are deleted; the record is not changed) |
| Random | none |
| Calls | 0x465b0f; 0x4305b5 GraphicsObjectDelete; 0x465b5d |
| Called by | 0x439d6d ScreenSurfaceFree |
| Data | none |
| Tests |  |

## What it does

When the surface has a device context (record + 0x18 not 0), selects the device context's previous bitmap (record + 0x14) back, deletes the surface's own bitmap that this returns (0x4305b5) and deletes the device context; otherwise does nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                         ; 0x439ce0-0x439ce3
i32 surface = argument 1                                        ; 0x439ce4
ptr device_context = u32[0x4dcd9c + surface * 28]     # 0x4dcd9c surface record +0x18 device context; surface * 28 as ((surface << 3) - surface) * 4 ; 0x439ce7-0x439cee
if device_context != 0                                          ; 0x439cf5-0x439cf7
{
    ptr own_bitmap = SelectObject 0x465b0f(device_context, u32[0x4dcd98 + surface * 28])     # 0x4dcd98 surface record +0x14 the device context's previous bitmap, put back; returns the surface's own bitmap ; 0x439cf9-0x439d08
    GraphicsObjectDelete 0x4305b5(own_bitmap)     # DeleteObject of the surface's bitmap; result not used ; 0x439d0d-0x439d0e
    DeleteDC 0x465b5d(device_context)     # result not used ; 0x439d13-0x439d14
}
frame pop ebx; pop ebp; ret 4     # eax is left as it is; no caller uses it ; 0x439d19-0x439d1b
```
