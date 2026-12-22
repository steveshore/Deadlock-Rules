# 0x41ffd9 ComputerPlayerSeenUnitStrengthsCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41ffd9 |
| Name | ComputerPlayerSeenUnitStrengthsCount |
| Range | 0x41ffd9-0x420190 439 sha256:58c3be3f21da341e6832ce39ad92ce35ee6469af7fa999a3ed278536ccf35359 |
| System | 12 |
| File | 12_computer_players/0x41ffd9_ComputerPlayerSeenUnitStrengthsCount.md |
| Status | written |
| Build order | 4 |
| Tracker | 714 |
| Rules | F33.15 .461704 |
| Arguments | stdcall ret 4; viewer:i32@[ebp+8] (player number of the computer player whose view is counted, 0 to 6) |
| Returns | none |
| Reads | 0x56545e:unit records, 560 of 0x5c bytes (the address is used as a number for the loop start); 0x571d9e:end of the unit records (the address is used as a number for the loop end); unit+0x6:i8 unit type; unit+0x7:i8 class; unit+0x8:i8 owner (player number); unit+0x38:ptr start-of-turn territory; 0x498550:i8 unit table byte 16 move points (24-byte records from 0x498540, by unit type); 0x498551:i8 unit table byte 17 move type (1 ground, 2 sea, 3 air; 24-byte records from 0x498540, by unit type); territory+0x22:i8 continent number (not checked); 0x4b8f78:continent records, 32 x 0x14e bytes, continent c at 0x4b8f78 + 0x14e x c (the address is used as a number); 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number for the loop end); 0x4f2aec:territory record 1 (the address is used as a number for the loop start); territory+0x1c:u32 flags (bit 0x1000 << player: reached, set by 0x422f48); and the fields in Writes, which are added to |
| Writes | 0x4b8f78+0x106:i32 ground and sea unit strength per player (7 x 4 bytes, by the unit's owner); 0x4b8f78+0x122:i32 unit strength of all units per player (7 x 4 bytes); territory+0x616:i32 the viewer's unit strength; territory+0x612:i32 the viewer's ground and sea unit strength; territory+0x5f8:u16 the viewer's unit count per class (2 x class); territory+0x648:i32 other players' unit strength; territory+0x644:i32 other players' ground and sea unit strength; territory+0x62a:u16 other players' unit count per class (2 x class); territory+0x654:u16 bit 1 << owner per player with a unit able to spy there; territory+0x61e:i32 the viewer's unit strength that can reach the territory; territory+0x61a:i32 the viewer's ground and sea unit strength that can reach it; territory+0x650:i32 other players' unit strength that can reach it; territory+0x64c:i32 other players' ground and sea unit strength that can reach it; territory+0x1c:u32 flag bit 0x1000 << owner (through ReachableTerritoriesSearch 0x422f48) |
| Random | none |
| Calls | 0x41ff97 TerritoryWherePlayerSeesUnit; 0x4239ff StrengthOfMapUnit; 0x455cc5 SpyMissionAllowedForUnit; 0x422f48 ReachableTerritoriesSearch |
| Called by | 0x4206f5 ComputerPlayerTerritoryCountsUpdate |
| Data | units.csv |
| Tests |  |

## What it does

The unit counts step of the territory counts 0x4206f5 (spec .461704): for every unit the viewer sees (0x41ff97), adds its strength (0x4239ff) to its continent's per-owner sums and, in the territory where the viewer sees it, to the viewer's or the other players' strength, class count and ground-and-sea strength, and marks an owner able to spy there (0x455cc5). Then it searches the territories the unit can reach from its start-of-turn territory (0x422f48 with its move points and move type) and adds the strength to each one's reach sums, the viewer's or the other players'.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx, esi, edi     ; 0x41ffd9-0x41ffe1
# i32 viewer = argument 1 ([ebp + 8], player number of the computer player whose view is counted), read where it is used
ptr unit = 0x56545e     # unit records, 560 of 0x5c bytes; the address is used as a number ; 0x41ffe2
while unit < 0x571d9e (unsigned)     # 0x571d9e end of the unit records; tested before each pass; continue goes to the step at the end ; 0x41ffe7, 0x42017b-0x420181
{
    ptr territory = TerritoryWherePlayerSeesUnit 0x41ff97(unit, viewer)     # 0 for an empty record or a unit the viewer does not see ; 0x41ffec-0x41fff5
    if territory == 0, continue                                  ; 0x41fff8-0x41fffa
    ptr continent = 0x4b8f78 + sx8(i8[territory + 0x22]) * 0x14e     # continent record of the territory; signed product, lower 32 bits; the continent number is not checked ; 0x420000-0x420013
    i32 strength = StrengthOfMapUnit 0x4239ff(unit)              ; 0x420016-0x42001c
    i32 ground_or_sea = (sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24]) == 1)     # unit table byte 17 move type 1 ground: 1, else 0 ; 0x42001e-0x420034
    ground_or_sea = ground_or_sea | (sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24]) == 2)     # or move type 2 sea ; 0x420036-0x42004e
    if ground_or_sea != 0, i32[continent + 0x106 + sx8(i8[unit + 0x8]) * 4] = i32[continent + 0x106 + sx8(i8[unit + 0x8]) * 4] + strength     # ground and sea unit strength of the unit's owner ; 0x420050-0x42005b
    i32[continent + 0x122 + sx8(i8[unit + 0x8]) * 4] = i32[continent + 0x122 + sx8(i8[unit + 0x8]) * 4] + strength     # unit strength of all units of the owner ; 0x420062-0x420069
    if sx8(i8[unit + 0x8]) == viewer     # the viewer's own unit ; 0x420070-0x420077
    {
        i32[territory + 0x616] = i32[territory + 0x616] + strength     # the viewer's unit strength here ; 0x420079-0x42007c
        u16[territory + 0x5f8 + sx8(i8[unit + 0x7]) * 2] = trunc16(u16[territory + 0x5f8 + sx8(i8[unit + 0x7]) * 2] + 1)     # the viewer's unit count of the unit's class ; 0x420082-0x420089
        if ground_or_sea != 0, i32[territory + 0x612] = i32[territory + 0x612] + strength     # the viewer's ground and sea unit strength ; 0x420091-0x42009e
    }
    else
    {
        i32[territory + 0x648] = i32[territory + 0x648] + strength     # other players' unit strength here ; 0x4200a0-0x4200a3
        u16[territory + 0x62a + sx8(i8[unit + 0x7]) * 2] = trunc16(u16[territory + 0x62a + sx8(i8[unit + 0x7]) * 2] + 1)     # other players' unit count of the class ; 0x4200a9-0x4200b0
        if ground_or_sea != 0, i32[territory + 0x644] = i32[territory + 0x644] + strength     # other players' ground and sea unit strength ; 0x4200b8-0x4200bf
    }
    if SpyMissionAllowedForUnit 0x455cc5(unit) != 0, u16[territory + 0x654] = u16[territory + 0x654] | trunc16(1 << u8[unit + 0x8])     # the owner's bit: a unit able to spy is here ; 0x4200c5-0x4200dc
    u32 reach_flag = 0x1000 << u8[unit + 0x8]     # wraps ; 0x4200e3-0x4200eb
    ReachableTerritoriesSearch 0x422f48(u32[unit + 0x38], sx8(i8[0x498550 + sx8(i8[unit + 0x6]) * 24]), sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24]), sx8(i8[unit + 0x8]), reach_flag)     # from the start-of-turn territory, with unit table byte 16 move points and byte 17 move type; clears reach_flag in every territory, then sets it in each one reached ; 0x4200ed-0x420116
    ptr reached = 0x4f2aec     # territory record 1 ; 0x42011b
    while reached <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # territories 1 to the territory count; tested before each pass ; 0x420120, 0x420161-0x420176
    {
        if (u32[reached + 0x1c] & (0x1000 << u8[unit + 0x8])) != 0     # the unit can reach this territory ; 0x420122-0x42012f
        {
            if sx8(i8[unit + 0x8]) == viewer                     ; 0x420131-0x420138
            {
                i32[reached + 0x61e] = i32[reached + 0x61e] + strength     # the viewer's unit strength that can reach ; 0x42013a
                if ground_or_sea != 0, i32[reached + 0x61a] = i32[reached + 0x61a] + strength     # the viewer's ground and sea strength that can reach ; 0x420140-0x42014a
            }
            else
            {
                i32[reached + 0x650] = i32[reached + 0x650] + strength     # other players' unit strength that can reach ; 0x42014c
                if ground_or_sea != 0, i32[reached + 0x64c] = i32[reached + 0x64c] + strength     # other players' ground and sea strength that can reach ; 0x420152-0x420156
            }
        }
        reached = reached + 0x6ce                                ; 0x42015c
    }
    unit = unit + 0x5c                                           ; 0x420178
}
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4 ; 0x420187-0x42018d
```
