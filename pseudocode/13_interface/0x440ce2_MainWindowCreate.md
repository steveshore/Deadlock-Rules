# 0x440ce2 MainWindowCreate
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x440ce2 |
| Name | MainWindowCreate |
| Range | 0x440ce2-0x440e56 372 sha256:eef8e4e74999fe55bff8cc00f8f1d0b315d542a6218e653fb7081aac47d21389 |
| System | 13 |
| File | 13_interface/0x440ce2_MainWindowCreate.md |
| Status | written |
| Build order | 4 |
| Tracker | 1383;159 |
| Rules | UI U1.1; UI U3.2 |
| Arguments | stdcall ret 4; show_command:i32@[ebp+8] (the show command Windows gave the program, passed to ShowWindow) |
| Returns | u32@eax 0, or 0xfffe (-2 as a 16-bit number; the main routine tests the lower 16 bits) when the window cannot be made |
| Reads | 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; 0x4dd8ec:i32 screen width; 0x4dd8f0:i32 screen height; 0x4a16b0:ptr window title text; 0x4dd8d8:u32 main window device context; 0x4dceb4:ptr pixels of bitmap resource 2 (set by 0x43b267); 0x4dd8e4:u32 bitmap resource 55; 0x47fcb4:u32 brush description, style (3, a pattern brush); 0x47fcb8:u32 brush description, color (0); 0x47fcbc:u32 brush description, pattern (0, replaced); 0x4af718:u8 menu colors (236 entries of 4 bytes, copied by memcpy 0x45f2dc) |
| Writes | 0x4dd8c4:u32 main window; 0x4dd8d8:u32 main window device context; 0x4dd8d0:u32 game menu (menu 100); 0x4dd8f8:u32 screen bits per pixel; 0x4dd8f4:u32 screen color planes; 0x4dd8dc:u32 memory device context; 0x4dd8e0:u32 background tile bitmap (128 x 64); 0x4df1a8-0x4e11a8:u8 background picture, 128 x 64 pixels; 0x4dd8e4:u32 bitmap resource 55; 0x4dd8e8:u32 pattern brush made from bitmap 55; 0x4dd8c0:u32 key table handle (key table 400); 0x4afc18:u8 live palette entries 10 to 245 (0x3b0 bytes) |
| Random | none |
| Calls | 0x4659d1; 0x46597d; 0x465965; 0x439b2c PaletteRebuild; 0x465b4b; 0x465a7f; 0x465adf; 0x43b267 BitmapResourceLoadWithGamePalette; 0x45f2dc; 0x46591d; 0x465ae5; 0x465aa9; 0x465a4f; 0x465a13; 0x439bc0 PaletteRebuildAndMainWindowInvalidate |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | menus_keys.json; palette.csv; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Makes the main window, slightly larger than the screen, and the program's drawing resources: its device contexts, menu 100, the game palette, the background tile bitmap, a pattern brush and key table 400. It then shows the window and applies the menu colors.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx ; 0x440ce2-0x440ce8
# style 0x2cb0000: caption, system menu, minimize and maximize boxes, clips its children; not yet visible; at (-1, -1), 2 pixels larger than the screen each way; no parent, no menu
u32[0x4dd8c4] main_window = CreateWindowExA 0x4659d1(0, 0x47fa27 "XenoMainWnd", u32[0x4a16b0] "Deadlock: Planetary Conquest", 0x2cb0000, -1, -1, u32[0x4dd8ec] screen_width + 2, u32[0x4dd8f0] screen_height + 2, 0, 0, u32[0x4dd8bc] program_handle, 0) ; 0x440ce9-0x440d22
if u32[0x4dd8c4] main_window == 0 ; 0x440d27-0x440d29
    return 0xfffe     # -2 as a 16-bit number; the caller tests only the lower 16 bits ; 0x440d2b-0x440d2f
end
u32[0x4dd8d8] main_window_device_context = GetDC 0x46597d(u32[0x4dd8c4]) ; 0x440d34-0x440d3f
u32[0x4dd8d0] game_menu = LoadMenuA 0x465965(u32[0x4dd8bc], 100)     # menu 100; put on the window only when play begins (0x44279a) ; 0x440d44-0x440d51
PaletteRebuild 0x439b2c()     # makes the game palette ; 0x440d56
ptr screen_context = GetDC 0x46597d(0)     # the whole screen ; 0x440d5b-0x440d62
u32[0x4dd8f8] screen_bits_per_pixel = GetDeviceCaps 0x465b4b(screen_context, 12)     # 12 = bits per pixel ; 0x440d64-0x440d6c
u32[0x4dd8f4] screen_color_planes = GetDeviceCaps 0x465b4b(screen_context, 14)     # 14 = color planes ; 0x440d71-0x440d79
ReleaseDC 0x465a7f(0, screen_context) ; 0x440d7e-0x440d81
u32[0x4dd8dc] memory_device_context = CreateCompatibleDC 0x465adf(u32[0x4dd8d8]) ; 0x440d86-0x440d91
u32[0x4dd8e0] background_tile_bitmap = BitmapResourceLoadWithGamePalette 0x43b267(u32[0x4dd8c4], 2)     # bitmap resource 2, 128 x 64; it also sets 0x4dceb4 to the resource's pixels ; 0x440d96-0x440da3
call 0x45f2dc(0x4df1a8, u32[0x4dceb4], 0x2000)     # C runtime copy: the 8,192 pixel bytes of the 128 x 64 background picture; cdecl ; 0x440da8-0x440dbd
u32[0x4dd8e4] pattern_bitmap = LoadBitmapA 0x46591d(u32[0x4dd8bc], 55)     # bitmap resource 55 ; 0x440dc0-0x440dcd
# brush_description is the 12-byte LOGBRUSH local at [ebp - 0xc]: + 0 style, + 4 color, + 8 pattern
u32[brush_description + 0] = u32[0x47fcb4]     # 3 in the file: a pattern brush ; 0x440dd2-0x440dd8
u32[brush_description + 4] = u32[0x47fcb8]     # 0 in the file ; 0x440ddb-0x440de1
u32[brush_description + 8] = u32[0x47fcbc]     # 0 in the file, replaced by the next line ; 0x440de4-0x440dea
u32[brush_description + 8] = u32[0x4dd8e4] pattern_bitmap ; 0x440ded-0x440df2
u32[0x4dd8e8] pattern_brush = CreateBrushIndirect 0x465ae5(address of brush_description) ; 0x440df5-0x440dfe
u32[0x4dd8c0] key_table = LoadAcceleratorsA 0x465aa9(u32[0x4dd8bc], 400)     # key table 400 ; 0x440e03-0x440e13
ShowWindow 0x465a4f(u32[0x4dd8c4], argument 1)     # argument 1 is the show command Windows gave the program ; 0x440e18-0x440e21
UpdateWindow 0x465a13(u32[0x4dd8c4]) ; 0x440e26-0x440e2c
call 0x45f2dc(0x4afc18, 0x4af718, 0x3b0)     # C runtime copy: the menu colors to live palette entries 10 to 245; cdecl ; 0x440e31-0x440e45
PaletteRebuildAndMainWindowInvalidate 0x439bc0() ; 0x440e48
return 0 ; 0x440e4d
frame pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x440e4f-0x440e53
```
