# 0x43c940 StillPictureWindowMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43c940 |
| Name | StillPictureWindowMake |
| Range | 0x43c940-0x43ca91 337 sha256:a1c92fd152b1bb8768c0f444d11c79365271423308e88d49a6b07c95ad3a07db |
| System | 14 |
| File | 14_graphics/0x43c940_StillPictureWindowMake.md |
| Status | written |
| Build order | 4 |
| Tracker | 1299 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0x24; parent:ptr@[ebp+8] (parent window: 0x4dd8c4 from 0x43ca91, the dialog from 0x457b5c); x:i32@[ebp+0xc]; y:i32@[ebp+0x10] (in the parent's client area); width:i32@[ebp+0x14] (the sum of the frame widths, from the caller); frames:ptr@[ebp+0x18] (frame list, 16-byte records: +4 i16 width, +6 i16 height, +0xc u32 offset in SPRITELG.DAT; ends at width 0); colors:ptr@[ebp+0x1c] (color table, 4-byte entries of blue, green, red, 0); first_entry:i32@[ebp+0x20] (first palette entry to replace: 10 from 0x43ca91, 32 from 0x457b5c); entry_count:i32@[ebp+0x24] (236 from 0x43ca91, 10 from 0x457b5c); text:ptr@[ebp+0x28] (zero-ended text drawn on the picture; 0 for none) |
| Returns | ptr@eax the StillPic window; 0 when CreateWindowExA fails (the window is returned, empty, when the buffer cannot be made) |
| Reads | 0x4dd8bc:ptr program handle; 0x4a1038:i32 selected font cell height; 0x47f424:string 'XenoWinG' window class; 0x47f42c:u8 the zero that ends 'XenoWinG', used as an empty window title; 0x47f42d:string 'StillPic' buffer name; 0x47f436:string 'SPRITELG.DAT'; colors + 0 - + 4 x entry_count:u32 the color entries; frames + 0x10 x i + 4, + 6, + 0xc (i16 width, i16 height, u32 file offset); the SPRITELG.DAT bytes of each frame |
| Writes | 0x4afbf0 + 4 x first_entry - + 4 x (first_entry + entry_count):u32 live palette table entries (copied by 0x45f2dc); the window's surface pixels (through 0x43a60f and 0x44fb7e); a temporary 'StillPic' buffer of the first frame's width x height (made by 0x41f1a0, freed by 0x41f260); the current surface becomes 1 (0x439f66) |
| Random | none |
| Calls | 0x45f2dc; 0x439bc0 PaletteRebuildAndMainWindowInvalidate; 0x4659d1; 0x46592f; 0x41f1a0 MemoryAllocationTableAllocate; 0x465935; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x4406c7 FileBytesAtOffsetRead; 0x43a60f ScreenPictureCopyInClipped; 0x44fb7e TextDrawCenteredInBox; 0x465929; 0x41f260 MemoryAllocationTableFree |
| Called by | 0x43ca91 StillPictureShowUntilTimeOrKey; 0x457b5c WorldBuildingProgressDialogProcedure |
| Data | palette.csv; sprite_groups.json |
| Tests |  |

## What it does

Makes the still picture window: copies entry_count colors into the live palette from first_entry on and refreshes the palette (0x439bc0), creates a visible XenoWinG child window with an empty title and id 0x1c7 at x, y, width wide and as high as the first frame, then reads each frame of the list from SPRITELG.DAT and copies it onto the window's surface side by side from x 0 (pixel 0 transparent), draws the text, when given, centered in color 255 in a box one font cell high whose top is 24 pixels plus one cell above the picture's bottom, invalidates the window and makes surface 1 current. Returns the window.

## How it is used

0x43ca91 shows a still screen centered on the screen (palette entries 10 to 245 from the picture's table) and destroys the window when the wait ends; 0x457b5c, the Approaching Gallius IV box (9850), puts its two-strip picture at y 20, copying entries 32 to 41 from 0x4afc70, the live table itself, which changes nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi     # two locals: the picture height, the next strip's x ; 0x43c940-0x43c948
ptr frame = argument 5     # frame list: 16-byte frame records, +4 i16 width, +6 i16 height, +0xc u32 offset in SPRITELG.DAT; ends at a width of 0 ; 0x43c949
i32 x = argument 2                                               ; 0x43c94c
# the C runtime copy 0x45f2dc(destination, source, bytes) (memcpy); cdecl, the caller removes its 3 arguments
call 0x45f2dc(0x4afbf0 + (argument 7 << 2), argument 6, argument 8 << 2)     # 0x4afbf0 live palette table: entries argument 7 onward, argument 8 of them, from the color table argument 6 ; 0x43c94f-0x43c96b
PaletteRebuildAndMainWindowInvalidate 0x439bc0()     # palette refresh: rebuilds the palette and realizes it in the main window's device context 0x4dd8d8 (0x439bac), then InvalidateRect(0x4dd8c4, 0, 0) ; 0x43c96e
# class 0x47f424 'XenoWinG' (the picture window, U2); title 0x47f42c, the zero that ends 'XenoWinG', so an empty title; style 0x50000000 child and visible; height the first frame's
ptr window = CreateWindowExA 0x4659d1(0, 0x47f424, 0x47f42c, 0x50000000, x, argument 3, argument 4, sx16(i16[frame + 6]), argument 1, 0x1c7, u32[0x4dd8bc], 0)     # argument 1 parent, argument 3 y, argument 4 width, child id 0x1c7 (455), 0x4dd8bc program handle ; 0x43c973-0x43c9a5
if window != 0                                                   ; 0x43c9a7-0x43c9a9
{
    MoveWindow 0x46592f(window, x, argument 3, argument 4, sx16(i16[frame + 6]), 0)     # the same place and size again, no repaint ; 0x43c9af-0x43c9be
    # 0x41f1a0(name, bytes): a recorded GlobalAlloc block named 'StillPic', zero-filled; 0 when it fails
    ptr buffer = MemoryAllocationTableAllocate 0x41f1a0(0x47f42d, sx16(i16[frame + 4]) * sx16(i16[frame + 6]))     # the first frame's width x height (signed product, lower 32 bits kept) ; 0x43c9c3-0x43c9d8
    if buffer != 0                                               ; 0x43c9da-0x43c9dc
    {
        # window long 0xc: the number of the surface the window's size handler 0x421070 made for it (not checked)
        ScreenSurfaceSelectAsCurrent 0x439f66(GetWindowLongA 0x465935(window, 0xc))     # makes the window's surface current ; 0x43c9e2-0x43c9eb
        i32 picture_height = sx16(i16[frame + 6])     # the first frame's height ; 0x43c9f0-0x43c9f4
        i32 strip_x = 0                                          ; 0x43c9f7-0x43c9f9
        while u16[frame + 4] != 0     # tested before each pass ; 0x43c9fc, 0x43ca3d-0x43ca42
        {
            # each frame is read whole into the one buffer, which has the first frame's size
            FileBytesAtOffsetRead 0x4406c7(0x47f436, buffer, u32[frame + 0xc], sx16(i16[frame + 4]) * sx16(i16[frame + 6]))     # 'SPRITELG.DAT'; width x height bytes (signed product, lower 32 bits kept); its result is not used ; 0x43c9fe-0x43ca12
            ScreenPictureCopyInClipped 0x43a60f(buffer, strip_x, 0, sx16(i16[frame + 4]), sx16(i16[frame + 6]), sx16(i16[frame + 4]), 0)     # at strip_x, 0; row length the width; mode 0, pixel 0 transparent ; 0x43ca17-0x43ca2e
            strip_x = strip_x + sx16(i16[frame + 4])             ; 0x43ca33-0x43ca37
            frame = frame + 0x10                                 ; 0x43ca3a
        }
        if argument 9 != 0     # argument 9 the text, 0 for none ; 0x43ca44-0x43ca48
        {
            # lot5's 0x44fb7e(x, y, box width, box height, text, color): draws the text centered in the box (0x44f947, 0x44f95f), in the current font
            TextDrawCenteredInBox 0x44fb7e(0, picture_height - 0x18 - u32[0x4a1038], argument 4, u32[0x4a1038], argument 9, 0xff)     # 0x4a1038 selected font cell height; a box one cell high whose top is 24 + one cell above the picture's bottom, as wide as the window; color 255 ; 0x43ca4a-0x43ca6a
        }
        InvalidateRect 0x465929(window, 0, 0)     # the whole window, background not erased ; 0x43ca6f-0x43ca74
        ScreenSurfaceSelectAsCurrent 0x439f66(1)     # surface 1 current again ; 0x43ca79-0x43ca7b
        MemoryAllocationTableFree 0x41f260(buffer)     # frees the recorded block ; 0x43ca80-0x43ca81
    }
}
return window     # 0 when CreateWindowExA failed; the window even when the buffer could not be made ; 0x43ca86
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0x24 ; 0x43ca88-0x43ca8e
```
