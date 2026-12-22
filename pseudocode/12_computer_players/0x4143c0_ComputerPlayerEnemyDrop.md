# 0x4143c0 ComputerPlayerEnemyDrop
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4143c0 |
| Name | ComputerPlayerEnemyDrop |
| Range | 0x4143c0-0x41444c 140 sha256:1e859c946186351c0dbacb7fe29f7ae80fac01955e9635cc1dd37361017ee843 |
| System | 12 |
| File | 12_computer_players/0x4143c0_ComputerPlayerEnemyDrop.md |
| Status | written |
| Build order | 23 |
| Tracker | 504 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (the computer player); enemy:i32@[ebp+0xc] (the player to drop; the bit tested is 1 << (enemy mod 32)) |
| Returns | u32@eax 1 when the enemy's bit was in the player's enemy mask (now dropped), 0 when it was not |
| Reads | 0x4b5330:u32 enemy masks, one per player (0x4b5330 + 4 x player); 0x4b6904 and 0x4b6d24 (the addresses are used as numbers: the player's 8 task-force records of 0x84 bytes from 0x4b6904 + 0x420 x player up to 0x4b6d24 + 0x420 x player): task force + 0x8 (i16 enemy) |
| Writes | 0x4b5330:u32 enemy masks, one per player (the enemy's bit cleared) |
| Random | none |
| Calls | 0x42b204 DiplomacyMessageQueueAdd; 0x41cf43 ComputerTaskForceEnd |
| Called by | 0x41444c ComputerPlayerEnemyDropAll; 0x41452b ComputerPlayerEnemyDropDeparted; 0x4153dd ComputerPlayerEventMessageReaction; 0x415775 ComputerPlayerDiplomacyMessageReaction; 0x41cd5f ComputerPlayerEnemyAttackTaskForcesUpdate; 0x4506ff ComputerTaskForceAttackTargetChoose |
| Data | none |
| Tests | T3-0x4143c0-01 |

## What it does

Drop an enemy (F33.15 .339771): when the enemy's bit is in the player's enemy mask it clears it, queues a peace request to the enemy (0x42b204(player, 1 << enemy, -1, 1, 0, 0, 0), notice kind 1), ends (ComputerTaskForceEnd 0x41cf43) every task-force record of the player whose enemy (+0x8) is that player, and returns 1; otherwise it returns 0 and changes nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x4143c0-0x4143c5
i32 enemy = argument 2                                       ; 0x4143c6
i32 player = argument 1                                      ; 0x4143c9
if (u32[0x4b5330 + player * 4] enemy_mask & (1 << (enemy & 31))) == 0, return 0     # not an enemy; the shift count is taken mod 32 ; 0x4143cc-0x4143dc, 0x414443
u32[0x4b5330 + player * 4] = u32[0x4b5330 + player * 4] & bitwise not (1 << (enemy & 31)) ; 0x4143de-0x4143e9
DiplomacyMessageQueueAdd 0x42b204(player, 1 << (enemy & 31), -1, 1, 0, 0, 0)     # diplomatic notice kind 1, peace request, to the dropped enemy ; 0x4143f0-0x414405
ptr task_force = player * 0x420 + 0x4b6904     # the player's first of 8 task-force records (signed, lower 32 bits kept) ; 0x41440a-0x414410
while task_force < player * 0x420 + 0x4b6d24 (unsigned)     # tested before each pass ; 0x414416, 0x41442c-0x41443a
{
    if enemy == sx16(i16[task_force + 0x8]) task_force_enemy, ComputerTaskForceEnd 0x41cf43(task_force) ; 0x414418-0x414421
    task_force = task_force + 0x84                           ; 0x414426
}
return 1                                                     ; 0x41443c-0x414441
frame pop edi; pop esi; pop ebx; pop ebp; ret 8             ; 0x414445-0x414449
```
