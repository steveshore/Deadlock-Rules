# 0x44f592 MusicModeSetStopped
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f592 |
| Name | MusicModeSetStopped |
| Range | 0x44f592-0x44f5a3 17 sha256:b1c34213f91979ba828f45c66192b1f120e88f89e92c05caa1cd664b16651256 |
| System | 15 |
| File | 15_sound_video/0x44f592_MusicModeSetStopped.md |
| Status | written |
| Build order | 1 |
| Tracker | 1756 |
| Rules | UI U11.2 |
| Arguments | none |
| Returns | none |
| Reads | none |
| Writes | 0x4a04b4:u32 music mode = 0 (stopped) |
| Random | none |
| Calls | 0x44eee3 MusicChannelEndAndFileClose |
| Called by | 0x440fac GameCloseAndResourcesFree; 0x441680 NewGamePlayersAndWorldSetup; 0x44f52c MusicRaceModeStart; 0x44f557 MusicCombatModeStart |
| Data | audio_video.json#tables.sound_cells |
| Tests | T3-0x44f592-01 |

## What it does

Stops the music: ends channel 0 and closes the music file (0x44eee3), then sets the music mode 0x4a04b4 to 0, so the music tick 0x44f5a3 starts no new track.

## How it is used

Called at program exit (0x440fd0 in 0x440fac) and before Select Your Race (0x4417a5 in NewGamePlayersAndWorldSetup 0x441680), UI U11.2 (mghqw6rscwp.96835, .97154); and first by the race mode 0x44f52c and the combat mode 0x44f557 before they set their mode.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44f592-0x44f593
MusicChannelEndAndFileClose 0x44eee3()     # end channel 0 and close the music file ; 0x44f595
u32[0x4a04b4] = 0     # music mode 0: stopped                    ; 0x44f59a-0x44f59c
frame pop ebp; ret                                               ; 0x44f5a1-0x44f5a2
```
