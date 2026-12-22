# 0x4333fd ColoniesInGameCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4333fd |
| Name | ColoniesInGameCount |
| Range | 0x4333fd-0x433420 35 sha256:a6532467f3a24fa2136600ca146e1da2c5e1b6d1c4e6e754f279ba4674b82816 |
| System | 2 |
| File | 02_turn_flow/0x4333fd_ColoniesInGameCount.md |
| Status | written |
| Build order | 0 |
| Tracker | 1087 |
| Rules | T8 |
| Arguments | none |
| Returns | i32@eax number of slots below the player count whose player type is not 0, 0 to 7 |
| Reads | 0x4ed50d:u8 player records + 1 player type (0x25e-byte records from 0x4ed50c); 0x47fb48:i32 player count |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x4356eb EndTurnCommand; 0x4361eb LastPlayerCountdownStartWhenDue; 0x4362ca AllPlayersOrdersGive |
| Data | none |
| Tests |  |

## What it does

Counts the player slots below the player count whose player type byte (player record + 1) is not 0: humans, computers and unclaimed network slots (type -1) all count.

## How it is used

The turn ends when ColoniesWithTurnEndedCount 0x4361bc reaches this count (spec T8 .150875): end turn 0x4356eb opens the waiting box while it is not reached; 0x4361eb compares this count minus 1 with the turns ended (one colony left); AllPlayersOrdersGive 0x4362ca loops until it is reached.

## Pseudocode

```
i32 colonies = 0                                                 ; 0x4333fd
i32 slot = 0                                                     ; 0x4333ff
while slot < i32[0x47fb48] player_count (signed)     # tested before each pass: the first jump goes to the test ; 0x433401, 0x433415-0x43341b
    if u8[0x4ed50d + slot * 0x25e] != 0     # player record + 1: player type; 1, 2, 3-7 and 0xff (-1 unclaimed) all count ; 0x433403-0x433411
        colonies = colonies + 1                                  ; 0x433413
    end
    slot = slot + 1                                              ; 0x433414
end
return colonies                                                  ; 0x43341f
frame ret, returns colonies in eax                               ; 0x43341d-0x43341f
```
