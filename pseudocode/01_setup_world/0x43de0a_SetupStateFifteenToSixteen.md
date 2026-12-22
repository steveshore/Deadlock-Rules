# 0x43de0a SetupStateFifteenToSixteen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43de0a |
| Name | SetupStateFifteenToSixteen |
| Range | 0x43de0a-0x43de10 6 sha256:75f533bd3e59de2588c8f1901e45a3eea6688bc16b7ecaf3dcaf4d49cf4f3d49 |
| System | 1 |
| File | 01_setup_world/0x43de0a_SetupStateFifteenToSixteen.md |
| Status | written |
| Build order | 0 |
| Tracker | 1326 |
| Rules | F29.3 |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax 16, the next setup state |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x43de1c SetupStateMachineRun |
| Data | none |
| Tests |  |

## What it does

Setup state 15 (spec F29.3): does nothing but go on to state 16.

## How it is used

States 15, 16 and 17 pass straight on to 18 (the game starts). 15 is returned by the start menu (Quick Start, Tutorial, 0x43d264), Planet Type 0x43d7fc, World Creation 0x43d8e4, the host session 0x43d9b2, joining 0x43dd46 and the MPLAYER start 0x410aff; a loaded game (0x43ddcd) returns 18 directly.

## Pseudocode

```
return 16     # next setup state: 16 (0x43de10)                  ; 0x43de0a
frame ret                                                        ; 0x43de0f
```
