# 0x442622 MainWindowChildWindowsDestroy
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x442622 |
| Name | MainWindowChildWindowsDestroy |
| Range | 0x442622-0x44265d 59 sha256:0e7136a8c132580c35bd149644cc4c73cf209566417951ca890653f6dc18dd6e |
| System | 13 |
| File | 13_interface/0x442622_MainWindowChildWindowsDestroy.md |
| Status | written |
| Build order | 0 |
| Tracker | 1414 |
| Rules | UI U1.5 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4dd8c8:u32 toolbar window; 0x4dd8cc:u32 map-area window |
| Writes | 0x4dd8c8:u32 toolbar window (set to 0); 0x4dd8cc:u32 map-area window (set to 0) |
| Random | none |
| Calls | 0x4659c5 |
| Called by | 0x440fac GameCloseAndResourcesFree; 0x441073 ProgramExitCleanUpAndQuit; 0x454473 MovieVictoryOrDefeatPlay |
| Data | none |
| Tests |  |

## What it does

Destroys the toolbar window and then the map-area window, each only when it exists, and clears their handles.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x442622-0x442623
if u32[0x4dd8c8] toolbar_window != 0 ; 0x442625-0x44262c
    DestroyWindow 0x4659c5(u32[0x4dd8c8]) ; 0x44262e-0x442634
    u32[0x4dd8c8] toolbar_window = 0 ; 0x442639-0x44263b
end
if u32[0x4dd8cc] map_area_window != 0 ; 0x442640-0x442647
    DestroyWindow 0x4659c5(u32[0x4dd8cc]) ; 0x442649-0x44264f
    u32[0x4dd8cc] map_area_window = 0 ; 0x442654-0x442656
end
frame pop ebp; ret ; 0x44265b-0x44265c
```
