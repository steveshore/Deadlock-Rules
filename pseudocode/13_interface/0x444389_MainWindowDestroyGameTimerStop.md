# 0x444389 MainWindowDestroyGameTimerStop
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x444389 |
| Name | MainWindowDestroyGameTimerStop |
| Range | 0x444389-0x4443b5 44 sha256:1cd0db5fb9737accbc7da20e27763c74b81223dfeccae0f5c68640c3478fa577 |
| System | 13 |
| File | 13_interface/0x444389_MainWindowDestroyGameTimerStop.md |
| Status | written |
| Build order | 0 |
| Tracker | 1462 |
| Rules | UI U2 |
| Arguments | stdcall ret 4; window:u32@[ebp+8] (the main window) |
| Returns | none (eax holds KillTimer's result, not read) |
| Reads | none |
| Writes | 0x4dd918:u32 quit flag (1); 0x4dd91c:u32 exit flag (1); 0x4dd8c4:u32 main window (0) |
| Random | none |
| Calls | 0x465941 |
| Called by | 0x445199 MainWindowProcedure |
| Data | none |
| Tests |  |

## What it does

Handles the main window's destroy message: sets the quit flag and the exit flag, clears the main window handle and stops the game timer, id 1.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x444389-0x44438a
u32[0x4dd918] quit_flag = 1                                  ; 0x44438c
u32[0x4dd91c] exit_flag = 1                                  ; 0x444396
u32[0x4dd8c4] main_window = 0                                ; 0x4443a0-0x4443a2
KillTimer 0x465941(argument 1, 1)     # the game timer, id 1 ; 0x4443a7-0x4443ac
frame pop ebp; ret 4                                         ; 0x4443b1-0x4443b2
```
