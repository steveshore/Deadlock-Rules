# 0x41f462 ContinentLandingValuesCompute
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41f462 |
| Name | ContinentLandingValuesCompute |
| Range | 0x41f462-0x41f55a 248 sha256:4fe477a26175bf62fdfab5b43164b7518cb02e1e8b34a55cf93814a79cd87df8 |
| System | 1 |
| File | 01_setup_world/0x41f462_ContinentLandingValuesCompute.md |
| Status | written |
| Build order | 0 |
| Tracker | 703 |
| Rules | F29.1 (.228350) |
| Arguments | cdecl; none |
| Returns | i32@eax the first continent (0 to 31) with the strictly highest value above 0, else 0; no caller uses it |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:ptr territory records, 0x6ce bytes each; 0x4f2aec:ptr territory record 1 (territory + 0x20:i8 owner, -1 none; + 0x22:i8 continent number); 0x4b8f78+0x4:u16 continent terrain mask (continent records 0x4b8f78 + 0x14e x continent); 0x4b8f78+0x6:i16 territories on the continent; 0x4b8f78+0x10:i16 territories owned by a colony; 0x4b8f78+0x16:i16 continent value |
| Writes | 0x4b8f78:u16 continent records, 32 x 0x14e bytes: + 0x6 territories on the continent, + 0x10 territories owned by a colony, + 0x12 and + 0x14 set to 0, + 0x16 continent value |
| Random | none |
| Calls | none |
| Called by | 0x41ddd2; 0x45cb34 LandingBestScoringTerritory; 0x45cda6 LandingTerritoryHoverText |
| Data | none |
| Tests |  |

## What it does

For each of the 32 continent records it counts the territories (records 1 to the territory count, both included) whose continent byte +0x22 is that continent (+0x6) and those of them with an owner (+0x10), clears +0x12 and +0x14, and sets the continent value +0x16 = +0x6 / (+0x10 + 1) (signed, rounds toward zero) + the terrain mask +0x4, kept to 16 bits. It returns the first continent with the strictly highest value above 0 (0 when none is above 0).

## How it is used

Run at the start of each computer landing pick (0x45cb34, F29.1 .228350), by the landing screen readout 0x45cda6, and by the unused 0x41ddd2; all three read the values +0x16 afterwards and none uses the returned continent number.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x41f462-0x41f468
ptr continents = 0x4b8f78     # continent records, 32 x 0x14e bytes (0xa7 16-bit values) ; 0x41f469
i32 best_value = 0                                               ; 0x41f46e
i32 best_continent = 0     # local [ebp-4]                       ; 0x41f470-0x41f472
i32 continent = 0                                                ; 0x41f475
while continent < 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41f4ac-0x41f4af
    u16[continents + continent * 0x14e + 0x10] = 0     # territories owned by a colony ; 0x41f477-0x41f47d
    u16[continents + continent * 0x14e + 0x12] = 0               ; 0x41f484-0x41f48a
    u16[continents + continent * 0x14e + 0x6] = 0     # territories on the continent ; 0x41f491-0x41f497
    u16[continents + continent * 0x14e + 0x14] = 0               ; 0x41f49e-0x41f4a4
    continent = continent + 1                                    ; 0x41f4ab
end
ptr territory = 0x4f2aec     # territory record 1                ; 0x41f4b1
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # territory count: records 1 to the count, both included; tested before each pass ; 0x41f4b6, 0x41f4e3-0x41f4f8
    i32 its_continent = sx8(i8[territory + 0x22])                ; 0x41f4b8
    if its_continent < 32 (signed)     # no lower bound: a record with no continent (-1, a record with no blocks, 0x41fae9) counts into continent row -1, the 16-bit values before the table (its +0x6 is 0x4b8e30, inside allocation entry 51's name); such a record has no owner, so its +0x10 is never touched; no effect on play ; 0x41f4bc-0x41f4bf
        if sx8(i8[territory + 0x20]) != -1     # owned by a colony ; 0x41f4c1-0x41f4c6
            u16[continents + its_continent * 0x14e + 0x10] = trunc16(u16[continents + its_continent * 0x14e + 0x10] + 1) ; 0x41f4c8-0x41f4ce
        end
        u16[continents + its_continent * 0x14e + 0x6] = trunc16(u16[continents + its_continent * 0x14e + 0x6] + 1) ; 0x41f4d3-0x41f4d9
    end
    territory = territory + 0x6ce                                ; 0x41f4de
end
continent = 0                                                    ; 0x41f4fa
while continent < 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41f54c-0x41f54f
    i32 count = sx16(i16[continents + continent * 0x14e + 0x6])  ; 0x41f4fc-0x41f502
    i32 divisor = sx16(i16[continents + continent * 0x14e + 0x10]) + 1 ; 0x41f507-0x41f513
    i32 quotient = count / divisor     # idiv: signed, rounds toward zero, quotient kept ; 0x41f515-0x41f516
    u16 value = trunc16(quotient + u16[continents + continent * 0x14e + 0x4])     # + terrain mask 16-bit value ; 0x41f518-0x41f51e
    u16[continents + continent * 0x14e + 0x16] = value     # continent value ; 0x41f523-0x41f529
    if best_value < sx16(i16[continents + continent * 0x14e + 0x16]) (signed)     # strictly higher: the first continent wins a tie ; 0x41f52e-0x41f53b
        best_value = sx16(i16[continents + continent * 0x14e + 0x16]) ; 0x41f53d-0x41f543
        best_continent = continent                               ; 0x41f548
    end
    continent = continent + 1                                    ; 0x41f54b
end
return best_continent                                            ; 0x41f551
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret           ; 0x41f554-0x41f559
```
