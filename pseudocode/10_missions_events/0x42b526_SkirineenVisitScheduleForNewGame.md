# 0x42b526 SkirineenVisitScheduleForNewGame
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42b526 |
| Name | SkirineenVisitScheduleForNewGame |
| Range | 0x42b526-0x42b532 12 sha256:54fb7c8daec5dcd841454b237c9c0aea333d6f6cb279bfe0c996c4cedcb3a6b9 |
| System | 10 |
| File | 10_missions_events/0x42b526_SkirineenVisitScheduleForNewGame.md |
| Status | written |
| Build order | 11 |
| Tracker | 961 |
| Rules | Black market |
| Arguments | cdecl, no arguments |
| Returns | none (eax is left as 0x42b445 left it) |
| Reads | none |
| Writes | none (0x42b445 writes the next-visit turn 0x478eb4) |
| Random | none |
| Calls | 0x42b445 SkirineenVisitCheckAndSchedule |
| Called by | 0x44195c GameVariablesReset |
| Data | none |
| Tests | T3-0x42b526-01 |

## What it does

Runs 0x42b445(1), which only sets the black market's next-visit turn; with the turn number at 0 this gives turn 20. Its only draw is the one inside 0x42b445 at 0x42b4e0.

## How it is used

Called by the game reset 0x44195c (at 0x441a76, after the turn number is set to 0), which runs before each new game and before a save is loaded (spec .279251).

## Pseudocode

```
frame push ebp; mov ebp, esp                                          ; 0x42b526-0x42b527
SkirineenVisitCheckAndSchedule 0x42b445(1)     # only set the next-visit turn: one draw ; 0x42b529-0x42b52b
frame pop ebp; ret     # cdecl, no arguments; eax is left as 0x42b445 left it ; 0x42b530-0x42b531
```
