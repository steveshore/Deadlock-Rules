# 0x44e885 SoundEffectChannelPick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44e885 |
| Name | SoundEffectChannelPick |
| Range | 0x44e885-0x44e95a 213 sha256:6a975982c094e4e247c4c4269f793543868d8ac551a38feed25a00a83fdc7138 |
| System | 15 |
| File | 15_sound_video/0x44e885_SoundEffectChannelPick.md |
| Status | written |
| Build order | 0 |
| Tracker | 1733 |
| Rules | UI U11.1 |
| Arguments | stdcall ret 4; sound:i32@[ebp+8] (sound number to play) |
| Returns | i32@eax the channel chosen, 1 to the channel count - 2 (1 to 6 with 8 channels open), or -1 when none is free |
| Reads | 0x57e0f0:u32 number of channels opened (up to 8); 0x57e0d0:u32 sample handles, one per channel (0x57e0d0 + 4 x channel); 0x4a0208:ptr AIL_sample_status; 0x4a00a0:channel records, 8 bytes each (the address is used as a number; 0x4a00a0 + 8 x channel: + 0 u32 state 0 empty, 1 loaded, 2 started; + 4 i32 sound number) |
| Writes | none |
| Random | none |
| Calls | indirect@0x44e8a6 |
| Called by | 0x44eacb; 0x44ec58 SoundEffectStart |
| Data | audio_video.json#tables.sound_cells; audio_video.json#tables.sound_rules |
| Tests |  |

## What it does

Picks the channel for a sound effect among channels 1 to count - 2 whose sample is done (library status 2, not playing): first one whose record holds the same sound (0 or more) loaded or started, then one with an empty record, then one started, then one loaded; each pass goes from channel 1 up. Returns -1 when every one of them is playing.

## How it is used

Called by the sound player 0x44ec58 (and by 0x44eacb, which nothing reaches); a channel picked in the first pass already holds the sound, so 0x44ec58 does not load the file again.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x20; push ebx; push esi; push edi ; 0x44e885-0x44e88d
ptr records = 0x4a00a0     # channel records, 8 bytes each: +0 state (0 empty, 1 loaded, 2 started), +4 sound number ; 0x44e88e
ptr channel_count = 0x57e0f0     # number of channels opened ; 0x44e893
# i32 status[8] at [ebp - 0x20]: entries 1 to count - 2 are filled; entry 0 and the last channels are never read
i32 channel = 1                                                  ; 0x44e898
while channel < u32[channel_count] - 1 (signed)     # jumps to this test first ; 0x44e89d, 0x44e8b1-0x44e8b6
    status[channel] = call through u32[0x4a0208](u32[0x57e0d0 + channel * 4])     # AIL_sample_status(the channel's sample handle); 2 = done (not playing) ; 0x44e89f-0x44e8ac
    channel = channel + 1                                        ; 0x44e8b0
end
# pass 1: a done channel whose record holds this sound, loaded or started
channel = 1                                                      ; 0x44e8b8
while channel < u32[channel_count] - 1 (signed)     # jumps to this test first ; 0x44e8bd, 0x44e8e7-0x44e8ec
    if status[channel] == 2 and u32[records + channel * 8 + 4] == argument 1 and i32[records + channel * 8 + 4] >= 0 (signed)     # argument 1 = sound number ; 0x44e8bf-0x44e8d4
        if u32[records + channel * 8] == 1 or u32[records + channel * 8] == 2, return channel     # jumps to the frame exit ; 0x44e8d6-0x44e8e4
    end
    channel = channel + 1                                        ; 0x44e8e6
end
# pass 2: a done channel whose record is empty
channel = 1                                                      ; 0x44e8ee
while channel < u32[channel_count] - 1 (signed)     # jumps to this test first ; 0x44e8f3, 0x44e907-0x44e90c
    if status[channel] == 2 and u32[records + channel * 8] == 0, return channel ; 0x44e8f5-0x44e904
    channel = channel + 1                                        ; 0x44e906
end
# pass 3: a done channel whose record is started
channel = 1                                                      ; 0x44e90e
while channel < u32[channel_count] - 1 (signed)     # jumps to this test first ; 0x44e913, 0x44e927-0x44e92c
    if status[channel] == 2 and u32[records + channel * 8] == 2, return channel ; 0x44e915-0x44e924
    channel = channel + 1                                        ; 0x44e926
end
# pass 4: a done channel whose record is loaded
channel = 1                                                      ; 0x44e92e
while channel < u32[channel_count] - 1 (signed)     # jumps to this test first ; 0x44e933, 0x44e947-0x44e94c
    if status[channel] == 2 and u32[records + channel * 8] == 1, return channel ; 0x44e935-0x44e944
    channel = channel + 1                                        ; 0x44e946
end
return -1     # no channel: the sound is not played ; 0x44e94e
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x44e951-0x44e957
```
