# 0x44f52c MusicRaceModeStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f52c |
| Name | MusicRaceModeStart |
| Range | 0x44f52c-0x44f557 43 sha256:386e71db7e3402fe3112414576e8b0bf2a263a2499d5c4a541a63d0cc08eda38 |
| System | 13 |
| File | 13_interface/0x44f52c_MusicRaceModeStart.md |
| Status | written |
| Build order | 2 |
| Tracker | 1753;187 |
| Rules | UI U9.4 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x4a04b4:u32 music mode (0 stopped, 2 race theme, 3 combat) |
| Writes | 0x4a04b4:u32 music mode (2); 0x57e150:u32 race track played flag (0); 0x57e14c:u32 time the wait between tracks ends (0) |
| Random | none |
| Calls | 0x44f592 MusicModeSetStopped |
| Called by | 0x442dd1 MainRoutineAndTurnLoop; 0x452f5a BattleReplayEnd |
| Data | none |
| Tests |  |

## What it does

Switches the music to the race theme: unless the music mode is already 2, stops the music (0x44f592), sets mode 2 and clears the race-track-played flag and the end time of the wait between tracks, so the music tick 0x44f5a3 picks the next track.

## How it is used

Called when a game starts or loads (0x443174 in 0x442dd1) and when the battle report closes (0x452f8e in 0x452f5a).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44f52c-0x44f52d
if u32[0x4a04b4] music_mode == 2, return     # already the race theme: the track playing goes on; jumps to the frame exit ; 0x44f52f-0x44f536
MusicModeSetStopped 0x44f592()                                   ; 0x44f538
u32[0x4a04b4] = 2     # race theme                               ; 0x44f53d
u32[0x57e150] race_track_played = 0                              ; 0x44f547-0x44f549
u32[0x57e14c] wait_between_tracks_end_time = 0                   ; 0x44f54e-0x44f550
frame pop ebp; ret                                               ; 0x44f555-0x44f556
```
