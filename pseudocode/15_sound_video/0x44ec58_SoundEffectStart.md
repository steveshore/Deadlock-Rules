# 0x44ec58 SoundEffectStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44ec58 |
| Name | SoundEffectStart |
| Range | 0x44ec58-0x44eda3 331 sha256:5d36050b94fe3f429c563798f2169a487b692f79e922ddb37c17c58f87d05bf6 |
| System | 15 |
| File | 15_sound_video/0x44ec58_SoundEffectStart.md |
| Status | written |
| Build order | 2 |
| Tracker | 1737 |
| Rules | Assets: audio |
| Arguments | stdcall ret 20; sound:i32@[ebp+8] (sound number 0 to 87); volume_percent:i32@[ebp+0xc] (percent of the sound volume setting: 100, or 0 or 100 for ambience); speed_percent:i32@[ebp+0x10] (percent of 11,025 Hz: 100, or 85 to 114); pan:i32@[ebp+0x14] (0 left, 64 center, 127 right; battle pans can fall outside); play_while_paused:u32@[ebp+0x18] (not 0: start even while sound is paused; every caller passes 0) |
| Returns | i32@eax the channel the effect started on, 1 to 6 (1 to the channel count - 2), or -1 when it was not started (Sound Effects On off, sound paused, no WAIL32.DLL or digital driver, no free channel, or the file could not be read) |
| Reads | 0x47fad4:u32 Sound Effects On; 0x4a04b8:u32 sound paused (0 or 1; read whole for bits above 0, then its low byte for bit 0); 0x57e0fc:u32 WAIL32.DLL module handle (0 when not loaded); 0x57e0cc:u32 digital driver handle (0 when none); 0x57e0d0:u32 sample handles, one per channel (0x57e0d0 + 4 x channel); 0x4a00a0:u32 channel record + 0 state (0x4a00a0 + 8 x channel; 0 empty, 1 loaded, 2 started); 0x4a00a4:i32 channel record + 4 sound number; 0x4a0260:ptr file images, one per channel (0x4a0260 + 4 x channel); 0x47fb40:i32 sound volume setting (0 to 127); 0x4a020c:ptr SoundDriver slot AIL_init_sample; 0x4a0210:ptr SoundDriver slot AIL_set_sample_file; 0x4a0214:ptr SoundDriver slot AIL_set_sample_volume; 0x4a0220:ptr SoundDriver slot AIL_set_sample_playback_rate; 0x4a0218:ptr SoundDriver slot AIL_set_sample_pan; 0x4a022c:ptr SoundDriver slot AIL_start_sample |
| Writes | 0x4a00a0:u32 channel record + 0 state = 2 (started) for the channel used (0x4a00a0 + 8 x channel) |
| Random | none |
| Calls | 0x44e885 SoundEffectChannelPick; indirect@0x44ecce; 0x44e95a SoundEffectLoadIntoChannel; indirect@0x44ed14; indirect@0x44ed4f; indirect@0x44ed6c; indirect@0x44ed7c; indirect@0x44ed89 |
| Called by | 0x44eda3 SoundEffectPlayCentered; 0x44edba SoundEffectPlayAtRandomPitch; 0x44ede2 SoundEffectPlayAtVolumeAndRandomPitch; 0x44ee0b SoundEffectPlayLooped |
| Data | audio_video.json#tables.sound_rules; audio_video.json#tables.sound_cells; audio_video.json#tables.sound_files |
| Tests |  |

## What it does

Starts a sound effect: refused (-1) when Sound Effects On is off, sound is paused, or the sound library or driver is missing; else it picks a channel (0x44e885), loads the sound's file into it unless the channel's record already holds that sound, and starts the sample with volume min(setting x volume percent / 100, setting), playback rate speed percent x 11,025 / 100 Hz (both rounded toward zero) and the pan as given, then marks the channel record started.

## How it is used

Reached only through the four wrappers SoundEffectPlayCentered 0x44eda3, SoundEffectPlayAtRandomPitch 0x44edba, SoundEffectPlayAtVolumeAndRandomPitch 0x44ede2 and SoundEffectPlayLooped 0x44ee0b. It draws nothing itself; its callee SoundEffectLoadIntoChannel 0x44e95a draws from the first generator (sound 24 twice, at 0x44e9c5 then 0x44ea2c; sounds 25 and 31 once, at 0x44ea2c) only when every test has passed, a channel was found and the channel does not already hold the sound; the wrappers' pitch draws come before this routine is called.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x44ec58-0x44ec5d
i32 volume_percent = argument 2     # 100 from every wrapper but the ambience one (0 or 100) ; 0x44ec5e
i32 sound = argument 1     # sound number 0 to 87                ; 0x44ec61
if u32[0x47fad4] == 0, return -1     # Sound Effects On is off; jumps to the frame exit ; 0x44ec64-0x44ec6b, 0x44ec88-0x44ec8b
if (u32[0x4a04b8] & 0xfffffffe) != 0, return -1     # sound paused flag above 1: never, the flag is only 0 or 1 (0x44f4a8, 0x44f522) ; 0x44ec6d-0x44ec77, 0x44ec88-0x44ec8b
if (u8[0x4a04b8] & 1) != 0 and argument 5 == 0, return -1     # sound paused and argument 5 (play while paused) is 0, as every wrapper passes ; 0x44ec79-0x44ec86, 0x44ec88-0x44ec8b
if u32[0x57e0fc] == 0, return -1     # WAIL32.DLL not loaded     ; 0x44ec90-0x44ec9c
if u32[0x57e0cc] == 0, return -1     # no digital driver opened  ; 0x44eca1-0x44ecad
i32 channel = SoundEffectChannelPick 0x44e885(sound)     # 1 to 6, or -1 when every effect channel plays ; 0x44ecb2-0x44ecb8
if channel == -1, return -1                                      ; 0x44ecba-0x44ecc2
call through u32[0x4a020c](u32[0x57e0d0 + channel * 4])     # AIL_init_sample(the channel's sample handle) ; 0x44ecc7-0x44ecce
if u32[0x4a00a0 + channel * 8] == 0 or sound != u32[0x4a00a4 + channel * 8] or i32[0x4a00a4 + channel * 8] < 0 (signed)     # the record does not already hold this sound loaded or started ; 0x44ecd4-0x44ecef
    if SoundEffectLoadIntoChannel 0x44e95a(channel, sound) == 0, return -1     # the file could not be read; draws for sounds 24, 25, 31 ; 0x44ecf1-0x44ecff
end
call through u32[0x4a0210](u32[0x57e0d0 + channel * 4], u32[0x4a0260 + channel * 4], -1)     # AIL_set_sample_file(sample, the channel's file image, block -1); its result is not read ; 0x44ed04-0x44ed14
i32 volume = u32[0x47fb40] * volume_percent / 100     # sound volume 0 to 127; imul keeps the lower 32 bits, cdq, idiv rounds toward zero and the quotient is kept ; 0x44ed1a-0x44ed27
if volume < u32[0x47fb40] (signed)                               ; 0x44ed29-0x44ed2f
    volume = u32[0x47fb40] * volume_percent / 100     # the same product and quotient computed again; then jumps over the else part ; 0x44ed31-0x44ed40
else
    volume = u32[0x47fb40]     # never louder than the setting   ; 0x44ed42
end
call through u32[0x4a0214](u32[0x57e0d0 + channel * 4], volume)     # AIL_set_sample_volume ; 0x44ed47-0x44ed4f
i32 rate = argument 3 * 0x2b11 / 100     # speed percent x 11,025 Hz; imul keeps the lower 32 bits, idiv rounds toward zero and the quotient is kept ; 0x44ed55-0x44ed62
call through u32[0x4a0220](u32[0x57e0d0 + channel * 4], rate)     # AIL_set_sample_playback_rate ; 0x44ed64-0x44ed6c
call through u32[0x4a0218](u32[0x57e0d0 + channel * 4], argument 4)     # AIL_set_sample_pan: 0 left, 64 center, 127 right; not kept to 0 to 127 ; 0x44ed72-0x44ed7c
call through u32[0x4a022c](u32[0x57e0d0 + channel * 4])     # AIL_start_sample ; 0x44ed82-0x44ed89
u32[0x4a00a0 + channel * 8] = 2     # channel record state: started ; 0x44ed8f
return channel                                                   ; 0x44ed9a
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x14               ; 0x44ed9c-0x44eda0
```
