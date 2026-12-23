# 0x43b267 BitmapResourceLoadWithGamePalette
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43b267 |
| Name | BitmapResourceLoadWithGamePalette |
| Range | 0x43b267-0x43b316 175 sha256:accae21b59a755d951926fb8e73f00c7bb41411f9194264bfc66a27cac560691 |
| System | 13 |
| File | 13_interface/0x43b267_BitmapResourceLoadWithGamePalette.md |
| Status | written |
| Build order | 0 |
| Tracker | 1268 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 8; window:ptr@[ebp+8] (window whose device context the bitmap is made for); resource_number:u32@[ebp+0xc] (bitmap resource) |
| Returns | ptr@eax the bitmap handle (0 when CreateDIBitmap fails); when the resource is not found, whatever register esi held in the caller, not 0 |
| Reads | 0x4dd8bc:ptr program handle; 0x4afbf0-0x4afff0:u8 live palette table, 256 entries of blue, green, red, 0 (copied); 0x4dceb4:ptr pixels of the bitmap resource loaded last; resource + 0 (u32 header size), + 0xe (u16 bits a pixel), the 40-byte header |
| Writes | 0x4dceb4:ptr pixels of the bitmap resource loaded last; the local 1,064-byte bitmap header and color table [ebp-0x428] |
| Random | none |
| Calls | 0x4657f1; 0x46587b; 0x45f2dc; 0x46597d; 0x465ad9; 0x465a7f |
| Called by | 0x440ce2 MainWindowCreate |
| Data | palette.csv |
| Tests |  |

## What it does

Loads a bitmap resource and makes a Windows bitmap of it for a window's device context, with the live palette 0x4afbf0 in place of the resource's own colors; the address of the resource's pixels is kept in 0x4dceb4.

## How it is used

Called once, at startup, for bitmap resource 2, the 128 x 64 background tile (0x440d9e, kept in 0x4dd8e0); the caller then copies the 8,192 pixel bytes from 0x4dceb4 to 0x4df1a8.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x428; push ebx; push esi; push edi     # local bitmap information: 40-byte header at [ebp-0x428], then 256 color entries at [ebp-0x400] ; 0x43b267-0x43b272
ptr bitmap = esi     # the register as the caller left it, returned as it is when the resource is not found ; 0x43b271
ptr window = argument 1                                      ; 0x43b273
ptr resource_place = FindResourceA 0x4657f1(u32[0x4dd8bc], argument 2, 2)     # 0x4dd8bc program handle; argument 2 the resource number; 2 RT_BITMAP ; 0x43b276-0x43b281
ptr resource = LoadResource 0x46587b(u32[0x4dd8bc], resource_place)     # the resource's bytes: header + 0 u32 header size, + 0xe u16 bits a pixel ; 0x43b286-0x43b292
if resource != 0                                             ; 0x43b294-0x43b296
    u32[0x4dceb4] bitmap_resource_pixels = ((1 << (u16[resource + 0xe] & 0x1f)) << 2) + u32[resource] + resource     # 0x4dceb4: the pixels, after the header and a full color table of 4 bytes a color (the header's count of colors used is not read); kept for the caller, which copies them ; 0x43b298-0x43b2ac
    call 0x45f2dc(address of local_0x428, resource, 0x28)     # C runtime memcpy: the 40-byte header; cdecl ; 0x43b2b1-0x43b2c0
    call 0x45f2dc(address of local_0x400, 0x4afbf0, 0x400)     # C runtime memcpy: 0x4afbf0 live palette table, 256 entries of blue, green, red, 0, in place of the resource's own colors; cdecl ; 0x43b2c3-0x43b2d9
    ptr device_context = GetDC 0x46597d(window)              ; 0x43b2dc-0x43b2e2
    bitmap = CreateDIBitmap 0x465ad9(device_context, address of local_0x428, 4, u32[0x4dceb4], address of local_0x428, 0)     # 4 CBM_INIT: filled with the pixels; 0 DIB_RGB_COLORS ; 0x43b2e4-0x43b302
    ReleaseDC 0x465a7f(window, device_context)               ; 0x43b304-0x43b306
end
return bitmap     # when the resource is not found, register esi as the caller left it, not 0 ; 0x43b30b
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x43b30d-0x43b313
```
