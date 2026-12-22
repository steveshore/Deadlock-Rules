# 0x42c024 BattleBuildingOrFortificationAddFromBuilding
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42c024 |
| Name | BattleBuildingOrFortificationAddFromBuilding |
| Range | 0x42c024-0x42c2bd 665 sha256:dc5a784448c98b00ee817c72a153f7843c8eddbd0c19c66186d8124a2db3d990 |
| System | 9 |
| File | 09_battles/0x42c024_BattleBuildingOrFortificationAddFromBuilding.md |
| Status | written |
| Build order | 4 |
| Tracker | 972 |
| Rules | F20.3 |
| Arguments | stdcall ret 4; building:ptr@[ebp+8] (building record of one of the battle territory's squares) |
| Returns | none |
| Reads | building + 0x2 (u8 flags, bit 0x4 switched on), + 0x4 (i8 building type), + 0x5 (i8 family), + 0x6 (u8 race byte), + 0x7 (i8 square number 0 to 35), + 0x14 (i16 labor left); 0x4979ad:i8 building table byte 9 size (40-byte records from 0x4979a4); 0x4979ca:u8 building table byte 38 hit points (read unsigned when the full labor is 0, else signed); 0x498554:i8 unit table byte 20 defense (24-byte records from 0x498540); 0x4d10c4:ptr current battle record; battle record + 0x2 (ptr territory), + 0x6 (i16 defending player), + 0x64 (ptr last battle building); territory + 0x21 (i8 terrain); 0x4ed50c:address player records of 0x25e bytes (the address is used as a number); 0x4d03bc:u32 next battle building index; 0x4d03c0:u32 battle building index limit = 999; 0x4cb59c:address battle building pool (1,000 entries of 20 bytes; the address is used as a number); 0x577f7c:ptr territory of the settlement view (saved and put back); local price records filled by PriceOfBuildingType 0x4295cd (+ 0 full labor) |
| Writes | fortification: local 0x5c-byte map unit record on the stack, all set to 0, then + 0x6 (u8 unit type = building type - 9), + 0x8 (u8 owner = defending player), + 0x24 (u8 battle order 19), + 0x25 (u8 0), + 0x26 (u8 retreat setting 100), + 0x28 (u16 experience 0), + 0x2c (u16 damage); battle unit + 0x0 (ptr building), + 0xc, + 0x19, + 0x1b (u8 column), + 0xd, + 0x1a, + 0x1c (u8 row); other building: 0x4d03bc:u32 next battle building index (+ 1, remainder 1,000); battle record + 0x60 (ptr first battle building), + 0x64 (ptr last battle building); last battle building + 0x10 (ptr next); battle building + 0x0 (ptr building), + 0x4 (u16 building type), + 0x6 (u8 column), + 0x7 (u8 row), + 0x8 (u16 battle damage 0), + 0xa (u16 twice the construction site picture group of 0x449ed5, or 0xfffe, or 0), + 0xc (u8 race byte), + 0xe (u16 battle hit points), + 0x10 (ptr next = 0); 0x577f7c:ptr territory of the settlement view (the battle territory during the call of 0x449ed5, then put back); 0x42b830 marks the building's battle field cells |
| Random | none |
| Calls | 0x42b830 BattleFieldBuildingBlockMark; 0x45f34c; 0x4295cd PriceOfBuildingType; 0x42bcbc BattleUnitAddFromMapUnit; 0x449ed5 ConstructionSitePictureGroup |
| Called by | 0x42f3cd TerritoryMainBattleSetUpAndRun |
| Data | buildings.csv; units.csv |
| Tests | T3-0x42c024-01 |

## What it does

Adds one building of the battle territory to the current battle (spec F20.3 .239456, .239783). Its cells are column (square mod 6) x 3 + 1 and row (square / 6) x 3 + 1, 3 rows higher for a 2 x 2 building, and are marked on the field (0x42b830). A finished, switched-on fortification (family 14, labor left 0, flag bit 0x4) joins as battle unit of type building type - 9 for the defending player with order 19 and retreat 100, through BattleUnitAddFromMapUnit 0x42bcbc, then gets the building as + 0 and its cell; any other building, unless the battle building pool is at its limit, takes the next 20-byte pool entry at the end of the battle's building list, with hit points = table hit points x (full labor - labor left) / full labor (product signed, lower 32 bits kept; signed division rounding toward zero; low byte kept), or the table hit points when the full labor is 0; full labor is the defending player's labor price of the type (PriceOfBuildingType 0x4295cd).

## How it is used

The land battle of 0x42f3cd calls it once for each of the territory's 36 squares whose building pointer (territory + 0x154 + 32 x square) is set, in square order; the order of calls fixes the order of the battle's building list.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc8; push ebx; push esi; push edi ; 0x42c024-0x42c02f
ptr building = argument 1     # building record of one of the battle territory's squares ; 0x42c030
# the building's cell on the 18 x 18 battle field: 3 x 3 cells per square, from its square number (+ 0x7, 0 to 35, 6 squares a row)
i32 column = (sx8(i8[building + 0x7]) mod 6) * 3 + 1     # signed division by 6, remainder kept (the square number is not negative) ; 0x42c033-0x42c043
i32 row = (sx8(i8[building + 0x7]) / 6) * 3 + 1     # signed division by 6, rounds toward zero, quotient kept ; 0x42c046-0x42c055
i32 size = sx8(i8[0x4979ad + sx8(i8[building + 0x4]) * 40])     # building table byte 9 size (1 or 2 squares across) of the building's type ; 0x42c056-0x42c05d
row = row - (((size - 1) * 3) & 0xff)     # a 2 x 2 building starts 3 cells higher ; 0x42c065-0x42c071
BattleFieldBuildingBlockMark 0x42b830(column, row, size)     # marks the building's block of battle field cells (stdcall) ; 0x42c073-0x42c078
if sx8(i8[building + 0x5]) == 0xe and u16[building + 0x14] == 0 and (u8[building + 0x2] & 4) != 0     # family 14 fortification, no labor left (finished), flag bit 0x4 switched on ; 0x42c07d-0x42c099
    # the fortification joins as a battle unit, through a map unit record made on the stack
    ptr fortification_unit = address of local_0x60     # 0x5c-byte record laid out as a unit record on the world map ; 0x42c0a3
    call 0x45f34c(fortification_unit, 0, 0x5c)     # memset (cdecl): the whole record to 0 ; 0x42c09f-0x42c0a1, 0x42c0a6-0x42c0ac
    u8[fortification_unit + 0x8] = u8[u32[0x4d10c4] + 0x6]     # owner = low byte of the current battle record's defending player ; 0x42c0af-0x42c0b7
    u8[fortification_unit + 0x6] = trunc8(u8[building + 0x4] + 0xf7)     # unit type = building type - 9: Laser, Energy, Anti-Matter Defense 28, 29, 30 give fortification units 19, 20, 21 ; 0x42c0ba-0x42c0bf
    u8[fortification_unit + 0x24] = 0x13     # battle order 19   ; 0x42c0c2
    u8[fortification_unit + 0x25] = 0                            ; 0x42c0c6
    u8[fortification_unit + 0x26] = 0x64     # retreat setting 100 % ; 0x42c0ca
    u16[fortification_unit + 0x28] = 0     # experience          ; 0x42c0ce
    ptr battle_territory = u32[u32[0x4d10c4] + 0x2]     # the current battle record's territory ; 0x42c0d4-0x42c0e0
    PriceOfBuildingType 0x4295cd(0x4ed50c + sx16(i16[u32[0x4d10c4] + 0x6]) * 0x25e, sx8(i8[building + 0x4]), sx8(i8[battle_territory + 0x21]), address of local_0x94)     # the defending player's record (0x25e-byte player records from 0x4ed50c; product signed, lower 32 bits kept), the building type, the territory's terrain; fills fortification_price at local_0x94, + 0 full labor ; 0x42c0e3-0x42c103
    i32 full_labor = i32 local_0x94                              ; 0x42c108
    if full_labor == 0                                           ; 0x42c108-0x42c10f
        u16[fortification_unit + 0x2c] = 0     # damage          ; 0x42c111-0x42c117
    else
        i32 defense = sx8(i8[0x498554 + sx8(i8[fortification_unit + 0x6]) * 24])     # unit table byte 20 defense of the fortification unit type ; 0x42c119-0x42c120
        u16[fortification_unit + 0x2c] = trunc16((defense * sx16(i16[building + 0x14])) / full_labor)     # damage = defense x labor left / full labor: product signed, lower 32 bits kept; signed division, rounds toward zero, quotient kept; always 0 here, as this branch runs only when labor left (+0x14) is 0 (0x42c08a) ; 0x42c128-0x42c135
    end
    ptr battle_unit = BattleUnitAddFromMapUnit 0x42bcbc(fortification_unit)     # 0 when the battle unit pool is full ; 0x42c139-0x42c13d
    if battle_unit != 0                                          ; 0x42c142-0x42c144
        u32[battle_unit + 0x0] = building     # the battle unit points at the building, not at a map unit ; 0x42c14a
        u8 column_byte = trunc8(column)                          ; 0x42c14c
        u8[battle_unit + 0x1b] = column_byte     # previous column ; 0x42c14f
        u8[battle_unit + 0xc] = column_byte     # start column    ; 0x42c152
        u8[battle_unit + 0x19] = column_byte     # column         ; 0x42c155
        u8 row_byte = trunc8(row)                                ; 0x42c158
        u8[battle_unit + 0x1c] = row_byte     # previous row     ; 0x42c15a
        u8[battle_unit + 0xd] = row_byte     # start row          ; 0x42c15d
        u8[battle_unit + 0x1a] = row_byte     # row; then to the end ; 0x42c160-0x42c163
    end
else
    # any other building joins as a battle building target
    if u32[0x4d03bc] != u32[0x4d03c0]     # next battle building index has not reached the limit 999 ; 0x42c168-0x42c173
        ptr battle_building = 0x4cb59c + u32[0x4d03bc] * 20     # next 20-byte entry of the battle building pool (index x 4, then x 5); the entry is not cleared here, but it is still all 0: 0x42fb6c clears the whole pool at the start of step 4 (0x42fb96) and the index stops at 999 ; 0x42c179-0x42c185
        u32[0x4d03bc] = (u32[0x4d03bc] + 1) mod 0x3e8     # unsigned remainder, 1,000 ; 0x42c18b-0x42c19a
        # put the entry at the end of the battle's building list
        if u32[u32[0x4d10c4] + 0x64] != 0     # battle record: last battle building ; 0x42c1a0-0x42c1a9
            u32[u32[u32[0x4d10c4] + 0x64] + 0x10] = battle_building     # the last entry's next pointer ; 0x42c1ab-0x42c1b6
        else
            u32[u32[0x4d10c4] + 0x60] = battle_building     # battle record: first battle building ; 0x42c1b8-0x42c1bd
        end
        u32[u32[0x4d10c4] + 0x64] = battle_building              ; 0x42c1c0-0x42c1c5
        u32[battle_building + 0x10] = 0     # next battle building ; 0x42c1c8-0x42c1ca
        u32[battle_building + 0x0] = building     # building record ; 0x42c1cd
        u16[battle_building + 0x4] = trunc16(sx8(i8[building + 0x4]))     # building type ; 0x42c1cf-0x42c1d3
        u8[battle_building + 0x6] = trunc8(column)     # column   ; 0x42c1d7-0x42c1da
        u8[battle_building + 0x7] = trunc8(row)     # row         ; 0x42c1dd-0x42c1df
        u16[battle_building + 0x8] = 0     # battle damage        ; 0x42c1e2
        if u16[building + 0x14] != 0     # labor left: a construction site ; 0x42c1e8-0x42c1ed
            u32 saved_view_territory = u32[0x577f7c]     # territory of the settlement view ; 0x42c1ef
            u32[0x577f7c] = u32[u32[0x4d10c4] + 0x2]     # for a moment the battle territory, whose owner and terrain the call reads ; 0x42c1f5-0x42c1fd
            i32 site_group = ConstructionSitePictureGroup 0x449ed5(building)     # construction site picture group: 93 to 95 by progress (+ 3 for a 2 x 2 building), or 99 / 100 ; 0x42c202-0x42c203
            u16[battle_building + 0xa] = trunc16(site_group + site_group)     # twice the site picture group ; 0x42c208-0x42c20a
            u32[0x577f7c] = saved_view_territory                 ; 0x42c20e-0x42c214
        else
            if sx8(i8[building + 0x5]) == 0xe     # a finished fortification that is switched off ; 0x42c216-0x42c21d
                u16[battle_building + 0xa] = 0xfffe     # -2      ; 0x42c21f-0x42c225
            else
                u16[battle_building + 0xa] = 0                   ; 0x42c227
            end
        end
        u8[battle_building + 0xc] = u8[building + 0x6]     # the building's race byte (set when it is made) ; 0x42c22d-0x42c230
        # battle hit points = table hit points x labor done / full labor
        battle_territory = u32[u32[0x4d10c4] + 0x2]     # the current battle record's territory ; 0x42c233-0x42c23f
        PriceOfBuildingType 0x4295cd(0x4ed50c + sx16(i16[u32[0x4d10c4] + 0x6]) * 0x25e, sx8(i8[building + 0x4]), sx8(i8[battle_territory + 0x21]), address of local_0xc8)     # the defending player's record, the building type, the territory's terrain; fills building_price at local_0xc8, + 0 full labor ; 0x42c242-0x42c262
        full_labor = i32 local_0xc8                              ; 0x42c267
        if full_labor == 0                                       ; 0x42c267-0x42c26e
            u16[battle_building + 0xe] = zx8(u8[0x4979ca + sx16(i16[battle_building + 0x4]) * 40])     # hit points = building table byte 38 hit points, read unsigned; then to the end ; 0x42c270-0x42c283
        else
            i32 labor_done = full_labor - sx16(i16[building + 0x14])     # full labor - labor left (passed through the stack) ; 0x42c285-0x42c291
            i32 table_hit_points = sx8(i8[0x4979ca + sx16(i16[battle_building + 0x4]) * 40])     # building table byte 38 hit points, read signed ; 0x42c293-0x42c29a
            u16[battle_building + 0xe] = ((labor_done * table_hit_points) / full_labor) & 0xff     # product signed, lower 32 bits kept; signed division, rounds toward zero, quotient kept; its low byte only ; 0x42c2a2-0x42c2b0
        end
    end
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x42c2b4-0x42c2ba
```
