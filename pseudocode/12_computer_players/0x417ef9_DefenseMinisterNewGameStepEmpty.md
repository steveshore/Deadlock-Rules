# 0x417ef9 DefenseMinisterNewGameStepEmpty
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x417ef9 |
| Name | DefenseMinisterNewGameStepEmpty |
| Range | 0x417ef9-0x417efa 1 sha256:ae3f4619b0413d70d3004b9131c3752153074e45725be13b9a148978895e359e |
| System | 12 |
| File | 12_computer_players/0x417ef9_DefenseMinisterNewGameStepEmpty.md |
| Status | written |
| Build order | 0 |
| Tracker | 571 |
| Rules | F33.16 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x412dc2 ComputerPlayerMinistersNewGameStepsRun |
| Data | none |
| Tests | T3-0x417ef9-01 |

## What it does

Does nothing (a lone ret). It is the Defense minister's new-game step, the first of the six steps that 0x412dc2 runs at a new game.

## Pseudocode

```
frame ret     # empty: does nothing                          ; 0x417ef9
```
