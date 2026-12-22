# 0x43576f MenuBarGrayAllButMap
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43576f |
| Name | MenuBarGrayAllButMap |
| Range | 0x43576f-0x4357a8 57 sha256:dca6f5514eb4726809b1ead483af578ee4e03c3c9dc3fb8d2375f393afc5a4e3 |
| System | 13 |
| File | 13_interface/0x43576f_MenuBarGrayAllButMap.md |
| Status | written |
| Build order | 0 |
| Tracker | 1128 |
| Rules | F37.2 |
| Arguments | cdecl, no arguments |
| Returns | none (eax holds DrawMenuBar's result, or the caller's eax when there is no menu) |
| Reads | 0x4dd8d0:u32 game menu (menu 100); 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x4659b3; 0x4659b9 |
| Called by | 0x4357dc CombatReportCommand |
| Data | menus_keys.json |
| Tests |  |

## What it does

When the game menu exists, grays the menus at places 0 and 2 to 9 of the menu bar by position (EnableMenuItem with MF_BYPOSITION | MF_GRAYED), leaving place 1 (Map), then redraws the bar. The bar has only six menus, so places 6 to 9 name nothing.

## How it is used

Called by the Combat Report 0x4357dc when a watched battle replay starts.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                          ; 0x43576f-0x435772
if u32[0x4dd8d0] game_menu != 0                                 ; 0x435773-0x43577a
    i32 place = 0                                               ; 0x43577c
    while place < 10 (signed)     # tested at the end of each pass; the first pass always runs ; 0x435795-0x435798
        if place != 1     # place 1 is the Map menu, left as it is ; 0x43577e-0x435781
            EnableMenuItem 0x4659b3(u32[0x4dd8d0] game_menu, place, 0x401 MF_BYPOSITION | MF_GRAYED) ; 0x435783-0x43578f
        end
        place = place + 1                                       ; 0x435794
    end
    DrawMenuBar 0x4659b9(u32[0x4dd8c4] main_window)             ; 0x43579a-0x4357a0
end
frame pop ebx; pop ebp; ret                                     ; 0x4357a5-0x4357a7
```
