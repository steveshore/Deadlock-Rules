# 0x41fe57 ComputerPlayerContinentCountsReset
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41fe57 |
| Name | ComputerPlayerContinentCountsReset |
| Range | 0x41fe57-0x41ff97 320 sha256:e0b841159f7d15e728951d6f3c908a34fc096ccefd9cf951278e074fd59d8918 |
| System | 12 |
| File | 12_computer_players/0x41fe57_ComputerPlayerContinentCountsReset.md |
| Status | written |
| Build order | 0 |
| Tracker | 712 |
| Rules | F33.15 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n, records 0 to the territory count (the address is used as a number); territory+0x5d8:i8 land group number |
| Writes | 0x4b8f78-0x4bb938:continent records, 32 x 0x14e bytes: + 0x0 u16 continent number (set to the record's index); set to 0: + 0x10, + 0x12, + 0x14 u16 territories owned by other players, by the viewer, unowned; + 0x16 u16 continent value; + 0x18 7 x u32 level of each player; + 0x34 7 x 15 u16 building family counts of each player; + 0x106 7 x u32 ground and sea unit strength of each player; + 0x122 7 x u32 unit strength of each player; + 0x13e u32 queued ground unit strength; + 0x142 u32 queued unit strength; + 0x146 and + 0x14a u32 (+ 0x2 to + 0xf are kept); territory+0x5d8 to +0x661:u8 bytes set to 0 except + 0x5d8 (the land group number, written back) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x4206f5 ComputerPlayerTerritoryCountsUpdate |
| Data | none |
| Tests |  |

## What it does

Resets the 32 continent records for a computer player's turn: each gets its index in + 0x0 and its counts, levels, strengths and building family counts (+ 0x10 to + 0x14d) set to 0, keeping + 0x2 to + 0xf. Then for every territory record from 0 through the territory count, it clears the bytes + 0x5d9 to + 0x661 (memset of + 0x5d8 for 0x8a bytes, the land group number + 0x5d8 saved and written back).

## How it is used

The second step of the territory counts 0x4206f5 (0x420707), after the colony summary 0x43f4b5 and before the land groups 0x41f6e7 (spec F33.15 .344005).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x41fe57-0x41fe5c
ptr continents = 0x4b8f78     # continent records, 32 of 0x14e bytes (0xa7 16-bit values) ; 0x41fe5d
i32 continent = 0                                                ; 0x41fe62
while continent < 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41ff48-0x41ff4b
    u16[continents + continent * 0x14e] = trunc16(continent)     # + 0x0 continent number ; 0x41fe64-0x41fe6a
    u16[continents + continent * 0x14e + 0x10] = 0     # other players' territories ; 0x41fe6e-0x41fe74
    u16[continents + continent * 0x14e + 0x12] = 0     # the viewer's territories ; 0x41fe7b-0x41fe81
    u16[continents + continent * 0x14e + 0x14] = 0     # unowned territories ; 0x41fe88-0x41fe8e
    u16[continents + continent * 0x14e + 0x16] = 0     # continent value ; 0x41fe95-0x41fe9b
    call 0x45f34c(continents + continent * 0x14e + 0x18, 0, 0x1c)     # C runtime memset (cdecl): + 0x18 level of each player, 7 x 32-bit ; 0x41fea2-0x41feb7
    call 0x45f34c(continents + continent * 0x14e + 0x106, 0, 0x1c)     # memset: + 0x106 ground and sea unit strength of each player, 7 x 32-bit ; 0x41feba-0x41fed2
    call 0x45f34c(continents + continent * 0x14e + 0x122, 0, 0x1c)     # memset: + 0x122 unit strength of each player, 7 x 32-bit ; 0x41fed5-0x41feed
    call 0x45f34c(continents + continent * 0x14e + 0x34, 0, 0xd2)     # memset: + 0x34 building family counts, 15 x 16-bit per player, 7 players ; 0x41fef0-0x41ff08
    u32[continents + continent * 0x14e + 0x13e] = 0     # queued ground unit strength ; 0x41ff0b-0x41ff13
    u32[continents + continent * 0x14e + 0x142] = 0     # queued unit strength ; 0x41ff1a-0x41ff22
    u32[continents + continent * 0x14e + 0x146] = 0                 ; 0x41ff29-0x41ff31
    u32[continents + continent * 0x14e + 0x14a] = 0                 ; 0x41ff38-0x41ff40
    continent = continent + 1                                    ; 0x41ff47
end
i32 number = 0                                                   ; 0x41ff51
while number <= sx16(i16[0x47fb68]) (signed)     # territory count; tested at 0x41ff87, entered there ; 0x41ff53, 0x41ff87-0x41ff90
    ptr territory = 0x4f241e + number * 0x6ce     # territory records, 0x6ce bytes each, from record 0 ; 0x41ff55-0x41ff5b
    i32 land_group = sx8(i8[territory + 0x5d8])     # kept       ; 0x41ff61
    call 0x45f34c(territory + 0x5d8, 0, 0x8a)     # C runtime memset (cdecl): bytes + 0x5d8 to + 0x661 ; 0x41ff68-0x41ff7b
    u8[territory + 0x5d8] = trunc8(land_group)     # the land group number put back ; 0x41ff7e-0x41ff80
    number = number + 1                                          ; 0x41ff86
end
frame pop edi; pop esi; pop ebx; pop ebp; ret                    ; 0x41ff92-0x41ff96
```
