# 0x41444c ComputerPlayerEnemyDropAll
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41444c |
| Name | ComputerPlayerEnemyDropAll |
| Range | 0x41444c-0x41447d 49 sha256:7550241ceaa13852a796b734514e5fdb742f5075ea7be4821b3e54e2e3ad4fe9 |
| System | 12 |
| File | 12_computer_players/0x41444c_ComputerPlayerEnemyDropAll.md |
| Status | written |
| Build order | 24 |
| Tracker | 505 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (the computer player, 0 to 6) |
| Returns | u32@eax 1 when at least one enemy was dropped, else 0 (the only caller, 0x41447d, ignores it) |
| Reads | 0x4b5330:u32 enemy masks, one per player (0x4b5330 + 4 x player) |
| Writes | none |
| Random | none |
| Calls | 0x4143c0 ComputerPlayerEnemyDrop |
| Called by | 0x41447d ComputerPlayerWarDeclare |
| Data | none |
| Tests | T3-0x41444c-01 |

## What it does

Drops every enemy of the player: calls ComputerPlayerEnemyDrop 0x4143c0 for players 0 to 6 in turn, stopping early once the player's enemy mask is 0, and returns 1 when any was dropped (each dropped enemy is sent a peace request).

## How it is used

Called by the war declaration 0x41447d before it sets the new enemy's bit, so a computer player is at war with at most one player at a time (F33.15).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi      ; 0x41444c-0x414451
i32 player = argument 1                                          ; 0x414452
u32 any_dropped = 0                                              ; 0x414455
i32 enemy = 0                                                    ; 0x414457
while u32[0x4b5330 + player * 4] != 0 and enemy < 7 (signed)     # 0x4b5330 enemy masks, one per player; tested first (the jump at 0x414459 enters at this test); stops early once the mask is 0 ; 0x414459, 0x414465-0x414472
    any_dropped = any_dropped | ComputerPlayerEnemyDrop 0x4143c0(player, enemy)     # 1 when enemy was in the mask and is now dropped, else 0 ; 0x41445b-0x414462
    enemy = enemy + 1                                            ; 0x414464
end
return any_dropped     # 1 when at least one enemy was dropped, else 0; the only caller ignores it ; 0x414474
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x414476-0x41447a
```
