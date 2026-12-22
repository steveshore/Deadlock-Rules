# 0x44e95a SoundEffectLoadIntoChannel
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44e95a |
| Name | SoundEffectLoadIntoChannel |
| Range | 0x44e95a-0x44eacb 369 sha256:5115af4ead581985a364b398c63ecb8425ba166f1ca5786be3fd84e39e38cbb3 |
| System | 15 |
| File | 15_sound_video/0x44e95a_SoundEffectLoadIntoChannel.md |
| Status | written |
| Build order | 1 |
| Tracker | 1734 |
| Rules | Assets: audio |
| Arguments | stdcall ret 8; channel:i32@[ebp+8] (channel 1 to 6, from 0x44e885); sound:i32@[ebp+0xc] (sound number 0 to 87; a negative number takes the name buffer 0x4a00e0) |
| Returns | u32@eax 1 when the file was read into the channel, 0 when not (no digital driver, or the file could not be read) |
| Reads | 0x57e0fc:u32 digital driver handle (0 when none); 0x4a0280:ptr sound file table, 88 entries (0x4a0280 + 4 x sound); 0x4a034c:ptr sound file table entry 51 (WAV\eye_a.WAV); 0x4a0260:ptr file images, one per channel (0x4a0260 + 4 x channel); 0x4a00e0 name buffer, 256 bytes (the address is used as a number: its text is copied; nothing writes it); 0x4a0240:ptr MEM_free_lock; 0x4a0244:ptr FILE_read |
| Writes | 0x4a0260:ptr file image of the channel (0x4a0260 + 4 x channel; 0 when freed or not read); 0x4a00a0:u32 channel record + 0 state (0x4a00a0 + 8 x channel; 0 empty, 1 loaded); 0x4a00a4:i32 channel record + 4 sound number; 0x47fad4:u32 Sound Effects On (set 0 when the file of a sound 0 or more cannot be read) |
| Random | first generator x2 @0x44e9c5,0x44ea2c |
| Calls | indirect@0x44e994; 0x440696 FirstGeneratorNext; 0x465839; 0x45f574; 0x440878 GameFilePathWithCdFolderBuild; indirect@0x44ea85 |
| Called by | 0x44eacb; 0x44ec58 SoundEffectStart |
| Data | audio_video.json#tables.sound_files; audio_video.json#tables.sound_cells |
| Tests |  |

## What it does

Frees the file image the channel holds, then reads the sound's WAV file whole into memory for the channel and marks the channel record loaded with the sound number. Sounds 24, 25 and 31 take a random variant: the last 'a' of the name is replaced by 'a' plus a draw modulo 9 (hit_a to hit_i), 13 (die_a to die_m) or 7 (bldg_a to bldg_g); for sound 24 a draw modulo 100 of 0 first switches to eye_a with 3 variants.

## How it is used

Called by the sound player 0x44ec58 after it picks a channel, only when that channel's record does not already hold the sound (0x44ecd4-0x44ecef); 0x44eacb also calls it but nothing reaches 0x44eacb. Draw order, covering every draw of the routine and its callees (lstrcpyA, 0x45f574, 0x440878 and the library calls draw nothing): with a digital driver and a sound number 0 or more, sound 24 draws twice from the first generator, at 0x44e9c5 the 1-in-100 eye test and then at 0x44ea2c the variant letter; sounds 25 and 31 draw once, the letter at 0x44ea2c; every other sound draws nothing. The draws happen when an effect is started and loaded: the hit, death and building explosion sounds of battle playback.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, 0xffffff2c; push ebx; push esi; push edi ; 0x44e95a-0x44e965
# locals: i32 variant_count at [ebp - 0x4]; u8 path[128] at [ebp - 0x84]; u8 name_copy[80] at [ebp - 0xd4]
i32 sound = argument 2     # sound number; negative: the name buffer 0x4a00e0 ; 0x44e966
i32 channel = argument 1     # 1 to 6, from 0x44e885 ; 0x44e969
ptr name = u32[0x4a0280 + sound * 4]     # sound file table entry (read even for a negative sound; then unused) ; 0x44e96c
if u32[0x57e0fc] == 0, return 0     # no digital driver; jumps to the frame exit ; 0x44e973-0x44e97e
if u32[0x4a0260 + channel * 4] != 0     # the channel holds a loaded file image ; 0x44e983-0x44e98b
    call through u32[0x4a0240](u32[0x4a0260 + channel * 4])     # MEM_free_lock(file image) ; 0x44e98d-0x44e994
    u32[0x4a0260 + channel * 4] = 0                              ; 0x44e99a-0x44e99c
    u32[0x4a00a0 + channel * 8] = 0     # channel record state: empty (its sound number stays) ; 0x44e9a3-0x44e9a5
end
if sound >= 0 (signed)     # else jumps to 0x44ea52 ; 0x44e9ac-0x44e9ae
    if sound == 24     # hit_a ; 0x44e9b4-0x44e9b9
        u32 draw = FirstGeneratorNext 0x440696()     # first draw: 0 to 32,767 ; 0x44e9c5
        if draw % 100 (unsigned) != 0     # div: the remainder is kept ; 0x44e9ca-0x44e9d5
            i32 variant_count = 9     # hit_a to hit_i ; 0x44e9d7-0x44e9de
        else
            name = u32[0x4a034c]     # sound file table entry 51: WAV\eye_a.WAV ; 0x44e9e0
            variant_count = 3     # eye_a to eye_c ; 0x44e9e6-0x44e9ed
        end
    else if sound == 25     # die_a ; 0x44e9bb-0x44e9bc
        variant_count = 13     # die_a to die_m ; 0x44e9ef-0x44e9f6
    else if sound == 31     # bldg_a ; 0x44e9be-0x44e9c1
        variant_count = 7     # bldg_a to bldg_g ; 0x44e9f8-0x44e9ff
    else
        variant_count = 0     # any other sound: one file ; 0x44e9c3, 0x44ea01-0x44ea03
    end
    if variant_count != 0                                        ; 0x44ea06-0x44ea0a
        lstrcpyA 0x465839(address of name_copy, name)            ; 0x44ea0c-0x44ea14
        ptr letter = call 0x45f574(address of name_copy, 0x61)     # C runtime strrchr: the last 'a' of the name (the variant letter; "WAV" is upper case) ; 0x44ea19-0x44ea2a
        u32 letter_draw = FirstGeneratorNext 0x440696()     # second draw for sound 24, the only one for 25 and 31 ; 0x44ea2c
        u8[letter] = trunc8(letter_draw % variant_count (unsigned) + 0x61)     # div: the remainder is kept; 'a' plus 0 to count - 1 ; 0x44ea31-0x44ea39
        name = address of name_copy                              ; 0x44ea3b
    end
    GameFilePathWithCdFolderBuild 0x440878(name, address of path, 0x7f)     # the file name as is when it opens, else the CD folder 0x4dd938 before it when 0x47fa94 is set; at most 0x7f characters appended ; 0x44ea41-0x44ea4b
else
    # the then part jumps over this part (0x44ea50)
    copy the text at 0x4a00e0 with its ending zero byte to path     # inline strcpy (repne scasb, rep movsd, rep movsb; esi saved and restored around it); nothing writes 0x4a00e0, so the path is empty ; 0x44ea50, 0x44ea52-0x44ea7b
end
u32[0x4a0260 + channel * 4] = call through u32[0x4a0244](address of path, 0)     # FILE_read(file name, 0): the whole file read into new memory, 0 when it fails ; 0x44ea7c-0x44ea8b
if u32[0x4a0260 + channel * 4] == 0                              ; 0x44ea92-0x44ea9a
    if sound >= 0 (signed), u32[0x47fad4] = 0     # Sound Effects On switched off ; 0x44ea9c-0x44eaa2
    return 0     # jumps to the frame exit                       ; 0x44eaa7-0x44eaa9
end
u32[0x4a00a0 + channel * 8] = 1     # channel record state: loaded ; 0x44eaab
u32[0x4a00a4 + channel * 8] = sound     # channel record sound number ; 0x44eab6
return 1                                                         ; 0x44eabd
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8    ; 0x44eac2-0x44eac8
```
