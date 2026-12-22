# 0x412dc2 ComputerPlayerMinistersNewGameStepsRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x412dc2 |
| Name | ComputerPlayerMinistersNewGameStepsRun |
| Range | 0x412dc2-0x412de5 35 sha256:03561b590d062c3279b9285369d134ce4fdf1164bc242bad32dc125bad016630 |
| System | 12 |
| File | 12_computer_players/0x412dc2_ComputerPlayerMinistersNewGameStepsRun.md |
| Status | written |
| Build order | 1 |
| Tracker | 487 |
| Rules | F33.16 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x417ef9 DefenseMinisterNewGameStepEmpty; 0x41b773 WarMinisterNewGameStepUnreadBlockClear; 0x41885c GovernmentMinisterNewGameStepEmpty; 0x418054 CommerceMinisterNewGameStepEmpty; 0x41956d LaborMinisterNewGameStepEmpty; 0x419a81 TechnologyMinisterNewGameResearchWishesReset |
| Called by | 0x41214f ComputerPlayerGameVariablesReset |
| Data | none |
| Tests | T3-0x412dc2-01 |

## What it does

Runs the six ministers' new-game steps in the order Defense 0x417ef9, War 0x41b773, Government 0x41885c, Commerce 0x418054, Labor 0x41956d, Technology 0x419a81; only the War step (clears an unread block) and the Technology step (research counters and starting wishes) do anything.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x412dc2-0x412dc3
DefenseMinisterNewGameStepEmpty 0x417ef9()                       ; 0x412dc5
WarMinisterNewGameStepUnreadBlockClear 0x41b773()                ; 0x412dca
GovernmentMinisterNewGameStepEmpty 0x41885c()                    ; 0x412dcf
CommerceMinisterNewGameStepEmpty 0x418054()                      ; 0x412dd4
LaborMinisterNewGameStepEmpty 0x41956d()                         ; 0x412dd9
TechnologyMinisterNewGameResearchWishesReset 0x419a81()          ; 0x412dde
frame pop ebp; ret                                               ; 0x412de3-0x412de4
```
