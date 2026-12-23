# 0x414a20 ComputerPlayerEmptyTerritoriesRaze
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x414a20 |
| Name | ComputerPlayerEmptyTerritoriesRaze |
| Range | 0x414a20-0x414af8 216 sha256:5308029f05e9bab112215d9aa7f78a867aede6af5c64178dcf43fcb454ef51c8 |
| System | 12 |
| File | 12_computer_players/0x414a20_ComputerPlayerEmptyTerritoriesRaze.md |
| Status | written |
| Build order | 24 |
| Tracker | 516 |
| Rules | F33.16 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number p, 0 to 6); list:ptr@[ebp+0xc] (first entry of the colony's territory list ring; every caller passes 0x4b4d60) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x57e854-0x57e870:i32 finished City Center count per colony slot (7, indexed by p; read only in the dead City Center check); 0x57e870:i32 City Center victory target; 0x4ed50c:player records of 0x25e bytes (the address is used as a number: p's record passed to SendSkirineenResourceTrade 0x446234); entry + 0 (ptr territory), + 4 (ptr next entry); territory + 0x30 (u16 colonists), + 0x650 (i32 enemy strength that can reach it), + 0x60e (i32 own defense and colonist strength), + 0x154 + 32 x square (ptr building anchored on each of the 36 squares, 0 for none), + 0x3a + 4 x resource (i32 stock of resources 1 to 10), + 0x1a (i16 territory number) |
| Writes | none (SendBuildingDemolish 0x44587e and SendSkirineenResourceTrade 0x446234 write) |
| Random | first generator xN @0x414a89 loop |
| Calls | 0x4149dd ComputerPlayerTerritoryHasHousingOfRace; 0x428d62 BuildingOfFamilyFind; 0x440696 FirstGeneratorNext; 0x44587e SendBuildingDemolish; 0x446234 SendSkirineenResourceTrade |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411b81 PsychoPsusieTurn; 0x411f14 TechademusTurn |
| Data | none |
| Tests |  |

## What it does

Razes the colony's empty territories (F33.16 .351162): each territory of the list that has no housing building whose race byte equals p (0x4149dd) and no colonists (+0x30 = 0) is razed when the enemy strength that can reach it is above its defense and colonist strength (+0x650 > +0x60e), else when a raw draw of the first generator is even; razing sends a demolish order (command 22) for every square with a building, then sells each non-zero stock 1 to 10 to the Skirineen in full (command 41 with minus the stock). A City Center check that would keep the territory when p is one City Center short of winning asks for family 33 (0x428d62), which no building has, so it never applies.

## How it is used

Called each turn by the turn routines of Senator Bob 0x411652, William the Cool 0x411957 and Psycho Psusie 0x411b81, and by Techademus 0x411f14 only when the difficulty setting 0x47fb58 is 2 or more; Spyder the Spoiler 0x411d33 does not call it; every caller passes the colony's territory list 0x4b4d60. Draw order: one first-generator draw at 0x414a89 per territory, in list order, that is not passed over (housing of race p, colonists) and whose enemy strength is not above its defense and colonist strength; this covers the routine's own draws only, not any draws of its callees.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x414a20-0x414a26
ptr entry = argument 2     # list: first entry of the colony's territory list ring (every caller passes 0x4b4d60; 10-byte entries: + 0 territory, + 4 next entry) ; 0x414a27
ptr first_entry = entry     # local_0x4, the start and end of the walk ; 0x414a2a
while entry != first_entry     # tested at the end of each pass; the first pass always runs ; 0x414ae7-0x414aea
    ptr territory = u32[entry + 0]                               ; 0x414a2d
    # argument 1 is the player number p
    if ComputerPlayerTerritoryHasHousingOfRace 0x4149dd(territory, argument 1) != 0, go to next_territory     # a housing building whose race byte equals p: passed over ; 0x414a2f-0x414a3a
    i32 city_center_square = BuildingOfFamilyFind 0x428d62(territory, 0x21, 0)     # family 33, which no building has: always -1 ; 0x414a40-0x414a45
    if city_center_square + 1 != 0     # never true (City Centers are family 9) ; 0x414a4a-0x414a4b
        if i32[0x57e854 + argument 1 * 4] >= i32[0x57e870] - 1 (signed)     # 0x57e854 finished City Center count per colony slot; 0x57e870 City Center victory target ; 0x414a4d-0x414a60
            if i32[0x57e854 + argument 1 * 4] < i32[0x57e870] (signed), go to next_territory     # one City Center short of winning: kept ; 0x414a62-0x414a72
        end
    end
    if u16[territory + 0x30] != 0, go to next_territory     # colonists: only an empty territory is razed ; 0x414a74-0x414a79
    if i32[territory + 0x650] <= i32[territory + 0x60e] (signed)     # enemy strength that can reach it not above its own defense and colonist strength ; 0x414a7b-0x414a87
        u32 draw = FirstGeneratorNext 0x440696()                 ; 0x414a89
        if (draw & 1) != 0, go to next_territory     # odd: kept this turn (a 50% roll) ; 0x414a8e-0x414a90
    end
    i32 square = 0                                               ; 0x414a92
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x414aad-0x414ab0
        if u32[territory + 0x154 + square * 32] != 0     # building anchored on the square (shift by 5 wraps) ; 0x414a94-0x414aa1
            SendBuildingDemolish 0x44587e(territory, square, 0)     # command 22; the refund goes to the owner, its resources into this territory's stocks ; 0x414aa3-0x414aa7
        end
        square = square + 1                                      ; 0x414aac
    end
    i32 resource = 1                                             ; 0x414ab2
    while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x414adf-0x414ae2
        if i32[territory + 0x3a + resource * 4] != 0     # the territory's stock of the resource (1 Food to 10 Art), refunds included ; 0x414ab7-0x414abc
            i32 territory_number = sx16(i16[territory + 0x1a])   ; 0x414abe-0x414ac2
            i32 amount = 0 - i32[territory + 0x3a + resource * 4]     # negative: a sale of the whole stock (wraps) ; 0x414ac3-0x414ac9
            ptr player_record = 0x4ed50c + argument 1 * 0x25e     # 0x4ed50c player records of 0x25e bytes (the address is used as a number); the product keeps its lower 32 bits ; 0x414aca-0x414ad8
            SendSkirineenResourceTrade 0x446234(player_record, resource, amount, territory_number)     # command 41 ; 0x414ad9
        end
        resource = resource + 1                                  ; 0x414ade
    end
    next_territory: entry = u32[entry + 4]     # next entry      ; 0x414ae4
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8     # eax is left as the last call left it ; 0x414af0-0x414af5
```
