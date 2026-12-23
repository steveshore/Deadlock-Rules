# 0x4333a0 HumanPlayersCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4333a0 |
| Name | HumanPlayersCount |
| Range | 0x4333a0-0x4333d7 55 sha256:6bd8ec3b369a9108e26029a4f4aeadde7ee1a085a91562ff7a84b93da96aad11 |
| System | 2 |
| File | 02_turn_flow/0x4333a0_HumanPlayersCount.md |
| Status | written |
| Build order | 0 |
| Tracker | 1085;188 |
| Rules | F23.2; T8 |
| Arguments | none |
| Returns | i32@eax number of slots whose player type is not 0 and below 3 (1, 2 or -1), 0 to 7 |
| Reads | 0x4ed50c+0x1:i8 player type, player records of 0x25e bytes; 0x47fb48:i32 player count |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x43018d DebugLogGameSettingsWrite; 0x433420 GameOptionsViewDialogProcedure; 0x441d98 ColonyLeavesGameApply; 0x442dd1 MainRoutineAndTurnLoop; 0x446dd6 NetworkSessionDropPlayer; 0x45318c ColonyEliminationRemoveEverything |
| Data | none |
| Tests | T3-0x4333a0-01 |

## What it does

Counts the player slots whose player type byte (player record + 1) is not 0 and is below 3, among the first `player count` slots (u32 0x47fb48). Types 1 (the local human) and 2 (a human on another machine) count. The byte is signed, so an unclaimed network slot (type -1) counts as a human too. Types 3 to 7 are the five computer personalities (spec F33.16 .460592) and type 0 is an empty slot; neither counts.

Player records start at 0x4ed50c and are 0x25e (606) bytes long.

## How it is used

The turn loop calls it at the head of every turn (0x443188): when exactly one human is left in a network game, NetworkPlayEndForLastHuman 0x446d6c runs (spec F23.2 .197021). The Game Options view (0x433420) shows it as the number of human players, and the host change 0x446dd6 counts the humans with it before a player leaves.

## Pseudocode

```
frame push ebx                                                  ; 0x4333a0
ptr players = 0x4ed50c            # player record 0             ; 0x4333a1
i32 humans = 0                                                  ; 0x4333a6
i32 slot = 0                                                    ; 0x4333a8
go to loop_test                                                 ; 0x4333aa
loop: i8 player_type = i8[players + slot * 0x25e + 1]  # player record + 1: player type (0 none, 1 local human, 2 other human, 3-7 computer, -1 unclaimed) ; 0x4333ac-0x4333b2
if player_type != 0 and sx8(player_type) < 3     # signed: -1 counts ; 0x4333b2-0x4333c7
    humans = humans + 1                                         ; 0x4333c9
end
slot = slot + 1                                                 ; 0x4333ca
loop_test: if slot < i32[0x47fb48] player_count (signed), go to loop       ; 0x4333cb-0x4333d1
return humans                                                    ; 0x4333d6
frame pop ebx; ret, returns humans                              ; 0x4333d3-0x4333d6
```
