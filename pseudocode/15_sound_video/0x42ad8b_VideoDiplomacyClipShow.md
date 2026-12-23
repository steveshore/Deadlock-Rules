# 0x42ad8b VideoDiplomacyClipShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42ad8b |
| Name | VideoDiplomacyClipShow |
| Range | 0x42ad8b-0x42aefc 369 sha256:dacd79d7dc99f1227f10e86cddc32e431ddb78ebea0df37d2bb2bd3adb712569 |
| System | 15 |
| File | 15_sound_video/0x42ad8b_VideoDiplomacyClipShow.md |
| Status | written |
| Build order | 8 |
| Tracker | 954 |
| Rules | Assets: Videos |
| Arguments | stdcall ret 0x10; sender:i32@[ebp+8] (player who sent the message, 0 to 6); recipients:u32@[ebp+0xc] (recipients mask, bit n for player n); situation:i32@[ebp+0x10] (35 insult, 36 threaten, 37 brag, 38 complain; only passed on to the computer players' reaction); clip:i32@[ebp+0x14] (clip number in the video clip table 0x4a7724) |
| Returns | none |
| Reads | 0x4a7724:u16 video clip table + 0x0 play count (8-byte records, by clip); 0x4a7726:ptr video clip table + 2 file name; 0x4a772a:i16 video clip table + 6 transcript string id; 0x4dd920:u32 local player; 0x4dd8bc:u32 program handle; 0x478538:u32 never written, always 0 (not 0 would skip the pop-up); 0x478e8c, 0x478e90, 0x478e94:u32 zero 12-byte record (copied into the dialog record, then every 16-bit value overwritten); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c) of the sender; 0x47fab8:u32 host player; 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c, slots 0 to 6); 0x470b1c:ptr personality table 0x470b10 + 0xc diplomacy clip reaction routine (24-byte records, by player type - 3); 0x478eee text '.SMK' |
| Writes | 0x4a7724:u16 video clip table + 0x0 play count (+ 1 for the clip, 16-bit, wraps) |
| Random | none |
| Calls | 0x45f4c4; 0x45f37c; 0x465917; 0x454013 MoviePopUpWindowOpenAndPlay; 0x46598f; 0x465ab5; indirect@0x42aee9 |
| Called by | 0x42b384 DiplomacyMessageQueueShowNext |
| Data | audio_video.json#tables.video_clips |
| Tests |  |

## What it does

Raises the clip's play count. When the local player is a recipient it plays the clip as a top-right pop-up that closes at its end, with its transcript as caption (0x454013); when the pop-up is refused it opens the custom message box 10200 (procedure 0x42abf6) with the transcript and the sender's race instead. Then, on the host only, it calls the diplomacy clip reaction (0x415775 for all five personalities) of each computer player in the mask, in player order 0 to 6, with the sender, the situation and the clip.

## How it is used

Called by the message queue's show step 0x42b384 for a message of kind 0 or more, on every machine. Draw order: this routine draws nothing itself; when box 10200 opens, its procedure draws once from the first generator through 0x42a970 (0x42acbe) while it opens, and the box closes before DialogBoxParamA returns; then, on the host, each computer recipient's reaction 0x415775 draws as its file gives, in player order.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, 0xfffffe74 (0x18c bytes of locals); push ebx; push esi; push edi ; 0x42ad8b-0x42ad96
u32 recipients = argument 2     # recipients mask, bit n for player n ; 0x42ad97
i32 clip = argument 4     # clip number in the video clip table ; 0x42ad9a
u16[0x4a7724 + clip * 8] = trunc16(u16[0x4a7724 + clip * 8] + 1)     # 0x4a7724 video clip table + 0 play count, raised on every machine whether or not its player is a recipient ; 0x42ad9d
if (recipients & (1 << u32[0x4dd920])) != 0     # 0x4dd920 local player: the local player is a recipient ; 0x42ada5-0x42adb4
{
    ptr file_name = u32[0x4a7726 + clip * 8]     # 0x4a7726 video clip table + 2 file name ; 0x42adba-0x42adbd
    i32 transcript_id = sx16(i16[0x4a772a + clip * 8])     # 0x4a772a video clip table + 6 transcript string id ; 0x42adc4-0x42adc7
    recipients = recipients & ~(1 << u32[0x4dd920])     # the local player is taken out of the mask ; 0x42adcf-0x42adde
    # local movie_name: 128 bytes at [ebp-0x80]; local transcript: 256 bytes at [ebp-0x180]
    call 0x45f4c4(movie_name, file_name, 25)     # C runtime strncpy (cdecl) ; 0x42ade0-0x42adec
    call 0x45f37c(movie_name, 0x478eee)     # C runtime strcat (cdecl) of '.SMK' ; 0x42adef-0x42adfd
    LoadStringA 0x465917(u32[0x4dd8bc], transcript_id, transcript, 0xff)     # 0x4dd8bc program handle; up to 255 characters ; 0x42ae00-0x42ae13
    # 0x478538 never written, always 0, so the pop-up is always tried; place 0 (top right), popup 1, close at the end 1, caption the transcript
    if u32[0x478538] != 0 or MoviePopUpWindowOpenAndPlay 0x454013(movie_name, 0, 1, 1, transcript) == 0     # the pop-up was refused: video off, window minimized, advisor box open, or the file missing ; 0x42ae18-0x42ae39
    {
        # record: a 12-byte dialog record at [ebp-0x18c]: first copied from the zero record 0x478e8c, then filled
        u32[address of record + 0] = u32[0x478e8c]     # 0x478e8c zero 12-byte record, 16-bit value 0 ; 0x42ae3b-0x42ae41
        u32[address of record + 4] = u32[0x478e90]     # 0x478e90 zero 12-byte record, 16-bit value 1 ; 0x42ae47-0x42ae4d
        u32[address of record + 8] = u32[0x478e94]     # 0x478e94 zero 12-byte record, 16-bit value 2 ; 0x42ae53-0x42ae59
        u32[address of record + 0] = file_name     # not read by the box ; 0x42ae5f
        u32[address of record + 4] = address of transcript     # the box's text ; 0x42ae65-0x42ae6b
        u32[address of record + 8] = sx8(i8[0x4ed50e + argument 1 * 0x25e])     # 0x4ed50e player records + 2 race of the sender (imul by 0x12f, then x 2) ; 0x42ae71-0x42ae80
        u32 parent = GetActiveWindow 0x46598f() ; 0x42ae86-0x42ae92
        DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 0x27d8, parent, 0x42abf6, address of record)     # custom message box 10200, procedure 0x42abf6; its result is not used ; 0x42ae97-0x42aea3
    }
}
if u32[0x47fab8] == u32[0x4dd920]     # 0x47fab8 host player: only the host runs the computer players' reactions ; 0x42aea8-0x42aeb3
{
    i32 player = 0 ; 0x42aeb5
    u32 player_bit = 1 ; 0x42aeb7
    while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42aeee-0x42aef1
    {
        if (player_bit & recipients) != 0 ; 0x42aebc-0x42aebe
        {
            i32 type_index = sx8(i8[0x4ed50d + player * 0x25e]) - 3     # 0x4ed50d player records + 1 player type; 3 and above are computer players ; 0x42aec0-0x42aece
            if type_index >= 0 (signed) ; 0x42aed1-0x42aed3
            {
                # personality table 0x470b10 + 0xc: the diplomacy clip reaction, 0x415775 for all five personalities
                call through u32[0x470b1c + type_index * 24](player, argument 1, argument 3, clip)     # ComputerPlayerDiplomacyMessageReaction 0x415775: player, sender, situation, clip ; 0x42aed5-0x42aee9
            }
        }
        player = player + 1 ; 0x42aeeb
        player_bit = player_bit + player_bit ; 0x42aeec
    }
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x42aef3-0x42aef9
```
