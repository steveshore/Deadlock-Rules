# 0x44e7fa SoundTick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44e7fa |
| Name | SoundTick |
| Range | 0x44e7fa-0x44e885 139 sha256:7ea8769407ee03943678a685ab12c74f2ab465d179d48067c6dd1900993a67ed |
| System | 15 |
| File | 15_sound_video/0x44e7fa_SoundTick.md |
| Status | written |
| Build order | 3 |
| Tracker | 1732 |
| Rules | UI U11.1 |
| Arguments | stdcall ret 4; unused:u32@[ebp+8] (every caller pushes 0; never read) |
| Returns | none |
| Reads | 0x4a04b8:u32 sound paused (0 or 1); 0x4a024c:ptr SoundDriver slot AIL_serve (the stub 0x44e130 until the library loads); 0x4b4cac:u32 MPLAYER mode; 0x4a04a8:u32 voice chat started; 0x4b4cc4:ptr MPSCanPlaySoundNow of Mpsound.dll |
| Writes | none |
| Random | none |
| Calls | 0x454219 MovieWindowIsOpen; 0x454234 AdvisorClipWindowIsOpen; 0x44f44a SoundPauseForReason; 0x44f4b7 SoundResumeForReason; indirect@0x44e83a; indirect@0x44e852; 0x44e6e2 MusicStreamFeed; 0x44e60c SoundVoiceChatPushToTalkPoll; 0x44f5a3 MusicNextTrackPickAndStart |
| Called by | 0x432dfc WorldMapViewIsometricDraw; 0x444445 GameTimerStep; 0x4496e9 SettlementPictureGroundShadesSmooth; 0x4497d7 SettlementPictureGroundRampEdgesClean; 0x449bd3 SettlementPictureGroundMake |
| Data | audio_video.json#tables.sound_cells |
| Tests |  |

## What it does

The sound tick (UI U11.1): while the movie window (0x454219) or the advisor box (AdvisorClipWindowIsOpen 0x454234) is open it pauses sound for reason 1 when sound is not already paused, and otherwise ends reason 1 when sound is paused; then it calls AIL_serve, feeds the music stream (MusicStreamFeed 0x44e6e2, skipped in MPLAYER mode with voice chat started while MPSCanPlaySoundNow says no), polls the voice chat push-to-talk in MPLAYER mode with voice chat started (SoundVoiceChatPushToTalkPoll 0x44e60c) and, unless that poll returned 1, runs the music tick MusicNextTrackPickAndStart 0x44f5a3.

## How it is used

Run on every 66-millisecond tick of the main window timer (0x444445 at 0x44446b) and from long drawing loops so sound keeps playing: the isometric world map 0x432dfc and the battle field drawing 0x449bd3 on every 4th row, 0x4496e9 and 0x4497d7 on every 256th pass. It draws no random number itself; through the music tick 0x44f5a3 it draws at most once per call from the first generator (the wait draw at 0x44f62f or one track draw), and in the timer handler that draw comes before the copy check's draw (0x42fe65 at 0x444496, Formulas 30 .496108) of the same tick.

## Pseudocode

```
frame push ebp; mov ebp, esp                           ; 0x44e7fa-0x44e7fb
# argument 1 (every caller pushes 0) is never read; ret 4 removes it
if MovieWindowIsOpen 0x454219() != 0 or AdvisorClipWindowIsOpen 0x454234() != 0     # the movie window 0x4a75fc is open, or the advisor box window 0x4a75f8; 0x454219 is called first and the second test runs only when it returns 0 ; 0x44e7fd-0x44e80d
    if u32[0x4a04b8] == 0, SoundPauseForReason 0x44f44a(1)     # sound paused flag; reason 1 video playing, added only while sound is not already paused; then jumps over the else part ; 0x44e80f-0x44e81f
else
    if u32[0x4a04b8] != 0, SoundResumeForReason 0x44f4b7(1)     # no video open while sound is paused: end reason 1 (sound resumes only when no other reason is left) ; 0x44e821-0x44e82c
end
if u32[0x4a024c] != 0     # SoundDriver slot AIL_serve (the no-argument stub 0x44e130 until the library loads, never 0 in practice); when 0 nothing more is done ; 0x44e831-0x44e838
    call through u32[0x4a024c]()     # SoundDriver slot AIL_serve: lets the sound library service its samples ; 0x44e83a
    if u32[0x4b4cac] == 0 or u32[0x4a04a8] == 0 or call through u32[0x4b4cc4]() != 0     # not MPLAYER mode, voice chat not started, or MPSCanPlaySoundNow of Mpsound.dll says yes ; 0x44e840-0x44e85a
        MusicStreamFeed 0x44e6e2()                           ; 0x44e85c
    end
    if u32[0x4b4cac] == 0 or u32[0x4a04a8] == 0 or SoundVoiceChatPushToTalkPoll 0x44e60c() == 0     # the push-to-talk poll runs only in MPLAYER mode with voice chat started; 1 from it skips the music tick this time ; 0x44e861-0x44e87a
        MusicNextTrackPickAndStart 0x44f5a3()                ; 0x44e87c
    end
end
frame pop ebp; ret 4                                   ; 0x44e881-0x44e882
```
