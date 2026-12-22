# 0x43de10 SetupStateSixteenToSeventeen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43de10 |
| Name | SetupStateSixteenToSeventeen |
| Range | 0x43de10-0x43de16 6 sha256:22954e48ba4d89914bc8c4663a473a80db700de51e9090145042da6fcbabdf10 |
| System | 1 |
| File | 01_setup_world/0x43de10_SetupStateSixteenToSeventeen.md |
| Status | written |
| Build order | 0 |
| Tracker | 1327 |
| Rules | F29.3 |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax 17, the next setup state |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x43de1c SetupStateMachineRun |
| Data | none |
| Tests |  |

## What it does

Setup state 16 (spec F29.3): does nothing but go on to state 17.

## How it is used

16 is also returned directly by the host session state 12 (0x43d9b2, at 0x43db53).

## Pseudocode

```
return 17     # next setup state: 17 (0x43de16)                  ; 0x43de10
frame ret                                                        ; 0x43de15
```
