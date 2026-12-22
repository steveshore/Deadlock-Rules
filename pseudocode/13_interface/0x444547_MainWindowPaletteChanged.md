# 0x444547 MainWindowPaletteChanged
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x444547 |
| Name | MainWindowPaletteChanged |
| Range | 0x444547-0x44455b 20 sha256:a602032b46df5a09834594874e5152c6dfc37141ab05cf4113516485464e2dd5 |
| System | 13 |
| File | 13_interface/0x444547_MainWindowPaletteChanged.md |
| Status | written |
| Build order | 3 |
| Tracker | 1470 |
| Rules | UI U2 |
| Arguments | stdcall ret 8; window:u32@[ebp+8] (the main window); changing_window:u32@[ebp+0xc] (the window that changed the palette, WM_PALETTECHANGED's word parameter) |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x4444a4 MainWindowPaletteRealizeAndRedraw |
| Called by | 0x445199 MainWindowProcedure |
| Data | none |
| Tests |  |

## What it does

Handles the main window's WM_PALETTECHANGED: unless the main window itself changed the palette, it redoes the game palette and redraws (0x4444a4).

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x444547-0x444548
if argument 1 != argument 2     # the palette was changed by a window other than the main window ; 0x44454a-0x444550
    MainWindowPaletteRealizeAndRedraw 0x4444a4()             ; 0x444552
end
frame pop ebp; ret 8                                         ; 0x444557-0x444558
```
