# 0x4428d6 HomeTerritoryForgetWhenOwnedByOthers
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4428d6 |
| Name | HomeTerritoryForgetWhenOwnedByOthers |
| Range | 0x4428d6-0x442929 83 sha256:02dfc3bfc31c6f7768f474e6f6a9ce193277414b93cd07ed5ded326c6bbcb69d |
| System | 11 |
| File | 11_victory/0x4428d6_HomeTerritoryForgetWhenOwnedByOthers.md |
| Status | written |
| Build order | 0 |
| Tracker | 1420;197 |
| Rules | F25.1 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x4ed50c:player records of 0x25e bytes (the address is used as a number); 0x4ed50c+0x1:i8 player type (0 an empty slot); 0x4ed50c+0x6:i16 home (landing) territory number (-1 none); 0x4f243e:i8 territory owner (territory records 0x4f241e + 0x6ce x number, + 0x20; -1 neutral) |
| Writes | 0x4ed50c+0x6:i16 home territory number, set to -1 |
| Random | none |
| Calls | none |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests | T3-0x4428d6-01 |

## What it does

For each of the 7 player slots that is in use and still has a home territory, sets the home territory to -1 (none) when the territory's owner is not that player, whether another colony owns it or it is neutral.

## How it is used

Main routine step "0.8", right after the surrender prompt 0x442929 (step "0.7"), so the prompt comes once per game and computer players are never asked (F25.1).

## Pseudocode

```
ptr players = 0x4ed50c     # player records of 0x25e bytes (index x 0x12f x 2) ; 0x4428d6
i32 player = 0                                               ; 0x4428db
while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x442923-0x442926
    if u8[players + player * 0x25e + 0x1] != 0     # player type: 0 is an empty slot ; 0x4428dd-0x4428e8
        if u16[players + player * 0x25e + 0x6] != 0xffff     # home (landing) territory; 0xffff is none ; 0x4428ea-0x4428f6
            i32 home = sx16(i16[players + player * 0x25e + 0x6]) ; 0x4428f8-0x4428fe
            i32 owner = sx8(i8[0x4f243e + home * 0x6ce])     # territory owner (record + 0x20, -1 neutral); index home x 0x367 x 2 ; 0x442903-0x442909
            if player != owner                               ; 0x442911-0x442913
                u16[players + player * 0x25e + 0x6] = 0xffff     # forget the home territory ; 0x442915-0x44291b
            end
        end
    end
    player = player + 1                                      ; 0x442922
end
frame ret                                                    ; 0x442928
```
