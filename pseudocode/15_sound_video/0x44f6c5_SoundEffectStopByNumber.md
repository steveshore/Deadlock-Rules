# 0x44f6c5 SoundEffectStopByNumber
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f6c5 |
| Name | SoundEffectStopByNumber |
| Range | 0x44f6c5-0x44f70c 71 sha256:f775a62dfbc1a16812a3a7bc1bf4aa4f6f7958ef01d27556a7e1e66c722a7c4d |
| System | 15 |
| File | 15_sound_video/0x44f6c5_SoundEffectStopByNumber.md |
| Status | written |
| Build order | 0 |
| Tracker | 1758 |
| Rules | Assets: audio |
| Arguments | stdcall ret 4; sound:i32@[ebp+8] (sound number) |
| Returns | none |
| Reads | 0x57e0d0:u32 channel sample handles (channels 1 to count - 2); 0x57e0f0:i32 channel count; 0x4a00a4:i32 sound number of each channel record (8-byte records from 0x4a00a0); 0x4a0208:ptr SoundDriver slot AIL_sample_status; 0x4a0238:ptr SoundDriver slot AIL_end_sample |
| Writes | none |
| Random | none |
| Calls | indirect@0x44f6dd; indirect@0x44f6f4 |
| Called by | 0x421ac3 SpriteScriptsAndMovesStep |
| Data | audio_video.json#tables.sound_cells |
| Tests |  |

## What it does

Stops every effect channel (1 to count - 2) that is playing sound n: for each, when the library's status (AIL_sample_status) is 4, playing, and the channel record holds sound n, it ends the sample (AIL_end_sample). The channel records are not changed.

## How it is used

Called only by the animation script interpreter 0x421ac3, opcode 11 (a defense test-fire in the settlement view), for sounds 53 and 54 (birds_1, birds_2) at 0x421da9 and 0x421db0, UI U11.3 (mghqw6rscwp.97594).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x44f6c5-0x44f6ca
i32 sound = argument 1     # sound number                         ; 0x44f6cb
ptr samples = 0x57e0d0     # channel_samples                      ; 0x44f6ce
i32 channel = 1     # effect channels start at 1 (0 is music); then jumps to the test ; 0x44f6d3-0x44f6d8
while channel < i32[0x57e0f0] - 1 (signed)     # channels 1 to count - 2; tested at the top ; 0x44f6fb-0x44f703
    i32 status = call through u32[0x4a0208](u32[samples + channel * 4])     # SoundDriver slot AIL_sample_status ; 0x44f6da-0x44f6dd
    if status == 4 and sound == i32[0x4a00a4 + channel * 8]     # playing, and the channel record's sound is this sound ; 0x44f6e3-0x44f6ef
        call through u32[0x4a0238](u32[samples + channel * 4])     # SoundDriver slot AIL_end_sample ; 0x44f6f1-0x44f6f4
    end
    channel = channel + 1                                        ; 0x44f6fa
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x44f705-0x44f709
```
