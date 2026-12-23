# 0x44f579 MusicTitleModeStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f579 |
| Name | MusicTitleModeStart |
| Range | 0x44f579-0x44f592 25 sha256:168c3692ac42b5ddcbdcc6c19fdd04581f04b93d94084498660682936b800969 |
| System | 15 |
| File | 15_sound_video/0x44f579_MusicTitleModeStart.md |
| Status | written |
| Build order | 0 |
| Tracker | 1755;170 |
| Rules | UI U11.2; Appendix: Developer labels |
| Arguments | cdecl, none |
| Returns | none |
| Reads | none |
| Writes | 0x4a04b4:u32 music mode (1 title); 0x57e150:u32 race track played flag (0); 0x57e14c:u32 time the wait between tracks ends (0) |
| Random | none |
| Calls | none |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

Sets the music mode 0x4a04b4 to 1 (title music, TITLE1 to TITLE4) and clears the race track played flag 0x57e150 and the end of the wait between tracks 0x57e14c; the music tick 0x44f5a3 then picks and starts a title track.

## How it is used

Called before every start menu: after the introduction videos at start-up and again each time the program returns to the start menu (0x4430a3, reached from 0x44344e; developer label StartIntroMusic, UI mghqw6rscwp.96723).

## Pseudocode

```
u32[0x4a04b4] = 1     # music mode: 1 title                      ; 0x44f579
u32[0x57e150] = 0     # race track played flag                   ; 0x44f583-0x44f585
u32[0x57e14c] = 0     # time the wait between tracks ends        ; 0x44f58a-0x44f58c
frame ret                                                        ; 0x44f591
```
