# 0x442586 MainWindowChildWindowsCreate
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x442586 |
| Name | MainWindowChildWindowsCreate |
| Range | 0x442586-0x442622 156 sha256:b1ee53d27054ac3ae8f88558fe70a975e6bcb9f6e018b37a62191fd2ac5d4fa3 |
| System | 13 |
| File | 13_interface/0x442586_MainWindowChildWindowsCreate.md |
| Status | written |
| Build order | 0 |
| Tracker | 1413 |
| Rules | UI U2 |
| Arguments | cdecl; none |
| Returns | none (the caller tests the two handles) |
| Reads | 0x4dd8ec:i32 screen width; 0x4dd8f0:i32 screen height; 0x577f8c:i32 toolbar height; 0x4dd8c4:u32 main window; 0x4dd8bc:u32 program handle; 0x47fcff:text empty window title (the 0 byte that ends the text at 0x47fcf4; the address is passed only) |
| Writes | 0x4dd8cc:u32 map-area window; 0x4dd8c8:u32 toolbar window |
| Random | none |
| Calls | 0x46595f; 0x4659d1 |
| Called by | 0x44279a MainWindowGameScreenSetUpAtPlayStart |
| Data | menus_keys.json |
| Tests |  |

## What it does

Makes the main window's two child windows: the map area (class XenoBackground) below the toolbar, its top row on the toolbar's bottom row and its height the screen height less the caption, the menu bar, the toolbar and 1, then the toolbar (class XenoSpeedBar) across the top.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx ; 0x442586-0x442589
i32 caption_height = GetSystemMetrics 0x46595f(4)     # 4 = height of a window caption ; 0x44258a-0x44258c
i32 map_area_height = u32[0x4dd8f0] screen_height - caption_height ; 0x442591-0x442597
map_area_height = map_area_height - GetSystemMetrics 0x46595f(15)     # 15 = height of a one-line menu bar ; 0x442599-0x4425a0
map_area_height = map_area_height - u32[0x577f8c] toolbar_height - 1 ; 0x4425b2-0x4425b8
# both windows: style 0x56000000 (child, visible, clips its siblings and children), 0x47fcff an empty title; the results are tested by the caller 0x44279a
u32[0x4dd8cc] map_area_window = CreateWindowExA 0x4659d1(0, 0x47fa5e "XenoBackground", 0x47fcff "", 0x56000000, 0, u32[0x577f8c] toolbar_height - 1, u32[0x4dd8ec] screen_width, map_area_height, u32[0x4dd8c4] main_window, 0, u32[0x4dd8bc] program_handle, 0)     # its top row and the toolbar's bottom row are the same screen row ; 0x4425a2-0x4425ac, 0x4425b9-0x4425df
u32[0x4dd8c8] toolbar_window = CreateWindowExA 0x4659d1(0, 0x47fa51 "XenoSpeedBar", 0x47fcff "", 0x56000000, 0, 0, u32[0x4dd8ec] screen_width, u32[0x577f8c] toolbar_height, u32[0x4dd8c4] main_window, 0, u32[0x4dd8bc] program_handle, 0) ; 0x4425e4-0x44261a
frame pop ebx; pop ebp; ret ; 0x44261f-0x442621
```
