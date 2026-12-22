# 0x42d137 BattleBuildingHitDamageAdd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42d137 |
| Name | BattleBuildingHitDamageAdd |
| Range | 0x42d137-0x42d26d 310 sha256:27d31adc2fb23d706c40347b85a879bee71139a747925652567049d3660a504b |
| System | 9 |
| File | 09_battles/0x42d137_BattleBuildingHitDamageAdd.md |
| Status | written |
| Build order | 6 |
| Tracker | 978 |
| Rules | F20.3 |
| Arguments | stdcall ret 8; entry:ptr@[ebp+8] (battle building entry hit); damage:u16@[ebp+0xc] (the shooter's attack from AttackOfBattleUnit 0x423c2d at 0x42d619 and 0x42eaec, the warhead damage at 0x42d7ae) |
| Returns | none |
| Reads | entry + 0x0 (ptr building record), + 0x4 (i16 building type), + 0x6 (u8 top-left column), + 0x7 (u8 top-left row), + 0x8 (u16 battle damage, read back), + 0xe (i16 battle hit points); building record + 0x7 (i8 anchor square 0 to 35); 0x4979ab:i8 building table byte 7 family (40-byte records from 0x4979a4; 3 power plant, 13 Housing); 0x4979ad:i8 building table byte 9 size (40-byte records from 0x4979a4); 0x4d10c4:ptr current battle record, + 0x2 (ptr territory of the battle), + 0x58 (ptr first battle unit); battle unit + 0x19 (i8 column), + 0x1a (i8 row), + 0x30 (ptr next battle unit); 0x478f44:u32 watched battle replay flag (1 while a battle is replayed) |
| Writes | entry + 0x8 (u16 battle damage += damage, 16 bits, wraps); 0x42cf85 writes the blasted units (power plant family); BuildingOnSquareRemove 0x428c4a removes the building from the territory (not a replay, not Housing) |
| Random | none |
| Calls | 0x42cf85 BattleUnitDamageAddAndDestroy; 0x428c4a BuildingOnSquareRemove; 0x45254c BattleExplosionMake |
| Called by | 0x42d619 JuggernautBuildingTargetChooseAndHit; 0x42d7ae BattleWarheadTargetChoiceAndDetonation; 0x42eaec BattleUnitFireStep |
| Data | buildings.csv |
| Tests | T3-0x42d137-01 |

## What it does

Adds a hit's damage to a battle building's damage (spec F20.3 .240047) and, once the damage (16-bit signed) reaches its battle hit points: for the power plant family (3) deals 3 damage through 0x42cf85 to every battle unit, either side, whose column and row lie from 1 before to 3 after the building's top-left cell (.240272); then, outside a replay, removes the building from the battle's territory (BuildingOnSquareRemove 0x428c4a with its anchor square) unless it is Housing (family 13). In a replay (0x478f44 not 0) it removes nothing and instead shows an explosion (0x45254c kind 1) on every cell of the footprint, 3 x size - 1 cells each way, 2 more on every side for the power plant family, row by row.

## How it is used

Called by the fire step 0x42eaec and 0x42d619 with the shooter's attack, and by the warhead strike 0x42d7ae. Draw order: no draw of its own; in a replay each 0x45254c call that gets an effect record from 0x421790 draws the first generator for its frame run (0x452588) and its wait (0x45259a), then for the pitch of sound 31 (0x44edc2 in 0x44edba), and the sound's variant as described for 0x42cf85, cell by cell, rows outer and columns inner, after the blast's 0x42cf85 calls (which may call 0x45254c themselves at 0x42d0f1; see 0x42cf85 for its draws).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x42d137-0x42d13f
ptr entry = argument 1     # battle building entry: + 0 ptr building record, + 0x4 i16 building type, + 0x6 u8 column, + 0x7 u8 row, + 0x8 u16 battle damage, + 0xe i16 battle hit points ; 0x42d140
u16 damage = u16 argument 2     # the damage of this hit             ; 0x42d143
u16[entry + 0x8] = trunc16(u16[entry + 0x8] + damage)     # battle damage, 16 bits, wraps ; 0x42d147
if i16[entry + 0x8] < i16[entry + 0xe] (signed), return     # damage below the battle hit points; jumps to the frame exit ; 0x42d14b-0x42d153
i32 family = sx8(i8[0x4979ab + sx16(i16[entry + 0x4]) * 40])     # building table byte 7 family of the type ; 0x42d159-0x42d160
if family == 3     # power plant family: blasts the units near it     ; 0x42d168-0x42d16b
    i32 blast_damage = 3                                              ; 0x42d16d
    ptr unit = u32[u32[0x4d10c4] + 0x58]     # current battle record: first battle unit ; 0x42d174-0x42d179
    while unit != 0     # tested before the first pass; then at the end of each pass ; 0x42d17c-0x42d17e, 0x42d1ca-0x42d1cc
        # unit + 0x19 i8 column, + 0x1a i8 row; the lower bound is a signed test, the upper bound an unsigned one
        if sx8(i8[unit + 0x19]) >= zx8(u8[entry + 0x6]) - 1 (signed) and sx8(i8[unit + 0x19]) <= zx8(u8[entry + 0x6]) + 3 (unsigned) and sx8(i8[unit + 0x1a]) >= zx8(u8[entry + 0x7]) - 1 (signed) and sx8(i8[unit + 0x1a]) <= zx8(u8[entry + 0x7]) + 3 (unsigned)     # from 1 before to 3 after the top-left cell, across and down ; 0x42d180-0x42d1ba
            BattleUnitDamageAddAndDestroy 0x42cf85(unit, blast_damage, 0)     # damage a battle unit ; 0x42d1bc-0x42d1c2
        end
        unit = u32[unit + 0x30]     # next battle unit                ; 0x42d1c7
    end
end
if u32[0x478f44] == 0     # watched battle replay flag: not a replay  ; 0x42d1ce-0x42d1d5
    if family == 13, return     # Housing stays; jumps to the frame exit ; 0x42d1d7-0x42d1da
    BuildingOnSquareRemove 0x428c4a(u32[u32[0x4d10c4] + 0x2], sx8(i8[u32[entry] + 0x7]))     # the battle's territory, the building record's anchor square ; 0x42d1e0-0x42d1ef
    return     # jumps to the frame exit                              ; 0x42d1f4
end
# a replay: explosions over the footprint (3 x size - 1 cells each way; family 3 two more on every side); nothing is removed
i32 footprint = sx8(i8[0x4979ad + sx16(i16[entry + 0x4]) * 40]) * 3 - 1     # building table byte 9 size ; 0x42d1f6-0x42d208
i32 first_column = zx8(u8[entry + 0x6])                               ; 0x42d209-0x42d20e
i32 first_row = zx8(u8[entry + 0x7])                                  ; 0x42d211-0x42d213
i32 end_column = first_column + footprint     # not included          ; 0x42d216-0x42d219
i32 end_row = first_row + footprint     # not included                ; 0x42d21b-0x42d21d
if sx8(i8[0x4979ab + sx16(i16[entry + 0x4]) * 40]) == 3     # power plant family, read again ; 0x42d220-0x42d232
    first_column = first_column - 2                                   ; 0x42d234
    first_row = first_row - 2                                         ; 0x42d238
    end_column = end_column + 2                                       ; 0x42d23b
    end_row = end_row + 2                                             ; 0x42d23e
end
i32 row = first_row                                                   ; 0x42d242
while row < end_row (signed)                                          ; 0x42d244-0x42d247, 0x42d25f-0x42d262
    i32 column = first_column                                         ; 0x42d249
    while end_column > column (signed)                                ; 0x42d24c-0x42d24e, 0x42d25a-0x42d25c
        BattleExplosionMake 0x45254c(column, row, 1)     # explosion at the cell, kind 1 ; 0x42d250-0x42d254
        column = column + 1                                           ; 0x42d259
    end
    row = row + 1                                                     ; 0x42d25e
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8        ; 0x42d264-0x42d26a
```
