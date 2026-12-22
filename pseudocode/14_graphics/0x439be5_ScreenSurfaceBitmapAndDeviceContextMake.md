# 0x439be5 ScreenSurfaceBitmapAndDeviceContextMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x439be5 |
| Name | ScreenSurfaceBitmapAndDeviceContextMake |
| Range | 0x439be5-0x439ce0 251 sha256:a1080cc96c05c2c61fde7fc379d7393d5a201be8f5e635222e4ab7ae9cd3513c |
| System | 14 |
| File | 14_graphics/0x439be5_ScreenSurfaceBitmapAndDeviceContextMake.md |
| Status | written |
| Build order | 2 |
| Tracker | 1236 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0xc; width:i32@[ebp+8] (bytes a row, rounded up to a multiple of 4 by 0x439df7); height:i32@[ebp+0xc] (rows); previous_bitmap_out:ptr@[ebp+0x10] (the surface record + 0x14, 0x4dcd98 + surface x 28, which gets the device context's previous bitmap) |
| Returns | ptr@eax the new WinG device context with the new 8-bit bitmap selected into it; 0 when WinGCreateDC, WinGRecommendDIBFormat or WinGCreateBitmap fails |
| Reads | 0x47d520-0x47d924:u8 logical palette (+4 256 entries of red, green, blue, flags; the red, green and blue of each are read); 0x47fca4:ptr WinGCreateDC entry point; 0x47fca8:ptr WinGRecommendDIBFormat entry point; 0x47fcb0:ptr WinGCreateBitmap entry point (each the stub 0x4409c9 when WING32.DLL or the entry is missing) |
| Writes | 0x4dceb0:i32 recommended row order (the recommended height: -1 top-down, +1 bottom-up; read as 16 bits by 0x439df7); 0x4dceac:ptr pixels of the new bitmap (written by WinGCreateBitmap, whose third argument is this address); previous_bitmap_out+0:ptr the device context's previous bitmap |
| Random | none |
| Calls | indirect@0x439bf8; indirect@0x439c0f; indirect@0x439c95; 0x430287 DebugLogMessageWrite; 0x465b0f; 0x465b5d |
| Called by | 0x439df7 ScreenSurfaceMake |
| Data | none |
| Tests |  |

## What it does

Makes a WinG device context, asks WinG for the recommended bitmap format (its height sign, the row order, is kept in 0x4dceb0), sets it to 8 bits a pixel, no compression, the given width and the height times that sign, copies the logical palette's 256 colors into its color table, makes the WinG bitmap (pixel pointer to 0x4dceac) and selects it into the device context, storing the previous bitmap through argument 3. Returns the device context, or 0 on a failure (a failed bitmap also writes 'Failed to Create WinG Bitmap' to DEBUG.TXT and deletes the device context).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, 0xfffffbd8; push ebx; push esi; push edi     # 0x428 bytes of locals: a BITMAPINFO (40-byte header at ebp - 0x428, 256 color entries at ebp - 0x400) ; 0x439be5-0x439bf0
ptr logical_palette = 0x47d520     # 0x47d520 logical palette, +4 256 entries of red, green, blue, flags ; 0x439bf1
i32 failed = 0                                                  ; 0x439bf6
# WinGCreateDC through the pointer 0x47fca4 (the stub 0x4409c9 when WING32.DLL is missing)
ptr device_context = call through u32[0x47fca4]()               ; 0x439bf8-0x439bfe
if device_context == 0                                          ; 0x439c00-0x439c02
{
    failed = 1                                                  ; 0x439cc4
}
else
{
    # WinGRecommendDIBFormat through the pointer 0x47fca8: fills the header, its height +1 or -1 by the faster row order
    i32 recommended = call through u32[0x47fca8](address of bitmap_info)     # bitmap_info = ebp - 0x428 ; 0x439c08-0x439c0f
    if recommended == 0                                         ; 0x439c15-0x439c17
    {
        return 0     # the device context is not deleted and 0x4dceb0 is not written ; 0x439c19-0x439c1b
    }
    u32[0x4dceb0] = i32[bitmap_info + 8]     # 0x4dceb0 recommended row order: the recommended height, -1 top-down, +1 bottom-up ; 0x439c20-0x439c26
    u16[bitmap_info + 0xe] = 8     # bits a pixel ; 0x439c2b
    u32[bitmap_info + 0x10] = 0     # compression: none ; 0x439c34-0x439c36
    i32[bitmap_info + 4] = argument 1     # width ; 0x439c3c-0x439c3f
    i32[bitmap_info + 8] = argument 2 * i32[bitmap_info + 8]     # height times the recommended sign (signed, lower 32 bits kept) ; 0x439c45-0x439c4f
    i32 entry = 0                                               ; 0x439c55
    while entry < 0x100 (signed)     # tested at the end of each pass; the first pass always runs ; 0x439c80-0x439c86
    {
        u8[bitmap_info + 0x28 + entry * 4 + 2] = u8[logical_palette + entry * 4 + 0x4]     # red ; 0x439c57-0x439c5b
        u8[bitmap_info + 0x28 + entry * 4 + 1] = u8[logical_palette + entry * 4 + 0x5]     # green ; 0x439c62-0x439c66
        u8[bitmap_info + 0x28 + entry * 4 + 0] = u8[logical_palette + entry * 4 + 0x6]     # blue ; 0x439c6d-0x439c71
        u8[bitmap_info + 0x28 + entry * 4 + 3] = 0                                         ; 0x439c78
        entry = entry + 1                                       ; 0x439c80
    }
    # WinGCreateBitmap through the pointer 0x47fcb0; it writes the pixel pointer to 0x4dceac
    ptr bitmap = call through u32[0x47fcb0](device_context, address of bitmap_info, 0x4dceac)     # 0x4dceac pixels of the new bitmap ; 0x439c88-0x439c9b
    if bitmap == 0                                              ; 0x439c9d-0x439c9f
    {
        DebugLogMessageWrite 0x430287(0x47d93c)     # appends 'Failed to Create WinG Bitmap' to DEBUG.TXT ; 0x439ca1-0x439ca6
    }
    if bitmap == 0                                              ; 0x439cab-0x439cad
    {
        failed = 1                                              ; 0x439cbd-0x439cc2
    }
    else
    {
        ptr previous_bitmap = SelectObject 0x465b0f(device_context, bitmap)     # the new bitmap into the device context ; 0x439caf-0x439cb1
        u32[argument 3] = previous_bitmap     # argument 3: where the device context's previous bitmap goes (the surface record + 0x14) ; 0x439cb6-0x439cbb
    }
}
if failed != 0                                                  ; 0x439cc9-0x439ccb
{
    DeleteDC 0x465b5d(device_context)     # also called with 0 when WinGCreateDC failed ; 0x439ccd-0x439cce
    device_context = 0                                          ; 0x439cd3
}
return device_context                                           ; 0x439cd5
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x439cd7-0x439cdd
```
