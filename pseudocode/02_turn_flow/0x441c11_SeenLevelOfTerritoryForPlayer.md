# 0x441c11 SeenLevelOfTerritoryForPlayer
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x441c11 |
| Name | SeenLevelOfTerritoryForPlayer |
| Range | 0x441c11-0x441d36 293 sha256:fb810479ad2026aa0f41b07272ba0f1cf7382ec34caf72bb15d13e047923c20d |
| System | 2 |
| File | 02_turn_flow/0x441c11_SeenLevelOfTerritoryForPlayer.md |
| Status | written |
| Build order | 1 |
| Tracker | 1399 |
| Rules | F23.6 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); player:i32@[ebp+0xc] (player number 0 to 6) |
| Returns | i32@eax the player's seen level of the territory, 0 to 4 (4 own or developer see-all for the local player; 3 a unit of the player among its invaders, the player's race has race table row 46, or a neighbor with map cells and without flag 0x100 that the player owns or holds invaders in; 2 Orbital Surveillance known and no ion storm; 1 a finished City Center; else 0) |
| Reads | 0x4d1d14:u32 developer see-all switch; 0x4dd920:u32 local player; 0x498f54:i16 Orbital Surveillance known-by bits (technology 22); 0x571da0:u8 event flags, bit 0 ion storm on; 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b8884:u16 race table row 46 see everything (working table 0x4b8600 + 14 x 46, 16-bit value per race); 0x4f241e:territory records, 0x6ce bytes each (neighbor records by index); territory + 0x20 (i8 owner), + 0x5c0 (7 x u16 neighbor mask, bit b of value w = territory 16 x w + b); neighbor + 0x1d (u8 bit 0, flag 0x100 of the flags value + 0x1c), + 0x7e (u8 map cell count), + 0x20 (i8 owner) |
| Writes | none |
| Random | none |
| Calls | 0x428d9a FinishedBuildingOfFamilyFind; 0x441be5 InvaderListHasPlayerUnit |
| Called by | 0x441d36 SeenLevelsOfAllTerritoriesRefresh |
| Data | races.csv; technologies.csv |
| Tests |  |

## What it does

Works out one player's seen level of one territory (spec F23.6), the highest rule that applies: 4 when the player owns it, or when the developer see-all switch is on and the player is the local player; 3 when one of the player's units is among its invaders (InvaderListHasPlayerUnit 0x441be5), when the player's race has race table row 46 (Re'Lu), or when a neighbor that has map cells and lacks flag 0x100 is owned by the player or holds one of the player's units among its invaders; 2 when the player knows Orbital Surveillance and no ion storm is on; 1 when the territory has a finished City Center (FinishedBuildingOfFamilyFind 0x428d9a, family 9); else 0.

## How it is used

Called only by SeenLevelsOfAllTerritoriesRefresh 0x441d36, for every territory and player.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x441c11-0x441c19
i32 level = 0                                                   ; 0x441c1a-0x441c1c
# argument 1 = territory record, argument 2 = player number
if FinishedBuildingOfFamilyFind 0x428d9a(argument 1, 9, 0) != -1     # a finished City Center (family 9) on any square ; 0x441c1f-0x441c2c
    level = 1                                                   ; 0x441c2e
end
if sx8(i8[argument 1 + 0x20]) == argument 2, go to owned     # the player owns the territory ; 0x441c35-0x441c3f
if u32[0x4d1d14] == 0, go to not_owned     # developer see-all switch off ; 0x441c41-0x441c48
if argument 2 != u32[0x4dd920], go to not_owned     # not the local player ; 0x441c4a-0x441c53
owned: level = 4                                                ; 0x441c55
go to done                                                      ; 0x441c5c
not_owned: if (sx16(i16[0x498f54]) & (1 << argument 2 (wraps))) != 0 and (u8[0x571da0] & 1) == 0     # Orbital Surveillance known, no ion storm ; 0x441c61-0x441c7d
    level = 2                                                   ; 0x441c7f
end
if InvaderListHasPlayerUnit 0x441be5(argument 1, argument 2) != 0, go to sees_three     # a unit of the player among the invaders ; 0x441c86-0x441c93
i32 race = sx8(i8[0x4ed50e + argument 2 * 0x25e])     # player record + 2 race (index argument 2 x 0x12f, x 2) ; 0x441c95-0x441c9c
if u16[0x4b8884 + race * 2] == 0, go to neighbors     # race table row 46 (Re'Lu) ; 0x441ca4-0x441cad
sees_three: level = 3                                           ; 0x441caf
go to done                                                      ; 0x441cb6
neighbors: i32 word_index = 0                                  ; 0x441cb8-0x441cba
while word_index < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x441d24-0x441d28
    i16 neighbor_bits = u16[argument 1 + 0x5c0 + word_index * 2]     # neighbor mask 16-bit value: bit b is territory word_index x 16 + b ; 0x441cbd-0x441cc3
    i32 bit_index = 0                                           ; 0x441ccb
    go to bit_test                                              ; 0x441ccd
    next_bit: if (trunc8(neighbor_bits) & 1) != 0              ; 0x441ccf-0x441cd2
        ptr neighbor = 0x4f241e + ((word_index << 4) + bit_index) * 0x6ce     # territory record; signed, lower 32 bits kept ; 0x441cd4-0x441ce2
        if u8[neighbor + 0x7e] != 0 and (u8[neighbor + 0x1d] & 1) == 0     # has map cells, not flag 0x100 ; 0x441ce8-0x441cf2
            if sx8(i8[neighbor + 0x20]) == argument 2 or InvaderListHasPlayerUnit 0x441be5(neighbor, argument 2) != 0     # owned by the player, or a unit of the player among its invaders ; 0x441cf4-0x441d08
                level = 3                                       ; 0x441d0a
                go to next_word     # leaves this 16-bit value only; the other words are still scanned ; 0x441d11
            end
        end
    end
    bit_index = bit_index + 1                                   ; 0x441d13
    neighbor_bits = neighbor_bits >> 1 (signed 16-bit, rounds toward minus infinity)     # bit 15 stays set once set ; 0x441d14
    bit_test: if neighbor_bits != 0 and bit_index < 16 (signed), go to next_bit ; 0x441d17-0x441d1f
    next_word: word_index = word_index + 1                      ; 0x441d21
end
done: return level                                              ; 0x441d2a
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 8 ; 0x441d2d-0x441d33
```
