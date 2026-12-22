# 0x439df7 ScreenSurfaceMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x439df7 |
| Name | ScreenSurfaceMake |
| Range | 0x439df7-0x439eda 227 sha256:fc773d046bcc1d519d34a7e603826373b5529cc813f46d28c7ad08a8a6dd121c |
| System | 14 |
| File | 14_graphics/0x439df7_ScreenSurfaceMake.md |
| Status | written |
| Build order | 3 |
| Tracker | 1240 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0xc; surface:i32@[ebp+8] (surface number, 0 to 9, not checked; callers pass 0x439fba's free number); width:i32@[ebp+0xc] (pixels a row; rounded up to a multiple of 4); height:i32@[ebp+0x10] (rows) |
| Returns | ptr@eax the surface's new WinG device context with its bitmap selected; 0 when 0x439be5 fails |
| Reads | 0x4dcd9c + surface x 28:ptr surface record + 0x18 device context (tested before the make); 0x4dceb0:u16 recommended row order (low 16 bits of the 32-bit value 0x439be5 writes: 0xffff top-down, 1 bottom-up); 0x4dceac:ptr pixels of the new bitmap (written by 0x439be5); 0x47fc94:ptr WinGSetDIBColorTable entry point (the stub 0x4409c9 when WING32.DLL or the entry is missing); 0x4afbf0:address live palette table, 256 entries of blue, green, red, 0 (passed as the color table); 0x4d2d84:address row tables, 0x1000 bytes a surface (the address is used as a number) |
| Writes | 0x4dcd84 + surface x 28:ptr surface record + 0 pixels; 0x4dcd88 + surface x 28:ptr + 4 row table pointer (0x4d2d84 + surface x 0x1000); 0x4dcd8c + surface x 28:i32 + 8 row step; 0x4dcd90 + surface x 28:i32 + 0xc width (rounded); 0x4dcd94 + surface x 28:i32 + 0x10 height; 0x4dcd98 + surface x 28:ptr + 0x14 the device context's previous bitmap (written by 0x439be5 through the address passed); 0x4dcd9c + surface x 28:ptr + 0x18 device context; 0x4d2d84 + surface x 0x1000, 0x1000 bytes:u32 the surface's 1,024 row offsets (written by 0x439d1e); the device context's color table (WinGSetDIBColorTable) |
| Random | none |
| Calls | 0x439d6d ScreenSurfaceFree; 0x439be5 ScreenSurfaceBitmapAndDeviceContextMake; 0x439d1e ScreenSurfaceRowOffsetsBuild; indirect@0x439ec9 |
| Called by | 0x421070 OffScreenPictureWindowSurfaceMake; 0x43a8e2 ScreenPictureCopyToDeviceContext |
| Data | palette.csv |
| Tests |  |

## What it does

Makes drawing surface n of the given size: rounds the width up to a multiple of 4, frees an old surface n (when its device context is not 0), makes a WinG device context and 8-bit bitmap in the recommended row order (0x439be5), builds the surface's row table (0x439d1e), fills the surface record (pixels, row table, row step, width, height, device context) and sets the live palette 0x4afbf0 as the device context's color table. Returns the device context; a failure is not checked, so the record then holds device context 0 and the pixel pointer of the last bitmap made.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi     # one local: the new device context ; 0x439df7-0x439dfd
i32 height = argument 3                                          ; 0x439dfe
i32 width = argument 2                                           ; 0x439e01
i32 surface = argument 1     # surface number, 0 to 9; not checked ; 0x439e04
width = (width + 3) & 0xfffc     # rounded up to a multiple of 4; the mask also clears bits 16 and up ; 0x439e07-0x439e0a
# the surface record is 0x4dcd84 + surface x 28 (the code forms surface x 7, then x 4 in the address)
if u32[0x4dcd9c + surface * 28] != 0     # 0x4dcd9c surface record + 0x18 device context: an old surface n exists ; 0x439e10-0x439e1f
{
    ScreenSurfaceFree 0x439d6d(surface)                          ; 0x439e21-0x439e22
}
ptr previous_bitmap_slot = 0x4dcd98 + surface * 0x1c     # 0x4dcd98 surface record + 0x14 the device context's previous bitmap (signed product, lower 32 bits kept) ; 0x439e27-0x439e2a
ptr device_context = ScreenSurfaceBitmapAndDeviceContextMake 0x439be5(width, height, previous_bitmap_slot)     # 0 on a failure ; 0x439e30-0x439e33
u32[0x4dcd9c + surface * 28] = device_context     # surface record + 0x18 device context ; 0x439e38-0x439e3f
ptr new_device_context = device_context     # kept in the local at ebp - 4 ; 0x439e46
# only the low 16 bits of the pushed register are replaced (the upper 16 are those of the device context); 0x439d1e tests the low 16 bits only
u16 row_order = u16[0x4dceb0]     # 0x4dceb0 recommended row order: 0xffff top-down, 1 bottom-up ; 0x439e49
i32 row_step = ScreenSurfaceRowOffsetsBuild 0x439d1e(0x4d2d84 + (surface << 12), width, height, row_order)     # 0x4d2d84 row tables, 0x1000 bytes a surface ; 0x439e4f-0x439e5e
u32[0x4dcd8c + surface * 28] = row_step     # 0x4dcd8c surface record + 8 row step ; 0x439e63-0x439e6a
u32[0x4dcd90 + surface * 28] = width     # 0x4dcd90 surface record + 0xc width (rounded) ; 0x439e71-0x439e78
u32[0x4dcd94 + surface * 28] = height     # 0x4dcd94 surface record + 0x10 height ; 0x439e7f-0x439e86
# 0x4dceac is not cleared when 0x439be5 fails, so a failed surface gets the pixel pointer of the last bitmap made
u32[0x4dcd84 + surface * 28] = u32[0x4dceac]     # 0x4dcd84 surface record + 0 pixels, from 0x4dceac pixels of the new bitmap ; 0x439e8d-0x439e9a
u32[0x4dcd88 + surface * 28] = 0x4d2d84 + (surface << 12)     # 0x4dcd88 surface record + 4 row table pointer ; 0x439ea1-0x439eb3
# WinGSetDIBColorTable through the pointer 0x47fc94 (the stub 0x4409c9 when WING32.DLL or the entry is missing): the live palette becomes the device context's color table
call through u32[0x47fc94](new_device_context, 0, 0x100, 0x4afbf0)     # WinGSetDIBColorTable(device context, first entry 0, 256 entries, 0x4afbf0 live palette table); its result is not used ; 0x439eba-0x439ec9
return new_device_context                                        ; 0x439ecf
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 0xc       ; 0x439ed2-0x439ed7
```
