# 0x446d6c NetworkPlayEndForLastHuman
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446d6c |
| Name | NetworkPlayEndForLastHuman |
| Range | 0x446d6c-0x446dd6 106 sha256:925a37c9352e0a1cd01a4c5595186863d74c80fe2f752cc31ef3538d95e91403 |
| System | 2 |
| File | 02_turn_flow/0x446d6c_NetworkPlayEndForLastHuman.md |
| Status | written |
| Build order | 22 |
| Tracker | 1576;189 |
| Rules | F23.2; T8 |
| Arguments | none |
| Returns | none |
| Reads | 0x4dd920:u32 local player; 0x4ed50c+0x1:i8 player type, player records of 0x25e bytes; 0x5748e4:u32 NetShutdown address |
| Writes | 0x4dd928:u32 network game flag; 0x47fab0:u32 connection kind; 0x47fab8:u32 host player; 0x4ed50c+0x1:i8 player type |
| Random | none |
| Calls | indirect@0x446d86; 0x441d70 EndTurnOfAllComputerColonies |
| Called by | 0x441d98 ColonyLeavesGameApply; 0x442dd1 MainRoutineAndTurnLoop; 0x446dd6 NetworkSessionDropPlayer |
| Data | none |
| Tests |  |

## What it does

Ends network play when only one human is left (spec F23.2 .197021, T8 .150875). It clears the network-game flag (u32 0x4dd928) and sets the connection kind (u32 0x47fab0) to -1 (no network), calls the network library's NetShutdown (its address is stored at 0x5748e4), and makes the local player the host (u32 0x47fab8 = local player 0x4dd920).

Then every other slot of slots 0 to 6 whose player type is not 0 and below 3 (1 or 2, a human, or -1, an unclaimed network slot) becomes type 3, a computer player with the Senator Bob personality type. The personality record at player + 0x42 is not copied here (the new-game routine 0x4120a4 does that, and it is not called). The local player's own slot is skipped. The loop always covers 7 slots, whatever the player count.

Last, it ends the turn of every computer colony (0x441d70), so a turn already under way does not wait for them.

## How it is used

The turn loop calls it at the head of a turn (0x443199) when HumanPlayersCount 0x4333a0 returns 1 and the connection kind is not -1. Both routines use the same test (not 0, below 3), so an unclaimed slot counts as a human there and becomes a computer player here.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                          ; 0x446d6c-0x446d6f
ptr players = 0x4ed50c            # player record 0, 0x25e bytes each ; 0x446d70
u32[0x4dd928] network_game = 0                                  ; 0x446d75-0x446d77
u32[0x47fab0] connection = -1     # -1 = no network game         ; 0x446d7c
call u32[0x5748e4]()              # network library NetShutdown (indirect@0x446d86) ; 0x446d86
u32[0x47fab8] host_player = u32[0x4dd920] local_player          ; 0x446d8c-0x446d91
i32 slot = 0                                                    ; 0x446d96
loop: if slot != u32[0x4dd920] local_player                           ; 0x446d98-0x446d9e
    i8 player_type = i8[players + slot * 0x25e + 1]             ; 0x446da0-0x446da6
    if player_type != 0 and sx8(player_type) < 3                # signed: types 1, 2 and -1 ; 0x446da6-0x446dbb
        i8[players + slot * 0x25e + 1] = 3                      # Senator Bob personality type ; 0x446dbd-0x446dc3
    end
end
slot = slot + 1                                                 ; 0x446dc8
if slot < 7 (signed), go to loop                                ; 0x446dc9-0x446dcc
call 0x441d70()                   # end the turn of every computer colony ; 0x446dce
frame pop ebx; pop ebp; ret                                     ; 0x446dd3-0x446dd5
```
