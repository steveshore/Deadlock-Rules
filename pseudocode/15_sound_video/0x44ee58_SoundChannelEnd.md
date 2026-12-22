# 0x44ee58 SoundChannelEnd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44ee58 |
| Name | SoundChannelEnd |
| Range | 0x44ee58-0x44ee6f 23 sha256:de4e7d6c26a8da251646ea969f621ae9692751a11d6835c64db8756a2a37f8e6 |
| System | 15 |
| File | 15_sound_video/0x44ee58_SoundChannelEnd.md |
| Status | written |
| Build order | 0 |
| Tracker | 1743 |
| Rules | UI U11.1 |
| Arguments | stdcall ret 4; channel:i32@[ebp+8] (channel number) |
| Returns | none (eax holds what the driver call left) |
| Reads | 0x57e0d0:u32 channel sample handles (indexed by channel); 0x4a0238:ptr SoundDriver slot AIL_end_sample |
| Writes | none |
| Random | none |
| Calls | indirect@0x44ee65 |
| Called by | 0x44f098 AmbienceSlotsRun; 0x452995 SoundEffectJuggernautLoopStop; 0x4529e9 SoundEffectJuggernautLoopStopAll |
| Data | audio_video.json#tables.sound_cells |
| Tests |  |

## What it does

Stops the sample of one channel: calls the sound library's AIL_end_sample (slot 0x4a0238) with the channel's sample handle 0x57e0d0[channel]. The channel record 0x4a00a0 is left as it is.

## How it is used

Called by the ambience runner 0x44f098 (a slot's fade-out ends) and by the Juggernaut loop stops 0x452995 (one unit) and 0x4529e9 (both loops, when the battle report closes).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44ee58-0x44ee59
i32 channel = argument 1                                         ; 0x44ee5b
ptr sample = u32[0x57e0d0 + channel * 4]     # channel_samples: the channel's sample handle ; 0x44ee5e
call through u32[0x4a0238](sample)     # SoundDriver slot AIL_end_sample: the sample stops; its result is left in eax ; 0x44ee65
frame pop ebp; ret 4                                             ; 0x44ee6b-0x44ee6c
```
