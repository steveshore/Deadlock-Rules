# 0x4333d7 ComputerPlayersCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4333d7 |
| Name | ComputerPlayersCount |
| Range | 0x4333d7-0x4333fd 38 sha256:d95da3d9b7f03f0240cf37806d3cf5913d160f783cc4eb015fb5094c6eaf19d6 |
| System | 2 |
| File | 02_turn_flow/0x4333d7_ComputerPlayersCount.md |
| Status | written |
| Build order | 0 |
| Tracker | 1086 |
| Rules | T8 + F37.11 |
| Arguments | none |
| Returns | i32@eax number of slots below the player count whose player type is 3 or more (a computer colony), 0 to 7 |
| Reads | 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c); 0x47fb48:i32 player count |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x433420 GameOptionsViewDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Counts the player slots below the player count whose player type byte (player record + 1), read as signed, is 3 or more: the computer colonies. Empty slots (0), humans (1, 2) and unclaimed network slots (-1) do not count.

## How it is used

The Game Options view (dialog procedure 0x433420) shows it as the number of computer players (spec F37.11 .412799).

## Pseudocode

```
i32 computers = 0                                                ; 0x4333d7
i32 slot = 0                                                     ; 0x4333d9
while slot < i32[0x47fb48] player_count (signed)     # tested before each pass: the first jump goes to the test ; 0x4333db, 0x4333f2-0x4333f8
    i32 player_type = sx8(i8[0x4ed50d + slot * 0x25e])     # player record + 1: player type (0 none, 1 local human, 2 other human, 3-7 computer, -1 unclaimed) ; 0x4333dd-0x4333e3
    if player_type >= 3 (signed)     # -1 does not count     ; 0x4333eb-0x4333ee
        computers = computers + 1                                ; 0x4333f0
    end
    slot = slot + 1                                              ; 0x4333f1
end
return computers                                                 ; 0x4333fc
frame ret, returns computers in eax                              ; 0x4333fa-0x4333fc
```
