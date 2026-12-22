# 0x41214f ComputerPlayerGameVariablesReset
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41214f |
| Name | ComputerPlayerGameVariablesReset |
| Range | 0x41214f-0x4121f9 170 sha256:1cce13ad70f2387e8316ffe2cb46a849b806477cd12bab3719dbabee2b7675b5 |
| System | 12 |
| File | 12_computer_players/0x41214f_ComputerPlayerGameVariablesReset.md |
| Status | written |
| Build order | 2 |
| Tracker | 472 |
| Rules | F33.16 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c) |
| Writes | 0x4b6904:task-force records, 7 players x 8 records of 0x84 bytes, 0x1ce0 bytes cleared (the address is passed to 0x45f34c); 0x4b5330:u32 enemy masks, one per player, 0x1c bytes cleared; 0x4b526c:i32 diplomacy odds, 7 x 7 x 32-bit, [player x 7 + other player], 0xc4 bytes cleared; 0x4b5250:i32 aggression by player number, 0x1c bytes cleared; 0x4b5234:i32 defense level by player number, 0x1c bytes cleared; 0x4b534c:u32 extra worker mask by player number, 0x1c bytes cleared; 0x4b85e4:u32 Ghosts flag per player, 0x1c bytes cleared |
| Random | none |
| Calls | 0x45f34c; 0x4120a4 ComputerPlayerPersonalitySetup; 0x412dc2 ComputerPlayerMinistersNewGameStepsRun |
| Called by | 0x44195c GameVariablesReset |
| Data | none |
| Tests | T3-0x41214f-01 |

## What it does

Clears the computer players' tables (task forces, enemy masks, diplomacy odds, aggression, defense levels, extra worker masks, Ghosts flags), runs ComputerPlayerPersonalitySetup 0x4120a4 for every player of type 3 or more in slot order 0 to 6, then the ministers' new-game steps 0x412dc2.

## How it is used

Called only from GameVariablesReset 0x44195c at 0x441a45, right after the player records are cleared at 0x4419ed, so its loop finds no computer player and calls no setup, both before a new game and at the start of a load. Draw order: no draw of its own; a setup reached through 0x4120a4 would draw as SenatorBobSetup and TechademusSetup say, but none is reached here; 0x412dc2 draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x41214f-0x412152
call 0x45f34c(0x4b6904, 0, 0x1ce0)     # memset: the task-force records, 7 players x 8 records of 0x84 bytes; cdecl, the caller removes the arguments ; 0x412153-0x412164
call 0x45f34c(0x4b5330, 0, 0x1c)     # memset: the enemy masks, 7 x 32-bit ; 0x412167-0x412175
call 0x45f34c(0x4b526c, 0, 0xc4)     # memset: the diplomacy values, 7 x 7 x 32-bit ; 0x412178-0x412189
call 0x45f34c(0x4b5250, 0, 0x1c)     # memset: the aggression values, 7 x 32-bit ; 0x41218c-0x41219a
call 0x45f34c(0x4b5234, 0, 0x1c)     # memset: the defense levels, 7 x 32-bit ; 0x41219d-0x4121ab
call 0x45f34c(0x4b534c, 0, 0x1c)     # memset: the extra worker masks, 7 x 32-bit ; 0x4121ae-0x4121bc
call 0x45f34c(0x4b85e4, 0, 0x1c)     # memset: the Ghosts flags, 7 x 32-bit ; 0x4121bf-0x4121cd
i32 player = 0                                               ; 0x4121d0
while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4121ec-0x4121ef
    if sx8(i8[0x4ed50d + player * 0x25e]) >= 3 (signed)     # player type (player record + 1) 3 or more: a computer; player * 0x12f * 2, signed product, lower 32 bits kept ; 0x4121d2-0x4121e3
        ComputerPlayerPersonalitySetup 0x4120a4(player)          ; 0x4121e5-0x4121e6
    end
    player = player + 1                                      ; 0x4121eb
end
ComputerPlayerMinistersNewGameStepsRun 0x412dc2()            ; 0x4121f1
frame pop ebx; pop ebp; ret                                  ; 0x4121f6-0x4121f8
```
