# 0x43d135 SetupStateOneToStartMenu
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43d135 |
| Name | SetupStateOneToStartMenu |
| Range | 0x43d135-0x43d13b 6 sha256:7140f35dee6220b79b12aecc27acf5105bf3b77d1588e89fce345de7c16c72b7 |
| System | 1 |
| File | 01_setup_world/0x43d135_SetupStateOneToStartMenu.md |
| Status | written |
| Build order | 0 |
| Tracker | 1308 |
| Rules | F29.3 |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax 2, the next setup state (the start menu, 0x43d264) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x43de1c SetupStateMachineRun |
| Data | none |
| Tests |  |

## What it does

Setup state 1 (spec F29.3): goes straight on to state 2, the start menu.

## How it is used

State 1 is the first state of an ordinary launch (neither MPLAYER nor TEN) in the setup state machine 0x43de1c.

## Pseudocode

```
return 2     # next setup state: 2, the start menu (0x43d264)     ; 0x43d135
frame ret                                                        ; 0x43d13a
```
