# 0x41b376 WarMinisterWantedBuildingChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41b376 |
| Name | WarMinisterWantedBuildingChoose |
| Range | 0x41b376-0x41b659 739 sha256:6452b3057d987e5a0fb47bf9d368d572ffe3e9e919d6984c5f5ae17fa0e6bbd7 |
| System | 12 |
| File | 12_computer_players/0x41b376_WarMinisterWantedBuildingChoose.md |
| Status | written |
| Build order | 5 |
| Tracker | 622 |
| Rules | F33.10 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the War minister's slot in the player record, player + 0x5a + 0x56 x slot) |
| Returns | i32@eax the building type the War minister wants: 33 City Center, 13 Factory, 25 Airport, 23 Shipyard, 31 Missile Base, the kept wish slot + 0x44, or 0 for none (the caller stores it at slot + 0x44) |
| Reads | 0x4b59ec-0x4b5cc2:i16 War minister's unit needs, 33 rows of 11 classes (value at 0x4b59ec + 22 x row + 2 x class; rows 0 to 31 continents, row 32 the whole colony; the address is used as a number): class 1 infantry, 2 artillery, 3 aircraft, 4 transport, 5 warship, 6 Command Corps, 7 scout, 8 colonizer; 0x4b5cbe whole-colony warheads (class 9); 0x4b6058:u32 War minister's building counts + 0x10 factories (family 4), counts 0x4b6048 + 60 x row + 4 x family, filled by 0x4138e1; 0x4b6064:u32 counts + 0x1c shipyards (family 7, Shipyard or Hydroport) by row; 0x4b6068:u32 counts + 0x20 airports (family 8) by row; 0x4b606c:u32 counts + 0x24 City Centers (family 9) by row; 0x4b67d8:u32 whole-colony factories; 0x4b67e4:u32 whole-colony shipyards; 0x4b67e8:u32 whole-colony airports; 0x4b67f0:u32 whole-colony Missile Bases (family 10); 0x4b4d60:the colony's territory list ring (the address is used as a number) and its first entry's territory pointer (u32[0x4b4d60]); territory + 0x22 (i8 continent) of that first territory; 0x4ed518:i32 player records + 0xc credits (0x4ed50c + 0x25e x player); 0x4b6804:ptr War minister's building site by player (re-read after each search); slot + 0x44 (i16 wished building type kept from an earlier turn) |
| Writes | 0x4b6804:ptr War minister's building site by player (7 x 4 bytes): the territory found by each search (0 when none), the launch site for a Missile Base, 0 before the random pick; not written when the earlier wish is kept or a Missile Base is wished with no site |
| Random | first generator x1 @0x41b625 |
| Calls | 0x4176bd ComputerPlayerBuildingSiteChoose; 0x41a076 WarMinisterWarheadLaunchSiteFind; 0x428d62 BuildingOfFamilyFind; 0x419fb8 WarMinisterWarheadTaskForceDestinationNext; 0x440696 FirstGeneratorNext |
| Called by | 0x41b97b WarMinisterScore |
| Data | none |
| Tests | T3-0x41b376-01 |

## What it does

Picks the building the War minister wants (spec F33.10): going through continents 0 to 31 and then the whole colony, the first of City Center, Factory, Airport and Shipyard whose condition holds and whose site search 0x4176bd finds a territory (kept in 0x4b6804 by player); then a Missile Base at a warhead task force's launch site without one, or a Missile Base anyway when warheads are needed and the War minister owns none; then an Airport anywhere when one was wanted with no site and none is owned. Otherwise it keeps the earlier wish, or with none, when the colony has 50 credits or more and the War minister owns no Factory, Shipyard or Airport, draws once: 0 or 1 Factory, 2 Shipyard, 3 Airport, 4 to 7 nothing.

## How it is used

The War minister's score step stores the result at slot + 0x44; the orders step places the building at the site 0x4b6804. It draws one number of the first generator, only at the end; its callees draw none.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x41b376-0x41b37e
i32 player = argument 1                                          ; 0x41b37f
ptr needs = 0x4b59ec     # War minister's unit needs: 33 rows (continents 0 to 31, row 32 the whole colony) of 11 i16 values by class ; 0x41b382
i32 airport_wanted_without_site = 0                              ; 0x41b387-0x41b389
i32 row = 0                                                      ; 0x41b38c
while row <= 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41b544-0x41b547
    # building counts of the War minister: 0x4b6048 + 60 x row + 4 x family (filled by the score step through 0x4138e1)
    # City Center: none on the row, and colonizers (class 8), Command Corps (class 6) or scouts (class 7) needed
    if u32[0x4b606c + row * 60] == 0 and (i16[needs + row * 22 + 0x10] != 0 or i16[needs + row * 22 + 0xc] != 0 or i16[needs + row * 22 + 0xe] != 0) ; 0x41b38e-0x41b3be
        i32 continent = row if row < 32 (signed), else -1 (any continent) ; 0x41b3c0-0x41b3c9
        u32[0x4b6804 + player * 4] = ComputerPlayerBuildingSiteChoose 0x4176bd(33 City Center, 0, 0x4b4d60 colony territory list, address of square, continent)     # building site, 0 when none ; 0x41b3cc-0x41b3df
        if u32[0x4b6804 + player * 4] != 0                       ; 0x41b3e6-0x41b3ee
            return 33     # City Center                           ; 0x41b3f0-0x41b3f5
        end
    end
    # Factory: fewer than 2 factories (family 4) on the row, and more wanted than it has
    if i32[0x4b6058 + row * 60] < 2 (signed)                     ; 0x41b3fa-0x41b409
        i32 factories_wanted = (sx16(i16[needs + row * 22 + 0x2]) + sx16(i16[needs + row * 22 + 0x4]) + 3) / 4     # infantry (class 1) + artillery (class 2) needs; signed division by 4 rounding toward zero (3 more is added to a negative sum before the shift) ; 0x41b40b-0x41b427
        if factories_wanted > i32[0x4b6058 + row * 60] (signed)   ; 0x41b42a-0x41b438
            continent = row if row < 32 (signed), else -1        ; 0x41b43a-0x41b443
            u32[0x4b6804 + player * 4] = ComputerPlayerBuildingSiteChoose 0x4176bd(13 Factory, 9, 0x4b4d60 colony territory list, address of square, continent) ; 0x41b446-0x41b459
            if u32[0x4b6804 + player * 4] != 0                   ; 0x41b460-0x41b468
                return 13     # Factory                          ; 0x41b46a-0x41b46f
            end
        end
    end
    # Airport: none (family 8) on the row, and aircraft (class 3) needed
    if u32[0x4b6068 + row * 60] == 0 and i16[needs + row * 22 + 0x6] != 0 ; 0x41b474-0x41b48e
        continent = row if row < 32 (signed), else -1            ; 0x41b490-0x41b499
        u32[0x4b6804 + player * 4] = ComputerPlayerBuildingSiteChoose 0x4176bd(25 Airport, 0, 0x4b4d60 colony territory list, address of square, continent) ; 0x41b49c-0x41b4af
        if u32[0x4b6804 + player * 4] != 0                       ; 0x41b4b6-0x41b4be
            return 25     # Airport                              ; 0x41b4c0-0x41b4c5
        end
        airport_wanted_without_site = 1                          ; 0x41b4ca
    end
    # Shipyard: none (family 7, Shipyard or Hydroport) on the row, and warships (class 5) or transports (class 4) needed
    if u32[0x4b6064 + row * 60] == 0 and (i16[needs + row * 22 + 0xa] != 0 or i16[needs + row * 22 + 0x8] != 0) ; 0x41b4d1-0x41b4f6
        continent = row if row < 32 (signed), else -1            ; 0x41b4f8-0x41b501
        i32 sea_continent = row if row < 32 (signed), else sx8(i8[u32[0x4b4d60] + 0x22])     # whole colony: the continent of the first territory in the colony's list ; 0x41b50e-0x41b51c
        u32[0x4b6804 + player * 4] = ComputerPlayerBuildingSiteChoose 0x4176bd(23 Shipyard, sea_continent, 0x4b4d60 colony territory list, address of square, continent) ; 0x41b504-0x41b509, 0x41b520-0x41b528
        if u32[0x4b6804 + player * 4] != 0                       ; 0x41b52f-0x41b537
            return 23     # Shipyard                             ; 0x41b539-0x41b53e
        end
    end
    row = row + 1                                                ; 0x41b543
end
# Missile Base: warheads (class 9) needed for the whole colony (row 32, 16-bit value 0x4b5cbe)
if i16[needs + 0x2d2] != 0                                       ; 0x41b54d-0x41b555
    while (ptr destination = WarMinisterWarheadTaskForceDestinationNext 0x419fb8(player)) != 0     # entered at this test (jump at 0x41b557); the next warhead task force's destination ; 0x41b557, 0x41b584-0x41b58e
        ptr launch_site = WarMinisterWarheadLaunchSiteFind 0x41a076(player, destination)     # territory to launch warheads at the destination from, 0 when none ; 0x41b559-0x41b560
        if launch_site != 0 and BuildingOfFamilyFind 0x428d62(launch_site, 10 Missile Base family, 0) == -1     # no Missile Base there, finished or not ; 0x41b562-0x41b571
            u32[0x4b6804 + player * 4] = launch_site             ; 0x41b573
            return 31     # Missile Base                         ; 0x41b57a-0x41b57f
        end
    end
    if u32[0x4b67f0] == 0     # the War minister owns no Missile Base (whole-colony row, family 10) ; 0x41b590-0x41b597
        return 31     # Missile Base; the site 0x4b6804 is left as it is ; 0x41b599-0x41b59e
    end
end
# an Airport was wanted on a row where no site was found: try anywhere, when the War minister owns no Airport at all
if airport_wanted_without_site != 0 and u32[0x4b67e8] == 0      ; 0x41b5a3-0x41b5b0
    u32[0x4b6804 + player * 4] = ComputerPlayerBuildingSiteChoose 0x4176bd(25 Airport, 0, 0x4b4d60 colony territory list, address of square, -1) ; 0x41b5b2-0x41b5c6
    if u32[0x4b6804 + player * 4] != 0                           ; 0x41b5cd-0x41b5d5
        return 25     # Airport                                  ; 0x41b5d7-0x41b5dc
    end
end
ptr slot = argument 2     # the War minister's slot in the player record ; 0x41b5de
if i16[slot + 0x44] != 0     # the wish kept from an earlier turn ; 0x41b5e1-0x41b5e6
    return sx16(i16[slot + 0x44])     # 0x4b6804 is not written  ; 0x41b5e8-0x41b5ef
end
u32[0x4b6804 + player * 4] = 0                                   ; 0x41b5f1-0x41b5f3
# random pick: credits 50 or more, and the War minister owns no Factory, Airport or Shipyard (whole-colony row)
if i32[0x4ed518 + player * 0x25e] >= 50 (signed) and u32[0x4b67d8] == 0 and u32[0x4b67e8] == 0 and u32[0x4b67e4] == 0 ; 0x41b5fa-0x41b623
    u32 draw = FirstGeneratorNext 0x440696() & 7                 ; 0x41b625-0x41b62a
    if draw < 2 (unsigned), return 13     # Factory, draws 0 and 1 ; 0x41b62d-0x41b630, 0x41b639-0x41b63e
    if draw == 2, return 23     # Shipyard                       ; 0x41b632, 0x41b640-0x41b645
    if draw == 3, return 25     # Airport                        ; 0x41b634-0x41b635, 0x41b647-0x41b64c
    return 0     # draws 4 to 7: no wish                         ; 0x41b637
end
return 0     # no wish                                           ; 0x41b64e
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 8     # returns the building type in eax ; 0x41b650-0x41b656
```
