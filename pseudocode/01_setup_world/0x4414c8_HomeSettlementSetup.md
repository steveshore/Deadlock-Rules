# 0x4414c8 HomeSettlementSetup
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4414c8 |
| Name | HomeSettlementSetup |
| Range | 0x4414c8-0x441680 440 sha256:2fada2da75f553c4e8b17f24bf9e12878284a12730fa7f5233bff4ebfad1f4ea |
| System | 1 |
| File | 01_setup_world/0x4414c8_HomeSettlementSetup.md |
| Status | written |
| Build order | 7 |
| Tracker | 1394 |
| Rules | T5; Formulas 29; 35 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number, 0 to 6); territory:ptr@[ebp+0xc] (the player's home territory record) |
| Returns | none |
| Reads | 0x4ed50c:player records of 0x25e bytes (the address is used as a number): record + 1 (i8 player type, 3 or more a computer), + 2 (i8 race), + 0xc (i32 treasury, read to double); 0x4a16fc:ptr format text "%s Landing"; 0x4a1068:ptr race name strings (one 32-bit pointer per race); 0x47fb5c:u8 computer flags (bits 0x08 race values -20, 0x40 computers ally against humans, 0x80 extra starting resources); 0x47fb5d:u8 computer flags second byte (bits 0x01 race values +20, 0x02 extra people, 0x04 Orbital Surveillance, 0x08 start with technology); 0x498f54:technology record 22 Orbital Surveillance (the address is used as a number); 0x498c0c:technology record 1 Nuclear Fusion (the address is used as a number); 0x498c34:technology record 2 Synthetic Fertilizer (the address is used as a number); 0x498c84:technology record 4 Metallurgy (the address is used as a number); 0x498c5c:technology record 3 Electronics (the address is used as a number); territory + 0x1a (u16 territory number), + 0x30 (u16 population, read to double), + 0x3a + 4 x resource (i32 stocks, read to double) |
| Writes | player record + 6 (u16 home territory number), + 0xc (i32 treasury, doubled with extra starting resources); territory + 0 (name text, "<race> Landing" by sprintf 0x461e8c), + 0x20 (i8 owner), + 0x30 (u16 population 400, doubled to 800 with extra people), + 0x35 (u8 energy % 100), + 0x38 (u16 last turn's colonists 400), + 0x3a + 4 x resource (i32 stocks: food + 0x3e 100, energy + 0x42 100, wood + 0x46 75, iron + 0x4a 150; all 11 doubled with extra starting resources); 0x4b526c:i32 attack odds, 7 x 7 x 32-bit at 28 x player + 4 x enemy (with flag 0x40: each computer's row gets 1 for every computer, itself included, and -1 for every other slot) |
| Random | none |
| Calls | 0x461e8c; 0x4294c2 AutomaticBuildingPlace; 0x422656 UnitCreateInTerritory; 0x441497 SetupRaceValuesAdjust; 0x44de3b TechnologyLearn; 0x4281d3 TerritoryWorkersAssignAutomatically |
| Called by | 0x441680 NewGamePlayersAndWorldSetup |
| Data | buildings.csv; units.csv; technologies.csv; strings.json#tables.string_pointers; setup.json#tables.skill_flags |
| Tests |  |

## What it does

Sets up one player's home territory at the start of a new game (spec Formulas 29 and 35): names it "<race> Landing", gives it the owner, 400 colonists, 100 food, 75 wood, 100 energy and 150 iron, places a Housing and a City Center (0x4294c2) and creates a Colonizer; for a computer player (type 3 or more) it then applies the computer advantages of the flags 0x47fb5c in this order: race values -20, race values +20, doubled treasury and stocks with a Laser Defense, another Housing with doubled population, Orbital Surveillance, the four free technologies, and the alliance against the humans in the attack odds table. Last it puts the territory's colonists to work (0x4281d3).

## How it is used

Called by the new-game setup 0x441680 for every slot whose player type is not 0, with the player's home territory (player record + 6), after the treasury is set to 500; the alliance loop runs again for each computer player and writes the same values each time.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x4414c8-0x4414cd
ptr territory = argument 2     # the player's home territory record ; 0x4414ce
i32 player = argument 1     # player number, 0 to 6              ; 0x4414d1
ptr players = 0x4ed50c     # player records of 0x25e bytes       ; 0x4414d4
# the player's record is players + player * 0x25e (written below as record)
i32 offset = player * 0x12f     # signed, lower 32 bits kept; used as offset * 2 ; 0x4414d9
u16 number = u16[territory + 0x1a]     # territory number        ; 0x4414df
u16[players + offset * 2 + 6] home territory = number            ; 0x4414e3
offset = player * 0x12f                                          ; 0x4414e8
i32 race = sx8(i8[players + offset * 2 + 2])     # record + 2 race ; 0x4414ee
call 0x461e8c(territory, u32[0x4a16fc] "%s Landing", u32[0x4a1068 + race * 4] race name)     # sprintf: the territory's name (+0) becomes for example "Human Landing"; cdecl, caller removes 12 bytes ; 0x4414f3-0x441506
u16[territory + 0x30] population = 400                           ; 0x441509
u16[territory + 0x38] last turn's colonists = 400                ; 0x44150f
u8[territory + 0x20] owner = trunc8(player)                      ; 0x441515-0x441517
i32[territory + 0x3e] food stock = 100                           ; 0x44151a
i32[territory + 0x46] wood stock = 75                            ; 0x441521
i32[territory + 0x42] energy stock = 100                         ; 0x441528
i32[territory + 0x4a] iron stock = 150                           ; 0x44152f
u8[territory + 0x35] energy % = 100                              ; 0x441536
AutomaticBuildingPlace 0x4294c2(territory, 1)     # places a Housing               ; 0x44153a-0x44153d
AutomaticBuildingPlace 0x4294c2(territory, 0x21)     # places a City Center (33)   ; 0x441542-0x441545
UnitCreateInTerritory 0x422656(territory, player, 0x18)     # a Colonizer (unit 24) ; 0x44154a-0x44154e
offset = player * 0x12f                                          ; 0x441553
i32 type = sx8(i8[players + offset * 2 + 1])     # record + 1 player type ; 0x441559
if type >= 3 (signed)     # a computer player: the computer advantages (flags 0x47fb5c) ; 0x44155e-0x441561
    if (u8[0x47fb5c] computer flags & 0x08) != 0     # race values -20 ; 0x441567-0x44156e
        SetupRaceValuesAdjust 0x441497(player, -20)              ; 0x441570-0x441573
    end
    if (u8[0x47fb5d] computer flags second byte & 0x01) != 0     # flag 0x100: race values +20 ; 0x441578-0x44157f
        SetupRaceValuesAdjust 0x441497(player, 20)               ; 0x441581-0x441584
    end
    if (u8[0x47fb5c] computer flags & 0x80) != 0     # extra starting resources ; 0x441589-0x441590
        offset = player * 0x12f                                  ; 0x441592
        i32[players + offset * 2 + 0xc] treasury = i32[players + offset * 2 + 0xc] << 1     # doubled, wraps ; 0x441598
        i32 resource = 0                                         ; 0x44159c
        while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44159e-0x4415a6
            i32[territory + 0x3a + resource * 4] stock = i32[territory + 0x3a + resource * 4] << 1     # resources 0 money to 10 art doubled, wraps ; 0x44159e
            resource = resource + 1                              ; 0x4415a2
        end
        AutomaticBuildingPlace 0x4294c2(territory, 0x1c)     # places a Laser Defense (28) ; 0x4415a8-0x4415ab
    end
    if (u8[0x47fb5d] computer flags second byte & 0x02) != 0     # flag 0x200: extra people ; 0x4415b0-0x4415b7
        AutomaticBuildingPlace 0x4294c2(territory, 1)     # places another Housing ; 0x4415b9-0x4415bc
        u16[territory + 0x30] population = trunc16(u16[territory + 0x30] << 1)     # 800; +0x38 stays 400 ; 0x4415c1
    end
    if (u8[0x47fb5d] computer flags second byte & 0x04) != 0     # flag 0x400: Orbital Surveillance ; 0x4415c5-0x4415cc
        TechnologyLearn 0x44de3b(player, 0x498f54)     # technology record 22 Orbital Surveillance ; 0x4415ce-0x4415d4
    end
    if (u8[0x47fb5d] computer flags second byte & 0x08) != 0     # flag 0x800: start with technology ; 0x4415d9-0x4415e0
        TechnologyLearn 0x44de3b(player, 0x498c0c)     # technology record 1 Nuclear Fusion ; 0x4415e2-0x4415e8
        TechnologyLearn 0x44de3b(player, 0x498c34)     # technology record 2 Synthetic Fertilizer ; 0x4415ed-0x4415f3
        TechnologyLearn 0x44de3b(player, 0x498c84)     # technology record 4 Metallurgy ; 0x4415f8-0x4415fe
        TechnologyLearn 0x44de3b(player, 0x498c5c)     # technology record 3 Electronics ; 0x441603-0x441609
    end
    if (u8[0x47fb5c] computer flags & 0x40) != 0     # computers ally against humans ; 0x44160e-0x441615
        i32 row = 0                                              ; 0x441617
        while row < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x441619-0x441671
            offset = row * 0x12f                                 ; 0x441619
            i32 row_type = sx8(i8[players + offset * 2 + 1])     # player type of slot row ; 0x44161f
            if row_type >= 3 (signed)     # only a computer's row is written ; 0x441624-0x441627
                i32 column = 0                                   ; 0x441629
                while column < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44162b-0x44166b
                    i32 cell_offset = column * 0x12f             ; 0x44162b
                    i32 column_type = sx8(i8[players + cell_offset * 2 + 1]) ; 0x441631
                    if column_type >= 3 (signed)                 ; 0x441636-0x441639
                        ptr odds_row = 0x4b526c + (row * 8 - row) * 4     # attack odds row: 7 x 32-bit per player ; 0x44163b-0x441642
                        i32[odds_row + column * 4] attack odds = 1     # computer to computer, itself included ; 0x441649
                    else                                         ; 0x441650
                        ptr odds_row_human = 0x4b526c + (row * 8 - row) * 4 ; 0x441652-0x441659
                        i32[odds_row_human + column * 4] attack odds = -1     # toward a human or an empty slot (type below 3) ; 0x441660
                    end
                    column = column + 1                          ; 0x441667
                end
            end
            row = row + 1                                        ; 0x44166d
        end
    end
end
TerritoryWorkersAssignAutomatically 0x4281d3(territory)        ; 0x441673-0x441674
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x441679-0x44167d
```
