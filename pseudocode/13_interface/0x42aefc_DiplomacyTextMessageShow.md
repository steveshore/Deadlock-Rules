# 0x42aefc DiplomacyTextMessageShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42aefc |
| Name | DiplomacyTextMessageShow |
| Range | 0x42aefc-0x42aff0 244 sha256:9c5a8fd3a7e717d26dcf523fc8be211d42c27c2357f6cdd5958f2d7d1086b926 |
| System | 13 |
| File | 13_interface/0x42aefc_DiplomacyTextMessageShow.md |
| Status | written |
| Build order | 3 |
| Tracker | 955 |
| Rules | Diplomacy; Assets: Videos |
| Arguments | stdcall ret 0xc; sender:i32@[ebp+8] (the sender's player number, 0 to 6); recipients:u32@[ebp+0xc] (recipients mask, bit n for player n); text:ptr@[ebp+0x10] (the message text, zero-ended) |
| Returns | none |
| Reads | 0x4dd920:u32 local player; 0x4ed50e:i8 player records + 2 race of the sender (0x25e-byte records from 0x4ed50c); 0x478e98, 0x478e9c, 0x478ea0:u32 zero 12-byte record (copied into the dialog record, then every 16-bit value overwritten); 0x4dd8bc:u32 program handle; 0x47fab8:u32 host player; 0x4ed50d:i8 player records + 1 player type (slots 0 to 6); 0x470b20:ptr personality table 0x470b10 + 0x10 custom message reaction routine (24-byte records, by player type - 3); the picked clip record + 0x2 (ptr file name) |
| Writes | the 12-byte local dialog record (ebp-0xc: + 0 the picked clip's file name, + 4 the text, + 8 the sender's race) |
| Random | none |
| Calls | 0x42a970 VideoClipPickBySpeakerAndSituation; 0x46598f; 0x465ab5; indirect@0x42afdd |
| Called by | 0x42aff0 DiplomaticNoticeTextBuildAndShow; 0x42b384 DiplomacyMessageQueueShowNext |
| Data | dialogs.json; audio_video.json#tables.clip_picks |
| Tests |  |

## What it does

Shows a diplomacy text message (spec Diplomacy .41229): when the local player is in the mask it opens the custom message box 10200 (procedure 0x42abf6, modal) with the text and the sender's race, after picking a clip of the sender race's situation 39 whose file name the box never reads; then, on the host only, it hands the text to each computer player in the mask, in player order 0 to 6, through personality-table slot 5 (0x415a7a, empty, for all five personalities).

## How it is used

Called by DiplomaticNoticeTextBuildAndShow 0x42aff0 with a computer notice's text and by DiplomacyMessageQueueShowNext 0x42b384 for a custom message (kind -2) with the text copy. Draw order (first generator, callees included), only when the local player is a recipient: the clip pick 0x42a970's draw (0x42a9e8) from the call at 0x42af42, then, while the box opens, the box procedure's own clip pick (0x42acbe, again 0x42a970); the computer players' reaction 0x415a7a draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x42aefc-0x42af04
u32 recipients = argument 2     # recipients mask, bit n for player n ; 0x42af05
if (recipients & (1 << u32[0x4dd920])) != 0     # 0x4dd920 local player: the local player is a recipient ; 0x42af08-0x42af17
    recipients = recipients & ~(1 << u32[0x4dd920])     # the local player is taken out of the mask ; 0x42af1d-0x42af2c
    # the race of the sender is read as sx8(i8[0x4ed50e + argument 1 * 0x25e]) (imul by 0x12f, then x 2): player records + 2 race
    ptr clip_record = VideoClipPickBySpeakerAndSituation 0x42a970(sx8(i8[0x4ed50e + argument 1 * 0x25e]), 0x27, -1)     # a random clip of the sender race's situation 39 (Custom); one first-generator draw ; 0x42af2e-0x42af42
    # 12-byte dialog record at [ebp-0xc]: first copied from the zero record 0x478e98, then every 16-bit value overwritten
    u32[address of record + 0] = u32[0x478e98]     # record: a local 12-byte dialog record at [ebp-0xc]; 0x478e98 zero 12-byte record, 16-bit value 0 ; 0x42af47-0x42af4d
    u32[address of record + 4] = u32[0x478e9c]     # 0x478e9c zero 12-byte record, 16-bit value 1 ; 0x42af50-0x42af56
    u32[address of record + 8] = u32[0x478ea0]     # 0x478ea0 zero 12-byte record, 16-bit value 2 ; 0x42af59-0x42af5f
    u32[address of record + 0] = u32[clip_record + 0x2]     # the picked clip's file name; the box never reads this 16-bit value ; 0x42af62-0x42af65
    u32[address of record + 4] = argument 3     # the message text, shown by the box ; 0x42af68-0x42af6b
    u32[address of record + 8] = sx8(i8[0x4ed50e + argument 1 * 0x25e])     # player records + 2 race of the sender: the box's title and its own clip pick ; 0x42af6e-0x42af7d
    ptr parent = GetActiveWindow 0x46598f()                  ; 0x42af80-0x42af89
    DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 0x27d8, parent, 0x42abf6, address of record)     # 0x4dd8bc program handle; custom message box 10200, procedure 0x42abf6; modal; its result is not used ; 0x42af8e-0x42af9a
end
if u32[0x47fab8] == u32[0x4dd920]     # 0x47fab8 host player: only the host hands the text to the computer players ; 0x42af9f-0x42afaa
    i32 player = 0                                           ; 0x42afac
    u32 player_bit = 1                                       ; 0x42afae
    while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42afe2-0x42afe5
        if (player_bit & recipients) != 0                    ; 0x42afb3-0x42afb5
            i32 type_index = sx8(i8[0x4ed50d + player * 0x25e]) - 3     # 0x4ed50d player records + 1 player type (imul by 0x12f, then x 2); 3 and above are computer players ; 0x42afb7-0x42afc5
            if type_index >= 0 (signed)                      ; 0x42afc8-0x42afca
                # personality table 0x470b10 + 0x10: the custom message reaction, ComputerPlayerCustomMessageReactionEmpty 0x415a7a for all five personalities
                call through u32[0x470b20 + type_index * 24](player, argument 1, argument 3)     # recipient, sender, text ; 0x42afcc-0x42afdd
            end
        end
        player = player + 1                                  ; 0x42afdf
        player_bit = player_bit + player_bit                 ; 0x42afe0
    end
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x42afe7-0x42afed
```
