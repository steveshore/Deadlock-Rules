# 0x41447d ComputerPlayerWarDeclare
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41447d |
| Name | ComputerPlayerWarDeclare |
| Range | 0x41447d-0x41452b 174 sha256:2ec850c8e8bd31d8c006be65445e710c9855b7f26b705cb3d95cebb7eceff79a |
| System | 12 |
| File | 12_computer_players/0x41447d_ComputerPlayerWarDeclare.md |
| Status | written |
| Build order | 25 |
| Tracker | 506 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (the computer player declaring war, 0 to 6); enemy:i32@[ebp+0xc] (the player war is declared on, 0 to 6; William the Cool and Spyder the Spoiler can pass -1 unchecked, spec .342651) |
| Returns | u32@eax 1 when war was declared; 0 when the enemy is already in the player's enemy mask, or when computers ally against humans (flag 0x40) and the enemy is a computer player (type 3 or more) |
| Reads | 0x4b5330:u32 enemy masks, one per player (0x4b5330 + 4 x player); 0x47fb5c:u8 computer flags (0x40 computers ally against humans); 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c, slots 0 to 6) |
| Writes | 0x4b5330:u32 enemy masks, one per player (the enemy's bit set, bit 31 for enemy -1); 0x4b526c:u32 diplomacy odds, 7 x 7 32-bit numbers, [player x 7 + other] (both [player][enemy] and [enemy][player] set to -1) |
| Random | first generator x1 @0x4144d0 |
| Calls | 0x41444c ComputerPlayerEnemyDropAll; 0x440696 FirstGeneratorNext; 0x42b204 DiplomacyMessageQueueAdd |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411ab0 PsychoPsusieWarStep; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn; 0x414575 ComputerPlayerWarOnNearWinnerDeclare; 0x4153dd ComputerPlayerEventMessageReaction; 0x415775 ComputerPlayerDiplomacyMessageReaction |
| Data | none |
| Tests | T3-0x41447d-01 |

## What it does

Declares war for a computer player (spec F33.15 .342651): returns 0 when the enemy is already in its enemy mask, or when computers ally against humans and the enemy is a computer; otherwise drops every current enemy with a peace request (0x41444c), sets the enemy's bit in its mask, on a 1 in 2 roll (first generator, low bit 0) queues a war-declaration notice to the enemy (0x42b204), sets both diplomacy odds between the two to -1 and returns 1.

## How it is used

Draw order: one first-generator draw (0x4144d0), after the enemies are dropped; the callees 0x41444c and 0x42b204 draw none, so a refused call draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi              ; 0x41447d-0x414481
i32 enemy = argument 2     # the player to declare war on, 0 to 6 (some callers may pass -1) ; 0x414482
i32 player = argument 1     # the computer player declaring war, 0 to 6 ; 0x414485
if (1 << (enemy & 31)) & u32[0x4b5330 + player * 4] != 0, go to refused     # 0x4b5330 enemy masks: already at war with that player; shl uses the count's low 5 bits, so enemy -1 tests bit 31 ; 0x414488-0x414498
if u8[0x47fb5c] & 0x40 != 0     # computer flags: computers ally against humans ; 0x41449e-0x4144a5
{
    i32 enemy_type = sx8(i8[0x4ed50d + enemy * 0x25e])     # player record + 1 player type; product signed, lower 32 bits kept ; 0x4144a7-0x4144ad
    if enemy_type >= 3 (signed), go to refused     # the enemy is a computer player ; 0x4144b5-0x4144b8
}
ComputerPlayerEnemyDropAll 0x41444c(player)     # every current enemy dropped, each with a peace request; result not used ; 0x4144ba-0x4144bb
u32[0x4b5330 + player * 4] = u32[0x4b5330 + player * 4] | (1 << (enemy & 31))     # the enemy's bit set in the player's enemy mask ; 0x4144c0-0x4144c9
u32 roll = FirstGeneratorNext 0x440696()                     ; 0x4144d0
if roll & 1 == 0     # a 1 in 2 roll (low bit of al) ; 0x4144d5-0x4144d7
{
    DiplomacyMessageQueueAdd 0x42b204(player, 1 << (enemy & 31), -1, 0, enemy, 0, 0)     # sender, recipients mask, kind -1 diplomatic notice, notice 0 (war declared), value_2 the enemy ; 0x4144d9-0x4144ed
}
u32[0x4b526c + player * 28 + enemy * 4] = 0xffffffff     # diplomacy odds [player][enemy] = -1 (row = player x 7 x 4 bytes) ; 0x4144f2-0x414500
u32[0x4b526c + enemy * 28 + player * 4] = 0xffffffff     # diplomacy odds [enemy][player] = -1 ; 0x414507-0x414515
i32 result = 1                                               ; 0x41451c
go to exit                                                   ; 0x414521
refused: result = 0                                          ; 0x414523
exit: return result     # in eax ; 0x414525
frame pop esi; pop ebx; pop ebp; ret 8 ; 0x414525-0x414528
```
