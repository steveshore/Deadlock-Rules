# 0x4364c0 EventMessageDialogEntryShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4364c0 |
| Name | EventMessageDialogEntryShow |
| Range | 0x4364c0-0x4366e5 549 sha256:0ee1e5a1770008f97b2954e6a734a654b04e27ffd91ac85f6ccb879da5264043 |
| System | 13 |
| File | 13_interface/0x4364c0_EventMessageDialogEntryShow.md |
| Status | written |
| Build order | 8 |
| Tracker | 1159 |
| Rules | Appendix: Event messages; Assets: Videos |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (the Current Events window, dialog 10150); entry:i32@[ebp+0xc] (message log index, 0 to 49) |
| Returns | i32@eax 1 when the entry is shown; 0 when it is skipped (its record's handler is 0, which only record 0 has, or its category switch is not 1) |
| Reads | 0x571db8:i32 message log entries + 0 message number (16-byte entries); 0x571dbc:ptr message log entry + 4 text pointer; 0x571dc0:i32 message log entry + 8 value 1 (the eliminated colony's player number for message 90); 0x47a8a2:ptr event message table + 2 handler (18-byte records from 0x47a8a0); 0x47a8a8:i16 event message table + 8 category; 0x47a8aa:i16 event message table + 10 picture (frame of sprite group 14); 0x47a8ac:i16 event message table + 12 advisor video situation; 0x47fafc:u32 Message Viewing Options switches (one per category, 1 = show); 0x47faf8:u32 the setting just before the switches, read as the switch of category -1; 0x4d1ed0:u32 advisor clip tried in this opening of the dialog; 0x47a860:u32 first-entry clip flag (never set to anything but 0); 0x47fa78:ptr local player record (+2 i8 race); 0x4dd920:u32 local player; 0x57e854:i32 finished City Center count per player (7); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4d2ad4:u32 the shown message's picture window; 0x47afa9:text empty text (the 0 that ends 'No event.') |
| Writes | 0x4d1ed0:u32 advisor clip tried in this opening (set to 1 when the draws pick a clip); 0x47a860:u32 set to 0 when the first-entry clip is picked; 0x4d2ad4:u32 the picture window (old one destroyed, new one from 0x44d167); dialog text 5 (transcript, emptied when no clip) and text 8 (the message text) |
| Random | first generator x2 @0x436521,0x43652a |
| Calls | 0x436440 EventMessageIndexFindByNumber; 0x440696 FirstGeneratorNext; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x454851 AdvisorClipPlayInDialog; 0x465a55; 0x4659c5; 0x44d167 MessagePictureWindowMake |
| Called by | 0x4366e5 EventMessageDialogProcedure |
| Data | events.json#tables.event_messages; setup.json#tables.message_switches; audio_video.json#tables.clip_picks; audio_video.json#tables.video_clips; dialogs.json |
| Tests |  |

## What it does

Shows one message log entry in the Current Events dialog when its category switch is 1 (checked) and its record has a handler: picks the advisor clip by the draws (while no clip was tried in this opening, an even first draw plays one, else a second draw plays one when it is a multiple of 5; situation 10 picks clip A, B or C by the local colony's City Center count against the highest other's, situation 29 the eliminated race's clip, any other a random clip; with no clip from the draws, entry 0 gets a random idle clip of situation 0), plays it in the advisor box or empties text 5, replaces the picture window with the message's group 14 frame and puts the message text into text 8. Returns 1 when shown, 0 when skipped.

## How it is used

Called by the Current Events procedure 0x4366e5 to find and show the next entry to show: at its initialization from the start entry (0, or n + 1 after a Combat Report), on OK after the shown message's handler, and on Cancel only for entries whose handler is the game-end handler 0x436d06. Draw order per shown entry: the routine's own draw at 0x436521 (only while 0x4d1ed0 is 0), then its draw at 0x43652a (when the first was odd or was not made), then at most one call of 0x42a970, which draws once (0x42a9e8) only when called with variant -1 (a situation other than 10 and 29, or the situation 0 clip of entry 0); the advisor window's idle loop draws later, not in this call.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi     # local_0x4 holds the message number ; 0x4364c0-0x4364c6
u32 dialog = argument 1     # the Current Events window (dialog 10150) ; 0x4364c7
i32 entry = argument 2     # message log index, 0 to 49 ; 0x4364ca
i32 message_number = u32[0x571db8 + entry * 16]     # 0x571db8 message log entries (16 bytes) + 0 message number; kept in local_0x4 ; 0x4364cd-0x4364d6
i32 record = EventMessageIndexFindByNumber 0x436440(message_number)     # record of the event message table 0x47a8a0 (18-byte records); 0 when the number is not found ; 0x4364d9-0x4364dc
i32 category = sx16(i16[0x47a8a8 + record * 18])     # 0x47a8a8 event message table + 8 category; -1 for messages 90 to 96 ; 0x4364e1-0x4364e4
i32 situation = sx16(i16[0x47a8ac + record * 18])     # 0x47a8ac event message table + 12 advisor video situation ; 0x4364ec-0x4364ef
ptr clip = 0     # clip record of the video clip table 0x4a7724; none yet ; 0x4364f7
if u32[0x47a8a2 + record * 18] == 0, return 0     # 0x47a8a2 event message table + 2 handler: 0 only in record 0, so an unknown number is never shown ; 0x4364f9-0x436504, 0x4366db
if u32[0x47fafc + category * 4] != 1, return 0     # 0x47fafc Message Viewing Options switches: only 1 (checked) shows; category -1 reads 0x47faf8 ; 0x43650a-0x436512
# the advisor clip draws: while no clip has been tried in this opening of the dialog, an even first draw plays a clip; otherwise (or after an odd first draw) a second draw plays one when it is a multiple of 5
if u32[0x4d1ed0] == 0     # 0x4d1ed0 advisor clip tried in this opening of the dialog (cleared by the dialog's initialization 0x436740) ; 0x436518-0x43651f
    u32 first_draw = FirstGeneratorNext 0x440696()               ; 0x436521
    if (first_draw & 1) == 0, go to play_clip                    ; 0x436526-0x436528
end
u32 second_draw = FirstGeneratorNext 0x440696()                  ; 0x43652a
if second_draw mod 5 != 0, go to after_draws     # unsigned division, the remainder is tested ; 0x43652f-0x43653a
play_clip: u32[0x4d1ed0] = 1                                     ; 0x436540
if situation == 10     # City Center news (messages 53, 54): compares the local colony's City Center count with the highest other colony's ; 0x43654a-0x43654f
    i32 own_count = i32[0x57e854 + u32[0x4dd920] * 4]     # 0x57e854 finished City Center count per player; 0x4dd920 local player ; 0x43658a-0x43658f
    i32 highest_other = 0                                        ; 0x436596
    i32 player = 0                                               ; 0x436598
    while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4365b3-0x4365b6
        if player != u32[0x4dd920] and highest_other < i32[0x57e854 + player * 4] (signed) ; 0x43659a-0x4365a9
            highest_other = i32[0x57e854 + player * 4]           ; 0x4365ab
        end
        player = player + 1                                      ; 0x4365b2
    end
    if highest_other < own_count (signed)     # the local colony leads ; 0x4365b8-0x4365ba
        clip = VideoClipPickBySpeakerAndSituation 0x42a970(sx8(i8[u32[0x47fa78] + 2]), situation, 0)     # 0x47fa78 local player record + 2 race; clip A, no draw ; 0x4365bc-0x4365d0
    else if highest_other == own_count     # level with the highest other ; 0x4365d2-0x4365d4
        clip = VideoClipPickBySpeakerAndSituation 0x42a970(sx8(i8[u32[0x47fa78] + 2]), situation, 1)     # clip B, no draw ; 0x4365d6-0x4365ea
    else if situation == 54     # never true: the situation is 10 on this path, so clip D (variant 3) is never picked ; 0x4365ec-0x4365ef
        clip = VideoClipPickBySpeakerAndSituation 0x42a970(sx8(i8[u32[0x47fa78] + 2]), situation, 3) ; 0x4365f1-0x436605
    else
        clip = VideoClipPickBySpeakerAndSituation 0x42a970(sx8(i8[u32[0x47fa78] + 2]), situation, 2)     # behind: clip C, no draw ; 0x436607-0x43661b
    end
else if situation == 29     # a colony has been eliminated (message 90) ; 0x436551-0x436554
    i32 eliminated_player = i32[0x571dc0 + entry * 16]     # 0x571dc0 message log entry + 8 value 1: the eliminated colony's player number ; 0x43655a-0x436560
    clip = VideoClipPickBySpeakerAndSituation 0x42a970(sx8(i8[u32[0x47fa78] + 2]), situation, sx8(i8[0x4ed50e + eliminated_player * 0x25e]))     # 0x4ed50e player records + 2 race: the clip of the eliminated race, no draw ; 0x436560-0x436585
else
    clip = VideoClipPickBySpeakerAndSituation 0x42a970(sx8(i8[u32[0x47fa78] + 2]), situation, -1)     # a random clip of the situation: one draw in 0x42a970 ; 0x43661d-0x43662f
end
after_draws: if u32[0x4d1ed0] == 0 and (entry == 0 or u32[0x47a860] != 0)     # no clip tried yet and the first log entry; 0x47a860 is never set to anything but 0 ; 0x436631-0x436647
    u32[0x47a860] = 0                                            ; 0x436649-0x43664b
    clip = VideoClipPickBySpeakerAndSituation 0x42a970(sx8(i8[u32[0x47fa78] + 2]), 0, -1)     # situation 0, the idle clips: one draw in 0x42a970; 0x4d1ed0 stays 0 ; 0x436650-0x436663
end
if clip != 0                                                     ; 0x436665-0x436667
    AdvisorClipPlayInDialog 0x454851(dialog, sx8(i8[u32[0x47fa78] + 2]), clip)     # plays it in the advisor box and puts its transcript into text 5 ; 0x436669-0x43667a
else
    SetDlgItemTextA 0x465a55(dialog, 5, 0x47afa9)     # 0x47afa9 empty text (the 0 that ends 'No event.'): clears the transcript box ; 0x43667c-0x436684
end
i32 picture = sx16(i16[0x47a8aa + message_number * 18])     # 0x47a8aa event message table + 10 picture; indexed by the message number, not the record (the same, as record i holds message i) ; 0x436689-0x43668f
if u32[0x4d2ad4] != 0     # 0x4d2ad4 the previous message's picture window ; 0x436697-0x43669e
    DestroyWindow 0x4659c5(u32[0x4d2ad4])                        ; 0x4366a0-0x4366a6
    u32[0x4d2ad4] = 0                                            ; 0x4366ab-0x4366ad
end
u32[0x4d2ad4] = MessagePictureWindowMake 0x44d167(dialog, 14, picture)     # sprite group 14, the event pictures ; 0x4366b2-0x4366bb
SetDlgItemTextA 0x465a55(dialog, 8, u32[0x571dbc + entry * 16])     # 0x571dbc message log entry + 4 text pointer ; 0x4366c0-0x4366cf
return 1     # the entry is shown ; 0x4366d4-0x4366d9
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8          ; 0x4366dd-0x4366e2
```
