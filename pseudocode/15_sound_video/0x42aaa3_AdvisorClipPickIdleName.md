# 0x42aaa3 AdvisorClipPickIdleName
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42aaa3 |
| Name | AdvisorClipPickIdleName |
| Range | 0x42aaa3-0x42ab60 189 sha256:fe593ead68b0f0a53f455dbdc842230ceb7035c915a82b03930a4ebc2ada4096 |
| System | 15 |
| File | 15_sound_video/0x42aaa3_AdvisorClipPickIdleName.md |
| Status | written |
| Build order | 1 |
| Tracker | 950 |
| Rules | Assets: Videos |
| Arguments | stdcall ret 4; speaker:i32@[ebp+8] (-1 the local player's race, 0 to 6 a race, 7 Skirineen, 8 Oolan; the advisor box speaker 0x4a7610) |
| Returns | ptr@eax pointer to the chosen idle clip's file name (folder and name, without .SMK) |
| Reads | 0x4dd920:u32 local player; 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x47853c:i32 race clip ranges, first clip (situation 0 row, 8 bytes a race); 0x478540:i32 race clip ranges, last clip; 0x478dfc:i32 Skirineen situation 0 (idle) first clip; 0x478e00:i32 Skirineen situation 0 last clip; 0x478e5c:i32 Oolan situation 0 (idle) first clip; 0x478e60:i32 Oolan situation 0 last clip; 0x478e64:i32 Oolan situation 1 (LOOP) first clip; 0x478e68:i32 Oolan situation 1 last clip; 0x499c20:u32 tutorial runs; 0x4a7726:ptr video clip table + 2 file name (8-byte records from 0x4a7724) |
| Writes | none |
| Random | first generator x2 @0x42aafe,0x42ab43 |
| Calls | 0x440696 FirstGeneratorNext |
| Called by | 0x4539a6 VideoFrameStepAndMovieEnd |
| Data | audio_video.json#tables.clip_ranges; audio_video.json#tables.video_clips |
| Tests |  |

## What it does

Picks the idle range of the speaker (situation 0: the local player's race for -1, Skirineen for 7, Oolan for 8, otherwise the speaker read as a race); for Oolan a first draw mod 10 of 0, outside the tutorial, takes the LOOP range (situation 1) instead. Then it returns the file name of clip first + draw mod (last - first + 1) (unsigned).

## How it is used

Called only by the frame step 0x4539a6 (0x453a2f), at the last frame of the advisor box window's movie when no repeat count is left, with the advisor box speaker 0x4a7610; the name gets .SMK and opens in the same window. Draw order: for Oolan two draws of the first generator, the LOOP test (0x42aafe) and then the clip (0x42ab43); for every other speaker one draw, the clip (0x42ab43); it calls nothing else that draws.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x42aaa3-0x42aaa7
i32 speaker = argument 1     # -1 the local player's race, 0 to 6 a race, 7 Skirineen, 8 Oolan ; 0x42aaa8
if speaker == -1     # speaker - (-1) == 0                       ; 0x42aaab-0x42aab0
    # idle clips (situation 0) of the local player's race; the race is read twice
    i32 first_clip = i32[0x47853c + sx8(i8[0x4ed50e + u32[0x4dd920] * 0x25e]) * 8]     # 0x4dd920 local player (imul by 0x12f, then x 2); player record + 2 race ; 0x42aabc-0x42aace
    i32 last_clip = i32[0x478540 + sx8(i8[0x4ed50e + u32[0x4dd920] * 0x25e]) * 8]     # then jumps to the pick ; 0x42aad5-0x42aaee
else if speaker == 7     # (speaker + 1) - 8 == 0                ; 0x42aab2-0x42aab5
    first_clip = i32[0x478dfc]     # Skirineen situation 0, idle ; 0x42aaf0
    last_clip = i32[0x478e00]     # then jumps to the pick       ; 0x42aaf6-0x42aafc
else if speaker == 8     # (speaker + 1) - 9 == 0; any other speaker jumps to the race case ; 0x42aab7-0x42aaba
    u32 loop_draw = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x42aafe
    if loop_draw mod 10 != 0 or u32[0x499c20] != 0     # unsigned remainder; 0x499c20 tutorial runs ; 0x42ab03-0x42ab17
        first_clip = i32[0x478e5c]     # Oolan situation 0, idle ; 0x42ab19
        last_clip = i32[0x478e60]     # then jumps to the pick   ; 0x42ab1f-0x42ab25
    else
        first_clip = i32[0x478e64]     # Oolan situation 1, LOOP ("Any more questions?") ; 0x42ab27
        last_clip = i32[0x478e68]     # then jumps to the pick   ; 0x42ab2d-0x42ab33
    end
else
    first_clip = i32[0x47853c + speaker * 8]     # read as a race: its situation 0 (idle) range ; 0x42ab35
    last_clip = i32[0x478540 + speaker * 8]                      ; 0x42ab3c
end
u32 draw = FirstGeneratorNext 0x440696()     # 0 to 32,767        ; 0x42ab43
i32 clip = first_clip + (draw mod (last_clip - first_clip + 1))     # unsigned division, the remainder kept ; 0x42ab48-0x42ab51
return u32[0x4a7726 + clip * 8]     # pointer to the clip's file name (clip record + 2) ; 0x42ab53
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x42ab5a-0x42ab5d
```
