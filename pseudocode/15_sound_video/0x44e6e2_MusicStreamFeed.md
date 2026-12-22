# 0x44e6e2 MusicStreamFeed
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44e6e2 |
| Name | MusicStreamFeed |
| Range | 0x44e6e2-0x44e7fa 280 sha256:78ecaf560f1cefdf675777ae18adc551c4aa67bb619e2811faf40333e30efaa5 |
| System | 15 |
| File | 15_sound_video/0x44e6e2_MusicStreamFeed.md |
| Status | written |
| Build order | 0 |
| Tracker | 1731 |
| Rules | UI U11.1 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fad0:u32 Background Music On; 0x4a04b8:u32 sound paused (0 or 1); 0x4a04b0:u32 music file handle (-1 when none is open); 0x57e154:u32 music file just opened (fill the read-ahead buffer first); 0x57e134:u32 stream buffer size in bytes (at least 16,384); 0x57e144:ptr read-ahead buffer; 0x57e148:u32 bytes in the read-ahead buffer; 0x57e138-0x57e140:ptr the two stream buffers (0x57e138 + 4 x buffer number 0 or 1); 0x57e0d0:u32 channel 0 sample handle (music); 0x57e100:u32 switch of a branch never taken (only ever 0); 0x57e140:ptr buffer of that branch (never set); 0x47fb3c:u32 music volume (0 to 127); 0x4a0250:ptr AIL_sample_buffer_ready; 0x4a025c:ptr method slot never loaded (the stub 0x44e145); 0x4a0214:ptr AIL_set_sample_volume; 0x4a0254:ptr AIL_load_sample_buffer |
| Writes | 0x57e148:u32 bytes in the read-ahead buffer (result of each read); 0x57e154:u32 music file just opened (cleared) |
| Random | none |
| Calls | 0x461284; indirect@0x44e742; 0x45f2dc; indirect@0x44e789; indirect@0x44e7b8; indirect@0x44e7d2 |
| Called by | 0x44e7fa SoundTick; 0x44ef0a MusicTrackStart |
| Data | audio_video.json#tables.sound_cells |
| Tests |  |

## What it does

Feeds the music stream on channel 0 when Background Music On is set, sound is not paused and a music file is open: right after the file is opened it first reads one buffer of it; then, when the library has one of the two stream buffers free, it copies the read-ahead buffer into it, sets the channel volume to the music volume, hands the buffer over with the byte count of the last read, and reads the next piece of the file into the read-ahead buffer.

## How it is used

Called on every sound tick (0x44e7fa, unless the Mplayer voice library says it cannot play sound now) and once by the music opener 0x44ef0a straight after it opens a track. It is the only place the music volume reaches the library, so a change of the music volume takes effect at the next buffer.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x44e6e2-0x44e6e5
if u32[0x47fad0] == 0, return     # Background Music On is off; jumps to the frame exit ; 0x44e6e6-0x44e6ed
if u32[0x4a04b8] != 0, return     # sound paused (any pause reason) ; 0x44e6f3-0x44e6fa
if u32[0x4a04b0] == -1, return     # music file handle: no music file open ; 0x44e700-0x44e707
if u32[0x57e154] != 0     # music file just opened (set by 0x44ef0a): fill the read-ahead buffer first ; 0x44e70d-0x44e714
    u32[0x57e148] = call 0x461284(u32[0x4a04b0], u32[0x57e144], u32[0x57e134])     # C runtime read(file handle, read-ahead buffer, buffer size): bytes read, 0 at the end of the file, -1 on an error ; 0x44e716-0x44e730
    u32[0x57e154] = 0                                            ; 0x44e735-0x44e737
end
i32 buffer_number = call through u32[0x4a0250](u32[0x57e0d0])     # AIL_sample_buffer_ready(channel 0 sample handle): 0 or 1, the stream buffer to refill, or -1 when neither is ready ; 0x44e73c-0x44e748
if buffer_number == -1, return                                   ; 0x44e74a-0x44e74d
if u32[0x57e100] != 0     # never true: the only writer 0x44e48c writes 0 ; 0x44e753-0x44e75a
    call 0x45f2dc(u32[0x57e140], u32[0x57e144], u32[0x57e134])     # C runtime memcpy(destination, source, length): read-ahead buffer to the buffer at 0x57e140, which nothing sets ; 0x44e75c-0x44e773
    call through u32[0x4a025c](u32[0x57e138 + buffer_number * 4], u32[0x57e140], u32[0x57e148])     # slot never loaded: still the 3-argument stub 0x44e145 that returns 0 ; 0x44e776-0x44e789
else
    # the then part jumps over this part (0x44e78f)
    call 0x45f2dc(u32[0x57e138 + buffer_number * 4], u32[0x57e144], u32[0x57e134])     # C runtime memcpy: the whole read-ahead buffer (buffer size bytes, whatever was read) into stream buffer 0 (0x57e138) or 1 (0x57e13c) ; 0x44e78f, 0x44e791-0x44e7a9
end
call through u32[0x4a0214](u32[0x57e0d0], u32[0x47fb3c])     # AIL_set_sample_volume(channel 0 sample handle, music volume 0 to 127) ; 0x44e7ac-0x44e7b8
call through u32[0x4a0254](u32[0x57e0d0], buffer_number, u32[0x57e138 + buffer_number * 4], u32[0x57e148])     # AIL_load_sample_buffer(sample, buffer number, buffer, bytes read) ; 0x44e7be-0x44e7d2
u32[0x57e148] = call 0x461284(u32[0x4a04b0], u32[0x57e144], u32[0x57e134])     # C runtime read: the next piece of the music file into the read-ahead buffer ; 0x44e7d8-0x44e7f2
frame pop ebx; pop ebp; ret                                      ; 0x44e7f7-0x44e7f9
```
