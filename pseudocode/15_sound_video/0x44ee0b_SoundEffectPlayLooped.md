# 0x44ee0b SoundEffectPlayLooped
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44ee0b |
| Name | SoundEffectPlayLooped |
| Range | 0x44ee0b-0x44ee3e 51 sha256:47e41ccb5dfb4ec95a56d4c1c78c46d6b11fcfd9580b02559f38f8be0c609f01 |
| System | 15 |
| File | 15_sound_video/0x44ee0b_SoundEffectPlayLooped.md |
| Status | written |
| Build order | 3 |
| Tracker | 1741 |
| Rules | Assets: audio |
| Arguments | stdcall ret 12; sound:i32@[ebp+8] (46 to 48, jugg_a to jugg_c); pan:i32@[ebp+0xc] (from 0x452074 of the Juggernaut's x); speed_percent:i32@[ebp+0x10] (85 to 114, drawn by the caller at 0x45290f) |
| Returns | i32@eax the channel the loop started on (1 to 6), or -1 when it was not started |
| Reads | 0x57e0d0:u32 sample handles, one per channel (0x57e0d0 + 4 x channel); 0x4a021c:ptr SoundDriver slot AIL_set_sample_loop_count |
| Writes | none |
| Random | none |
| Calls | 0x44ec58 SoundEffectStart; indirect@0x44ee31 |
| Called by | 0x45287b SoundEffectJuggernautLoopStart |
| Data | audio_video.json#tables.sound_calls |
| Tests |  |

## What it does

Starts a sound effect at full volume with the given pan and speed through SoundEffectStart 0x44ec58, not while sound is paused, and when it started sets the sample's loop count to 99 (after the sample has started), so it plays at most 99 times.

## How it is used

Called only by the Juggernaut loop start 0x45287b at 0x452943 (spec .125594), which keeps the channel returned so that 0x452995 can end it. It draws no random number; SoundEffectStart's callee 0x44e95a draws nothing for sounds 46 to 48.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x44ee0b-0x44ee0e
i32 channel = SoundEffectStart 0x44ec58(argument 1, 100, argument 3, argument 2, 0)     # sound, full volume, speed percent, pan, not while paused ; 0x44ee0f-0x44ee21
if channel != -1                                                 ; 0x44ee23-0x44ee26
    call through u32[0x4a021c](u32[0x57e0d0 + channel * 4], 0x63)     # AIL_set_sample_loop_count(sample, 99), set after AIL_start_sample; its result is not read ; 0x44ee28-0x44ee31
end
return channel                                                   ; 0x44ee37
frame pop ebx; pop ebp; ret 0xc                                  ; 0x44ee39-0x44ee3b
```
