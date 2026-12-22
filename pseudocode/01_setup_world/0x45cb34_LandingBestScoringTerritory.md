# 0x45cb34 LandingBestScoringTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45cb34 |
| Name | LandingBestScoringTerritory |
| Range | 0x45cb34-0x45ccc4 400 sha256:81c67c3dd59b0175d24c3664b7a11454cc5c9181a0be185dcd22a3a8b6affdb4 |
| System | 1 |
| File | 01_setup_world/0x45cb34_LandingBestScoringTerritory.md |
| Status | written |
| Build order | 1 |
| Tracker | 2011 |
| Rules | F29.1 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number 0 to 6); allow_unowned:u32@[ebp+0xc] (not 0: an unowned territory may be picked; every caller passes 1); ignore_neighbors:u32@[ebp+0x10] (not 0: the rule that no neighbor may be owned by another colony is dropped) |
| Returns | i32@eax the territory number (1 to the territory count) with the highest landing score, the first in map order on a tie; -1 when no territory qualifies |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:ptr territory records, 0x6ce bytes each: territory + 0x20 (i8 owner, -1 none), + 0x21 (i8 terrain, 0 ocean), + 0x22 (i8 continent number), + 0x74 (i8 marker cell (index in the cell list), -1 none), + 0x75 (i8 inland spot (index in the cell list), -1 none), + 0x7e (u8 world cell count, 0 = not in use), + 0x5c0 (u16 neighbor bits, bit b of value w = territory 16 w + b), neighbor + 0x20 (i8 owner); 0x4af298:i32 landing score by terrain (5 numbers: ocean 0, plains 8, forest 8, swamp 3, mountains 5); 0x4b8f8e:i16 continent value (value + 0x16 of the continent records 0x4b8f78, 0x14e bytes each) |
| Writes | none |
| Random | none |
| Calls | 0x41f462 ContinentLandingValuesCompute; 0x41f3e0 TerritoryBuildingSitesCount; 0x41f40a TerritoryLandNeighborsCount; 0x428ddf TerritoryBordersTerritoryOfTerrain |
| Called by | 0x45c808 LandingTimerTick; 0x45cd1c LandingStageRun |
| Data | none |
| Tests |  |

## What it does

Works out the continent values (0x41f462), then scores every territory from 1 to the territory count that is in use, has its marker cell and inland spot, is land, is unowned (or already the player's) and, unless argument 3 is set, has no neighbor owned by another colony: score = terrain score (0x4af298) + its continent's value (when the continent number is below 32) + building sites (0x41f3e0) + land neighbors (0x41f40a) + 10 if it borders ocean + 5 mountains + 4 swamp + 3 forest (0x428ddf). It returns the first territory with the strictly highest score above 0, or -1.

## How it is used

The landing screen timer 0x45c808 calls it for a computer colony's pick with argument 3 the stored choice 0x57f5e0, which it sets to 1 for this and every later pick when the answer is -1; the landing stage 0x45cd1c, when the screen could not start, calls it for each colony in slot order with (player, 1, 0) and again with (player, 1, 1) on -1. Both then make the territory the colony's (owner + 0x20, player record + 0x6).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x45cb34-0x45cb3c
i32 best_score = 0     # local_0x8                                ; 0x45cb3d-0x45cb3f
i32 best_territory = -1     # local_0xc                           ; 0x45cb42
ContinentLandingValuesCompute 0x41f462()     # fills each continent's value 16-bit value +0x16; its result is not used ; 0x45cb49
i32 index = 1     # local_0x4                                     ; 0x45cb4e
while sx16(i16[0x47fb68]) >= index (signed)     # 0x47fb68 territory count; the jump goes to this test first; runs for territories 1 through the count itself ; 0x45cb55, 0x45cca8-0x45ccb2
{
    ptr territory = 0x4f241e + index * 0x6ce     # territory records, 0x6ce bytes each; signed product, lower 32 bits kept ; 0x45cb5a-0x45cb61
    i32 enemy_neighbor = 0     # local_0x10                      ; 0x45cb67-0x45cb69
    if u32 argument 3 == 0     # argument 3 (ignore neighbors) 0: the neighbor rule applies ; 0x45cb6c-0x45cb70
    {
        i32 word_index = 0                                        ; 0x45cb72
        while word_index < (sx16(i16[0x47fb68]) + 15) / 16 (signed)     # neighbor 16-bit values in use; signed division rounds toward zero (add 15 when negative, then sar 4); the jump goes to this test first ; 0x45cb74, 0x45cbb9-0x45cbcf
        {
            u16 bits = u16[territory + word_index * 2 + 0x5c0]     # neighbor set: bit b of 16-bit value w is territory 16w + b ; 0x45cb76
            i32 bit = 0                                           ; 0x45cb7e
            while bit < 16 (signed)     # tested at the end of each pass; the first pass always runs; all 16 bits are always tested ; 0x45cbb3-0x45cbb6
            {
                if (bits & 1) != 0                                ; 0x45cb80-0x45cb83
                {
                    ptr neighbor = 0x4f241e + (word_index * 16 + bit) * 0x6ce     # shl 4 wraps; signed product, lower 32 bits kept ; 0x45cb85-0x45cb92
                    if sx8(i8[neighbor + 0x20]) + 1 != 0     # neighbor owned by a colony (owner not -1) ; 0x45cb98-0x45cb9d
                    {
                        if sx8(i8[neighbor + 0x20]) != i32 argument 1, enemy_neighbor = 1     # owned by another colony than argument 1 (player) ; 0x45cb9f-0x45cba8
                    }
                }
                bit = bit + 1                                     ; 0x45cbaf
                bits = trunc16(sx16(bits) >> 1)     # 16-bit sar: rounds toward minus infinity ; 0x45cbb0
            }
            word_index = word_index + 1                           ; 0x45cbb8
        }
    }
    if enemy_neighbor != 0, go to next                           ; 0x45cbd1-0x45cbd5
    if u8[territory + 0x7e] == 0, go to next     # world cell count 0: not in use ; 0x45cbdb-0x45cbdf
    if sx8(i8[territory + 0x74]) + 1 == 0, go to next     # marker cell -1: none ; 0x45cbe5-0x45cbea
    if sx8(i8[territory + 0x75]) + 1 == 0, go to next     # inland spot -1: none ; 0x45cbf0-0x45cbf5
    if u8[territory + 0x21] == 0, go to next     # terrain 0: ocean ; 0x45cbfb-0x45cbff
    if sx8(i8[territory + 0x20]) != i32 argument 1     # not already the player's own ; 0x45cc05-0x45cc0c
    {
        if sx8(i8[territory + 0x20]) + 1 != 0, go to next     # owned by another colony ; 0x45cc0e-0x45cc13
        if u32 argument 2 == 0, go to next     # argument 2 (allow unowned) 0: an unowned territory is refused ; 0x45cc19-0x45cc1d
    }
    i32 score = i32[0x4af298 + sx8(i8[territory + 0x21]) * 4]     # landing score by terrain: 0, 8, 8, 3, 5 ; 0x45cc23-0x45cc27
    if sx8(i8[territory + 0x22]) < 32 (signed)     # continent number ; 0x45cc2e-0x45cc35
    {
        score = score + sx16(i16[0x4b8f8e + sx8(i8[territory + 0x22]) * 0x14e])     # continent value, 16-bit value +0x16 of the continent records 0x4b8f78 (0x14e bytes each); index x 0xa7 x 2, signed product, lower 32 bits kept ; 0x45cc37-0x45cc49
    }
    score = score + TerritoryBuildingSitesCount 0x41f3e0(territory)     ; 0x45cc4b-0x45cc51
    score = score + TerritoryLandNeighborsCount 0x41f40a(territory)     ; 0x45cc53-0x45cc59
    if TerritoryBordersTerritoryOfTerrain 0x428ddf(territory, 0) != 0, score = score + 10     # borders ocean ; 0x45cc5b-0x45cc67
    if TerritoryBordersTerritoryOfTerrain 0x428ddf(territory, 4) != 0, score = score + 5     # borders mountains ; 0x45cc6a-0x45cc76
    if TerritoryBordersTerritoryOfTerrain 0x428ddf(territory, 3) != 0, score = score + 4     # borders swamp ; 0x45cc79-0x45cc85
    if TerritoryBordersTerritoryOfTerrain 0x428ddf(territory, 2) != 0, score = score + 3     # borders forest ; 0x45cc88-0x45cc94
    if score > best_score (signed)     # strictly higher: the first in map order wins a tie ; 0x45cc97-0x45cc9a
    {
        best_score = score                                        ; 0x45cc9c
        best_territory = index                                    ; 0x45cc9f-0x45cca2
    }
    next: index = index + 1                                       ; 0x45cca5
}
return best_territory     # -1 when no territory qualified        ; 0x45ccb8
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc   ; 0x45ccbb-0x45ccc1
```
