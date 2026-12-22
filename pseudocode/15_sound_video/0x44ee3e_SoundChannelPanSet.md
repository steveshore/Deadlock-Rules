# 0x44ee3e SoundChannelPanSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44ee3e |
| Name | SoundChannelPanSet |
| Range | 0x44ee3e-0x44ee58 26 sha256:3236a388c67d3deef561bc467c6fda20e8f0e03ef14272460b0adf622f6d3e9d |
| System | 15 |
| File | 15_sound_video/0x44ee3e_SoundChannelPanSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 1742 |
| Rules | UI U11.1 |
| Arguments | stdcall ret 8; channel:i32@[ebp+8] (channel number, 1 to count - 2 in use); pan:i32@[ebp+0xc] (0 left to 127 right, from 0x452074) |
| Returns | none (eax holds what the driver call left) |
| Reads | 0x57e0d0:u32 channel sample handles (indexed by channel); 0x4a0218:ptr SoundDriver slot AIL_set_sample_pan |
| Writes | none |
| Random | none |
| Calls | indirect@0x44ee4e |
| Called by | 0x45287b SoundEffectJuggernautLoopStart |
| Data | audio_video.json#tables.sound_cells |
| Tests |  |

## What it does

Sets the pan of a playing channel: calls the sound library's AIL_set_sample_pan (slot 0x4a0218) with the channel's sample handle 0x57e0d0[channel] and the pan.

## How it is used

Called by the Juggernaut loop routine 0x45287b to move a loop that already plays as its Juggernaut moves (pan from 0x452074 of the sprite's x).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44ee3e-0x44ee3f
i32 pan = argument 2     # 0 left to 127 right; pushed first     ; 0x44ee41
i32 channel = argument 1                                         ; 0x44ee44
ptr sample = u32[0x57e0d0 + channel * 4]     # channel_samples: the channel's sample handle ; 0x44ee47
call through u32[0x4a0218](sample, pan)     # SoundDriver slot AIL_set_sample_pan; stdcall, its result is left in eax ; 0x44ee4e
frame pop ebp; ret 8                                             ; 0x44ee54-0x44ee55
```
