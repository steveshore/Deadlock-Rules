# 0x420190 ComputerPlayerSeenBuildingsCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x420190 |
| Name | ComputerPlayerSeenBuildingsCount |
| Range | 0x420190-0x420332 418 sha256:e3634284a3f372fff838880302b61d117092d152ea12d0547150fa60850bf14c |
| System | 12 |
| File | 12_computer_players/0x420190_ComputerPlayerSeenBuildingsCount.md |
| Status | written |
| Build order | 5 |
| Tracker | 715 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; viewer:i32@[ebp+8] (player number of the computer player whose view is counted, 0 to 6) |
| Returns | none |
| Reads | 0x521e3e:building records, 1,000 of 0x114 bytes (the address is used as a number for the loop start); 0x56545e:end of the building records (the address is used as a number for the loop end); building+0x4:i8 building type (0 unused, 33 City Center); building+0x5:i8 family; building+0x8:i16 territory number; building+0x23:i8 unit queue places 0 to 3 (unit type, 0 empty); 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number); territory+0x20:i8 owner (-1 none); territory+0x22:i8 continent number; territory+0x66:i8 seen level per player (7 bytes, 0 to 4); 0x4b8f78:continent records, 32 x 0x14e bytes, continent c at 0x4b8f78 + 0x14e x c (the address is used as a number); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540, by unit type); 0x498551:i8 unit table byte 17 move type (1 ground, 2 sea, 3 air; 24-byte records from 0x498540, by unit type); and the fields in Writes, which are added to |
| Writes | 0x4b8f78+0x34:u16 family counts per owner (continent + 0x34 + 30 x owner + 2 x family); 0x4b8f78+0x142:i32 queued unit strength of the continent; 0x4b8f78+0x13e:i32 queued ground unit strength of the continent; territory+0x5da:u16 building count per family (2 x family); territory+0x5f8:u16 unit count per class (2 x class); territory+0x626:i32 queued unit strength; territory+0x622:i32 queued ground unit strength; territory+0x60e:i32 the viewer's defense and colonist strength; territory+0x640:i32 other players' defense and colonist strength |
| Random | none |
| Calls | 0x423a76 StrengthOfNewUnitOfType |
| Called by | 0x4206f5 ComputerPlayerTerritoryCountsUpdate |
| Data | buildings.csv; units.csv |
| Tests |  |

## What it does

The building counts step of the territory counts 0x4206f5 (spec .344005): every building in an owned territory that the viewer has seen at level 3 or more, and every City Center, adds 1 to its territory's family count and its continent's family count of the territory's owner. At level 3 or more a defense (family 14) adds its strength (0x423a76, unit type = building type - 9) to the viewer's or the other players' defense strength, and at level 4 the units queued in families 4, 7, 8 and 9 add to the class counts and queued strengths of the territory and its continent.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx, esi, edi ; 0x420190-0x420198
# i32 viewer = argument 1 ([ebp + 8], player number of the computer player whose view is counted), read where it is used
ptr building = 0x521e3e     # building records, 1,000 of 0x114 bytes; the address is used as a number ; 0x420199
while building < 0x56545e (unsigned)     # 0x56545e end of the building records; tested before each pass ; 0x42019e, 0x42031d-0x420323
{
    if u8[building + 0x4] == 0, go to next_building     # unused record (building type 0) ; 0x4201a3-0x4201a7
    ptr territory = 0x4f241e + sx16(i16[building + 0x8]) * 0x6ce     # the building's territory; signed product, lower 32 bits ; 0x4201ad-0x4201b7
    if sx8(i8[territory + 0x20]) == -1, go to next_building     # the territory has no owner ; 0x4201bd-0x4201c2
    if sx8(i8[territory + 0x66 + viewer]) < 3 and sx8(i8[building + 0x4]) != 0x21, go to next_building     # seen level of the viewer below 3 (signed) and not a City Center (type 33) ; 0x4201c8-0x4201dc
    if sx8(i8[territory + 0x22]) >= 0x20 (unsigned), go to next_building     # continent number -1 or 32 or more: the building is not counted at all ; 0x4201e2-0x4201e9
    ptr continent = 0x4b8f78 + sx8(i8[territory + 0x22]) * 0x14e     # continent record; signed product, lower 32 bits ; 0x4201ef-0x4201ff
    i32 owner = sx8(i8[territory + 0x20])     # the territory's owner ; 0x420202
    u16[continent + 0x34 + owner * 30 + sx8(i8[building + 0x5]) * 2] = trunc16(u16[continent + 0x34 + owner * 30 + sx8(i8[building + 0x5]) * 2] + 1)     # the continent's count of the building's family for that owner (15 16-bit values per owner) ; 0x420206-0x420217
    u16[territory + 0x5da + sx8(i8[building + 0x5]) * 2] = trunc16(u16[territory + 0x5da + sx8(i8[building + 0x5]) * 2] + 1)     # the territory's count of the family ; 0x42021c-0x420220
    if sx8(i8[territory + 0x66 + viewer]) < 3 (signed), go to next_building     # a City Center seen below level 3 adds only the two counts ; 0x420228-0x420233
    u8 family = u8[building + 0x5]                               ; 0x420239
    if family == 4 or family is 7, 8 or 9     # factories, Shipyard and Hydroport, Airport and Military Airbase, City Center (unsigned byte arithmetic: family - 7 below 3) ; 0x42023c-0x420244
    {
        if sx8(i8[territory + 0x66 + viewer]) < 4 (signed), go to next_building     # the queue is counted only at seen level 4 ; 0x42027f-0x42028a
        i32 place = 0                                            ; 0x420290
        while place < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42030e-0x420311
        {
            i32 unit_type = sx8(i8[building + 0x23 + place])     # unit type in queue place 0 to 3, 0 empty ; 0x420292-0x420297
            if unit_type != 0                                    ; 0x42029a-0x42029c
            {
                i32 unit_class = sx8(i8[0x49854b + unit_type * 24])     # unit table byte 11 class ; 0x42029e-0x4202ac
                i32 unit_strength = StrengthOfNewUnitOfType 0x423a76(owner, unit_type)     # owner = the territory's owner ; 0x4202af-0x4202b7
                u16[territory + 0x5f8 + unit_class * 2] = trunc16(u16[territory + 0x5f8 + unit_class * 2] + 1)     # unit count of the class, whoever owns the territory ; 0x4202bc-0x4202bf
                i32[territory + 0x626] = i32[territory + 0x626] + unit_strength     # queued unit strength ; 0x4202c7
                if sx8(i8[0x498551 + unit_type * 24]) == 1, i32[territory + 0x622] = i32[territory + 0x622] + unit_strength     # unit table byte 17 move type 1 ground: queued ground strength ; 0x4202cd-0x4202de
                if continent != 0     # always true here (checked above) ; 0x4202e4-0x4202e8
                {
                    i32[continent + 0x142] = i32[continent + 0x142] + unit_strength     # the continent's queued unit strength ; 0x4202ea-0x4202ed
                    if sx8(i8[0x498551 + unit_type * 24]) == 1, i32[continent + 0x13e] = i32[continent + 0x13e] + unit_strength     # the continent's queued ground strength ; 0x4202f3-0x420307
                }
            }
            place = place + 1                                    ; 0x42030d
        }
    }
    else if family == 14     # defenses (other families add nothing more) ; 0x420246-0x420248
    {
        i32 defense_strength = StrengthOfNewUnitOfType 0x423a76(owner, sx8(i8[building + 0x4]) - 9)     # building types 28 to 30 give unit types 19 to 21 ; 0x42024e-0x42025b
        if sx8(i8[territory + 0x20]) == viewer                   ; 0x420260-0x420267
        {
            i32[territory + 0x60e] = i32[territory + 0x60e] + defense_strength     # the viewer's defense and colonist strength ; 0x420269-0x42026f
        }
        else
        {
            i32[territory + 0x640] = i32[territory + 0x640] + defense_strength     # other players' defense and colonist strength ; 0x420274-0x42027a
        }
    }
    next_building: building = building + 0x114                                  ; 0x420317
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x420329-0x42032f
```
