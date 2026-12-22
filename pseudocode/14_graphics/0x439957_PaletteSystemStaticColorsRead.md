# 0x439957 PaletteSystemStaticColorsRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x439957 |
| Name | PaletteSystemStaticColorsRead |
| Range | 0x439957-0x439990 57 sha256:9ce0d9611fa54c4d121e98aac3416569a8bdb4d11015041fa3748b6123c6b5ad |
| System | 14 |
| File | 14_graphics/0x439957_PaletteSystemStaticColorsRead.md |
| Status | written |
| Build order | 0 |
| Tracker | 1229 |
| Rules | UI U10.1 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | none |
| Writes | 0x4d2d1c-0x4d2d44:u8 system static colors, system palette entries 0 to 9 (10 entries of red, green, blue, flags, written by GetSystemPaletteEntries); 0x4d2d44-0x4d2d6c:u8 system static colors, system palette entries 246 to 255 (same form) |
| Random | none |
| Calls | 0x46597d; 0x465b39; 0x465a7f |
| Called by | 0x440c75 ScreenSizeReadAndLibrariesLoad |
| Data | none |
| Tests |  |

## What it does

Reads the 20 static colors of the Windows system palette from the screen's device context (GetDC(0)): entries 0 to 9 into 0x4d2d1c and entries 246 to 255 into 0x4d2d44, the two halves of one 20-entry table of red, green, blue, flags; then releases the device context.

## How it is used

Called once at start-up (0x440ccd, after 0x4398ec has cleared the system palette); the logical palette build 0x439a14 copies the 20 colors into palette entries 0 to 9 and 246 to 255.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                         ; 0x439957-0x43995a
ptr screen_dc = GetDC 0x46597d(0)     # the device context of the whole screen ; 0x43995b-0x43995d
# the system palette's first 10 entries (red, green, blue, flags) into 0x4d2d1c, the last 10 (246 to 255) into 0x4d2d44
GetSystemPaletteEntries 0x465b39(screen_dc, 0, 10, 0x4d2d1c)     # 0x4d2d1c system static colors, entries 0 to 9 ; 0x439962-0x43996e
GetSystemPaletteEntries 0x465b39(screen_dc, 246, 10, 0x4d2d44)     # 0x4d2d44 system static colors, entries 246 to 255 ; 0x439973-0x439980
ReleaseDC 0x465a7f(0, screen_dc)                                ; 0x439985-0x439988
frame pop ebx; pop ebp; ret                                     ; 0x43998d-0x43998f
```
