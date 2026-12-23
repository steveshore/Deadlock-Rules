# 0x414f00 ComputerPlayerPersonalityChange
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x414f00 |
| Name | ComputerPlayerPersonalityChange |
| Range | 0x414f00-0x415084 388 sha256:404bf9b6ebb7febba46b9bf7f40dbd3ee583743f434330b3956d94a10f67e18c |
| System | 12 |
| File | 12_computer_players/0x414f00_ComputerPlayerPersonalityChange.md |
| Status | written |
| Build order | 1 |
| Tracker | 521 |
| Rules | F33.16 .460592 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number, slot 0 to 6) |
| Returns | none |
| Reads | 0x4ed50c:player records, 0x25e bytes each (the address is used as a number); player + 0x1 (i8 player type: 3 Senator Bob, 4 William the Cool, 5 Psycho Psusie, 6 Techademus, 7 Spyder the Spoiler); player + 0x6 (u16 home territory number, 0 none, 0xffff lost); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); territory + 0x22 (i8 continent number); 0x4b8f78:continent records, 32 x 0x14e bytes (the address is used as a number); continent + 0x6 (i16 territories on the continent), + 0x10 (i16 territories owned by other players), + 0x12 (i16 territories seen and owned by the player), + 0x14 (i16 territories seen and unowned), + 0x18 + 4 x player (i32 level of each player, 7 entries); 0x47fb48:i32 player count; 0x47fb4c:i32 City Centers needed to win; 0x4b6904:task-force records, 8 per player of 0x84 bytes at 0x4b6904 + 0x420 x player + 0x84 x index (the address is used as a number) |
| Writes | player + 0x1 (i8 player type: set to 4 William the Cool or 5 Psycho Psusie on a change) |
| Random | first generator x3 @0x414fb2,0x415014,0x415033 |
| Calls | 0x440696 FirstGeneratorNext; 0x41cf43 ComputerTaskForceEnd; 0x4120a4 ComputerPlayerPersonalitySetup |
| Called by | 0x4362ca AllPlayersOrdersGive |
| Data | none |
| Tests | T3-0x414f00-01 |

## What it does

Lets Psycho Psusie (type 5) and Spyder the Spoiler (type 7) change personality, judged on the player's home continent (spec .460592): Psusie becomes William the Cool on a 10% roll when the seen territories that are hers or unowned make up the whole continent and number at least the City Centers needed to win; Spyder, when every territory of the continent is in use and seen, becomes William on a 10% roll if no other player has level 5 or more there, or Psusie on a 50% roll if exactly one has. On a change all 8 of the player's task forces are ended (0x41cf43) and the new personality is set up as at a new game (0x4120a4); the other three personalities never change, nor does a player whose home territory number is 0. A player that lost its home territory has 0xffff there for good (0x44291b) and can change: the record address is then 0x4f1d50, 0x6ce below record 0, and the continent number is the byte at 0x4f1d72 inside the world cells (row 35, column 29), 0 on a map without that cell.

## How it is used

Called once per computer player each turn by AllPlayersOrdersGive 0x4362ca, right after the territory counts. Draw order (its own draws): at most one first-generator draw per call, raw number mod 100: Psusie at 0x414fb2 (below 10 changes), Spyder with no strong other player at 0x415014 (below 10 changes), Spyder with exactly one at 0x415033 (below 50 changes); no draw when the continent test fails. A change adds one draw: 0x4120a4 runs the setup of the new personality by pointer (0x412146; 0x4117b0 for William the Cool, 0x411c9d for Psycho Psusie), and both choose an opening script (0x417774), which draws once (0x4177a9).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x414f00-0x414f08
i32 player_number = argument 1                               ; 0x414f09
ptr player = 0x4ed50c + player_number * 0x25e     # player record (signed product, lower 32 bits kept) ; 0x414f0c-0x414f12
i32 old_type = sx8(i8[player + 0x1])     # player type: 3 Senator Bob, 4 William the Cool, 5 Psycho Psusie, 6 Techademus, 7 Spyder the Spoiler ; 0x414f18-0x414f1c
if u16[player + 0x6] != 0     # home territory number, 0 = none; 0xffff (lost) passes ; 0x414f1f-0x414f24
    ptr home_territory = 0x4f241e + sx16(i16[player + 0x6]) * 0x6ce     # territory record ; 0x414f2a-0x414f34
else
    home_territory = 0                                       ; 0x414f26-0x414f28
end
if home_territory != 0                                       ; 0x414f3a-0x414f3c
    ptr continent = 0x4b8f78 + sx8(i8[home_territory + 0x22]) * 0x14e     # continent record of the home territory's continent number ; 0x414f42-0x414f4c
else
    continent = 0                                            ; 0x414f3e-0x414f40
end
# switch on old_type - 3: an index above 4 (unsigned; a type below 3 wraps to a large number) goes straight to the check after the switch
u32 case_index = old_type - 3                                ; 0x414f52-0x414f55
if case_index > 4 (unsigned), go to changed_check            ; 0x414f58-0x414f5b
switch case_index (table 0x414f68): types 3, 4 and 6 -> changed_check; type 5 -> psusie; type 7 -> spyder ; 0x414f61
# table 0x414f68, 20 bytes (jump); the jmp 0x41504a at 0x414f7c right after the table is never reached
psusie: if u16[player + 0x6] == 0, go to changed_check     # home territory number 0 ; 0x414f81-0x414f86
if sx16(i16[continent + 0x12]) + sx16(i16[continent + 0x14]) != sx16(i16[continent + 0x6]), go to changed_check     # seen territories that are p's or unowned are not all the continent's territories ; 0x414f8c-0x414f9c
if sx16(i16[continent + 0x6]) < i32[0x47fb4c] (signed), go to changed_check     # fewer territories than the City Centers needed to win ; 0x414fa2-0x414fac
u32 roll = FirstGeneratorNext 0x440696()                     ; 0x414fb2
if roll mod 100 < 10 (unsigned), i8[player + 0x1] = 4     # 10%: becomes William the Cool ; 0x414fb7-0x414fc9
go to changed_check                                          ; 0x414fcd
spyder: if u16[player + 0x6] == 0, go to changed_check     # home territory number 0 ; 0x414fcf-0x414fd4
i32 strong_others = 0                                        ; 0x414fd6-0x414fd8
i32 other = 0                                                ; 0x414fdb
while other < i32[0x47fb48] (signed)     # player count; tested at the top (0x414fdd jumps to the test) ; 0x414fdd, 0x414fee-0x414ff4
    if player_number != other and i32[continent + 0x18 + other * 4] >= 5 (signed)     # level of player other on the continent ; 0x414fdf-0x414fe8
        strong_others = strong_others + 1                    ; 0x414fea
    end
    other = other + 1                                        ; 0x414fed
end
if sx16(i16[continent + 0x12]) + sx16(i16[continent + 0x14]) + sx16(i16[continent + 0x10]) != sx16(i16[continent + 0x6]), go to changed_check     # not every territory of the continent in use and seen ; 0x414ff6-0x41500c
if strong_others == 0                                        ; 0x41500e-0x415012
    u32 roll_william = FirstGeneratorNext 0x440696()         ; 0x415014
    if roll_william mod 100 < 10 (unsigned)                  ; 0x415019-0x415025
        i8[player + 0x1] = 4     # 10%: becomes William the Cool ; 0x415027
        go to changed_check                                  ; 0x41502b
    end
end
if strong_others == 1     # a failed roll above comes here with strong_others 0, so this is false then ; 0x41502d-0x415031
    u32 roll_psusie = FirstGeneratorNext 0x440696()          ; 0x415033
    if roll_psusie mod 100 < 50 (unsigned), i8[player + 0x1] = 5     # 50%: becomes Psycho Psusie ; 0x415038-0x415046
end
changed_check: if sx8(i8[player + 0x1]) != old_type                         ; 0x41504a-0x415051
    i32 index = 0                                            ; 0x415053
    while index < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x415070-0x415073
        ComputerTaskForceEnd 0x41cf43(0x4b6904 + player_number * 0x420 + index * 0x84)     # task force number index of the player ; 0x415055-0x41506a
        index = index + 1                                    ; 0x41506f
    end
    ComputerPlayerPersonalitySetup 0x4120a4(player_number)   ; 0x415075-0x415076
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4 ; 0x41507b-0x415081
```
