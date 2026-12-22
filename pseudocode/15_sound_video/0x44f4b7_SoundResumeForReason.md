# 0x44f4b7 SoundResumeForReason
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f4b7 |
| Name | SoundResumeForReason |
| Range | 0x44f4b7-0x44f52c 117 sha256:1a0ee4f9fe5045292885a2d269433f999357624aed6a68c4fcc3f264e900db68 |
| System | 15 |
| File | 15_sound_video/0x44f4b7_SoundResumeForReason.md |
| Status | written |
| Build order | 0 |
| Tracker | 1752 |
| Rules | UI U11.1 |
| Arguments | stdcall ret 4; reason:u32@[ebp+8] (pause reason bit to clear: 1 video playing, 2 window inactive, 4 voice chat) |
| Returns | none |
| Reads | 0x57e0fc:u32 WAIL32.DLL module handle (0 when the sound library is not loaded); 0x4b4cac:u32 MPLAYER mode; 0x4a04a8:u32 voice chat started; 0x4b4cc4:ptr MPSCanPlaySoundNow of Mpsound.dll; 0x4a04bc:u32 pause reason bits; 0x57e0f0:i32 count of sample handles opened; 0x57e0d0-0x57e0f0 sample handles (8 of u32, one per channel); 0x4a0208:ptr AIL_sample_status; 0x4a0234:ptr AIL_resume_sample |
| Writes | 0x4a04bc:u32 pause reason bits (the reason is cleared); 0x4a04b8:u32 sound paused (set to 0 when no reason is left) |
| Random | none |
| Calls | indirect@0x44f4d6; indirect@0x44f4ff; indirect@0x44f511 |
| Called by | 0x4444f4 MainWindowApplicationActivationChanged; 0x44e60c SoundVoiceChatPushToTalkPoll; 0x44e7fa SoundTick |
| Data | audio_video.json#tables.sound_cells |
| Tests |  |

## What it does

Ends one reason for the sound pause (UI U11.1): clears the reason bit in 0x4a04bc and, when no bit is left, resumes every sample handle whose status is 8 (stopped) and sets the paused flag 0x4a04b8 to 0. Nothing is done when the sound library is not loaded, or in MPLAYER mode with voice chat started while MPSCanPlaySoundNow says no.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                 ; 0x44f4b7-0x44f4ba
if u32[0x57e0fc] != 0     # sound library (WAIL32.DLL) loaded; else nothing is done ; 0x44f4bb-0x44f4c2
    # MPSCanPlaySoundNow is asked only in MPLAYER mode with voice chat started; when it says no, nothing is done (the reason bit stays set)
    if u32[0x4b4cac] == 0 or u32[0x4a04a8] == 0 or call through u32[0x4b4cc4]() != 0     # not MPLAYER mode, voice chat not started, or MPSCanPlaySoundNow of Mpsound.dll says yes ; 0x44f4c4-0x44f4de
        u32[0x4a04bc] = u32[0x4a04bc] & (bitwise not argument 1)     # clear the reason bit: 1 video, 2 window inactive, 4 voice ; 0x44f4e0-0x44f4e5
        if u32[0x4a04bc] == 0     # no pause reason left     ; 0x44f4eb-0x44f4f2
            i32 channel = 0                                  ; 0x44f4f4
            while channel < i32[0x57e0f0] (signed)     # count of sample handles opened; tested first (jump 0x44f4f6) ; 0x44f4f6, 0x44f518-0x44f51e
                if call through u32[0x4a0208](u32[0x57e0d0 + channel * 4]) == 8     # AIL_sample_status: 8 stopped ; 0x44f4f8-0x44f508
                    call through u32[0x4a0234](u32[0x57e0d0 + channel * 4])     # AIL_resume_sample ; 0x44f50a-0x44f511
                end
                channel = channel + 1                        ; 0x44f517
            end
            u32[0x4a04b8] = 0     # sound no longer paused   ; 0x44f520-0x44f522
        end
    end
end
frame pop ebx; pop ebp; ret 4                                ; 0x44f527-0x44f529
```
