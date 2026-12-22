# 0x440045 RiotEffectsOnTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x440045 |
| Name | RiotEffectsOnTerritory |
| Range | 0x440045-0x440114 207 sha256:8540d9a243d1e47921b6fefebecbd4259f4c554bbce19d890bb11ec909e429b1 |
| System | 5 |
| File | 05_colonists/0x440045_RiotEffectsOnTerritory.md |
| Status | written |
| Build order | 7 |
| Tracker | 1365 |
| Rules | Formulas 28; F28.4 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record of the riot); killed:u16@[ebp+0xc] (colonists killed; the callers push a 32-bit number and the lower 16 bits are used) |
| Returns | none |
| Reads | 0x4979a4:u32 building catalog name pointer (40-byte records, + 0, by building type); 0x4ed50c:player records of 0x25e bytes (the address is used as a number to form the owner's record); territory + 0x20 (i8 owner), + 0x21 (i8 terrain), + 0x27 (i8 morale), + 0x30 (u16 population), + 0x154 + 32 x square (ptr building record of each of the 36 squares); building + 4 (i8 type), + 0x14 (i16 labor left) |
| Writes | territory + 0x30 (u16 population, less the killed colonists, wraps); building + 0x14 (u16 labor left, the damage) |
| Random | second generator xN @0x440076 loop |
| Calls | 0x440678 RandomBelowLimit; 0x4295cd PriceOfBuildingType; 0x437021 EventMessagePost |
| Called by | 0x4401ae RiotsAndDefectionsInTerritory; 0x448560 SkirineenScandalRoll |
| Data | buildings.csv |
| Tests | T3-0x440045-01 |

## What it does

Applies a riot to a territory (spec F28.4, Formulas 28): the population loses the killed colonists (16-bit, wraps, no floor), then for each of the 36 squares that holds a building one draw below 100 ("DoRiot") hits the building when it is at most (100 - morale) / 4, rounded toward zero, so the chance is that + 1 %. A hit building's labor left becomes the lower of its labor left + half its full labor cost (0x4295cd for the owner, type and terrain; half rounded toward zero) and the full labor cost, and the owner gets message 61 with the building's name.

## How it is used

Called by the riot of the morale step 0x4401ae (killed = 50 x unhappy icons) and by a scandal riot 0x448560 (killed = random below colonists + 3, divided by 4), each right after message 62.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x38; push ebx; push esi; push edi     # 0x38 bytes of locals ; 0x440045-0x44004d
ptr territory = argument 1                                           ; 0x44004e
u16 killed = u16 argument 2     # colonists killed                   ; 0x440051
u16[territory + 0x30] population = trunc16(u16[territory + 0x30] - killed)     # wraps, no floor at 0 ; 0x440055
i32 square = 0                                                       ; 0x440059
while square < 36 (signed)     # squares 0 to 35; tested after each pass, square starts at 0 ; 0x440102-0x440105
    i32 offset = square << 5     # 32 bytes per square               ; 0x44005b-0x44005d
    ptr building = u32[territory + offset + 0x154]     # building record of the square, 0 when empty ; 0x440060
    if building != 0                                                 ; 0x440067-0x440069
        u32 draw = RandomBelowLimit 0x440678(100, "DoRiot")     # 0 to 99; name string 0x47f9ac ; 0x44006f-0x440076
        i32 chance = 100 - sx8(i8[territory + 0x27]) morale          ; 0x44007b-0x440084
        chance = chance / 4     # signed, rounds toward zero (adds 3 before the shift when negative) ; 0x440086-0x44008d
        if draw <= chance (unsigned)     # the building is hit         ; 0x440090-0x440092
            ptr cost = address of local_0x38     # cost record, 0x34 bytes: + 0 labor cost (i32), + 4 the 11 resource costs, + 0x30 technology ; 0x440094
            call 0x4295cd(0x4ed50c + sx8(i8[territory + 0x20]) owner * 0x25e, sx8(i8[building + 4]) type, sx8(i8[territory + 0x21]) terrain, cost)     # owner's player record (product signed, lower 32 bits); fills the cost record ; 0x440097-0x4400b3
            i32 damaged = sx16(i16[building + 0x14]) labor_left + i32[cost + 0] labor_cost / 2     # the half is signed, rounds toward zero ; 0x4400b8-0x4400c6
            i32 local_0x4 = damaged                                  ; 0x4400c8
            if i32[cost + 0] < damaged (signed)                      ; 0x4400cb-0x4400d1
                ptr chosen = cost     # the labor cost               ; 0x4400d3
            else     # jumps over the next line                      ; 0x4400d6
                chosen = address of local_0x4     # damaged          ; 0x4400d8
            end
            u16[building + 0x14] labor_left = u16[chosen]     # the lower of the two, lower 16 bits ; 0x4400db-0x4400de
            EventMessagePost 0x437021(sx8(i8[territory + 0x20]) owner, 61, territory, u32[0x4979a4 + sx8(i8[building + 4]) * 40] building name, 0, 0)     # post message 61 ; 0x4400e2-0x4400fc
        end
    end
    square = square + 1                                              ; 0x440101
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8         ; 0x44010b-0x440111
```
