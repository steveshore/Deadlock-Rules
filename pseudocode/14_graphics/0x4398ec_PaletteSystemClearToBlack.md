# 0x4398ec PaletteSystemClearToBlack
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4398ec |
| Name | PaletteSystemClearToBlack |
| Range | 0x4398ec-0x439957 107 sha256:176fd380d336e2e1aa64d15008845373994ac423b68ffc79036b3c5b9285a19d |
| System | 14 |
| File | 14_graphics/0x4398ec_PaletteSystemClearToBlack.md |
| Status | written |
| Build order | 1 |
| Tracker | 1228 |
| Rules | UI U10.1 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47d520:u16 logical palette header (+0 version 0x300, +2 entry count 256, both set in the file; the palette is passed to CreatePalette by address) |
| Writes | 0x47d520-0x47d924:u8 logical palette (+4 256 entries of red, green, blue, flags; every entry set to 0, 0, 0, flags 4; the header is not written); the system palette, filled with black through RealizePalette on the screen device context |
| Random | none |
| Calls | 0x46597d; 0x465ad3; 0x465b09; 0x465b21; 0x4305b5 GraphicsObjectDelete; 0x465a7f |
| Called by | 0x440c75 ScreenSizeReadAndLibrariesLoad |
| Data | none |
| Tests |  |

## What it does

Sets all 256 entries of the logical palette 0x47d520 to black with flag 4 (PC_NOCOLLAPSE), makes a palette of it, selects and realizes it in the screen device context (GetDC(0)), selects the old palette back, deletes the black palette (0x4305b5) and releases the device context; when CreatePalette fails it only releases the device context. This clears the system palette to black.

## How it is used

Called once at start-up by 0x440c75 (0x440cc8), before the system's static colors are read (0x439957 at 0x440ccd) and before the game palette is first built (0x439b2c at 0x440d56).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi              ; 0x4398ec-0x4398f0
ptr logical_palette = 0x47d520     # 0x47d520 logical palette: +0 version 0x300 and +2 entry count 256 are set in the file; +4 256 entries of red, green, blue, flags ; 0x4398f1
i32 entry = 0                                                   ; 0x4398f6
while entry < 0x100 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43990c-0x439912
{
    u8[logical_palette + entry * 4 + 0x4] = 0     # red ; 0x4398f8
    u8[logical_palette + entry * 4 + 0x5] = 0     # green ; 0x4398fd
    u8[logical_palette + entry * 4 + 0x6] = 0     # blue ; 0x439902
    u8[logical_palette + entry * 4 + 0x7] = 4     # flags: 4 (PC_NOCOLLAPSE, a new system palette entry for each) ; 0x439907
    entry = entry + 1                                           ; 0x43990c
}
ptr screen_device_context = GetDC 0x46597d(0)     # the device context of the whole screen ; 0x439914-0x43991b
ptr black_palette = CreatePalette 0x465ad3(logical_palette)     # 256 black entries ; 0x43991d-0x439923
if black_palette != 0                                           ; 0x439925-0x439927
{
    ptr old_palette = SelectPalette 0x465b09(screen_device_context, black_palette, 0)     # not forced into the background ; 0x439929-0x439932
    RealizePalette 0x465b21(screen_device_context)     # fills the system palette with black; result not used ; 0x439934-0x439935
    black_palette = SelectPalette 0x465b09(screen_device_context, old_palette, 0)     # the old palette back; returns the black palette ; 0x43993a-0x439943
    GraphicsObjectDelete 0x4305b5(black_palette)     # DeleteObject of the black palette; result not used ; 0x439945-0x439946
}
ReleaseDC 0x465a7f(0, screen_device_context)                    ; 0x43994b-0x43994e
frame pop esi; pop ebx; pop ebp; ret                            ; 0x439953-0x439956
```
