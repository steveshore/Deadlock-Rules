# 0x415138 PsychoPsusieMessageReaction
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x415138 |
| Name | PsychoPsusieMessageReaction |
| Range | 0x415138-0x4153dd 677 sha256:11acff20215d845b0fcb79f089a3c5c9178d6794e5b213f21ec4d34159684194 |
| System | 12 |
| File | 12_computer_players/0x415138_PsychoPsusieMessageReaction.md |
| Status | written |
| Build order | 23 |
| Tracker | 523 |
| Rules | F33.16 |
| Arguments | stdcall ret 0x20; player:i32@[ebp+8] (the computer colony the event message was posted to, 0 to 6); message:i32@[ebp+0xc] (event message number); text_argument_1:u32@[ebp+0x10] (not read); text_argument_2:u32@[ebp+0x14]; text_argument_3:u32@[ebp+0x18]; text_argument_4:u32@[ebp+0x1c] (the message's text arguments 2 to 4, passed on to the queued clip); other_colony:i32@[ebp+0x20] (not read); territory:i32@[ebp+0x24] (not read) |
| Returns | none |
| Reads | 0x4dd918:u32 quit flag; 0x4b53c8-0x4b53e4:u32 message reaction flags, one per player (7), indexed by player; 0x4ed50e:i8 race (player records of 0x25e bytes + 2, indexed by player); 0x470f1e-0x4759c4:u8 message reaction table (7 races x 21 kinds x 0x82-byte entries; read: +0x4 u8 clip count, +0x6 i16 clip numbers) |
| Writes | 0x4b53c0-0x4b53c7:u8 patrol flag, one per player (2 on message 14; 1 on messages 16, 19 and 21); 0x4b53c8-0x4b53e4:u32 message reaction flags, one per player (set to 1 when a clip is queued) |
| Random | first generator x2 @0x415369,0x4153a3 |
| Calls | 0x440696 FirstGeneratorNext; 0x42b204 DiplomacyMessageQueueAdd |
| Called by | 0x4153dd ComputerPlayerEventMessageReaction; ptr@0x470b54 |
| Data | computer_players.json#tables.message_reactions |
| Tests | T3-0x415138-01 |

## What it does

Psycho Psusie's reaction to an event message: unless the game is quitting or the colony has already reacted this turn, message 14 sets its patrol flag to 2 and messages 16, 19 and 21 set it to 1; then, for the 21 messages that have a reaction, a draw mod 100 below the message's chance (5 to 80 percent) picks a random clip of the message's comment kind for the colony's race from the reaction table, sets the reaction flag and queues that clip from the colony to every player (mask 0x7f). A kind with no clips for the race queues nothing and leaves the flag clear.

## How it is used

Reached through Psusie's message reaction slot of the personality table (pointer 0x470b54, record +0x14) from the message posters 0x437021 and 0x437118 on the host, and called with the same 8 arguments at the end of the other four personalities' reaction 0x4153dd. Draw order (its own draws only): first generator at 0x415369 (mod 100, against the chance) for every message with a case, then at 0x4153a3 (mod the clip count) only when that roll passed and the race has clips of the kind; its callee 0x42b204 calls no draw routine directly.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi           ; 0x415138-0x41513d
i32 message = i32[ebp + 0xc]     # event message number              ; 0x41513e
i32 player = i32[ebp + 8]     # the computer colony that got the message ; 0x415141
i32 kind = -1     # comment kind; -1 = the message has no reaction    ; 0x415144
u32 chance = 0     # percent                                         ; 0x415147
if u32[0x4dd918] quit_flag != 0, return                              ; 0x415149-0x415150
if u32[0x4b53c8 + 4 * player] reaction_flag != 0, return     # one reaction per turn ; 0x415156-0x41515e
if message == 14                                                     ; 0x415164-0x415167
    u8[0x4b53c0 + player] patrol_flag = 2     # then on to the switch ; 0x415169-0x415170
else
    if message == 16 or message == 21 or message == 19               ; 0x415172-0x41517f
        u8[0x4b53c0 + player] patrol_flag = 1                        ; 0x415181
    end
end
if message <= 88 (unsigned)     # a larger message, or a negative one, has no case ; 0x415188-0x41518b
    u8 case_index = u8[0x41519e + message]     # byte table of the switch; the upper 24 bits of the register are 0 as message <= 88 ; 0x415191
    switch case_index through jump table 0x4151f7     # cases by message number from d.sh func ; 0x415197
    # table 0x41519e, 89 bytes (index)
    # table 0x4151f7, 88 bytes (jump)
        case 3: chance = 5; kind = 0     # a unit became elite        ; 0x41524f-0x415256
        case 8: chance = 75; kind = 2     # an enemy spy caught       ; 0x41525b-0x415265
        case 12: chance = 75; kind = 2     # an enemy spy caught      ; 0x41526a-0x415274
        case 14: chance = 50; kind = 3                               ; 0x415279-0x415283
        case 16: chance = 50; kind = 4                               ; 0x415288-0x415292
        case 21: chance = 50; kind = 5                               ; 0x415297-0x4152a1
        case 19: chance = 50; kind = 6                               ; 0x4152a6-0x4152b0
        case 22: chance = 10; kind = 7     # new settlement           ; 0x4152b5-0x4152bf
        case 31: chance = 25; kind = 8                               ; 0x4152c4-0x4152ce
        case 43: chance = 10; kind = 9     # starving                 ; 0x4152d3-0x4152dd
        case 44: chance = 5; kind = 10     # short on energy          ; 0x4152e2-0x4152ec
        case 53: chance = 50; kind = 11     # another colony's new City Center ; 0x4152ee-0x4152f8
        case 54: chance = 80; kind = 12     # our new City Center     ; 0x4152fa-0x415304
        case 32: chance = 20; kind = 13                              ; 0x415306-0x415310
        case 33: chance = 30; kind = 14                              ; 0x415312-0x41531c
        case 37: chance = 70; kind = 15     # our home territory captured ; 0x41531e-0x415328
        case 61: chance = 5; kind = 16     # riots damaged a building ; 0x41532a-0x415334
        case 63: chance = 75; kind = 17     # colonists defected from us ; 0x415336-0x415340
        case 64: chance = 50; kind = 18     # defectors joined us     ; 0x415342-0x41534c
        case 84: chance = 50; kind = 19     # celebration             ; 0x41534e-0x415358
        case 88: chance = 50; kind = 20     # loyal infantry          ; 0x41535a-0x41535f
        // every other message 0 to 88 has no case: kind stays -1
    end
end
if kind == -1, return                                                ; 0x415364-0x415367
u32 roll = FirstGeneratorNext 0x440696()     # 0 to 32,767           ; 0x415369
if roll mod 100 (unsigned remainder) >= chance (unsigned), return    ; 0x41536e-0x415379
i32 race = sx8(i8[0x4ed50e + 0x25e * player])     # player records + 2 race; index player * 0x12f, times 2 (signed product, lower 32 bits kept) ; 0x41537b-0x415381
ptr entry = 0x470f1e + race * 0xaaa + kind * 0x82     # message reaction table: race block of 0xaaa bytes, kind entry of 0x82 bytes (signed products, lower 32 bits kept) ; 0x415389-0x415397
if u8[entry + 4] clip_count == 0, return     # the race has no clip of this kind; the flag stays clear ; 0x41539d-0x4153a1
u32 roll2 = FirstGeneratorNext 0x440696()     # 0 to 32,767          ; 0x4153a3
u32 clip_place = roll2 mod zx8(u8[entry + 4]) (unsigned remainder)   ; 0x4153a8-0x4153b1
i32 clip = sx16(i16[entry + 6 + 2 * clip_place])     # clip number   ; 0x4153b3
u32[0x4b53c8 + 4 * player] reaction_flag = 1                         ; 0x4153b8
DiplomacyMessageQueueAdd 0x42b204(player, 0x7f, kind, clip, i32[ebp + 0x14] text_argument_2, i32[ebp + 0x18] text_argument_3, i32[ebp + 0x1c] text_argument_4)     # queue the clip from player to every player (mask 0x7f); result not used ; 0x4153c3-0x4153d1
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x20                  ; 0x4153d6-0x4153da
```
