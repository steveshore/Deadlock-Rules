# 0x4444a4 MainWindowPaletteRealizeAndRedraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4444a4 |
| Name | MainWindowPaletteRealizeAndRedraw |
| Range | 0x4444a4-0x4444c2 30 sha256:383654ff3ed5f41b87820d4f7660a238211efecb9b5dd94ecc9fc54237c96bac |
| System | 15 |
| File | 15_sound_video/0x4444a4_MainWindowPaletteRealizeAndRedraw.md |
| Status | written |
| Build order | 2 |
| Tracker | 1465 |
| Rules | UI U11 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4dd8c4:u32 main window handle |
| Writes | none |
| Random | none |
| Calls | 0x439b2c PaletteRebuild; 0x465929; 0x4543dc MovieWindowInvalidate |
| Called by | 0x4444f4 MainWindowApplicationActivationChanged; 0x44452d MainWindowActivationChanged; 0x444547 MainWindowPaletteChanged; 0x44455b MainWindowSizeChanged; 0x445199 MainWindowProcedure |
| Data | none |
| Tests |  |

## What it does

Makes, selects and realizes the game palette again (0x439b2c), marks the whole main window for redrawing without erasing its background (InvalidateRect), and redraws the movie window 0x4a75fc when it is open (0x4543dc).

## How it is used

The WM_QUERYNEWPALETTE (0x30f) case of the main window procedure 0x445199 (at 0x4452ab), and called when the window becomes active (0x44452d), when the game is switched back to (0x4444f4), when another window changed the palette (0x444547) and after a size change (0x44455b); UI .155303.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4444a4-0x4444a5
PaletteRebuild 0x439b2c()     # makes, selects and realizes the game palette again ; 0x4444a7
InvalidateRect 0x465929(u32[0x4dd8c4], 0, 0)     # 0x4dd8c4 main window: the whole client area, background not erased ; 0x4444ac-0x4444b6
MovieWindowInvalidate 0x4543dc()     # redraws the movie window 0x4a75fc when it is open ; 0x4444bb
frame pop ebp; ret                                               ; 0x4444c0-0x4444c1
```
