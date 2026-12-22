# 0x44f5a3 MusicNextTrackPickAndStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f5a3 |
| Name | MusicNextTrackPickAndStart |
| Range | 0x44f5a3-0x44f6c5 290 sha256:8d2af53afe141c9d3709aa33447c5272580e9080695968baf9897efd702b3f3c |
| System | 15 |
| File | 15_sound_video/0x44f5a3_MusicNextTrackPickAndStart.md |
| Status | written |
| Build order | 2 |
| Tracker | 1757 |
| Rules | Assets: audio |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x57e0d0:u32 channel 0 sample handle (music; 0 when none was opened); 0x4a0208:ptr SoundDriver slot AIL_sample_status; 0x4b4cac:u32 MPLAYER mode; 0x4a04a8:u32 voice chat started; 0x4b4cc4:ptr MPSCanPlaySoundNow of Mpsound.dll; 0x4a04b4:u32 music mode (0 stopped, 1 title, 2 race, 3 combat); 0x4a04b8:u32 sound paused (0 or 1); 0x47fad0:u32 Background Music On; 0x57e150:u32 race track played flag; 0x57e14c:i32 time the wait between tracks ends (timeGetTime milliseconds, compared signed); 0x47fa78:ptr local player record; local player record + 2 (i8 race 0 to 6) |
| Writes | 0x57e150:u32 race track played flag (0 when a race track's end is seen, 1 when a race track is picked); 0x57e14c:i32 time the wait between tracks ends (now + 0 to 75,000 milliseconds in steps of 15,000) |
| Random | first generator x4 @0x44f62f,0x44f662,0x44f66f,0x44f6a8 |
| Calls | indirect@0x44f5b7; indirect@0x44f5d1; 0x465b81; 0x440696 FirstGeneratorNext; 0x44ef0a MusicTrackStart |
| Called by | 0x44e7fa SoundTick |
| Data | audio_video.json#tables.music_files; audio_video.json#tables.sound_cells |
| Tests |  |

## What it does

The music tick (Assets: audio, Music .126820): when channel 0's track has ended (AIL_sample_status 2; the test is skipped when channel 0 has no sample handle), a music mode is set, sound is not paused, Background Music On is set and, in MPLAYER mode with voice chat started, MPSCanPlaySoundNow says yes, it starts the next track. After a race track it first draws the wait (draw mod 6 x 15,000 milliseconds added to timeGetTime); once timeGetTime is past the wait end (signed compare) it picks the track for the mode, title 21 + (draw & 3), race race x 3 + (draw mod 10: 0 to 5 track 1, 6 to 8 track 2, 9 track 3, and marks a race track played), combat 25 + draw mod 3, and starts it with MusicTrackStart 0x44ef0a.

## How it is used

Called only by the sound tick 0x44e7fa (at 0x44e87c), which runs on every 66 milliseconds main window timer tick and from the drawing loops. It draws at most once per call, from the first generator: the wait draw (0x44f62f) on the first call that finds a race track ended, or one track draw (0x44f662 title, 0x44f66f race, 0x44f6a8 combat) when a track starts; MusicTrackStart draws nothing. With a sound device these draws happen only at track ends and mode changes (the modes are set by 0x44f52c race, 0x44f557 combat, 0x44f579 title, which also clear the flag and the wait end, so the new mode's first track starts at the next tick).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi       ; 0x44f5a3-0x44f5a7
# u32[0x4a04b4] music mode: 0 stopped, 1 title, 2 race (game), 3 combat; u32[0x57e150] race track played flag; i32[0x57e14c] time the wait between tracks ends (timeGetTime milliseconds)
# music_status (ebx) is set only when channel 0 has a sample handle, and read only then
if u32[0x57e0d0] != 0     # channel 0 sample handle (music) ; 0x44f5a8-0x44f5af
    u32 music_status = call through u32[0x4a0208](u32[0x57e0d0])     # SoundDriver slot AIL_sample_status(channel 0): 2 done, 4 playing, 8 stopped ; 0x44f5b1-0x44f5bd
end
if u32[0x4b4cac] != 0 and u32[0x4a04a8] != 0     # MPLAYER mode and voice chat started ; 0x44f5bf-0x44f5cf
    if call through u32[0x4b4cc4]() == 0, return     # MPSCanPlaySoundNow of Mpsound.dll says no; jumps to the frame exit ; 0x44f5d1-0x44f5d9
end
if u32[0x57e0d0] != 0 and music_status != 2, return     # channel 0 has a sample handle and its track has not ended (status not 2 done); with no handle the test is skipped ; 0x44f5df-0x44f5eb
if u32[0x4a04b4] == 0, return     # music mode 0: stopped    ; 0x44f5f1-0x44f5f8
if u32[0x4a04b8] != 0, return     # sound paused (any pause reason) ; 0x44f5fe-0x44f605
if u32[0x47fad0] == 0, return     # Background Music On is off ; 0x44f60b-0x44f612
i32 now = timeGetTime 0x465b81()     # milliseconds since Windows started, compared signed below ; 0x44f618-0x44f61d
if u32[0x57e150] != 0     # a race track was playing and has now ended: draw the wait before the next one ; 0x44f61f-0x44f626
    u32[0x57e150] = 0                                        ; 0x44f628-0x44f62a
    u32 wait_draw = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x44f62f
    u32 wait_steps = wait_draw mod 6     # unsigned division, remainder kept: 0 to 5 ; 0x44f634-0x44f63b
    i32[0x57e14c] = wait_steps * 15000 + now     # wait 0, 15, 30, 45, 60 or 75 seconds; signed multiply, lower 32 bits kept; the sum wraps ; 0x44f63d-0x44f645
end
if now <= i32[0x57e14c] (signed), return     # the wait has not passed (also when it was just drawn as 0) ; 0x44f64a-0x44f650
# the mode is counted down by 1 three times to pick the branch (0x44f652-0x44f65e)
if u32[0x4a04b4] == 1     # title mode                     ; 0x44f652-0x44f658
    u32 title_draw = FirstGeneratorNext 0x440696()           ; 0x44f662
    i32 track = (title_draw & 3) + 0x15     # tracks 21 to 24: TITLE1 to TITLE4; then jumps to the track start ; 0x44f667-0x44f66d
else if u32[0x4a04b4] == 2     # race (game) mode       ; 0x44f65a-0x44f65b
    u32 race_draw = FirstGeneratorNext 0x440696()            ; 0x44f66f
    i32 tenth = race_draw mod 10     # unsigned division, remainder kept: 0 to 9 ; 0x44f674-0x44f67d
    track = sx8(i8[u32[0x47fa78] + 2]) * 3     # local player record pointer; + 2 race 0 to 6: the race's first track ; 0x44f67f-0x44f689
    if tenth >= 9 (signed)     # 1 in 10: the race's track 3 ; 0x44f68c-0x44f68f
        track = track + 2     # then jumps over the else part ; 0x44f691-0x44f694
    else if tenth >= 6 (signed)     # 3 in 10: the race's track 2; else (6 in 10) track 1 ; 0x44f696-0x44f699
        track = track + 1                                    ; 0x44f69b
    end
    u32[0x57e150] = 1     # race track played: when it ends, the next tick draws a wait; then jumps to the track start ; 0x44f69c-0x44f6a6
else if u32[0x4a04b4] == 3     # combat mode; any other mode jumps straight to the track start (0x44f660) ; 0x44f65d-0x44f660
    u32 combat_draw = FirstGeneratorNext 0x440696()          ; 0x44f6a8
    track = (combat_draw mod 3) + 0x19     # unsigned division, remainder kept; tracks 25 to 27: COMBAT1 to COMBAT3 ; 0x44f6ad-0x44f6b8
else
    # track is never set here (esi as the caller left it); the mode is only ever 0 to 3 (written at 0x44f53d, 0x44f55f, 0x44f579, 0x44f59c), so this is not reached
end
MusicTrackStart 0x44ef0a(track)                              ; 0x44f6bb-0x44f6bc
frame pop esi; pop ebx; pop ebp; ret                         ; 0x44f6c1-0x44f6c4
```
