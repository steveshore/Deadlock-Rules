# 0x41e2a8 ComputerTaskForceEnemyChooseAgain
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41e2a8 |
| Name | ComputerTaskForceEnemyChooseAgain |
| Range | 0x41e2a8-0x41e307 95 sha256:3b7bd46cc463c919a2e6c5834f90ae2215fbb14e9dfb34a96f973002d30ce45f |
| System | 12 |
| File | 12_computer_players/0x41e2a8_ComputerTaskForceEnemyChooseAgain.md |
| Status | written |
| Build order | 2 |
| Tracker | 685 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (a task-force record) |
| Returns | none |
| Reads | task_force+0xa:i16 player; task_force+0x8:i16 enemy player (-1 none); 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c, by the enemy; 0 an empty slot); 0x4b5330:u32 enemy masks, one per player (0x4b5330 + 4 x player); 0x4b85e4:u32 Ghosts flag per player (7 x 32-bit at 4 x player), passed to 0x4140a9 |
| Writes | task_force+0x8:i16 enemy player, the result of 0x4140a9 (-1 when it finds none), only when the enemy is chosen again |
| Random | none |
| Calls | 0x4140a9 ComputerPlayerEnemyAndTaskForceKindChoose |
| Called by | 0x41eaf4 ComputerTaskForceOwnSeasAction; 0x450d1b ComputerTaskForceAttackAndGhostsAction |
| Data | none |
| Tests | T3-0x41e2a8-01 |

## What it does

Keeps the task force's enemy (+ 0x8) while it is a player (not -1), its player slot is not empty (type not 0) and the task force's player is at war with it (bit in 0x4b5330); otherwise chooses again with ComputerPlayerEnemyAndTaskForceKindChoose 0x4140a9(player, the player's Ghosts flag 0x4b85e4) and stores the result, dropping the kind and continent that 0x4140a9 also gives (spec F33.15 .338721, .324972).

## How it is used

Called at the start of the OwnSeas step 0x41eaf4 (kind 13) and the Attack and Ghosts act step 0x450d1b, before their members are handled. Draw order: this routine draws nothing itself; when the enemy is chosen again, the draws are those of 0x4140a9 (one at 0x4140d5 when the Ghosts flag is 0 and the Spy test passes, then one per continent in passes 2 and 3 when the earlier passes find nobody), as its file gives them.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi    ; 0x41e2a8-0x41e2af
ptr task_force = argument 1                                      ; 0x41e2b0
i32 player = sx16(i16[task_force + 0xa])     # the task force's player ; 0x41e2b3
i32 enemy = sx16(i16[task_force + 0x8])     # the task force's enemy, -1 none ; 0x41e2b7
if enemy != -1                                                   ; 0x41e2bb-0x41e2be
    if u8[0x4ed50d + enemy * 0x25e] != 0     # player records + 1 player type: 0 is an empty slot ; 0x41e2c0-0x41e2ce
        # the enemy stays while the player is still at war with it, and the shift count is taken mod 32
        if ((1 << enemy) & u32[0x4b5330 + player * 4]) != 0, return     # enemy masks; jumps to the frame exit ; 0x41e2d0-0x41e2e0
    end
end
# local_0x4 (kind_result) and local_0x8 (continent_result) receive the callee's task force kind and continent, which this routine never reads
i32 new_enemy = ComputerPlayerEnemyAndTaskForceKindChoose 0x4140a9(player, u32[0x4b85e4 + sx16(i16[task_force + 0xa]) * 4], address of kind_result, address of continent_result)     # Ghosts flag per player ; 0x41e2e2-0x41e2f6
u16[task_force + 0x8] = trunc16(new_enemy)     # -1 when no player is found ; 0x41e2fb
frame pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4         ; 0x41e2ff-0x41e304
```
