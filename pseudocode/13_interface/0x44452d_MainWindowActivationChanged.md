# 0x44452d MainWindowActivationChanged
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44452d |
| Name | MainWindowActivationChanged |
| Range | 0x44452d-0x444547 26 sha256:ec17b6a8c9cf9d13287eda58c56a41cf77df578de1278c5cd2c4de9cb98f54a4 |
| System | 13 |
| File | 13_interface/0x44452d_MainWindowActivationChanged.md |
| Status | written |
| Build order | 6 |
| Tracker | 1469 |
| Rules | UI U2 |
| Arguments | stdcall ret 8; activation:u16@[ebp+8] (WM_ACTIVATE's word parameter, lower 16 bits: 0 when the window becomes inactive); long_parameter:u32@[ebp+0xc] (not read) |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x4444c2 PointerPictureRemoveAndBalloonHelpClose; 0x4444a4 MainWindowPaletteRealizeAndRedraw |
| Called by | 0x445199 MainWindowProcedure |
| Data | none |
| Tests |  |

## What it does

Handles the main window's WM_ACTIVATE. When the window becomes inactive it takes any picture off the pointer and closes the balloon help (0x4444c2); when it becomes active it redoes the palette and redraws (0x4444a4).

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x44452d-0x44452e
if u16 argument 1 == 0     # the window becomes inactive (lower 16 bits of WM_ACTIVATE's word parameter) ; 0x444530-0x444535
    PointerPictureRemoveAndBalloonHelpClose 0x4444c2()     # then jumps to the frame exit ; 0x444537-0x44453c
else
    MainWindowPaletteRealizeAndRedraw 0x4444a4()             ; 0x44453e
end
frame pop ebp; ret 8                                         ; 0x444543-0x444544
```
