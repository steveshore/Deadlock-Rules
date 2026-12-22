# 0x436d06 GameEndMessageHandler
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x436d06 |
| Name | GameEndMessageHandler |
| Range | 0x436d06-0x436e83 381 sha256:bec3827725b8e55242fa06bc4dc0093ae64a6b54646063e8511367bdfed5aac8 |
| System | 11 |
| File | 11_victory/0x436d06_GameEndMessageHandler.md |
| Status | written |
| Build order | 11 |
| Tracker | 1167 |
| Rules | Assets: Videos |
| Arguments | stdcall ret 8; entry:i32@[ebp+8] (message log entry number, 0 to 49); dialog:u32@[ebp+0xc] (the Events for turn N dialog window; not read) |
| Returns | none |
| Reads | 0x4d1ecc:u32 Events dialog handle (0 when none); 0x571db8:u32 message log entries + 0 message number (16-byte entries); 0x4dd8bc:u32 program handle; 0x47fa78:ptr local player record (+2 i8 race); 0x47a868:u32 race still frame lists (one per race, indexed by race); 0x47a884:u32 race still color tables (one per race, indexed by race); 0x484f9c:game-end still frame list (the address is passed); 0x4b11d8:game-end still color table (the address is passed); 0x47d3b6:text " " (the address is passed); clip+0x6:i16 transcript string number (clip record from 0x42a970) |
| Writes | 0x4dd918:u32 quit flag, set to 1 |
| Random | none |
| Calls | 0x4659a7; 0x454473 MovieVictoryOrDefeatPlay; 0x43ca91 StillPictureShowUntilTimeOrKey; 0x465917; 0x44f726 TextWrapAtSpacesToWidth; 0x42a970 VideoClipPickBySpeakerAndSituation |
| Called by | ptr@0x47af1a; ptr@0x47af2c; ptr@0x47af3e; ptr in 0x4366e5 |
| Data | events.json#tables.event_messages; audio_video.json#tables.video_clips; strings.json#tables.constants; strings.json#tables.clip_transcripts; sprite_groups.json |
| Tests |  |

## What it does

Ends the Events dialog if one is open, then for game-end message 92 or 93 plays the defeat movie (0x454473) and, if it cannot play, shows the defeat speech (string 2434, wrapped to 615 pixels) on the game-end still for 45 seconds (0x43ca91); for message 94 plays the victory movie and, if it cannot play, shows the transcript of a victory clip of the local player's race on that race's still. Each of these sets the quit flag 0x4dd918 to 1; any message outside 90 to 94 does nothing more.

## How it is used

The handler of event messages 92 to 94 (event message table 0x47a8a0, handler pointers at 0x47af1a, 0x47af2c, 0x47af3e), run from the Events for turn N dialog 0x4366e5 with the dialog window as argument 2; on Cancel only these handlers are run. Draw order: the movie routine 0x454473 draws first (one first generator draw at its clip pick 0x42a970; the playback it starts can draw more for idle clips through 0x42aaa3), then for message 94 only, when the movie fails, one more first generator draw at 0x42a970 called at 0x436e0f.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x200; push ebx      # local text: 512-byte buffer at [ebp-0x200] ; 0x436d06-0x436d0f
i32 entry = argument 1     # message log entry number; argument 2 (the Events dialog window) is not read ; 0x436d10
if u32[0x4d1ecc] != 0     # Events dialog handle                    ; 0x436d13-0x436d1a
    EndDialog 0x4659a7(u32[0x4d1ecc], 0)                      ; 0x436d1c-0x436d24
end
u32 case = u32[0x571db8 + entry * 16] - 0x5a     # message log entry + 0 message number, minus 90 ; 0x436d29-0x436d34
if case < 2 (unsigned)     # messages 90 and 91; sub 2 borrows ; 0x436d37-0x436d3a
    i32 played = MovieVictoryOrDefeatPlay 0x454473(u32[0x571db8 + entry * 16])     # victory or defeat movie; 0 when it cannot play ; 0x436d4c-0x436d55
    if played == 0                                           ; 0x436d5a-0x436d5c
        StillPictureShowUntilTimeOrKey 0x43ca91(0x484f9c, 0x4b11d8, 45000, 0x47d3b6)     # still screen: frame list, color table, milliseconds, text " " ; 0x436d5e-0x436d72
    end
    u32[0x4dd918] = 1     # quit flag                        ; 0x436d77
    go to exit                                               ; 0x436d81
end
if case < 4 (unsigned)     # messages 92 and 93; the second sub 2 borrows ; 0x436d3c-0x436d3f
    i32 played = MovieVictoryOrDefeatPlay 0x454473(u32[0x571db8 + entry * 16])     # defeat movie ; 0x436d86-0x436d8f
    if played == 0                                           ; 0x436d94-0x436d96
        LoadStringA 0x465917(u32[0x4dd8bc], 2434, text, 0x200)     # program handle; string 2434, the defeat speech ; 0x436d98-0x436daf
        TextWrapAtSpacesToWidth 0x44f726(text, 0x267)     # wrap the text to 615 pixels ; 0x436db4-0x436dc0
        StillPictureShowUntilTimeOrKey 0x43ca91(0x484f9c, 0x4b11d8, 45000, text)     # still screen with the speech ; 0x436dc5-0x436ddb
    end
    u32[0x4dd918] = 1     # quit flag                        ; 0x436de0
    go to exit                                               ; 0x436dea
end
if case != 4, go to exit     # any other message than 94 does nothing more (flags of the second sub 2) ; 0x436d41-0x436d47
i32 played = MovieVictoryOrDefeatPlay 0x454473(u32[0x571db8 + entry * 16])     # message 94: victory movie ; 0x436def-0x436df8
if played == 0                                               ; 0x436dfd-0x436dff
    i32 race = sx8(i8[u32[0x47fa78] + 0x2])     # local player record + 2 race ; 0x436e05-0x436e0a
    ptr clip = VideoClipPickBySpeakerAndSituation 0x42a970(race, 33, -1)     # pick a victory clip of the race at random (a first generator draw) ; 0x436e01-0x436e03, 0x436e0e-0x436e0f
    LoadStringA 0x465917(u32[0x4dd8bc], sx16(i16[clip + 0x6]), text, 0x200)     # clip + 6 transcript string number ; 0x436e14-0x436e2b
    TextWrapAtSpacesToWidth 0x44f726(text, 0x267)     # wrap the text to 615 pixels ; 0x436e30-0x436e3c
    race = sx8(i8[u32[0x47fa78] + 0x2])                      ; 0x436e4d-0x436e52, 0x436e5d-0x436e62
    StillPictureShowUntilTimeOrKey 0x43ca91(u32[0x47a868 + race * 4], u32[0x47a884 + race * 4], 45000, text)     # the race's still: frame list, color table ; 0x436e41-0x436e48, 0x436e56, 0x436e66-0x436e6d
end
u32[0x4dd918] = 1     # quit flag                            ; 0x436e72
exit: frame pop ebx; mov esp, ebp; pop ebp; ret 8            ; 0x436e7c-0x436e80
```
