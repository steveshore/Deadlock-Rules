# 0x44ef0a MusicTrackStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44ef0a |
| Name | MusicTrackStart |
| Range | 0x44ef0a-0x44efd4 202 sha256:878443bd5c44ffd3335dcacbec6c31936d1159a38c7e53e36d4a969d20324a3c |
| System | 15 |
| File | 15_sound_video/0x44ef0a_MusicTrackStart.md |
| Status | written |
| Build order | 1 |
| Tracker | 1746 |
| Rules | Assets: audio |
| Arguments | stdcall ret 4; track:i32@[ebp+8] (music track 0 to 27: race x 3 + track 0 to 20, titles 21 to 24, combat 25 to 27) |
| Returns | none |
| Reads | 0x47fad0:u32 Background Music On; 0x4a04b0:i32 music file handle; 0x57e0d0:u32 channel sample handle of channel 0 (music); 0x4a04b4:u32 music mode (1 title); 0x4a0438:ptr music file table (indexed by track); 0x4a020c:ptr SoundDriver slot AIL_init_sample; 0x4a0220:ptr SoundDriver slot AIL_set_sample_playback_rate; 0x4a0224:ptr SoundDriver slot AIL_set_sample_type |
| Writes | 0x4a04b0:i32 music file handle (-1 when the file did not open); 0x47fad0:u32 Background Music On = 0 when the file did not open; 0x57e154:u32 music stream first block still to be read = 1 |
| Random | none |
| Calls | 0x44eee3 MusicChannelEndAndFileClose; indirect@0x44ef31; indirect@0x44ef4b; indirect@0x44ef5b; indirect@0x44ef6e; indirect@0x44ef7e; 0x440878 GameFilePathWithCdFolderBuild; 0x46127c; 0x44e6e2 MusicStreamFeed |
| Called by | 0x44f5a3 MusicNextTrackPickAndStart |
| Data | audio_video.json#tables.music_files; audio_video.json#tables.sound_cells |
| Tests |  |

## What it does

Starts music track t when Background Music On (0x47fad0) is set: closes any open music file (0x44eee3), sets up channel 0 again (AIL_init_sample), at 22,050 Hz with sample type format 2 in title mode (0x4a04b4 = 1) and at 11,025 Hz with format 0 otherwise (flags 0 in both), opens the track's file (name from 0x4a0438[t], resolved by 0x440878, C runtime open binary read-only 0x46127c) into 0x4a04b0, then marks the first block to be read (0x57e154 = 1) and calls the stream feed 0x44e6e2. When the file does not open, Background Music On is set to 0 and the feed stops at once.

## How it is used

Called only by the music tick 0x44f5a3 with the track it picked (spec .128298).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x80     # 128-byte local file name buffer ; 0x44ef0a-0x44ef0d
if u32[0x47fad0] != 0     # Background Music On; when off, jumps to the frame exit ; 0x44ef10-0x44ef17
    if u32[0x4a04b0] != 0xffffffff, MusicChannelEndAndFileClose 0x44eee3()     # a music file is open: end channel 0 and close it ; 0x44ef1d-0x44ef26
    call through u32[0x4a020c](u32[0x57e0d0])     # SoundDriver slot AIL_init_sample on channel 0, the music channel ; 0x44ef2b-0x44ef31
    if u32[0x4a04b4] == 1     # music mode 1: title           ; 0x44ef37-0x44ef3e
        call through u32[0x4a0220](u32[0x57e0d0], 0x5622)     # SoundDriver slot AIL_set_sample_playback_rate: 22,050 Hz ; 0x44ef40-0x44ef4b
        call through u32[0x4a0224](u32[0x57e0d0], 2, 0)     # SoundDriver slot AIL_set_sample_type: format 2, flags 0; then jumps past the else part ; 0x44ef51-0x44ef61
    else
        call through u32[0x4a0220](u32[0x57e0d0], 0x2b11)     # SoundDriver slot AIL_set_sample_playback_rate: 11,025 Hz ; 0x44ef63-0x44ef6e
        call through u32[0x4a0224](u32[0x57e0d0], 0, 0)     # SoundDriver slot AIL_set_sample_type: format 0, flags 0 ; 0x44ef74-0x44ef7e
    end
    i32 track = argument 1     # music track 0 to 27 (music_files) ; 0x44ef8a
    GameFilePathWithCdFolderBuild 0x440878(u32[0x4a0438 + track * 4], address of local_0x80, 0x7f)     # the track's file name into the local buffer, at most 127 characters (the name as it is, or behind the CD path); stdcall ret 0xc ; 0x44ef84-0x44ef89, 0x44ef8d-0x44ef94
    i32 handle = call 0x46127c(address of local_0x80, 0x8000)     # C runtime open, mode 0x8000 binary, read only; -1 on failure; cdecl, add esp 8 ; 0x44ef99-0x44efa7
    u32[0x4a04b0] = handle     # music file                      ; 0x44efaa
    if u32[0x4a04b0] == 0xffffffff, u32[0x47fad0] = 0     # the file did not open: Background Music On is switched off ; 0x44efaf-0x44efba
    u32[0x57e154] = 1     # music stream: the first block is still to be read ; 0x44efbf
    MusicStreamFeed 0x44e6e2()     # music stream feed (stops at once when the file did not open) ; 0x44efc9
end
frame mov esp, ebp; pop ebp; ret 4                               ; 0x44efce-0x44efd1
```
