# 0x43de16 SetupStateSeventeenToGameStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43de16 |
| Name | SetupStateSeventeenToGameStart |
| Range | 0x43de16-0x43de1c 6 sha256:8e3e785d41dddc521601c78e6b419295110be69e63907076843ba16e092e98c9 |
| System | 1 |
| File | 01_setup_world/0x43de16_SetupStateSeventeenToGameStart.md |
| Status | written |
| Build order | 0 |
| Tracker | 1328 |
| Rules | F29.3 |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax 18, the setup state that ends setup and starts the game |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x43de1c SetupStateMachineRun |
| Data | none |
| Tests |  |

## What it does

Setup state 17 (spec F29.3): does nothing but go on to state 18, which ends setup and starts the game.

## Pseudocode

```
return 18     # next setup state: 18, setup ends and the game starts ; 0x43de16
frame ret                                                        ; 0x43de1b
```
