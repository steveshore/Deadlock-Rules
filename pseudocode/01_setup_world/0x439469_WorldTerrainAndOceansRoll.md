# 0x439469 WorldTerrainAndOceansRoll
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x439469 |
| Name | WorldTerrainAndOceansRoll |
| Range | 0x439469-0x4395c0 343 sha256:bebd03895fb69da3884a93e4553fda94c08a4340518020e98f28a5d60094c9af |
| System | 1 |
| File | 01_setup_world/0x439469_WorldTerrainAndOceansRoll.md |
| Status | written |
| Build order | 4 |
| Tracker | 1224 |
| Rules | F18.2 |
| Arguments | cdecl, no arguments read |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x47fb60:world settings base (the address is used as a number; + 8 territory count, + 0xd and on the terrain percents); 0x47fb68:i16 territory count (read as base + 8); 0x47fb6d:i8 Oceans percent (read as base + 0xd); 0x47fb6e-0x47fb71:i8 Plains, Forests, Marshes and Mountains percents (read as base + 0xd + terrain 1 to 4); 0x47fb48:u32 player count; 0x4d2d14:i32 ocean territories made in this try; 0x4f249c:u8 territory record + 0x7e block count; 0x4f243b:u8 territory record + 0x1d flags, bit 0x1 = flag 0x100 unused; 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number) |
| Writes | 0x4f243f:u8 territory record + 0x21 terrain (1 Plains, 2 Forest, 3 Swamp, 4 Mountains; set for territories 1 to count); 0x4d2d18:i32 ocean territories still to make in this try (1 to the remaining target); 0x4d2d14:i32 ocean territories made in this try (0 before each try) |
| Random | second generator xN @0x43949c,0x439565,0x439587 loop |
| Calls | 0x438944 WorldBuildMessagePumpAndQuitCheck; 0x438b0f WorldTerritoryBlockListBuild; 0x439225 WorldTerritoryNeighborSetBuild; 0x4636fc SecondGeneratorNext; 0x4393e7 WorldOceanFloodFromTerritory |
| Called by | 0x439737 WorldBuild |
| Data | none |
| Tests | T3-0x439469-01 |

## What it does

Gives every territory 1 to count its block list (0x438b0f), its neighbor set (0x439225) and a terrain from a roll of 0 to 99 against the Plains, Forests, Marshes and Mountains sliders (Plains when the roll is above all four), counting the territories with blocks and without the unused flag (spec F18.2 .447618). Then turns land into ocean (.447970): target = Oceans percent x that count / 100, at most count of them - players - 1, at least 0; up to 20 tries while target is above 0, each with a size of 1 + draw mod target and a start territory of draw mod count, flooded by 0x4393e7, the territories made taken off the target.

## How it is used

Draw order (second generator, 0x4636fc; the callees draw nothing): one terrain roll per territory 1 to count in order (0x43949c, mod 100), after that territory's block list and neighbor set; then per ocean try the size (0x439565, mod the remaining target) and then the start territory (0x439587, mod the territory count, skipped only when the count is 0). Called by the world build 0x439737 after the growth step 0x438ed2; the clean-up 0x4395c0 follows it there.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x439469-0x439471
ptr settings = 0x47fb60     # world settings base: + 8 territory count (0x47fb68), + 0xd Oceans percent (0x47fb6d), + 0xe to + 0x11 Plains, Forests, Marshes, Mountains percents (0x47fb6e-0x47fb71) ; 0x439472
# Terrain: for each territory 1 to count, its block list, its neighbor set, then one roll of 0 to 99 against the land sliders
i32 land_territories = 0     # local_0x4: territories with blocks and without the unused flag ; 0x439477-0x439479
i32 territory_number = 1                                     ; 0x43947c
while territory_number <= sx16(i16[settings + 8]) (signed)     # territory count; tested at the top; entered through the jump at 0x439481 ; 0x439481, 0x439500-0x439506
    if WorldBuildMessagePumpAndQuitCheck 0x438944() != 0, return     # quit asked: jumps to the frame exit ; 0x439483-0x43948a
    WorldTerritoryBlockListBuild 0x438b0f(territory_number)  ; 0x439490-0x439491
    WorldTerritoryNeighborSetBuild 0x439225(territory_number) ; 0x439496-0x439497
    u32 terrain_draw = SecondGeneratorNext 0x4636fc()        ; 0x43949c
    i32 roll = terrain_draw % 100     # signed idiv, remainder kept, quotient dropped; the draw is 0 to 2,147,483,647, so 0 to 99 ; 0x4394a1-0x4394a7
    u8[0x4f243f + territory_number * 0x6ce] = 1     # territory record + 0x21 terrain: 1 Plains, kept when the roll is above all four sliders ; 0x4394a9-0x4394af
    i32 terrain = 1     # 1 Plains, 2 Forest, 3 Swamp, 4 Mountains ; 0x4394b7
    while terrain < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4394d7-0x4394da
        roll = roll - sx8(i8[settings + 0xd + terrain])     # 0x47fb6e-0x47fb71: Plains, Forests, Marshes, Mountains percent ; 0x4394bc-0x4394c1
        if roll <= 0 (signed)                                ; 0x4394c3-0x4394c5
            u8[0x4f243f + territory_number * 0x6ce] = trunc8(terrain) ; 0x4394c7-0x4394cd
            leave the loop                                   ; 0x4394d4
        end
        terrain = terrain + 1                                ; 0x4394d6
    end
    if u8[0x4f249c + territory_number * 0x6ce] != 0 and (u8[0x4f243b + territory_number * 0x6ce] & 1) == 0     # + 0x7e block count not 0, + 0x1d bit 0x1 (flag 0x100 unused) clear ; 0x4394dc-0x4394fa
        land_territories = land_territories + 1              ; 0x4394fc
    end
    territory_number = territory_number + 1                  ; 0x4394ff
end
# Oceans: the target, then up to 20 tries while some target remains
i32 target = (sx8(i8[settings + 0xd]) * land_territories) / 100     # Oceans percent; signed product, lower 32 bits kept; signed idiv rounds toward zero, quotient kept ; 0x43950c-0x43951b
i32 most = land_territories - u32[0x47fb48] - 1     # 0x47fb48 player count ; 0x43951e-0x439528
if target >= most (signed), target = most     # through the address of the smaller ; 0x43952b-0x43953d
i32 least = 0     # local_0x10                                ; 0x439540-0x439542
if target <= least (signed), target = least     # through the address of the larger ; 0x439545-0x439557
i32 try_number = 0                                           ; 0x43955a
while target > 0 (signed) and try_number < 20 (signed)     # tested at the top; entered through the jump at 0x43955c ; 0x43955c, 0x4395ae-0x4395b7
    i32 size_limit = target                                  ; 0x43955e
    # i32 size_part: set below
    if size_limit != 0     # always true here, since target is above 0 ; 0x439561-0x439563
        u32 size_draw = SecondGeneratorNext 0x4636fc()       ; 0x439565
        size_part = size_draw % size_limit     # signed idiv, remainder kept; 0 to target - 1 ; 0x43956a-0x43956d
    else
        size_part = 0     # no draw                          ; 0x43956f
    end
    u32[0x4d2d18] = size_part + 1     # ocean territories still to make in this try: 1 to target ; 0x439571-0x439572
    u32[0x4d2d14] = 0     # ocean territories made in this try ; 0x439578-0x43957a
    i32 count = sx16(i16[settings + 8])     # territory count ; 0x43957f
    # i32 start: the start territory number, set below
    if count != 0                                            ; 0x439583-0x439585
        u32 start_draw = SecondGeneratorNext 0x4636fc()      ; 0x439587
        start = start_draw % count     # signed idiv, remainder kept; territory 0 to count - 1 ; 0x43958c-0x43958f
    else
        start = 0     # no draw                              ; 0x439591
    end
    WorldOceanFloodFromTerritory 0x4393e7(0x4f241e + start * 0x6ce)     # 0x4f241e territory records, 0x6ce bytes each ; 0x439593-0x4395a0
    target = target - u32[0x4d2d14]                          ; 0x4395a5-0x4395aa
    try_number = try_number + 1                              ; 0x4395ad
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret ; 0x4395b9-0x4395bf
```
