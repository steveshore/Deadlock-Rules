# 0x42a970 VideoClipPickBySpeakerAndSituation
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42a970 |
| Name | VideoClipPickBySpeakerAndSituation |
| Range | 0x42a970-0x42aa11 161 sha256:3c84c10bfe66158e661e7a33fa90af27f6283b02d1a0989721fdbe3f4bfcef1f |
| System | 15 |
| File | 15_sound_video/0x42a970_VideoClipPickBySpeakerAndSituation.md |
| Status | written |
| Build order | 2 |
| Tracker | 948 |
| Rules | Assets: Videos |
| Arguments | stdcall ret 0xc; speaker:i32@[ebp+8] (0 to 6 race, 7 Skirineen, 8 Oolan); situation:i32@[ebp+0xc] (row of the speaker's clip ranges); variant:i32@[ebp+0x10] (-1: a random clip of the range; else the clip's place in the range) |
| Returns | ptr@eax the clip's 8-byte record in the video clip table, 0x4a7724 + 8 x clip; 0 when the range holds no clip (last clip below the first) |
| Reads | 0x47853c:i32 race clip ranges, first clip (56 bytes a situation, 8 a race); 0x478540:i32 race clip ranges, last clip; 0x478dfc:i32 Skirineen clip ranges, first clip (8 bytes a situation); 0x478e00:i32 Skirineen clip ranges, last clip; 0x478e5c:i32 Oolan clip ranges, first clip (8 bytes a situation); 0x478e60:i32 Oolan clip ranges, last clip; 0x478eb8 text 'The MESSAGE_RANGE table is messed up.  Better fix it.'; 0x4a7724 video clip table, 8-byte records (only its address is used, to make the returned record address) |
| Writes | none |
| Random | first generator x1 @0x42a9e8 |
| Calls | 0x430287 DebugLogMessageWrite; 0x440696 FirstGeneratorNext |
| Called by | 0x427181 MercenaryLandingDialogInitialize; 0x427211 MercenaryLandingDialogCommand; 0x42777d SkirineenTechnologyDialogInitialize; 0x427824 SkirineenTechnologyDialogCommand; 0x42abf6 DiplomacyCustomMessageDialogProcedure; 0x42aefc DiplomacyTextMessageShow; 0x42b445 SkirineenVisitCheckAndSchedule; 0x42b532 OrdersStartGreetingOrSkirineenVisit; 0x43561d ResearchReportCommand; 0x4359ac SkirineenMarketOpenByPlayer; 0x435a8b HelpButtonCommand; 0x4364c0 EventMessageDialogEntryShow; 0x4366e5 EventMessageDialogProcedure; 0x43694d AdvisorQuestionDialogProcedure; 0x436b07 EventMessageHandlerTechnologyResults; 0x436c04 EventMessageHandlerArtifactTechnology; 0x436c85 EventMessageHandlerDefectorTechnology; 0x436d06 GameEndMessageHandler; 0x43b4d7 HelpDialogEntryShow; 0x454473 MovieVictoryOrDefeatPlay; 0x45ac91 ResearchDialogInitialize; 0x45af0f ResearchDialogCommand; 0x45dd65 SkirineenMarketDialogCommand; 0x45dec3 SkirineenMarketDialogInitialize |
| Data | audio_video.json#tables.clip_ranges; audio_video.json#tables.video_clips; audio_video.json#tables.clip_picks |
| Tests | T3-0x42a970-01 |

## What it does

Looks up the first and last clip of the situation's range for the speaker (Skirineen and Oolan tables, or the race table by situation and race) and returns the record of one clip in it: first + draw mod (last - first + 1), unsigned, when the variant is -1, else first + variant mod (last - first + 1), signed. When the range is empty it writes 'The MESSAGE_RANGE table is messed up.  Better fix it.' as a debug line (0x430287) and returns 0.

## How it is used

Called by the dialogs, pop-ups and messages that show an advisor, Skirineen or Oolan clip (every call with its arguments: audio_video.json#tables.clip_picks); only Current Events (0x4364c0) passes a variant (the eliminated race for situation 29, 0 to 3 for situation 10). Draw order: this routine's own draw only, one draw of the first generator (0x42a9e8) after the range lookup, made only when the variant is -1 and the range is not empty; 0x430287 draws nothing; a caller's own 1 in 3, 1 in 5 or 1 in 10 draw comes before the call. No caller runs from the 66-millisecond timer.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x42a970-0x42a975
i32 variant = argument 3     # -1: a random clip of the range     ; 0x42a976
i32 situation = argument 2                                       ; 0x42a979
i32 speaker = argument 1     # 0 to 6 race, 7 Skirineen, 8 Oolan  ; 0x42a97c
if speaker == 7                                                  ; 0x42a97f-0x42a982
    i32 first_clip = i32[0x478dfc + situation * 8]     # 0x478dfc Skirineen clip ranges, first clip ; 0x42a984
    i32 last_clip = i32[0x478e00 + situation * 8]     # 0x478e00 Skirineen clip ranges, last clip; then to the count ; 0x42a98b-0x42a992
else
    if speaker == 8                                              ; 0x42a994-0x42a997
        first_clip = i32[0x478e5c + situation * 8]     # 0x478e5c Oolan clip ranges, first clip ; 0x42a999
        last_clip = i32[0x478e60 + situation * 8]     # 0x478e60 Oolan clip ranges, last clip; then to the count ; 0x42a9a0-0x42a9a7
    else
        first_clip = i32[0x47853c + situation * 56 + speaker * 8]     # 0x47853c race clip ranges, first clip (situation x 7, then x 8) ; 0x42a9a9-0x42a9b7
        last_clip = i32[0x478540 + situation * 56 + speaker * 8]     # 0x478540 race clip ranges, last clip ; 0x42a9ba-0x42a9c8
    end
end
i32 clip_count = last_clip - first_clip + 1                      ; 0x42a9cb-0x42a9cf
if clip_count < 1 (signed)                                       ; 0x42a9d0-0x42a9d3
    DebugLogMessageWrite 0x430287(0x478eb8 "The MESSAGE_RANGE table is messed up.  Better fix it.")     # a line in the debug file ; 0x42a9d5-0x42a9da
    return 0     # no clip record                                ; 0x42a9df-0x42a9e1
end
if variant == -1                                                 ; 0x42a9e3-0x42a9e6
    u32 draw = FirstGeneratorNext 0x440696()                     ; 0x42a9e8
    i32 clip = (draw mod clip_count, unsigned) + first_clip     # then to the record ; 0x42a9ed-0x42a9f5
else
    clip = (variant mod clip_count, signed: the remainder takes the sign of the variant) + first_clip ; 0x42a9f7-0x42a9fe
end
return 0x4a7724 + clip * 8     # 0x4a7724 video clip table: the clip's 8-byte record ; 0x42aa01-0x42aa04
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x42aa0a-0x42aa0e
```
