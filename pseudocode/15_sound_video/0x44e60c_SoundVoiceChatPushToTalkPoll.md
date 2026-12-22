# 0x44e60c SoundVoiceChatPushToTalkPoll
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44e60c |
| Name | SoundVoiceChatPushToTalkPoll |
| Range | 0x44e60c-0x44e6e2 214 sha256:f713910bebc8785bea74d3ae42213d32c49412c93edaf602f5c81f1d1b91162f |
| System | 15 |
| File | 15_sound_video/0x44e60c_SoundVoiceChatPushToTalkPoll.md |
| Status | written |
| Build order | 1 |
| Tracker | 1730 |
| Rules | UI U11.1 |
| Arguments | cdecl; none |
| Returns | i32@eax 1 when this call started recording, stopped the recorder or paused sound for the voice (also 1 when MPLAYER mode is off, which the caller never lets happen); 0 otherwise, including every call while Scroll Lock stays held |
| Reads | 0x4b4cac:u32 MPLAYER mode; 0x4a04ac:i32 voice state (0 sound playing, 1 sound paused for the voice, 2 recording); 0x4b4cd4:ptr MPSStartRecorder of Mpsound.dll; 0x4b4cd8:ptr MPSStopRecorder of Mpsound.dll; 0x4b4cc4:ptr MPSCanPlaySoundNow of Mpsound.dll |
| Writes | 0x4a04ac:u32 voice state (0, 1 or 2) |
| Random | none |
| Calls | 0x465a49; 0x454219 MovieWindowIsOpen; 0x454234 AdvisorClipWindowIsOpen; 0x44f44a SoundPauseForReason; indirect@0x44e661; indirect@0x44e682; indirect@0x44e68d; 0x44f4b7 SoundResumeForReason |
| Called by | 0x44e7fa SoundTick |
| Data | audio_video.json#tables.sound_cells |
| Tests |  |

## What it does

The Mplayer voice chat push-to-talk (UI U11.1): when Scroll Lock was pressed since the last query and no movie window or advisor box is open, it pauses game sound for reason 4 and starts the voice recorder; when Scroll Lock is up after recording it stops the recorder. Then, from MPSCanPlaySoundNow, it resumes sound for reason 4 when the library can play again, or pauses it for reason 4 when it cannot.

## How it is used

Polled by the sound tick 0x44e7fa (at 0x44e873) only in MPLAYER mode with voice chat started; a result of 1 makes the tick skip the music tick 0x44f5a3 for that call.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi       ; 0x44e60c-0x44e610
if u32[0x4b4cac] == 0     # MPLAYER mode off (the only caller 0x44e7fa tests it first, so this never happens) ; 0x44e611-0x44e618
    return 1                                                 ; 0x44e6d9
end
u32 key_state = GetAsyncKeyState 0x465a49(0x91)     # Scroll Lock ; 0x44e61e-0x44e623
u32 sound_held = 0     # returned: 1 tells the caller to skip the sound tick this time ; 0x44e628
# i32[0x4a04ac] voice state: 0 sound playing, 1 sound paused for the voice, 2 recording
if (key_state & 0x8000) != 0     # bit 15: Scroll Lock is down now ; 0x44e62a-0x44e62d
    if (key_state & 1) != 0 and i32[0x4a04ac] < 2 (signed)     # bit 0: pressed since the previous query ; 0x44e62f-0x44e63a
        if MovieWindowIsOpen 0x454219() == 0     # no movie window open (0x4a75fc) ; 0x44e63c-0x44e643
            if AdvisorClipWindowIsOpen 0x454234() == 0     # no advisor box open (0x4a75f8) ; 0x44e645-0x44e64c
                u32[0x4a04ac] = 2     # recording                ; 0x44e64e
                SoundPauseForReason 0x44f44a(4)     # SoundPauseForReason, reason 4 voice ; 0x44e658-0x44e65a
                call through u32[0x4b4cd4](0)     # MPSStartRecorder of Mpsound.dll; cdecl, the caller removes the argument ; 0x44e65f-0x44e667
                sound_held = 1     # then jumps over the key-up branch ; 0x44e668-0x44e66d
            end
        end
    end
else
    if u32[0x4a04ac] == 2     # Scroll Lock released after recording ; 0x44e66f-0x44e676
        u32[0x4a04ac] = 1     # sound paused for the voice       ; 0x44e678
        call through u32[0x4b4cd8]()     # MPSStopRecorder of Mpsound.dll ; 0x44e682
        sound_held = 1                                           ; 0x44e688
    end
end
u32 can_play = call through u32[0x4b4cc4]()     # MPSCanPlaySoundNow of Mpsound.dll ; 0x44e68d-0x44e693
if u32[0x4a04ac] == 1 and can_play != 0                     ; 0x44e695-0x44e6a0
    u32[0x4a04ac] = 0     # sound playing                    ; 0x44e6a2-0x44e6a4
    SoundResumeForReason 0x44f4b7(4)     # SoundResumeForReason, reason 4 voice ; 0x44e6a9-0x44e6ab
    sound_held = 0                                           ; 0x44e6b0
end
if u32[0x4a04ac] == 0 and can_play == 0                     ; 0x44e6b2-0x44e6bd
    u32[0x4a04ac] = 1     # sound paused for the voice       ; 0x44e6bf
    SoundPauseForReason 0x44f44a(4)     # SoundPauseForReason, reason 4 voice ; 0x44e6c9-0x44e6cb
    sound_held = 1                                           ; 0x44e6d0
end
return sound_held     # jumps over the return 1 above        ; 0x44e6d5-0x44e6d7
frame pop esi; pop ebx; pop ebp; ret                         ; 0x44e6de-0x44e6e1
```
