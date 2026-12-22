# 0x436c85 EventMessageHandlerDefectorTechnology
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x436c85 |
| Name | EventMessageHandlerDefectorTechnology |
| Range | 0x436c85-0x436d06 129 sha256:077eecb222f3804399936e14d6fb1eb61e23e26bae850e45aaefa488b3fefa17 |
| System | 13 |
| File | 13_interface/0x436c85_EventMessageHandlerDefectorTechnology.md |
| Status | written |
| Build order | 8 |
| Tracker | 1166 |
| Rules | Assets: Videos |
| Arguments | stdcall ret 8; log_entry:i32@[ebp+8] (index of the message's entry in the message log); events_window:u32@[ebp+0xc] (the Events box, dialog 10150, parent of the research dialog and host of the advisor clip) |
| Returns | none |
| Reads | 0x4dd920:u32 local player; 0x4ed546:i8 player records + 0x3a technology being researched (0x25e-byte records from 0x4ed50c, indexed by player); 0x571dc0:u32 message log entry + 8 value 1 (16-byte entries from 0x571db8; message 65 is posted without values, so 0); 0x47fa78:ptr local player record (+ 2 i8 race); 0x4dd8bc:u32 program handle |
| Writes | none |
| Random | none |
| Calls | 0x44ddb9 ResearchAutomaticPick; 0x4542a7 AdvisorClipWindowClose; 0x465ab5; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x454851 AdvisorClipPlayInDialog |
| Called by | ptr@0x47ad34 |
| Data | events.json#tables.event_messages; dialogs.json; audio_video.json#tables.clip_ranges |
| Tests |  |

## What it does

Handler of event message 65 (defectors brought a technology, F28.3), the same code as message 60's handler 0x436c04: when the log entry's value 1 equals the local colony's technology being researched and some technology is still open (0x44ddb9 not 0), it closes the advisor clip window, opens Assign Research Project (10250, procedure 0x45b091, lParam 17) over the Events box, and after it closes plays a race advisor idle clip (situation 0) in the Events box. Since message 65 carries no values, the test passes only when the colony is researching nothing (technology 0).

## How it is used

Its pointer is message 65's handler in the event message table (0x47ad34, record 65 + 2 of the 18-byte records from 0x47a8a0); the Events box 0x4366e5 calls it at 0x436810 with the entry index and its window when the player presses OK on that message. Draw order: it draws nothing itself; when the test passes, the research dialog's own draws come first inside DialogBoxParamA (its initialization 0x45ac91 picks a situation 17 clip with 0x42a970, and its commands 0x45af0f may draw while the player uses it), then one first-generator draw in 0x42a970 (0x42a9e8) for the idle clip; nothing is drawn when the test fails.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x436c85-0x436c86
i32 research = sx8(i8[0x4ed546 + u32[0x4dd920] * 0x25e])     # 0x4ed546 player records + 0x3a technology being researched, of the local player 0x4dd920 (signed multiply by 0x12f, then x 2, lower 32 bits kept) ; 0x436c88-0x436c92
i32 log_offset = argument 1 << 4     # argument 1: message log entry index (16-byte entries) ; 0x436c9a-0x436c9d
if research != u32[0x571dc0 + log_offset]     # 0x571dc0 message log entry + 8 value 1: message 65 is posted without values (0x4402da), so this is 0 ; 0x436ca0-0x436ca6
    return     # research is not technology 0                    ; 0x436ca6
end
if ResearchAutomaticPick 0x44ddb9(u32[0x47fa78], 0) == 0     # 0x47fa78 local player record; used only as a test: is any technology open ; 0x436ca8-0x436cb7
    return                                                       ; 0x436cb7
end
AdvisorClipWindowClose 0x4542a7()                                ; 0x436cb9
DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 0x280a, argument 2, 0x45b091, 0x11)     # 0x4dd8bc program handle; Assign Research Project 10250 with procedure 0x45b091, the Events box (argument 2) as parent, lParam 17 (advisor situation 17); the result is not used ; 0x436cbe-0x436cd3
ptr clip = VideoClipPickBySpeakerAndSituation 0x42a970(sx8(i8[u32[0x47fa78] + 2]), 0, -1)     # the local player's race advisor (player record + 2 race), situation 0 idle, random variant: one first-generator draw ; 0x436cd8-0x436ce6
if clip != 0                                                     ; 0x436ceb-0x436ced
    AdvisorClipPlayInDialog 0x454851(argument 2, sx8(i8[u32[0x47fa78] + 2]), clip)     # in the Events box ; 0x436cef-0x436cfd
end
frame pop ebp; ret 8                                             ; 0x436d02-0x436d03
```
