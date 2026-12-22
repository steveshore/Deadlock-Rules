# 0x415775 ComputerPlayerDiplomacyMessageReaction
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x415775 |
| Name | ComputerPlayerDiplomacyMessageReaction |
| Range | 0x415775-0x415a7a 773 sha256:14a280018dfbd8a4bc406e746dfd973c906b2071bf7a50b0695b86e16fb02581 |
| System | 12 |
| File | 12_computer_players/0x415775_ComputerPlayerDiplomacyMessageReaction.md |
| Status | written |
| Build order | 26 |
| Tracker | 528 |
| Rules | F33.16 + .379612 |
| Arguments | stdcall ret 0x10; player:i32@[ebp+8] (the computer player among the clip's recipients, 0 to 6); sender:i32@[ebp+0xc] (the player whose diplomacy clip was shown); situation:i32@[ebp+0x10] (35 insult, 36 threaten, 37 brag, 38 complain; any other value changes nothing and gets no reply); clip:u32@[ebp+0x14] (the clip shown; not read) |
| Returns | none |
| Reads | 0x4dd918:u32 quit flag; 0x4b526c:i32 diplomacy odds, 7 x 7 x 32-bit, [player x 7 + sender] (the diplomacy value V, -1 to 1); 0x4b5330:u32 enemy masks, one per player (0x4b5330 + 4 x player, bit sender); 0x4759c4, 0x4759f4, 0x475a24, 0x475a54 (the addresses are used as numbers: the reply tables for a threat, a brag, a complaint and an insult received, passed to 0x415727) |
| Writes | 0x4b526c:i32 diplomacy odds, 7 x 7 x 32-bit, [player x 7 + sender] (V - 1 or V + 1, kept within -1 to 1) |
| Random | first generator x9 @0x4157be,0x415820,0x415882,0x4158cc,0x41592e,0x415978,0x4159d3,0x415a2b,0x415a61 |
| Calls | 0x440696 FirstGeneratorNext; 0x415727 ComputerPlayerReplyMessageTypeFirstGeneratorRoll; 0x42aa11 VideoDiplomacyClipPickLeastPlayed; 0x42b204 DiplomacyMessageQueueAdd; 0x41447d ComputerPlayerWarDeclare; 0x4143c0 ComputerPlayerEnemyDrop |
| Called by | ptr@0x470b1c; ptr@0x470b34; ptr@0x470b4c; ptr@0x470b64; ptr@0x470b7c |
| Data | computer_players.json#tables.reply_tables |
| Tests | T3-0x415775-01 |

## What it does

A computer player's reaction to another player's diplomacy clip (insult, threaten, brag, complain), the same for all five personalities: it moves its diplomacy value toward the sender by one step on a roll (kept within -1 to 1), then on a 50% roll answers the sender with a diplomacy clip whose type 0x415727 picks from the reply table of the situation received; last, for any situation, at value -1 it may declare war on a sender who is not an enemy (1 in 4) and at value 1 it may drop an enemy sender (1 in 8). Nothing happens while the game is quitting.

## How it is used

Personality-table slot 4 (+0xc) of all five personalities; called on the host by 0x42ad8b at 0x42aee9 for each computer recipient of a shown diplomacy clip, with (recipient, sender, situation, clip). Draw order (first generator, callees included): for situations 35 to 38 the value roll (0x4157be, 0x415820, 0x415882 then 0x4158cc only when the first fails, or 0x41592e then 0x415978 only when the first fails), then 0x415727's draw (0x41572f), then the 50% reply roll 0x4159d3, then, when it passes, 0x42aa11's draw (0x42aa78); then for any situation the war roll 0x415a2b (value -1, sender not an enemy) followed, when it passes, by 0x41447d's draw (0x4144d0, when war is declared), and the peace roll 0x415a61 (value 1, sender an enemy).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x34; push ebx; push esi; push edi ; 0x415775-0x41577d
i32 sender = argument 2     # the player whose diplomacy clip was shown ; 0x41577e
i32 player = argument 1     # the computer player reacting to it ; 0x415781
u32 reply_chance = 0     # percent; set to 50 by each of the four situations ; 0x415784-0x415786
i32 reply_type = -1     # -1: no reply ; 0x415789
if u32[0x4dd918] quit_flag == 0     # nothing while the game is quitting ; 0x41578c-0x415793
    # diplomacy value V = i32[0x4b526c + (player * 7 + sender) * 4] (diplomacy odds, 7 x 7 x 32-bit), kept within -1 to 1
    i32 situation = argument 3     # 35 insult, 36 threaten, 37 brag, 38 complain ; 0x415799
    if situation == 35     # insult ; 0x41579c-0x41579f
        reply_chance = 50                                        ; 0x4157b7
        u32 draw = FirstGeneratorNext 0x440696()                 ; 0x4157be
        if (draw & 1) == 0     # 1 in 2: V - 1 ; 0x4157c3-0x4157c5
            i32 lowered = i32[0x4b526c + (player * 8 - player) * 4 + sender * 4] - 1     # diplomacy odds: V - 1 ; 0x4157c7-0x4157d9
            i32 lowest = -1                                      ; 0x4157dc
            i32 new_value = lowered if lowest <= lowered (signed), else lowest     # the larger of the two, picked through their addresses ; 0x4157e3-0x4157f3
            i32[0x4b526c + (player * 8 - player) * 4 + sender * 4] = new_value     # diplomacy odds ; 0x4157f5-0x415803
        end
        reply_type = ComputerPlayerReplyMessageTypeFirstGeneratorRoll 0x415727(player, sender, 0x475a54)     # reply table for an insult received; then on to the reply test ; 0x415806-0x415814
    else if situation == 36     # threaten ; 0x4157a1-0x4157a2
        reply_chance = 50                                        ; 0x415819
        u32 draw = FirstGeneratorNext 0x440696()                 ; 0x415820
        if (draw & 1) == 0     # 1 in 2: V - 1 ; 0x415825-0x415827
            i32 lowered = i32[0x4b526c + (player * 8 - player) * 4 + sender * 4] - 1     # diplomacy odds: V - 1 ; 0x415829-0x41583b
            i32 lowest = -1                                      ; 0x41583e
            i32 new_value = lowered if lowest <= lowered (signed), else lowest     # the larger of the two ; 0x415845-0x415855
            i32[0x4b526c + (player * 8 - player) * 4 + sender * 4] = new_value     # diplomacy odds ; 0x415857-0x415865
        end
        reply_type = ComputerPlayerReplyMessageTypeFirstGeneratorRoll 0x415727(player, sender, 0x4759c4)     # reply table for a threat received; then on to the reply test ; 0x415868-0x415876
    else if situation == 37     # brag ; 0x4157a4-0x4157a5
        reply_chance = 50                                        ; 0x41587b
        u32 draw = FirstGeneratorNext 0x440696()                 ; 0x415882
        if (draw & 3) == 0     # 1 in 4: V - 1 ; 0x415887-0x415889
            i32 lowered = i32[0x4b526c + (player * 8 - player) * 4 + sender * 4] - 1     # diplomacy odds: V - 1 ; 0x41588b-0x41589d
            i32 lowest = -1                                      ; 0x4158a0
            i32 new_value = lowered if lowest <= lowered (signed), else lowest     # the larger of the two ; 0x4158a7-0x4158b7
            i32[0x4b526c + (player * 8 - player) * 4 + sender * 4] = new_value     # diplomacy odds; then on to the reply type ; 0x4158b9-0x4158ca
        else
            u32 second_draw = FirstGeneratorNext 0x440696()      ; 0x4158cc
            if (second_draw & 3) == 0     # another 1 in 4: V + 1 ; 0x4158d1-0x4158d3
                i32 raised = i32[0x4b526c + (player * 8 - player) * 4 + sender * 4] + 1     # diplomacy odds: V + 1 ; 0x4158d5-0x4158e7
                i32 highest = 1                                  ; 0x4158ea
                i32 new_value = highest if highest < raised (signed), else raised     # the smaller of the two, picked through their addresses ; 0x4158f1-0x415901
                i32[0x4b526c + (player * 8 - player) * 4 + sender * 4] = new_value     # diplomacy odds ; 0x415903-0x415911
            end
        end
        reply_type = ComputerPlayerReplyMessageTypeFirstGeneratorRoll 0x415727(player, sender, 0x4759f4)     # reply table for a brag received; then on to the reply test ; 0x415914-0x415922
    else if situation == 38     # complain; any other situation jumps straight to the reply test with reply_type -1 ; 0x4157ab-0x4157b2
        reply_chance = 50                                        ; 0x415927
        u32 draw = FirstGeneratorNext 0x440696()                 ; 0x41592e
        if (draw & 1) == 0     # 1 in 2: V + 1 ; 0x415933-0x415935
            i32 raised = i32[0x4b526c + (player * 8 - player) * 4 + sender * 4] + 1     # diplomacy odds: V + 1 ; 0x415937-0x415949
            i32 highest = 1                                      ; 0x41594c
            i32 new_value = highest if highest < raised (signed), else raised     # the smaller of the two ; 0x415953-0x415963
            i32[0x4b526c + (player * 8 - player) * 4 + sender * 4] = new_value     # diplomacy odds; then on to the reply type ; 0x415965-0x415976
        else
            u32 second_draw = FirstGeneratorNext 0x440696()      ; 0x415978
            if (second_draw & 3) == 0     # 1 in 4: V - 1 ; 0x41597d-0x41597f
                i32 lowered = i32[0x4b526c + (player * 8 - player) * 4 + sender * 4] - 1     # diplomacy odds: V - 1 ; 0x415981-0x415993
                i32 lowest = -1                                  ; 0x415996
                i32 new_value = lowered if lowest <= lowered (signed), else lowest     # the larger of the two ; 0x41599d-0x4159ad
                i32[0x4b526c + (player * 8 - player) * 4 + sender * 4] = new_value     # diplomacy odds ; 0x4159af-0x4159bd
            end
        end
        reply_type = ComputerPlayerReplyMessageTypeFirstGeneratorRoll 0x415727(player, sender, 0x475a24)     # reply table for a complaint received ; 0x4159c0-0x4159cc
    end
    if reply_type != -1     # only the four situations above reply ; 0x4159ce-0x4159d1
        u32 reply_draw = FirstGeneratorNext 0x440696()           ; 0x4159d3
        u32 reply_roll = reply_draw mod 100     # unsigned division, remainder kept: 0 to 99 (the quotient is not used) ; 0x4159d8-0x4159df
        if reply_roll < reply_chance (unsigned)     # 50% ; 0x4159e1-0x4159e4
            i32 clip = VideoDiplomacyClipPickLeastPlayed 0x42aa11(player, reply_type)     # the player's race's least-played clip of that type ; 0x4159e6-0x4159e8
            DiplomacyMessageQueueAdd 0x42b204(player, 1 << sender, reply_type, clip, 0, 0, 0)     # recipients: the sender alone (shift by sender mod 32) ; 0x4159ed-0x415a00
        end
    end
    if i32[0x4b526c + (player * 8 - player) * 4 + sender * 4] == -1     # diplomacy odds: V is -1 (for any situation) ; 0x415a05-0x415a17
        if (u32[0x4b5330 + player * 4] & (1 << sender)) == 0     # enemy masks: the sender is not an enemy yet (shift by sender mod 32) ; 0x415a19-0x415a29
            u32 war_draw = FirstGeneratorNext 0x440696()         ; 0x415a2b
            if (war_draw & 3) == 0     # 1 in 4 ; 0x415a30-0x415a32
                ComputerPlayerWarDeclare 0x41447d(player, sender)     # result not used ; 0x415a34-0x415a36
            end
        end
    end
    if i32[0x4b526c + (player * 8 - player) * 4 + sender * 4] == 1     # diplomacy odds: V is 1 ; 0x415a3b-0x415a4d
        if (u32[0x4b5330 + player * 4] & (1 << sender)) != 0     # enemy masks: the sender is an enemy ; 0x415a4f-0x415a5f
            u32 peace_draw = FirstGeneratorNext 0x440696()       ; 0x415a61
            if (peace_draw & 7) == 0     # 1 in 8 ; 0x415a66-0x415a68
                ComputerPlayerEnemyDrop 0x4143c0(player, sender)     # result not used ; 0x415a6a-0x415a6c
            end
        end
    end
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x415a71-0x415a77
```
