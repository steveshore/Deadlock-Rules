# 0x4444f4 MainWindowApplicationActivationChanged
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4444f4 |
| Name | MainWindowApplicationActivationChanged |
| Range | 0x4444f4-0x44452d 57 sha256:ecd79a2cb994068186b86a4fb1ad5cda8e9b575390e3ea1a06697b38b183ac45 |
| System | 13 |
| File | 13_interface/0x4444f4_MainWindowApplicationActivationChanged.md |
| Status | written |
| Build order | 7 |
| Tracker | 1468 |
| Rules | UI U2 |
| Arguments | stdcall ret 8; active:u32@[ebp+8] (WM_ACTIVATEAPP's word parameter: 0 when another program becomes active); long_parameter:u32@[ebp+0xc] (not read) |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x4444d1 MouseModeCancelAndMoviesClose; 0x46598f; 0x465929; 0x4444a4 MainWindowPaletteRealizeAndRedraw; 0x44f4b7 SoundResumeForReason |
| Called by | 0x445199 MainWindowProcedure |
| Data | none |
| Tests |  |

## What it does

Handles the main window's WM_ACTIVATEAPP. When another program becomes active it runs the Esc routine with the sound pause (0x4444d1 with 1); when the game comes back it marks the active window, if any, for redrawing, redoes the palette and redraws (0x4444a4), and lifts the sound pause of reason 2 (0x44f4b7).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x4444f4-0x4444f7
if argument 1 == 0     # another program becomes active      ; 0x4444f8-0x4444fc
    MouseModeCancelAndMoviesClose 0x4444d1(1)     # 1 = also pause the sound; then jumps to the frame exit ; 0x4444fe-0x444505
else
    u32 active_window = GetActiveWindow 0x46598f()           ; 0x444507-0x44450c
    if active_window != 0                                    ; 0x44450e-0x444510
        InvalidateRect 0x465929(active_window, 0, 0)     # the whole client area, without erasing the background ; 0x444512-0x444517
    end
    MainWindowPaletteRealizeAndRedraw 0x4444a4()             ; 0x44451c
    SoundResumeForReason 0x44f4b7(2)     # pause reason 2, window inactive ; 0x444521-0x444523
end
frame pop ebx; pop ebp; ret 8                                ; 0x444528-0x44452a
```
