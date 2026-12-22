# 0x436b07 EventMessageHandlerTechnologyResults
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x436b07 |
| Name | EventMessageHandlerTechnologyResults |
| Range | 0x436b07-0x436c04 253 sha256:0a9d7c0d0459178037a042aa722068df3b2c03f4041dfb333d546d82e96a4d74 |
| System | 13 |
| File | 13_interface/0x436b07_EventMessageHandlerTechnologyResults.md |
| Status | written |
| Build order | 24 |
| Tracker | 1164 |
| Rules | Assets: Videos + F37.5; Formulas 30 |
| Arguments | stdcall ret 8; log_entry:i32@[ebp+8] (index of the message's entry in the message log); events_window:u32@[ebp+0xc] (the Events box, dialog 10150, parent of the research dialog and host of the advisor clip) |
| Returns | none |
| Reads | 0x47fa78:ptr local player record (+ 0x3a i8 technology being researched, + 2 i8 race); 0x571dc0:u32 message log entry + 8 value 1 (16-byte entries from 0x571db8; for message 46 the technology just developed, for message 47 0; set by 0x437118); 0x498c00:i16 technology table + 0x1c level (40-byte records from 0x498be4, indexed by technology); 0x479338:ptr version limits routine (0x42fdf4 full game, 0x42fd99 limited version); 0x47a864:u32 sales pitch shown flag (0 in the data); 0x47af84:ptr the seven Unabashed Sales Pitch texts (pointer table, 0x47af84 + 4 x pitch); 0x47d3a0 text 'Unabashed Sales Pitch' (the address is passed); 0x481aec message box picture record (the address is passed); 0x4dd8bc:u32 program handle; 0x4dd920:u32 local player number |
| Writes | 0x47a864:u32 sales pitch shown flag (set to 1, limited version only; nothing clears it) |
| Random | first generator x1 @0x436b7f |
| Calls | 0x44ddb9 ResearchAutomaticPick; 0x4542a7 AdvisorClipWindowClose; 0x440696 FirstGeneratorNext; 0x45a5fc MessageBoxShow; 0x465ab5; 0x445e48 SendResearchChoice; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x454851 AdvisorClipPlayInDialog |
| Called by | ptr@0x47abde; ptr@0x47abf0 |
| Data | events.json#tables.event_messages; dialogs.json#dialogs.10250; strings.json#tables.pointer_tables; strings.json#tables.code_literals; audio_video.json#tables.clip_picks; technologies.csv |
| Tests |  |

## What it does

Handler of event messages 46 (a technology has been developed) and 47 (the research center has come on-line): when the colony's current research equals the log entry's value (the technology just developed, or 0 for message 47) and some technology is still open (0x44ddb9 not 0), it closes the advisor clip window, in the limited version only shows once the Unabashed Sales Pitch (one of seven texts by a first-generator draw mod 7) when the current research's level is above 1, opens Assign Research Project (10250, procedure 0x45b091, lParam 17) over the Events box, sends the automatic choice (0x44ddb9, 0x445e48) when that dialog ends with Cancel (2), and plays a race advisor idle clip (situation 0) in the Events box.

## How it is used

Its pointer is the handler of messages 46 and 47 in the event message table (0x47abde and 0x47abf0, record 46 + 2 and record 47 + 2 of the 18-byte records from 0x47a8a0); the Events box 0x4366e5 calls it at 0x436810 with the entry index and its window when the player presses OK on one of them. Draw order: when the test passes, first its own draw at 0x436b7f (limited version only, so never in v1.31), then the research dialog's draws inside DialogBoxParamA (its initialization 0x45ac91 picks a situation 17 clip with 0x42a970; its commands 0x45af0f may draw), then after Cancel 0x44ddb9 and SendResearchChoice 0x445e48, which have no draw of their own, then one first-generator draw in 0x42a970 (0x42a9e8) for the idle clip when its range is not empty; nothing is drawn when the test fails.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x436b07-0x436b08
i32 research = sx8(i8[u32[0x47fa78] + 0x3a])     # 0x47fa78 local player record + 0x3a technology being researched ; 0x436b0a-0x436b0f
i32 log_offset = argument 1 << 4     # argument 1: index of the message's entry in the message log (16-byte entries) ; 0x436b13-0x436b16
if research != u32[0x571dc0 + log_offset]     # 0x571dc0 message log entry + 8 value 1: the technology just developed (message 46), 0 (message 47) ; 0x436b19-0x436b1f
    return                                                       ; 0x436b1f
end
if ResearchAutomaticPick 0x44ddb9(u32[0x47fa78], 0) == 0     # used only as a test: is any technology open ; 0x436b25-0x436b34
    return                                                       ; 0x436b34
end
AdvisorClipWindowClose 0x4542a7()                                ; 0x436b3a
# the sales pitch, limited version only (never in v1.31, where 0x479338 is always 0x42fdf4)
if i16[0x498c00 + sx8(i8[u32[0x47fa78] + 0x3a]) * 40] > 1 (signed)     # technology table + 0x1c level of the technology being researched (40-byte records from 0x498be4) ; 0x436b3f-0x436b54
    if u32[0x479338] == 0x42fd99     # version limits routine is the limited version's ; 0x436b56-0x436b61
        if u32[0x47a864] == 0     # sales pitch not yet shown in this run ; 0x436b63-0x436b6a
            u32[0x47a864] = 1                                    ; 0x436b6c
            u32 draw = FirstGeneratorNext 0x440696()             ; 0x436b76-0x436b7f
            u32 pitch = draw mod 7 (unsigned)                    ; 0x436b84-0x436b8b
            MessageBoxShow 0x45a5fc(0x47d3a0, u32[0x47af84 + pitch * 4], 4, 0, 0x481aec)     # title text 'Unabashed Sales Pitch' (its address), one of the seven sales pitch texts, OK button, no advice, picture record 0x481aec ; 0x436b8d-0x436b99
        end
    end
end
i32 result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 0x280a, argument 2, 0x45b091, 0x11)     # 0x4dd8bc program handle; Assign Research Project 10250 with procedure 0x45b091 over the Events box (argument 2), lParam 17 (advisor situation 17) ; 0x436b9e-0x436bb3
if result == 2     # Cancel: the automatic choice is sent at once ; 0x436bb8-0x436bbb
    SendResearchChoice 0x445e48(u32[0x4dd920], ResearchAutomaticPick 0x44ddb9(u32[0x47fa78], 0))     # 0x4dd920 local player number ; 0x436bbd-0x436bd1
end
ptr clip = VideoClipPickBySpeakerAndSituation 0x42a970(sx8(i8[u32[0x47fa78] + 2]), 0, -1)     # the local player's race advisor (player record + 2 race), situation 0 idle, random variant: one first-generator draw ; 0x436bd6-0x436be4
if clip != 0                                                     ; 0x436be9-0x436beb
    AdvisorClipPlayInDialog 0x454851(argument 2, sx8(i8[u32[0x47fa78] + 2]), clip)     # in the Events box ; 0x436bed-0x436bfb
end
frame pop ebp; ret 8                                             ; 0x436c00-0x436c01
```
