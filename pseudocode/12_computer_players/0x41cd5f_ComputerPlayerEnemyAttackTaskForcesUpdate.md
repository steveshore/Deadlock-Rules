# 0x41cd5f ComputerPlayerEnemyAttackTaskForcesUpdate
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41cd5f |
| Name | ComputerPlayerEnemyAttackTaskForcesUpdate |
| Range | 0x41cd5f-0x41cec4 357 sha256:00e735dca19901d0daeaea71bcd920df622f92695027e959aa0c4d97cbfdc053 |
| System | 12 |
| File | 12_computer_players/0x41cd5f_ComputerPlayerEnemyAttackTaskForcesUpdate.md |
| Status | written |
| Build order | 24 |
| Tracker | 646 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number, 0 to 6) |
| Returns | none (eax is left as the last step left it; the five callers do not read it) |
| Reads | 0x4b5330:u32 enemy masks, one per player (0x4b5330 + 4 x player; read again on each pass and after the loop); 0x4ed50d:u8 player records + 1 player type (0x25e-byte records from 0x4ed50c, by the enemy); 0x4b85e4:u32 Ghosts flag per player (7 x 32-bit at 4 x player); 0x4b6904:task-force records, 7 players x 8 records of 0x84 bytes, record i of player p at 0x4b6904 + 0x420 x p + 0x84 x i (the address is used as a number); task force + 0x0 (u32 kind, 3 Attack, 9 Ghosts), + 0x8 (i16 enemy player) |
| Writes | none (its callees end, create and drop: ComputerTaskForceEnd 0x41cf43, ComputerTaskForceCreate 0x41cec4, ComputerPlayerEnemyDrop 0x4143c0) |
| Random | none |
| Calls | 0x41cf43 ComputerTaskForceEnd; 0x41cec4 ComputerTaskForceCreate; 0x4143c0 ComputerPlayerEnemyDrop |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411b81 PsychoPsusieTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn |
| Data | none |
| Tests |  |

## What it does

For each player 0 to 6 that is in the player's enemy mask, is not the player and has a player type other than 0, it creates a Ghosts task force (when the player's Ghosts flag is set) or an Attack task force against that enemy (weight 100, no region, no destination) when none of the player's 8 task forces is an Attack or Ghosts one aimed at it; every other player is dropped from the mask (ComputerPlayerEnemyDrop, which changes only a set bit). Then, when the mask is 0 (at the start or after those drops), every Attack and Ghosts task force of the player is ended.

## How it is used

Called every turn near the end of the turn of all five personalities (call sites 0x411796, 0x411a92, 0x411c82, 0x411e8b, 0x412086), after ComputerPlayerUnitMissionsAssign 0x413ee2 and before ComputerPlayerDiplomaticTauntsSend 0x4155b6.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x41cd5f-0x41cd65
i32 player = argument 1     # player number                     ; 0x41cd66
ptr task_forces = 0x4b6904     # task-force records: record i of player p at 0x4b6904 + 0x420 x p + 0x84 x i (the address is used as a number) ; 0x41cd69
if u32[0x4b5330 + player * 4] != 0     # the player's enemy mask holds at least one enemy ; 0x41cd6e-0x41cd76
    i32 enemy = 0                                                ; 0x41cd7c
    while enemy < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41ce5f-0x41ce62
        i32 kept = 0     # [ebp - 4], the slot of the pushed ecx  ; 0x41cd7e-0x41cd80
        if (1 << enemy) & u32[0x4b5330 + player * 4] != 0 and enemy != player and u8[0x4ed50d + enemy * 0x25e] != 0     # in the mask (read again each pass), not the player itself, player type not 0 (signed multiply, lower 32 bits kept) ; 0x41cd83-0x41cdaf
            i32 index = 0                                        ; 0x41cdb5
            while index < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41ce20-0x41ce23
                ptr record = task_forces + player * 0x420 + index * 0x84     # index * 33 * 4; signed multiplies, lower 32 bits kept ; 0x41cdb7-0x41cdc4
                if (u32[record + 0] == 3 or u32[record + 0] == 9) and sx16(i16[record + 8]) == enemy     # an Attack (3) or Ghosts (9) task force aimed at this enemy ; 0x41cdb7-0x41cdfa
                    if kept == 0                                 ; 0x41cdfc-0x41ce00
                        kept = kept + 1                          ; 0x41ce02
                        go to checked     # leaves the index loop at the first match ; 0x41ce05
                    end
                    ComputerTaskForceEnd 0x41cf43(task_forces + player * 0x420 + index * 0x84)     # never reached: kept is 0 at every match ; 0x41ce07-0x41ce18
                    go to checked                                ; 0x41ce1d
                end
                index = index + 1                                ; 0x41ce1f
            end
            checked: if kept == 0     # no Attack or Ghosts task force aims at this enemy ; 0x41ce25-0x41ce29
                if u32[0x4b85e4 + player * 4] != 0     # the player's Ghosts flag ; 0x41ce2b-0x41ce33
                    ComputerTaskForceCreate 0x41cec4(player, -1, enemy, 0, 9, 100)     # Ghosts task force: no region, no destination, weight 100 ; 0x41ce35-0x41ce44
                else
                    ComputerTaskForceCreate 0x41cec4(player, -1, enemy, 0, 3, 100)     # Attack task force: no region, no destination, weight 100 ; 0x41ce46-0x41ce55
                end
            end
        else
            ComputerPlayerEnemyDrop 0x4143c0(player, enemy)     # also called for every player not in the mask and for the player itself; it changes only a set bit ; 0x41ce57-0x41ce59
        end
        enemy = enemy + 1                                        ; 0x41ce5e
    end
end
if u32[0x4b5330 + player * 4] == 0     # read again: no enemy left, also when the loop above dropped the last one ; 0x41ce68-0x41ce70
    i32 index = 0                                                ; 0x41ce72
    while index < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41ceb7-0x41ceba
        if u32[task_forces + player * 0x420 + index * 0x84] == 3 or u32[task_forces + player * 0x420 + index * 0x84] == 9     # an Attack or Ghosts task force (signed multiplies, lower 32 bits kept) ; 0x41ce74-0x41ce9e
            ComputerTaskForceEnd 0x41cf43(task_forces + player * 0x420 + index * 0x84) ; 0x41cea0-0x41ceb1
        end
        index = index + 1                                        ; 0x41ceb6
    end
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 4     # eax is left as the last step left it; the callers do not read it ; 0x41cebc-0x41cec1
```
