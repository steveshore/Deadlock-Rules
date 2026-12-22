# 0x41452b ComputerPlayerEnemyDropDeparted
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41452b |
| Name | ComputerPlayerEnemyDropDeparted |
| Range | 0x41452b-0x414575 74 sha256:22b407694a912eeb40048e9e508a6a393c336feacca1e381256dfecbac7bf2ae |
| System | 12 |
| File | 12_computer_players/0x41452b_ComputerPlayerEnemyDropDeparted.md |
| Status | written |
| Build order | 24 |
| Tracker | 507 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (the computer player, 0 to 6) |
| Returns | none (eax is left as the last instruction left it) |
| Reads | 0x4b5330:u32 enemy masks, one per player (0x4b5330 + 4 x player; the address is used as a number); 0x4ed50d:u8 player records + 1 player type (0x25e-byte records from 0x4ed50c, by the enemy) |
| Writes | none |
| Random | none |
| Calls | 0x4143c0 ComputerPlayerEnemyDrop |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn |
| Data | none |
| Tests | T3-0x41452b-01 |

## What it does

Drops every enemy of the player whose player type (+0x1) is 0, a slot no longer in the game: for players 0 to 6 in turn whose bit is in the player's enemy mask, calls ComputerPlayerEnemyDrop 0x4143c0, stopping early once the mask is 0.

## How it is used

First step of the turn of Senator Bob, William the Cool, Spyder the Spoiler and Techademus (spec .348421); Psycho Psusie's turn does not call it.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi      ; 0x41452b-0x414530
i32 player = argument 1                                          ; 0x414531
ptr enemy_masks = 0x4b5330     # 0x4b5330 enemy masks, one per player (the address is used as a number) ; 0x414534
i32 enemy = 0                                                    ; 0x414539
while u32[enemy_masks + player * 4] != 0 and enemy < 7 (signed)     # tested first (the jump at 0x41453b enters at this test); stops early once the mask is 0 ; 0x41453b, 0x414563-0x41456c
    if ((1 << enemy) & u32[enemy_masks + player * 4]) != 0     # enemy is in the player's mask; shift count is enemy mod 32 ; 0x41453d-0x414549
        if u8[0x4ed50d + enemy * 0x25e] == 0     # 0x4ed50d player records + 1 player type; 0 = the slot is empty (the player left); signed multiply enemy x 0x12f, lower 32 bits kept, then x 2 ; 0x41454b-0x414559
            ComputerPlayerEnemyDrop 0x4143c0(player, enemy)     # result not used ; 0x41455b-0x41455d
        end
    end
    enemy = enemy + 1                                            ; 0x414562
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 4     # eax is left as the last instruction left it; no caller reads it ; 0x41456e-0x414572
```
