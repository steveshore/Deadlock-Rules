# 0x439bc0 PaletteRebuildAndMainWindowInvalidate
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x439bc0 |
| Name | PaletteRebuildAndMainWindowInvalidate |
| Range | 0x439bc0-0x439be5 37 sha256:e875246274aa2e3de847d0ac4b32fcb2445099e72df6bc7866a8fddf4841b0ff |
| System | 13 |
| File | 13_interface/0x439bc0_PaletteRebuildAndMainWindowInvalidate.md |
| Status | written |
| Build order | 3 |
| Tracker | 1235 |
| Rules | UI U6.2 |
| Arguments | cdecl; none |
| Returns | i32@eax 1 when the palette was realized in the main window's device context; 0 when the device context or the palette is missing (from 0x439bac) |
| Reads | 0x4dd8d8:u32 main window device context; 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x439bac PaletteRebuildAndRealizeInDeviceContext; 0x465929 |
| Called by | 0x410aff SetupStateNineteenMplayerLaunch; 0x43965c WorldTerrainColorPaletteLoad; 0x43c940 StillPictureWindowMake; 0x43d264 SetupStateTwoStartMenu; 0x43d7fc SetupPlanetTypeDialogRun; 0x43de1c SetupStateMachineRun; 0x440ce2 MainWindowCreate; 0x440e56 SalesPitchDialogProcedure; 0x442c84 MemoryAvailableCheckAndSmallSpritesApply; 0x4546ad AdvisorClipStillPictureShow |
| Data | none |
| Tests |  |

## What it does

Rebuilds the game palette from the live color table 0x4afbf0, realizes it in the main window's device context (0x439bac) and marks the whole main window for repainting without erasing.

## How it is used

Its callers run it after changing the live color table: the menu colors at the setup steps and start screens, the planet's terrain colors, and the colors of still and advisor pictures.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x439bc0-0x439bc3
i32 realized = PaletteRebuildAndRealizeInDeviceContext 0x439bac(u32[0x4dd8d8] main_window_device_context)     # 1 realized, 0 no device context or no palette ; 0x439bc4-0x439bcf
InvalidateRect 0x465929(u32[0x4dd8c4] main_window, 0, 0)     # the whole window, without erasing ; 0x439bd1-0x439bdb
return realized                                              ; 0x439be0
frame pop ebx; pop ebp; ret                                  ; 0x439be2-0x439be4
```
