# 0x43d4d3 SetupStateFiveEmailNotImplemented
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43d4d3 |
| Name | SetupStateFiveEmailNotImplemented |
| Range | 0x43d4d3-0x43d4e7 20 sha256:66c4843b6d2337e9ca2dc57126d801a62383e56825d224f05577e545400cf627 |
| System | 1 |
| File | 01_setup_world/0x43d4d3_SetupStateFiveEmailNotImplemented.md |
| Status | written |
| Build order | 2 |
| Tracker | 1314 |
| Rules | F29.3; UI U6.6 |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax 3, the next setup state (Game Style) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x430287 DebugLogMessageWrite |
| Called by | 0x43de1c SetupStateMachineRun |
| Data | strings.json#tables.code_literals; dialogs.json |
| Tests |  |

## What it does

Setup state 5, the E-mail choice of Game Style (spec F29.3 .424262): writes the line "Not Implemented." (0x47f443) to the debug log DEBUG.TXT through 0x430287 and goes back to Game Style (state 3); nothing is shown to the player.

## How it is used

Returned only by Game Style's button 12 (0x43d42a), and Game Style is returned only by this state, so neither is reached (UI U6.6).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43d4d3-0x43d4d4
DebugLogMessageWrite 0x430287(0x47f443 text "Not Implemented.")     # debug log line: writes "Turn %3d: " with the turn number, then the text, to DEBUG.TXT; nothing is shown ; 0x43d4d6-0x43d4db
return 3     # setup state 3, Game Style                         ; 0x43d4e0
frame pop ebp; ret                                               ; 0x43d4e5-0x43d4e6
```
