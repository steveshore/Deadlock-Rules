# 0x4153dd ComputerPlayerEventMessageReaction
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4153dd |
| Name | ComputerPlayerEventMessageReaction |
| Range | 0x4153dd-0x4155a0 451 sha256:2fd09862f2bf625f72a8b71fea80aba1020def16bb052efdd2ea8447026a7f9d |
| System | 12 |
| File | 12_computer_players/0x4153dd_ComputerPlayerEventMessageReaction.md |
| Status | written |
| Build order | 26 |
| Tracker | 524 |
| Rules | F33.16 |
| Arguments | stdcall ret 0x20; player:i32@[ebp+8] (the computer colony the event message was posted to, 0 to 6); message:i32@[ebp+0xc] (event message number); text_argument_1:u32@[ebp+0x10]; text_argument_2:u32@[ebp+0x14]; text_argument_3:u32@[ebp+0x18]; text_argument_4:u32@[ebp+0x1c] (the message's text arguments, not read here, passed on to 0x415138); other_colony:i32@[ebp+0x20] (s, the other colony involved, 0 to 6 for the messages handled here); territory:i32@[ebp+0x24] (the territory number, sent as the notice's argument for notices 5 and 6) |
| Returns | none |
| Reads | 0x4b53c8-0x4b53e4:u32 message reaction flags, one per player (7), indexed by player; 0x4b5330:u32 enemy masks, one per player (0x4b5330 + 4 x player); 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c, slots 0 to 6) |
| Writes | 0x4b53c8-0x4b53e4:u32 message reaction flags, one per player (set to 1 when a notice is queued or an enemy dropped); 0x4b526c:i32 diplomacy odds, 7 x 7 32-bit numbers, [player x 7 + other] ([player][s] set to -1 after a war declaration, whether it succeeded or not) |
| Random | first generator x2 @0x415457,0x41555b |
| Calls | 0x440696 FirstGeneratorNext; 0x41447d ComputerPlayerWarDeclare; 0x42b204 DiplomacyMessageQueueAdd; 0x4143c0 ComputerPlayerEnemyDrop; 0x415138 PsychoPsusieMessageReaction |
| Called by | ptr@0x470b24; ptr@0x470b3c; ptr@0x470b6c; ptr@0x470b84 |
| Data | none |
| Tests | T3-0x4153dd-01 |

## What it does

The event message reaction of Senator Bob, William the Cool, Spyder the Spoiler and Techademus (spec F33.16 .376705): on messages 14, 16, 19, 21, 32, 33 and 38, with the reaction flag clear and (when already at war with anyone) a 1 in 8 roll, it declares war on s and asks the humans not at war with it for help (notice 2), setting its diplomacy value toward s to -1, or when s is already an enemy sends s notice 5 (message 32) or 6 with the territory; on messages 31 and 34 a 1 in 4 roll with the flag clear drops s as an enemy. Then, for every message, it runs Psusie's reaction 0x415138 with the same 8 arguments.

## How it is used

Reached through personality-table slot +0x14 (pointers 0x470b24, 0x470b3c, 0x470b6c, 0x470b84) from the event message posters 0x437021 and 0x437118 on the host. Draw order: its own draw first, at 0x415457 (& 7, only on messages 14, 16, 19, 21, 32, 33, 38 with the flag clear and the colony at war with anyone) or at 0x41555b (& 3, on messages 31 and 34, drawn even when the flag is set); then ComputerPlayerWarDeclare 0x41447d draws once at 0x4144d0 when it is called and not refused; then 0x415138 draws at 0x415369 and 0x4153a3 as its own entry says; 0x4143c0 and 0x42b204 draw none.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x4153dd-0x4153e5
i32 other_colony = i32[ebp + 0x20]     # s: the other colony involved  ; 0x4153e6
i32 message = i32[ebp + 0xc]     # event message number                ; 0x4153e9
i32 player = i32[ebp + 8]     # the computer colony that got the message ; 0x4153ec
u32 case_number = message - 14                                       ; 0x4153ef-0x4153f1
if case_number <= 0x18 (unsigned)     # messages 14 to 38; any other message goes straight to Psusie's reaction below ; 0x4153f4-0x4153f7
    u8 case_index = u8[0x41540a + case_number]     # byte table of the switch; the upper 24 bits of the register are 0 as case_number <= 0x18 ; 0x4153fd
    switch case_index through jump table 0x415423     # cases by message number from d.sh func ; 0x415403
    # table 0x41540a, 25 bytes (index)
    # table 0x415423, 16 bytes (jump)
        case messages 14, 16, 19, 21, 32, 33, 38: u32 other_bit = 1 << (other_colony mod 32)     # attacked by s; shl by cl ; 0x415433-0x41543c
            if u32[0x4b53c8 + 4 * player] reaction_flag != 0, break     # one reaction per turn ; 0x41543f-0x415447
            if u32[0x4b5330 + 4 * player] enemy_mask != 0     # already at war with anyone ; 0x41544d-0x415455
                u32 roll = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x415457
                if (roll & 7) != 0, break     # only a 1 in 8 roll goes on ; 0x41545c-0x41545e
            end
            if (u32[0x4b5330 + 4 * player] enemy_mask & other_bit) == 0     # s is not an enemy yet ; 0x415464-0x41546e
                if ComputerPlayerWarDeclare 0x41447d(player, other_colony) != 0     # war declared ; 0x415474-0x41547d
                    i32 colony = 0                                   ; 0x41547f-0x415481
                    while colony < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x415484
                        if colony != other_colony                    ; 0x415484-0x415487
                            if i8[0x4ed50d + 0x25e * colony] != 0 and sx8(i8[0x4ed50d + 0x25e * colony]) < 3 (signed)     # player records + 1 player type, index colony * 0x12f times 2 (signed product, lower 32 bits kept); human (1, 2) or any negative type (-1 unclaimed after a network load) ; 0x415489-0x4154ac
                                if (u32[0x4b5330 + 4 * player] enemy_mask & (1 << (colony mod 32))) == 0     # not at war with that colony ; 0x4154ae-0x4154bf
                                    u32[0x4b53c8 + 4 * player] reaction_flag = 1     ; 0x4154c1
                                    DiplomacyMessageQueueAdd 0x42b204(player, 1 << (colony mod 32), -1, 2, other_colony, 0, 0)     # notice 2: we were attacked by s, help us; result not used ; 0x4154cc-0x4154e1
                                end
                            end
                        end
                        colony = colony + 1                          ; 0x4154e6
                    end     # loop test colony < 7 (signed)          ; 0x4154e9-0x4154ed
                end
                i32[0x4b526c + 28 * player + 4 * other_colony] diplomacy_odds = -1     # [player x 7 + s], also when the declaration failed ; 0x4154ef-0x4154fd
                break                                                ; 0x415504
            end
            if message == 32     # s is already an enemy; our defenses held against s ; 0x415506-0x415509
                u32[0x4b53c8 + 4 * player] reaction_flag = 1         ; 0x41550b
                DiplomacyMessageQueueAdd 0x42b204(player, other_bit, -1, 5, i32[ebp + 0x24] territory, 0, 0)     # notice 5 to s: we refuse to give up the territory; the mask is 1 << s computed again; result not used ; 0x415516-0x41552c
                break                                                ; 0x415531
            end
            u32[0x4b53c8 + 4 * player] reaction_flag = 1             ; 0x415533
            DiplomacyMessageQueueAdd 0x42b204(player, other_bit, -1, 6, i32[ebp + 0x24] territory, 0, 0)     # notice 6 to s: we want the territory back; the mask is 1 << s computed again; result not used ; 0x41553e-0x415554
            break                                                    ; 0x415559
        case messages 31, 34: u32 roll = FirstGeneratorNext 0x440696()     # we took a territory, or our attack was beaten off; 0 to 32,767, drawn before the flag is tested ; 0x41555b
            if (roll & 3) != 0, break     # only a 1 in 4 roll goes on ; 0x415560-0x415562
            if u32[0x4b53c8 + 4 * player] reaction_flag != 0, break      ; 0x415564-0x41556c
            u32[0x4b53c8 + 4 * player] reaction_flag = 1             ; 0x41556e
            ComputerPlayerEnemyDrop 0x4143c0(player, other_colony)     # with its peace request when s was an enemy; result not used ; 0x415579-0x41557b
        // messages 15, 17, 18, 20, 22 to 30, 35, 36, 37: no case
    end
end
PsychoPsusieMessageReaction 0x415138(player, message, i32[ebp + 0x10], i32[ebp + 0x14], i32[ebp + 0x18], i32[ebp + 0x1c], other_colony, i32[ebp + 0x24])     # the same 8 arguments, always: patrol flag and comment clip ; 0x415580-0x415592
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0x20 ; 0x415597-0x41559d
```
