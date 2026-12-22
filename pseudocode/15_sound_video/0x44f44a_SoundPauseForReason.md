# 0x44f44a SoundPauseForReason
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f44a |
| Name | SoundPauseForReason |
| Range | 0x44f44a-0x44f4b7 109 sha256:49085dce8aa9dd26e7107939d572c2bc03c2ca2a2d6928cd1a4bc7e0435cde2e |
| System | 15 |
| File | 15_sound_video/0x44f44a_SoundPauseForReason.md |
| Status | written |
| Build order | 0 |
| Tracker | 1751 |
| Rules | UI U11.1 |
| Arguments | stdcall ret 4; reason:u32@[ebp+8] (pause reason bit: 1 video playing, 2 window inactive, 4 voice chat) |
| Returns | none |
| Reads | 0x57e0fc:u32 WAIL32.DLL module handle (0 when the sound library is not loaded); 0x4b4cac:u32 MPLAYER mode; 0x4a04a8:u32 voice chat started; 0x4b4cc4:ptr MPSCanPlaySoundNow of Mpsound.dll; 0x4a04bc:u32 pause reason bits; 0x57e0f0:i32 count of sample handles opened; 0x57e0d0-0x57e0f0 sample handles (8 of u32, one per channel); 0x4a0208:ptr AIL_sample_status; 0x4a0230:ptr AIL_stop_sample |
| Writes | 0x4a04bc:u32 pause reason bits (the reason is added); 0x4a04b8:u32 sound paused (set to 1) |
| Random | none |
| Calls | indirect@0x44f469; indirect@0x44f487; indirect@0x44f499 |
| Called by | 0x4444d1 MouseModeCancelAndMoviesClose; 0x44e60c SoundVoiceChatPushToTalkPoll; 0x44e7fa SoundTick |
| Data | audio_video.json#tables.sound_cells |
| Tests |  |

## What it does

Pauses game sound for a reason (UI U11.1): adds the reason bit to 0x4a04bc, stops every sample handle whose status is 4 (playing) and sets the paused flag 0x4a04b8 to 1. Nothing is done when the sound library is not loaded; in MPLAYER mode with voice chat started and MPSCanPlaySoundNow saying no, only the paused flag is set.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                 ; 0x44f44a-0x44f44d
if u32[0x57e0fc] != 0     # sound library (WAIL32.DLL) loaded; else nothing is done ; 0x44f44e-0x44f455
    # MPSCanPlaySoundNow is asked only in MPLAYER mode with voice chat started; when it says no, the reason bit is not recorded and nothing is stopped
    if u32[0x4b4cac] == 0 or u32[0x4a04a8] == 0 or call through u32[0x4b4cc4]() != 0     # not MPLAYER mode, voice chat not started, or MPSCanPlaySoundNow of Mpsound.dll says yes ; 0x44f457-0x44f471
        u32[0x4a04bc] = u32[0x4a04bc] | argument 1     # pause reason bits: 1 video, 2 window inactive, 4 voice ; 0x44f473-0x44f476
        i32 channel = 0                                      ; 0x44f47c
        while channel < i32[0x57e0f0] (signed)     # count of sample handles opened; tested first (jump 0x44f47e) ; 0x44f47e, 0x44f4a0-0x44f4a6
            if call through u32[0x4a0208](u32[0x57e0d0 + channel * 4]) == 4     # AIL_sample_status: 4 playing ; 0x44f480-0x44f490
                call through u32[0x4a0230](u32[0x57e0d0 + channel * 4])     # AIL_stop_sample ; 0x44f492-0x44f499
            end
            channel = channel + 1                            ; 0x44f49f
        end
    end
    u32[0x4a04b8] = 1     # sound paused                     ; 0x44f4a8
end
frame pop ebx; pop ebp; ret 4                                ; 0x44f4b2-0x44f4b4
```
