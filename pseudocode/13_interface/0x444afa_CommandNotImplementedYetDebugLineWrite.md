# 0x444afa CommandNotImplementedYetDebugLineWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x444afa |
| Name | CommandNotImplementedYetDebugLineWrite |
| Range | 0x444afa-0x444b09 15 sha256:32a8d255d3b12f76cb118f2996d116fe09eaa9cedd788327ccda6a20e8ec8361 |
| System | 13 |
| File | 13_interface/0x444afa_CommandNotImplementedYetDebugLineWrite.md |
| Status | written |
| Build order | 2 |
| Tracker | 1479 |
| Rules | F37.1; UI U3.2 |
| Arguments | cdecl, none |
| Returns | none (eax holds whatever 0x430287 left) |
| Reads | none |
| Writes | none (DEBUG.TXT gets a line through 0x430287 and 0x430140) |
| Random | none |
| Calls | 0x430287 DebugLogMessageWrite |
| Called by | 0x444b09 MainWindowCommand |
| Data | none |
| Tests |  |

## What it does

Command 806: writes the line 'Turn nnn: Not Implemented Yet' at the end of DEBUG.TXT (0x430287, which calls 0x430140: fopen mode 'a', 'Turn %3d: ' with the turn 0x4ed500, then the text); it shows nothing on screen.

## How it is used

Reached only from case 806 of the main window's command switch 0x444b09 (call at 0x444fc2); no menu item, key or toolbar button sends 806, so it never runs in play.

## Pseudocode

```
frame push ebp; mov ebp, esp                                  ; 0x444afa-0x444afb
DebugLogMessageWrite 0x430287(0x480103)     # writes "Turn nnn: Not Implemented Yet" as a line at the end of DEBUG.TXT (0x430140); no box is shown ; 0x444afd-0x444b02
frame pop ebp; ret                                            ; 0x444b07-0x444b08
```
