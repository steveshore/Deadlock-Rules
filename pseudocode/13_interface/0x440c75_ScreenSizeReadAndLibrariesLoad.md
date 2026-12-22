# 0x440c75 ScreenSizeReadAndLibrariesLoad
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x440c75 |
| Name | ScreenSizeReadAndLibrariesLoad |
| Range | 0x440c75-0x440ce2 109 + 0x465b93-0x465bbf 44 sha256:bb6e77787e8b0b6ea6b9eb80d21d8f634561f280c666dddbecc18d801c78e7b6 |
| System | 13 |
| File | 13_interface/0x440c75_ScreenSizeReadAndLibrariesLoad.md |
| Status | written |
| Build order | 2 |
| Tracker | 1382;157 |
| Rules | UI U1.1; UI U2.1 |
| Arguments | stdcall ret 4; program_handle:u32@[ebp+8] (never read) |
| Returns | i32@eax 0 always |
| Reads | 0x4dd8ec:i32 screen width |
| Writes | 0x4dd8ec:i32 screen width (at most 1,280); 0x4dd8f0:i32 screen height (at most 1,024); 0x577f8c:i32 toolbar height (32 below a width of 1,000, else 40) |
| Random | none |
| Calls | 0x465905; 0x465809; 0x46595f; 0x4398ec PaletteSystemClearToBlack; 0x439957 PaletteSystemStaticColorsRead; 0x45458f VideoSmackerLibraryLoad; 0x447548 NetworkLibraryLoad |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

Reads the screen width and height (capped at 1,280 and 1,024), sets the toolbar height to 32 below a width of 1,000 and to 40 from there, clears the system palette to black and reads its static colors, and loads SMACKW32.DLL and DLNET. Before that it takes and frees at once a memory block of nearly 2 GB.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x440c75-0x440c76
ptr probe = GlobalAlloc 0x465905(2, 0x7fffffff)     # 2 = a moveable block, of 2,147,483,647 bytes ; 0x440c78-0x440c7f
if probe != 0 ; 0x440c84-0x440c86
    GlobalFree 0x465809(probe)     # freed at once; nothing uses the outcome ; 0x440c88-0x440c89
end
u32 width = GetSystemMetrics 0x46595f(0)     # 0 = screen width in pixels; the code then jumps to the patch at 0x465b93 ; 0x440c8e-0x440c95
if width > 1280 (unsigned), width = 1280 ; 0x465b93-0x465b9a
u32[0x4dd8ec] screen_width = width     # then back to 0x440c9a ; 0x465b9f-0x465ba4
u32 height = GetSystemMetrics 0x46595f(1)     # 1 = screen height in pixels; the code then jumps to the patch at 0x465ba9 ; 0x440c9a-0x440ca1
if height > 1024 (unsigned), height = 1024 ; 0x465ba9-0x465bb0
u32[0x4dd8f0] screen_height = height     # then back to 0x440ca6 ; 0x465bb5-0x465bba
if i32[0x4dd8ec] screen_width < 1000 (signed) ; 0x440ca6-0x440cb0
    u32[0x577f8c] toolbar_height = 32 ; 0x440cb2-0x440cbc
else
    u32[0x577f8c] toolbar_height = 40 ; 0x440cbe
end
PaletteSystemClearToBlack 0x4398ec() ; 0x440cc8
PaletteSystemStaticColorsRead 0x439957() ; 0x440ccd
VideoSmackerLibraryLoad 0x45458f()     # SMACKW32.DLL ; 0x440cd2
NetworkLibraryLoad 0x447548()     # DLNET ; 0x440cd7
return 0 ; 0x440cdc
frame pop ebp; ret 4     # argument 1, the program handle, is never read ; 0x440cde-0x440cdf
```
