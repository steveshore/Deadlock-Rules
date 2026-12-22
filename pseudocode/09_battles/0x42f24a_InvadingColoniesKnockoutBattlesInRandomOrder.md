# 0x42f24a InvadingColoniesKnockoutBattlesInRandomOrder
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42f24a |
| Name | InvadingColoniesKnockoutBattlesInRandomOrder |
| Range | 0x42f24a-0x42f361 279 sha256:0a4457f4b55f56779c9045a17d1d167391c93c1409c644210077d34d706b046c |
| System | 9 |
| File | 09_battles/0x42f24a_InvadingColoniesKnockoutBattlesInRandomOrder.md |
| Status | written |
| Build order | 28 |
| Tracker | 1005 |
| Rules | F20.5 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record whose invaders are to fight each other) |
| Returns | none |
| Reads | territory + 0x7a (ptr first unit of the invaders list); unit + 0x6 (i8 unit type), + 0x8 (i8 owner: player number), + 0x54 (ptr next unit); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540; 9 warhead); 0x479114-0x479130 7 zero 32-bit numbers copied into the colony-present flags (the address is used as a number); 0x479130-0x47914c 7 zero 32-bit numbers copied into the player-used flags (the address is used as a number); 0x4bfdbc:u32 turn number; 0x47fb48:i32 player count; 0x4d1864:u32 battle random seed |
| Writes | 0x4d1864:u32 battle random seed = turn number, then seed x 0x41c64e6d + 0x3039 (lower 32 bits) once per player number; locals: colony-present flags, player-used flags and colony list, 7 32-bit numbers each |
| Random | none |
| Calls | 0x422ff1 UnitIsOnCovertMission; 0x42f142 InvaderColoniesPairBattleFight |
| Called by | 0x42f5ee TerritoryBorderBattlesThenMainBattle |
| Data | units.csv |
| Tests | T3-0x42f24a-01 |

## What it does

When the non-covert, non-warhead invaders of a territory belong to two or more colonies (spec F20.5 .287643), puts those colonies in a random order: the battle seed is set to the turn number, and for each player number 0 to player count - 1 the seed steps once, (seed >> 16) mod player count picks a player number, moving up (wrapping to 0) to the next unused one, and the picked player is added to the list when it is one of the invading colonies. Then the first two list entries fight an open-field battle (0x42f142 with the later entry as its attacking side and the earlier as its defending side), the winner (the later entry when attackers are left, else the earlier) goes to the end of the list, and this repeats until the last battle.

## How it is used

Called by the battle per territory 0x42f5ee before the territory's normal battle 0x42f3cd. Draw order: this routine's own draws are one step of the battle seed (inline, F20) per player number, all before the first battle; each call 0x42f142 then opens a new battle record whose seed replaces the battle seed (0x42ee56) and runs that battle through 0x42c88a, whose draws (through 0x42fa99 and 0x42f9eb) are given in those routines.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x54; push ebx; push esi; push edi ; 0x42f24a-0x42f252
i32 colony_count = 0     # invading colonies found                                       ; 0x42f253
# u32 colony_present[7] at [ebp - 0x1c], one per player number: copied (rep movsd, 7 times 4 bytes) from 0x479114, which holds 7 zeros; the push and pop keep colony_count
u32 colony_present[0..6] = u32[0x479114 .. 0x479130]     # all 0                          ; 0x42f255-0x42f265
ptr territory = argument 1                                                                ; 0x42f266
ptr unit = u32[territory + 0x7a]     # invaders list, in list order                       ; 0x42f269
while unit != 0                                                                           ; 0x42f26c-0x42f26e, 0x42f2a9-0x42f2ab
    if colony_present[sx8(i8[unit + 0x8])] == 0     # unit + 0x8: owner (player number)   ; 0x42f270-0x42f279
        if call 0x422ff1(unit) == 0     # not a covert unit (mission 1 to 6)              ; 0x42f27b-0x42f283
            # unit + 0x6: i8 unit type; 0x49854b: unit table byte 11 class (24-byte records from 0x498540)
            if sx8(i8[0x49854b + sx8(i8[unit + 0x6]) * 24]) != 9     # class 9: warhead    ; 0x42f285-0x42f297
                colony_present[sx8(i8[unit + 0x8])] = 1                                  ; 0x42f299-0x42f29d
                colony_count = colony_count + 1                                           ; 0x42f2a5
            end
        end
    end
    unit = u32[unit + 0x54]     # next unit in the list                                   ; 0x42f2a6
end
colony_count = colony_count - 1                                                           ; 0x42f2ad
if colony_count <= 0 (signed)     # fewer than two invading colonies: nothing to do       ; 0x42f2ae
    return                                                                                ; 0x42f2ae
end
i32 list_read = 0     # index of the next colony to fight                                 ; 0x42f2b4
i32 list_end = 0     # number of entries put in colony_list                               ; 0x42f2b6
# u32 player_used[7] at [ebp - 0x54]: copied (rep movsd) from 0x479130, which holds 7 zeros; the push and pop keep list_read
u32 player_used[0..6] = u32[0x479130 .. 0x47914c]     # all 0                             ; 0x42f2b8-0x42f2c8
# u32 colony_list[7] at [ebp - 0x38]: the invading colonies in random order, then the winners
u32[0x4d1864] battle_random_seed = u32[0x4bfdbc] turn_number                              ; 0x42f2c9-0x42f2ce
i32 pick = 0                                                                              ; 0x42f2d3
while pick < i32[0x47fb48] player_count (signed)                                          ; 0x42f2d5, 0x42f329-0x42f32f
    u32 count = u32[0x47fb48]                                                             ; 0x42f2d7
    u32[0x4d1864] = u32[0x4d1864] * 0x41c64e6d + 0x3039     # battle random seed: x 1,103,515,245 + 12,345, lower 32 bits kept ; 0x42f2dd-0x42f2ec
    u32 random_number = u32[0x4d1864] >> 16     # upper 16 bits of the new seed, 0 to 65,535 ; 0x42f2f1-0x42f2f6
    i32 player = random_number mod count     # unsigned division, remainder kept          ; 0x42f2f9-0x42f2fd
    while player_used[player] != 0     # move up to the next unused player number, wrapping to 0 ; 0x42f2ff, 0x42f30d-0x42f312
        player = (player + 1) mod i32[0x47fb48]     # signed division, remainder kept (sign of the dividend) ; 0x42f301-0x42f30b
    end
    player_used[player] = 1                                                               ; 0x42f314
    if colony_present[player] != 0                                                        ; 0x42f31c-0x42f321
        colony_list[list_end] = player                                                    ; 0x42f323
        list_end = list_end + 1                                                           ; 0x42f327
    end
    pick = pick + 1                                                                       ; 0x42f328
end
if list_end == list_read     # list_end is at least 2 when every invading colony's number is below the player count (always so in play: units belong to player numbers below it); a colony at or above the count is never picked: with none picked list_end is 0 and this returns, with one picked list_end is 1, this test fails and the loop below still runs once, its later colony read from colony_list[1], never written (0x42f33f) ; 0x42f331-0x42f333
    return                                                                                ; 0x42f333
end
while list_end != list_read     # tested at the end of each pass; the first pass always runs ; 0x42f354-0x42f356
    u32 earlier = colony_list[list_read]     # pushed first: argument 3 of 0x42f142 (its second_colony), the defending side ; 0x42f335-0x42f338
    list_read = list_read + 1                                                             ; 0x42f337
    u32 later = colony_list[list_read]     # pushed second: argument 2 of 0x42f142 (its first_colony), the attacking side ; 0x42f33c-0x42f33f
    list_read = list_read + 1                                                             ; 0x42f33e
    u32 winner = InvaderColoniesPairBattleFight 0x42f142(territory, later, earlier)     # open-field battle; gives later when attackers are left (0x4bfdcc != 0), else earlier ; 0x42f343-0x42f346
    if list_end != list_read     # colonies remain: the winner goes to the end of the list ; 0x42f34b-0x42f34d
        colony_list[list_end] = winner                                                    ; 0x42f34f
        list_end = list_end + 1                                                           ; 0x42f353
    end
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4                             ; 0x42f358-0x42f35e
```
