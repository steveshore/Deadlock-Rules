# 0x44265d ModelessDialogClose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44265d |
| Name | ModelessDialogClose |
| Range | 0x44265d-0x44267d 32 sha256:a8a70df0d95f1ab633e2f45a6a6779e4196083631dd109e07758a9d4ff6d0931 |
| System | 13 |
| File | 13_interface/0x44265d_ModelessDialogClose.md |
| Status | written |
| Build order | 0 |
| Tracker | 1415;206 |
| Rules | UI U6.5; F23.2 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4dd908:u32 handle of the open modeless box (Waiting For Opponents, Re-synching Machines and the other network boxes share it; 0 when none is open) |
| Writes | 0x4dd908:u32 handle of the open modeless box (set to 0 after the box is destroyed) |
| Random | none |
| Calls | 0x4659c5 |
| Called by | 0x438579 SavedGameFileRead; 0x442dd1 MainRoutineAndTurnLoop |
| Data | dialogs.json |
| Tests |  |

## What it does

Closes the shared modeless box, if one is open: DestroyWindow on the handle 0x4dd908, then the handle is set to 0.

## How it is used

Main routine call 56 (0x443322, every turn after the message log is cleared) and the load (0x438639), before the saved game's parts are read.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44265d-0x44265e
if u32[0x4dd908] != 0     # the shared modeless box is open      ; 0x442660-0x442667
    DestroyWindow 0x4659c5(u32[0x4dd908])                        ; 0x442669-0x44266f
    u32[0x4dd908] = 0     # no modeless box open                 ; 0x442674-0x442676
end
frame pop ebp; ret                                               ; 0x44267b-0x44267c
```
