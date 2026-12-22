# 0x43f2f2 WantedLevelsAddMissingSiteMaterials
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43f2f2 |
| Name | WantedLevelsAddMissingSiteMaterials |
| Range | 0x43f2f2-0x43f3b8 198 sha256:c6a33d4dde700ae859c421e84091d2ed81dcfbbeb58f3ee35a327dcfae604242 |
| System | 12 |
| File | 12_computer_players/0x43f2f2_WantedLevelsAddMissingSiteMaterials.md |
| Status | written |
| Build order | 2 |
| Tracker | 1344 |
| Rules | F33.15 (.344005) |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | none |
| Reads | territory+0x20:i8 owner; territory+0x21:i8 terrain; territory+0x154+32 x square:ptr building of square 0 to 35; building+2:u8 flags (4 switched on, 2 materials all received); building+4:i8 type (0x21 City Center); building+0x30+4r:u16 low half of the amount of resource r received (r 1 to 10; for iron the metal value of + 0x40 to + 0x4c through 0x443684); 0x4ed50c:player records (0x25e bytes, slots 0 to 6; the owner's record is passed, address used as a number); territory+0x670+4r:i32 wanted level of resource r |
| Writes | territory+0x670+4r:i32 wanted level of resource r, 1 to 10 (each site's missing amount added) |
| Random | none |
| Calls | 0x429641 PriceOfCityCenterByNumber; 0x4295cd PriceOfBuildingType; 0x443684 MetalValueOfResourceAmounts |
| Called by | 0x43f3b8 ColonySummaryAddTerritory |
| Data | none |
| Tests | T3-0x43f2f2-01 |

## What it does

Adds to a territory's wanted levels (+0x670 + 4 x resource, resources 1 to 10) what its switched-on building sites still lack (spec F33.15 .344005, F23.5 .208341): for each building with flag 4 set and flag 2 clear, its full price (0x429641 for a City Center, type 0x21, else 0x4295cd for the owner's record, type and terrain) less what it has received (+0x30 + 4 x resource), where for iron the received metal value (iron + 5 steel + 5 endurium + 10 triidium, 0x443684) is taken off instead. Each difference is worked on the low 16 bits, sign-extended, and added with no floor.

## How it is used

Called only by the territory summary 0x43f3b8, which first clears +0x670 and +0x69c; automatic shipping L-6 (0x44427c) later ships toward these levels.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x38; push ebx; push esi; push edi ; 0x43f2f2-0x43f2fa
ptr territory = argument 1 ; 0x43f2fb
i32 square = 0 ; 0x43f2fe-0x43f300
while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43f3a5-0x43f3a9
    ptr building = ptr[territory + 0x154 + square * 32] ; 0x43f303-0x43f309
    if building != 0 and (u8[building + 2] & 2) == 0 and (u8[building + 2] & 4) != 0     # materials not all received, switched on ; 0x43f310-0x43f326
        if sx8(i8[building + 4]) == 0x21     # City Center ; 0x43f328-0x43f32f
            PriceOfCityCenterByNumber 0x429641(building, address of i32 price[13] at [ebp - 0x38]) ; 0x43f331-0x43f33b
        else
            PriceOfBuildingType 0x4295cd(0x4ed50c + sx8(i8[territory + 0x20]) * 0x25e, sx8(i8[building + 4]), sx8(i8[territory + 0x21]), address of price)     # owner's player record, type, terrain ; 0x43f33d-0x43f35c
        end
        i32 resource = 1 ; 0x43f361
        while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43f39d-0x43f3a0
            if resource == 4     # iron ; 0x43f366-0x43f369
                i32 metal = MetalValueOfResourceAmounts 0x443684(building + 0x30)     # iron + 5 steel + 5 endurium + 10 triidium received ; 0x43f36b-0x43f36f
                i32[territory + 0x670 + resource * 4] = i32[territory + 0x670 + resource * 4] + sx16(trunc16(u16[price + 4 + resource * 4] - trunc16(metal))) ; 0x43f374-0x43f386
            else
                i32[territory + 0x670 + resource * 4] = i32[territory + 0x670 + resource * 4] + sx16(trunc16(u16[price + 4 + resource * 4] - u16[building + 0x30 + resource * 4])) ; 0x43f388-0x43f395
            end
            resource = resource + 1 ; 0x43f39c
        end
    end
    square = square + 1 ; 0x43f3a2
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x43f3af-0x43f3b5
```
