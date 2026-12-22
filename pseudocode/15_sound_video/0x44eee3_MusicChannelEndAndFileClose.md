# 0x44eee3 MusicChannelEndAndFileClose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44eee3 |
| Name | MusicChannelEndAndFileClose |
| Range | 0x44eee3-0x44ef0a 39 sha256:7d7b3ee4de1a099bf56e0e29c6091d38d91186b71cde90dfbbfd68524a866976 |
| System | 15 |
| File | 15_sound_video/0x44eee3_MusicChannelEndAndFileClose.md |
| Status | written |
| Build order | 0 |
| Tracker | 1745 |
| Rules | UI U11.2 |
| Arguments | none |
| Returns | none |
| Reads | 0x57e0d0:u32 channel sample handle of channel 0 (music); 0x4a0238:ptr SoundDriver slot AIL_end_sample; 0x4a04b0:i32 music file handle (-1 none) |
| Writes | 0x4a04b0:i32 music file handle = -1 |
| Random | none |
| Calls | indirect@0x44eeec; 0x46126c |
| Called by | 0x44ef0a MusicTrackStart; 0x44f592 MusicModeSetStopped |
| Data | audio_video.json#tables.sound_cells |
| Tests |  |

## What it does

Stops the music: ends the sample of channel 0 (AIL_end_sample, slot 0x4a0238), closes the music file with the C runtime close (0x46126c) and sets the music file handle 0x4a04b0 to -1 (none).

## How it is used

Called by the track start 0x44ef0a only when a file is open, and by MusicModeSetStopped 0x44f592 without that test.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44eee3-0x44eee4
call through u32[0x4a0238](u32[0x57e0d0])     # SoundDriver slot AIL_end_sample on channel 0, the music channel ; 0x44eee6-0x44eeec
call 0x46126c(u32[0x4a04b0])     # C runtime close of the music file handle (also when it is -1, none open); cdecl, pop ecx removes the argument ; 0x44eef2-0x44eefd
u32[0x4a04b0] = 0xffffffff     # music file: none               ; 0x44eefe
frame pop ebp; ret                                               ; 0x44ef08-0x44ef09
```
