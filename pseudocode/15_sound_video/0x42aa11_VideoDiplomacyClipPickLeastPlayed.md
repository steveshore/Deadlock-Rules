# 0x42aa11 VideoDiplomacyClipPickLeastPlayed
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42aa11 |
| Name | VideoDiplomacyClipPickLeastPlayed |
| Range | 0x42aa11-0x42aaa3 146 sha256:e3f503975f1daf25fe587252c04ae7415d7588e335f6a6f2f2efd0816fef01aa |
| System | 15 |
| File | 15_sound_video/0x42aa11_VideoDiplomacyClipPickLeastPlayed.md |
| Status | written |
| Build order | 1 |
| Tracker | 949 |
| Rules | Assets: Videos |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number; its race gives the clip range); situation:i32@[ebp+0xc] (35 to 38: Insult, Threaten, Brag, Complain) |
| Returns | i32@eax the clip number (index into the clip table 0x4a7724): the first clip from a random start in the range, wrapping round, whose play count is the lowest of the range |
| Reads | 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x47853c:i32 race clip ranges, first clip (56 bytes a situation, 8 a race); 0x478540:i32 race clip ranges, last clip; 0x4a7724:i16 video clip table + 0x0 play count (8-byte records) |
| Writes | none |
| Random | first generator x1 @0x42aa78 |
| Calls | 0x440696 FirstGeneratorNext |
| Called by | 0x415775 ComputerPlayerDiplomacyMessageReaction; 0x42b599 DiplomacyCannedMessageSend; 0x45d02e SendMessageDialogCommand |
| Data | audio_video.json#tables.clip_ranges; audio_video.json#tables.video_clips |
| Tests | T3-0x42aa11-01 |

## What it does

Finds the lowest play count among the clips of the situation's range for the player's race (starting from 10,000), then draws a random start clip first + draw mod (last - first + 1) (unsigned) and walks forward from it, wrapping from the last clip to the first, to the first clip whose count is not above that lowest count, and returns that clip number.

## How it is used

Called by the computer players' reply to a diplomacy clip 0x415775 (its own player, after its odds draw there), by the diplomacy message sender 0x42b599 and by Send Message 0x45d02e (both with the local player and situation 35 + type); the clip number goes to the message queue 0x42b204. Draw order: one draw of the first generator (0x42aa78), after the play-count scan; it calls nothing else that draws.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x42aa11-0x42aa17
i32 situation = argument 2     # 35 to 38: Insult, Threaten, Brag, Complain ; 0x42aa18
i32 race = sx8(i8[0x4ed50e + argument 1 * 0x25e])     # race of the sending player (player record + 2; imul by 0x12f, then x 2) ; 0x42aa1b-0x42aa22
i32 first_clip = i32[0x47853c + situation * 56 + race * 8]     # clip range of the situation for the race: first clip (situation x 7, then x 8) ; 0x42aa2a-0x42aa38
i32 last_clip = i32[0x478540 + situation * 56 + race * 8]     # last clip ; 0x42aa3b-0x42aa49
u32 clip_count = last_clip - first_clip + 1     # kept at [ebp-4] ; 0x42aa4c-0x42aa51
i32 lowest_count = 10000     # when every clip of the range has a play count above 10,000, no clip passes test_clip and the walk never ends ; 0x42aa54
i32 clip = first_clip                                            ; 0x42aa59
if last_clip >= clip (signed)                                    ; 0x42aa5b-0x42aa5d
    while last_clip >= clip (signed)     # tested at the end of each pass; the first pass always runs ; 0x42aa74-0x42aa76
        if lowest_count > sx16(i16[0x4a7724 + clip * 8]) (signed)     # play count of the clip (clip record + 0) ; 0x42aa5f-0x42aa69
            lowest_count = sx16(i16[0x4a7724 + clip * 8])        ; 0x42aa6b
        end
        clip = clip + 1                                          ; 0x42aa73
    end
end
u32 draw = FirstGeneratorNext 0x440696()     # 0 to 32,767        ; 0x42aa78
clip = first_clip + (draw mod clip_count)     # unsigned division, the remainder kept: a random start clip in the range ; 0x42aa7d-0x42aa84
go to test_clip                                                  ; 0x42aa86
next_clip: clip = clip + 1                                       ; 0x42aa88
if last_clip < clip (signed), clip = first_clip     # wraps round to the first clip of the range ; 0x42aa89-0x42aa8d
test_clip: if lowest_count < sx16(i16[0x4a7724 + clip * 8]) (signed), go to next_clip     # not a least-played clip: try the next one ; 0x42aa8f-0x42aa99
return clip                                                      ; 0x42aaa0
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8     # returns clip in eax ; 0x42aa9b-0x42aaa0
```
