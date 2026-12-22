# 0x44f557 MusicCombatModeStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f557 |
| Name | MusicCombatModeStart |
| Range | 0x44f557-0x44f579 34 sha256:3cdcd5567b0f86f125a7ecb408d17529aac7d38f7ed187f2fbceb6f2974518ce |
| System | 13 |
| File | 13_interface/0x44f557_MusicCombatModeStart.md |
| Status | written |
| Build order | 2 |
| Tracker | 1754 |
| Rules | UI U9.1 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | none |
| Writes | 0x4a04b4:u32 music mode (3 combat); 0x57e150:u32 race track played flag (0); 0x57e14c:u32 time the wait between tracks ends (0) |
| Random | none |
| Calls | 0x44f592 MusicModeSetStopped |
| Called by | 0x452e86 BattleReplayStart |
| Data | none |
| Tests |  |

## What it does

Switches the music to combat: always stops the music (0x44f592), sets the music mode to 3 and clears the race-track-played flag and the end time of the wait between tracks, so the music tick 0x44f5a3 picks one of COMBAT1 to COMBAT3.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44f557-0x44f558
MusicModeSetStopped 0x44f592()     # always, also when combat music already plays ; 0x44f55a
u32[0x4a04b4] music_mode = 3     # combat                        ; 0x44f55f
u32[0x57e150] race_track_played = 0                              ; 0x44f569-0x44f56b
u32[0x57e14c] wait_between_tracks_end_time = 0                   ; 0x44f570-0x44f572
frame pop ebp; ret                                               ; 0x44f577-0x44f578
```
