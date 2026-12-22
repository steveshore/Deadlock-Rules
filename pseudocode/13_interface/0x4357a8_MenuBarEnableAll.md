# 0x4357a8 MenuBarEnableAll
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4357a8 |
| Name | MenuBarEnableAll |
| Range | 0x4357a8-0x4357dc 52 sha256:5bb243aeed7c04fff26f1cf2a571a18f69e83303265c5c36d1ce0de405aeed61 |
| System | 13 |
| File | 13_interface/0x4357a8_MenuBarEnableAll.md |
| Status | written |
| Build order | 0 |
| Tracker | 1129 |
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

When the game menu exists, enables the menus at places 0 to 9 of the menu bar by position (EnableMenuItem with MF_BYPOSITION | MF_ENABLED), without looking at the tutorial flag, then redraws the bar. The bar has only six menus, so places 6 to 9 name nothing.

## How it is used

Called by the Combat Report 0x4357dc when the watched battle replay ends.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                          ; 0x4357a8-0x4357ab
if u32[0x4dd8d0] game_menu != 0                                 ; 0x4357ac-0x4357b3
    i32 place = 0                                               ; 0x4357b5
    while place < 10 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4357c9-0x4357cc
        EnableMenuItem 0x4659b3(u32[0x4dd8d0] game_menu, place, 0x400 MF_BYPOSITION | MF_ENABLED) ; 0x4357b7-0x4357c3
        place = place + 1                                       ; 0x4357c8
    end
    DrawMenuBar 0x4659b9(u32[0x4dd8c4] main_window)             ; 0x4357ce-0x4357d4
end
frame pop ebx; pop ebp; ret                                     ; 0x4357d9-0x4357db
```
