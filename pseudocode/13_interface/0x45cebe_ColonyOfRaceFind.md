# 0x45cebe ColonyOfRaceFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45cebe |
| Name | ColonyOfRaceFind |
| Range | 0x45cebe-0x45cef6 56 sha256:0a5788c45b6ad72d4454a33dce2f2b211e7afb9c777c8bdaaee2b5623612c82e |
| System | 13 |
| File | 13_interface/0x45cebe_ColonyOfRaceFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 2016 |
| Rules |  |
| Arguments | stdcall ret 4; race:i32@[ebp+8] |
| Returns | i32@eax the player number 0 to 6 of the first colony of that race, or -1 when there is none |
| Reads | 0x4ed50c:player records, 0x25e bytes each, players 0 to 6 (the address is used as a number); 0x4ed50d:u8 player records + 1 player type (0 not in the game); 0x4ed50e:i8 player records + 2 race |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x457fdd StatisticsDialogRaceBoxesTick |
| Data | races.csv |
| Tests |  |

## What it does

Returns the number of the first player, 0 to 6, that is in the game and has the given race, or -1 when there is none.

## How it is used

Used by the Statistics race loop 0x457fdd to disable the box of a race with no colony in the game.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx ; 0x45cebe-0x45cec1
i32 race = argument 1 ; 0x45cec2
ptr players = 0x4ed50c     # player records, 0x25e bytes each ; 0x45cec5
i32 player = 0 ; 0x45ceca
while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45cee9-0x45ceec
    if u8[players + player * 0x25e + 0x1] != 0     # player type, 0 when the slot is not in the game ; 0x45cecc-0x45ced7
        if race == sx8(i8[players + player * 0x25e + 0x2])     # the player's race ; 0x45ced9-0x45cee4
            return player     # jumps to the frame exit ; 0x45cee6
        end
    end
    player = player + 1 ; 0x45cee8
end
return -1     # no colony of this race ; 0x45ceee
frame pop ebx; pop ebp; ret 4 ; 0x45cef1-0x45cef3
```
