# 0x4361bc ColoniesWithTurnEndedCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4361bc |
| Name | ColoniesWithTurnEndedCount |
| Range | 0x4361bc-0x4361eb 47 sha256:2101a0efe7cd7df87817b6c7e0861dd510d33e7fc0910ce8562234b60fee9752 |
| System | 2 |
| File | 02_turn_flow/0x4361bc_ColoniesWithTurnEndedCount.md |
| Status | written |
| Build order | 0 |
| Tracker | 1152 |
| Rules | T8 |
| Arguments | none |
| Returns | i32@eax number of slots 0 to 6 whose player type is not 0 and whose turn-done byte is set, 0 to 7 |
| Reads | 0x4ed50c+0x1:u8 player type, player records of 0x25e bytes, slots 0 to 6; 0x4ed50c+0x8:u8 turn done, player records of 0x25e bytes, slots 0 to 6 |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x4356eb EndTurnCommand; 0x4361eb LastPlayerCountdownStartWhenDue; 0x4362ca AllPlayersOrdersGive |
| Data | none |
| Tests |  |

## What it does

Counts the player slots 0 to 6 whose player type byte (player record + 1) is not 0 and whose turn-done byte (player record + 8) is not 0; unclaimed network slots (type -1) count like any other colony.

## How it is used

Compared with ColoniesInGameCount 0x4333fd: the turn ends when this count reaches that one (spec T8 .150875).

## Pseudocode

```
frame push ebx                                                   ; 0x4361bc
ptr players = 0x4ed50c     # player record 0                    ; 0x4361bd
i32 turns_ended = 0                                              ; 0x4361c2
i32 slot = 0                                                     ; 0x4361c4
while slot < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4361e2-0x4361e5
    if u8[players + slot * 0x25e + 1] != 0     # player record + 1: player type (any type but 0, -1 included) ; 0x4361c6-0x4361d1
        if u8[players + slot * 0x25e + 8] != 0     # player record + 8: turn done ; 0x4361d3-0x4361de
            turns_ended = turns_ended + 1                        ; 0x4361e0
        end
    end
    slot = slot + 1                                              ; 0x4361e1
end
return turns_ended                                               ; 0x4361ea
frame pop ebx; ret, returns turns_ended in eax                   ; 0x4361e7-0x4361ea
```
