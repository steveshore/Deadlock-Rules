# 0x42bcbc BattleUnitAddFromMapUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42bcbc |
| Name | BattleUnitAddFromMapUnit |
| Range | 0x42bcbc-0x42c024 872 sha256:c8ab03a49e245122f309508ef70e88d8be675b35788a881dc305dee47dcfb4a6 |
| System | 9 |
| File | 09_battles/0x42bcbc_BattleUnitAddFromMapUnit.md |
| Status | written |
| Build order | 3 |
| Tracker | 971 |
| Rules | F20.1; F20.5; C4; C7 |
| Arguments | stdcall ret 4; map_unit:ptr@[ebp+8] (map unit record, or a caller's record of the same layout: 0x42c024 passes a local one for a fortification) |
| Returns | ptr@eax the new battle unit record; 0 when the unit is covert, is a warhead of the defending player, or the battle unit pool is full |
| Reads | map_unit + 0x6 (i8 unit type), + 0x8 (i8 owner), + 0xb (name text, compared), + 0x24 (i8 order), + 0x26 (i8 retreat setting %), + 0x28 (u16 experience), + 0x2c (u16 damage); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540; 9 warhead, 10 fortification); 0x498551:i8 unit table byte 17 movement type (3 air); 0x4d10c4:ptr current battle record; battle record + 0x6 (i16 defending player), + 0x8 (i16 attacking player; its low byte as the side of a third player's warhead), + 0x5c (ptr last battle unit), + 0xa (u8 player mask); 0x4cb594:u32 next battle unit index; 0x4cb598:u32 battle unit index limit = 839; 0x4bfdd4:address battle unit pool (840 entries of 56 bytes; the address is used as a number); 0x42c014:80-bit extended float constant, bytes 00 d8 a3 70 3d 0a d7 a3 f8 3f = 0xa3d70a3d70a3d800 x 2^-70 = the double nearest 0.01 (0x3f847ae147ae147b), then 2 padding bytes 4f 00; 0x42c020:32-bit float constant, bytes 00 00 00 3f = 0.5; 0x4ed515:u8 player records + 9 bit 0 colony unpaid (0x25e-byte records from 0x4ed50c); 0x47fab0:u32 connection kind (-1 no network); 0x4792f7:text bytes 05 00 (warhead name test; the address is used as a number); 0x4792d8:text bytes 06 00 (Command Corps name test; the address is used as a number); 0x4d10cc:u8 battle field cells (27 a row); 0x4bfdcc:u32 attackers alive; 0x4bfdd0:u32 defenders alive; battle unit + 0x4, + 0x8, + 0xc (u8 start column), + 0xd (u8 start row), + 0xe, + 0x10, + 0x12, + 0x18, + 0x19, + 0x1a (read back after they are set) |
| Writes | 0x4cb594:u32 next battle unit index (+ 1, remainder 840); battle record + 0x58 (ptr first battle unit), + 0x5c (ptr last battle unit), + 0xa (u8 player mask: bit of the owner), + 0xc (u8 defender has a Command Corps = 1), + 0xd (u8 attacker has a Command Corps = 1); last battle unit + 0x30 (ptr next battle unit); battle unit + 0x0 (ptr map unit record, not for class 10), + 0x4 (u32 unit type), + 0x8 (u8 side at the start), + 0x9 (u8 battle order), + 0xa (u16 experience), + 0xe (u8 start heading: 8 attacker, 2 defender), + 0x10 (u16 damage at the start, from map unit + 0x2c; never changed), + 0x12 (u16 retreat damage), + 0x14 (u16 result of 0x42bb67: retreat territory), + 0x16 (u8 unpaid flag: 0xff or 0), + 0x17 (u8 alive = 1), + 0x18 (u8 side: player number), + 0x19 (u8 column), + 0x1a (u8 row), + 0x1b (u8 previous column), + 0x1c (u8 previous row), + 0x1d (u8 heading), + 0x1e (u16 damage, starts at the damage at the start; hits add to it), + 0x20 (u8 move countdown), + 0x21 (u8 fire countdown), + 0x22 (u8 = 0), + 0x28 (ptr unit target = 0), + 0x2c (ptr building target = 0), + 0x30 (ptr next battle unit = 0); 0x4d10cc:u8 battle field cells (bit 0 of the unit's cell); 0x4bfdcc:u32 attackers alive; 0x4bfdd0:u32 defenders alive; BattleUnitStartCellChoose 0x42b985 also writes battle unit + 0xc, + 0xd, 0x4d186c and 0x478f48 |
| Random | none |
| Calls | 0x422ff1 UnitIsOnCovertMission; 0x423d6c DefenseOfBattleUnit; 0x4632ac; 0x42bb67 BattleUnitRetreatTerritoryChoose; 0x42b985 BattleUnitStartCellChoose; 0x423eab MoveDelayOfBattleUnit; 0x423f19 FireDelayOfBattleUnit; 0x4658b1 |
| Called by | 0x42c024 BattleBuildingOrFortificationAddFromBuilding; 0x42c62a BattleMilitiaPlaceAroundBuilding; 0x42ef7e BorderBattleOfCrossingArmiesFight; 0x42f142 InvaderColoniesPairBattleFight; 0x42f3cd TerritoryMainBattleSetUpAndRun |
| Data | units.csv; battle_tables.json#tables.special_unit_names |
| Tests | T3-0x42bcbc-01 |

## What it does

Adds one unit to the current battle (spec F20.1, F20.5, C4, C7): refuses a covert unit (0x422ff1), a warhead of the defending player and any unit once the turn's pool is full (index 0x4cb594 equal to 839); otherwise takes the next 56-byte pool entry, links it at the end of the battle's unit list, copies type, side, order, experience and damage, works out the retreat damage, retreat territory, unpaid flag, start cell, heading and countdowns, marks its field cell and raises its side's alive count. Retreat damage, exactly: product = battle defense (0x423d6c) x retreat setting (signed byte), low 32 bits signed; loaded exactly into the x87 (fild 32-bit), multiplied by the 80-bit constant at 0x42c014 (the double nearest 0.01), then the 32-bit float 0.5 at 0x42c020 is added, both at the precision of the x87 control word in force and rounded to nearest; 0x4632ac truncates toward zero to a 64-bit integer and the low 16 bits are stored. This equals (product + 50) / 100 with signed division rounding toward zero (checked by exact simulation at 64-bit and at 53-bit precision), so a half rounds up for a product of 0 or more; a setting above 0 then gives at least 1. A warhead's retreat damage is replaced by the low byte of its defense, its order becomes 18. No square root is used.

## How it is used

0x42c024 (a fortification building), 0x42c62a (Militia) and the battle set-up routines 0x42ef7e, 0x42f142, 0x42f3cd call it once per unit. It chooses no start cell for a fortification (class 10) or a Militia (type 22): 0x42c024 sets the fortification's + 0 and cell after it returns (0x42c14a-0x42c158). The order of calls fixes the order of the battle's unit list and the start cells, which count the units of the side already added.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi     # push ecx makes room for the local at ebp - 4 ; 0x42bcbc-0x42bcc2
ptr map_unit = argument 1     # map unit record, or a caller's record of the same layout ; 0x42bcc3
i32 unit_class = sx8(i8[0x49854b + sx8(i8[map_unit + 0x6]) * 24])     # unit table byte 11 class of the unit's type ; 0x42bcc6-0x42bccd
# covert units and the defending player's warheads stay out
if call 0x422ff1(map_unit) != 0 or (unit_class == 9 and sx8(i8[map_unit + 0x8]) == sx16(i16[u32[0x4d10c4] + 0x6]))     # on a covert mission (missions 1 to 6), or a warhead (class 9) owned by the battle's defending player ; 0x42bcd5-0x42bcf4
    i32 result = 0                                               ; 0x42bcf6
    go to done                                                   ; 0x42bcf8
end
if u32[0x4cb594] == u32[0x4cb598]     # next battle unit index has reached the limit 839: the pool is full ; 0x42bcfd-0x42bd08
    result = 0                                                   ; 0x42bd0a
    go to done                                                   ; 0x42bd0c
end
ptr battle_unit = 0x4bfdd4 + u32[0x4cb594] * 0x38     # next free 56-byte entry of the battle unit pool; the entry is not cleared here, but it is still all 0: 0x42fb6c clears the whole pool at the start of step 4 (0x42fb82) and the index stops at 839, so no entry is used twice in a turn ; 0x42bd11-0x42bd18
u32[0x4cb594] = (u32[0x4cb594] + 1) mod 0x348     # unsigned remainder, 840 ; 0x42bd1e-0x42bd2d
# put the entry at the end of the battle's unit list
if u32[u32[0x4d10c4] + 0x5c] != 0     # battle record: last battle unit ; 0x42bd33-0x42bd3c
    u32[u32[u32[0x4d10c4] + 0x5c] + 0x30] = battle_unit     # the last unit's next pointer ; 0x42bd3e-0x42bd49
else
    u32[u32[0x4d10c4] + 0x58] = battle_unit     # battle record: first battle unit ; 0x42bd4b-0x42bd50
end
u32[u32[0x4d10c4] + 0x5c] = battle_unit                          ; 0x42bd53-0x42bd58
u32[battle_unit + 0x30] = 0     # next battle unit               ; 0x42bd5b-0x42bd5d
u32[battle_unit + 0x4] = sx8(i8[map_unit + 0x6])     # unit type ; 0x42bd60-0x42bd64
# side: a warhead of a third player fights for the attacker
bool is_warhead = (sx8(i8[0x49854b + u32[battle_unit + 0x4] * 24]) == 9)     # unit table byte 11 class ; 0x42bd67-0x42bd7b
if is_warhead and sx8(i8[map_unit + 0x8]) != sx16(i16[u32[0x4d10c4] + 0x6]) and sx8(i8[map_unit + 0x8]) != sx16(i16[u32[0x4d10c4] + 0x8])     # owner is neither the defending nor the attacking player ; 0x42bd7e-0x42bda4
    u8 side = u8[u32[0x4d10c4] + 0x8]     # low byte of the attacking player ; 0x42bda6-0x42bdab
    u8[battle_unit + 0x18] = side     # side now                 ; 0x42bdae
    u8[battle_unit + 0x8] = side     # side at the start         ; 0x42bdb1-0x42bdb4
else
    side = u8[map_unit + 0x8]     # the owner                    ; 0x42bdb6
    u8[battle_unit + 0x18] = side                                ; 0x42bdb9
    u8[battle_unit + 0x8] = side                                 ; 0x42bdbc
end
u8[u32[0x4d10c4] + 0xa] = u8[u32[0x4d10c4] + 0xa] | trunc8(1 << (u8[map_unit + 0x8] & 31))     # battle record: bit of every owner that took part (the owner, not the side); an 8-bit shift, so a count of 8 or more gives 0 ; 0x42bdbf-0x42bdcc
# battle order: an attacker's order 19 and a defender's order 2 (Juggernaut) become 0 (Attack Normal)
if (zx8(u8[battle_unit + 0x18]) == sx16(i16[u32[0x4d10c4] + 0x8]) and sx8(i8[map_unit + 0x24]) == 0x13) or (zx8(u8[battle_unit + 0x18]) == sx16(i16[u32[0x4d10c4] + 0x6]) and sx8(i8[map_unit + 0x24]) == 2)     # on the attacking side with order 19, or on the defending side with order 2; the attacking side is tested first ; 0x42bdcf-0x42be15
    u8[battle_unit + 0x9] = 0     # battle order                 ; 0x42be17-0x42be1b
else
    u8[battle_unit + 0x9] = u8[map_unit + 0x24]     # battle order = the unit's order ; 0x42be1d-0x42be20
end
u16[battle_unit + 0xa] = u16[map_unit + 0x28]     # experience   ; 0x42be23-0x42be27
u16[battle_unit + 0x10] = u16[map_unit + 0x2c]     # damage at the start (kept to test for damage taken in this battle) ; 0x42be2b-0x42be2f
# retreat damage = retreat setting % of the battle defense, rounded to nearest (halves away from zero)
i32 defense = DefenseOfBattleUnit 0x423d6c(battle_unit)     # reads + 0x4, + 0x18 and + 0x16; + 0x16 is not yet set here, so it is still 0 from the pool clear (spec .171776) ; 0x42be33-0x42be34
i32 product = defense * sx8(i8[map_unit + 0x26])     # retreat setting %, a signed byte; low 32 bits of the signed product, stored to the local at ebp - 4 ; 0x42be39-0x42be3f
x87 st0 = product     # fild of the 32-bit signed integer: exact  ; 0x42be42
x87 st0 = product * tbyte[0x42c014]     # fld of the 80-bit extended constant (the double nearest 0.01, a little above 0.01), then fmulp at the precision of the x87 control word in force, rounded to nearest; the routine does not change the control 16-bit value: start-up 0x464fad sets it from 0x4b3dc8 = 0x1332 (64-bit precision, round to nearest) and no code in the exe changes the precision later (0x463254 callers 0x4632a2, 0x464fad and 0x4634b2-0x4634f2, which changes only the rounding bits and restores them) ; 0x42be45-0x42be4b
x87 st0 = st0 + float32[0x42c020]     # fadd of the 32-bit float 0.5 (exact), same precision, rounded to nearest ; 0x42be4d
i32 retreat_damage = call 0x4632ac()     # C runtime float to integer: pops st0, fistp to a 64-bit integer with the rounding control set to truncate toward zero, returns its low 32 bits. Same result as (product + 50) / 100 with signed division rounding toward zero, at 64-bit and at 53-bit x87 precision ; 0x42be53
u16[battle_unit + 0x12] = trunc16(retreat_damage)     # retreat damage: low 16 bits kept ; 0x42be58
if i8[map_unit + 0x26] > 0 (signed) and u16[battle_unit + 0x12] == 0     # a setting above 0 gives at least 1 ; 0x42be5c-0x42be67
    u16[battle_unit + 0x12] = 1                                  ; 0x42be69
end
u16[battle_unit + 0x14] = trunc16(BattleUnitRetreatTerritoryChoose 0x42bb67(battle_unit))     # retreat territory, -1 for none ; 0x42be6f-0x42be75
u8 unpaid = 0xff                                                 ; 0x42be79
if (u8[0x4ed515 + sx8(i8[map_unit + 0x8]) * 0x25e] & 1) == 0     # player record of the owner + 9 bit 0: the colony is unpaid ; 0x42be7b-0x42be8d
    unpaid = trunc8(unpaid + 1)     # add 0xffffff01, low byte: 0 ; 0x42be8f
end
u8[battle_unit + 0x16] = unpaid     # unpaid flag: 0xff or 0     ; 0x42be94
if unit_class != 0xa     # 10 fortification                      ; 0x42be97-0x42be9a
    u32[battle_unit + 0x0] = map_unit     # map unit record      ; 0x42be9c
end
if u32[battle_unit + 0x4] != 0x16 and unit_class != 0xa     # not Militia (type 22) and not a fortification: their callers set the cell ; 0x42be9e-0x42bea7
    BattleUnitStartCellChoose 0x42b985(battle_unit)     # sets + 0xc column and + 0xd row ; 0x42bea9-0x42beaa
end
u8 heading = 8     # west, for the attacking side                ; 0x42beaf
if zx8(u8[battle_unit + 0x18]) != sx16(i16[u32[0x4d10c4] + 0x8])     # not on the attacking side ; 0x42beb1-0x42beca
    heading = heading - 6     # 2 east                           ; 0x42becc
end
u8[battle_unit + 0xe] = heading     # start heading              ; 0x42becf
u8[battle_unit + 0x17] = 1     # alive                           ; 0x42bed2
u8[battle_unit + 0x18] = u8[battle_unit + 0x8]     # side now = side at the start ; 0x42bed6-0x42bed9
u8[battle_unit + 0x1b] = u8[battle_unit + 0xc]     # previous column = start column ; 0x42bedc-0x42bedf
u8[battle_unit + 0x19] = u8[battle_unit + 0xc]     # column      ; 0x42bee2
u8[battle_unit + 0x1c] = u8[battle_unit + 0xd]     # previous row = start row ; 0x42bee5-0x42bee8
u8[battle_unit + 0x1a] = u8[battle_unit + 0xd]     # row         ; 0x42beeb
u8[battle_unit + 0x1d] = u8[battle_unit + 0xe]     # heading     ; 0x42beee-0x42bef1
u16[battle_unit + 0x1e] = u16[battle_unit + 0x10]     # damage, starting at the damage at the start ; 0x42bef4-0x42bef8
u32[battle_unit + 0x28] = 0     # unit target                    ; 0x42befc-0x42befe
u32[battle_unit + 0x2c] = 0     # building target                ; 0x42bf01-0x42bf03
u8[battle_unit + 0x20] = trunc8(MoveDelayOfBattleUnit 0x423eab(battle_unit))     # move countdown ; 0x42bf06-0x42bf0c
u8[battle_unit + 0x21] = trunc8(FireDelayOfBattleUnit 0x423f19(battle_unit))     # fire countdown ; 0x42bf0f-0x42bf15
u8[battle_unit + 0x22] = 0                                       ; 0x42bf18
if unit_class == 9     # warhead: never retreats before it is destroyed, order 18 ; 0x42bf1c-0x42bf1f
    u16[battle_unit + 0x12] = DefenseOfBattleUnit 0x423d6c(battle_unit) & 0xff     # retreat damage = the low byte of the defense, now with the unpaid flag set ; 0x42bf21-0x42bf2c
    u8[battle_unit + 0x9] = 0x12     # battle order 18           ; 0x42bf30
    if u32[0x47fab0] == -1     # no network game                 ; 0x42bf34-0x42bf3b
        if lstrcmpA 0x4658b1(map_unit + 0xb, 0x4792f7) == 0     # the unit's name equals the string at 0x4792f7 (bytes 05 00) ; 0x42bf3d-0x42bf4d
            u16[battle_unit + 0xa] = 0x56ce     # experience 22222 ; 0x42bf4f
        end
    end
end
if u32[battle_unit + 0x4] == 0xf     # type 15 Command Corps     ; 0x42bf55-0x42bf59
    if zx8(u8[battle_unit + 0x18]) == sx16(i16[u32[0x4d10c4] + 0x6])     # on the defending side ; 0x42bf5b-0x42bf74
        u8[u32[0x4d10c4] + 0xc] = 1     # battle record: the defender has a Command Corps ; 0x42bf76-0x42bf7f
    else
        u8[u32[0x4d10c4] + 0xd] = 1     # battle record: the attacker has a Command Corps ; 0x42bf81-0x42bf86
    end
    if u32[0x47fab0] == -1     # no network game                 ; 0x42bf8a-0x42bf91
        if lstrcmpA 0x4658b1(map_unit + 0xb, 0x4792d8) == 0     # the unit's name equals the string at 0x4792d8 (bytes 06 00) ; 0x42bf93-0x42bfa3
            u16[battle_unit + 0xa] = 0x56ce     # experience 22222 ; 0x42bfa5
        end
    end
end
if sx8(i8[0x498551 + u32[battle_unit + 0x4] * 24]) != 3 and u32[battle_unit + 0x4] != 0x16 and unit_class != 0xa     # unit table byte 17 movement type is not 3 air; not Militia; not a fortification ; 0x42bfab-0x42bfc7
    u8[0x4d10cc + sx8(i8[battle_unit + 0x1a]) * 27 + sx8(i8[battle_unit + 0x19])] = u8[0x4d10cc + sx8(i8[battle_unit + 0x1a]) * 27 + sx8(i8[battle_unit + 0x19])] | 1     # battle field cell of the unit's row and column: bit 0, a unit stands here ; 0x42bfc9-0x42bfdc
end
if zx8(u8[battle_unit + 0x18]) == sx16(i16[u32[0x4d10c4] + 0x8])     # on the attacking side ; 0x42bfe0-0x42bff9
    u32[0x4bfdcc] = u32[0x4bfdcc] + 1     # attackers alive      ; 0x42bffb-0x42c001
else
    u32[0x4bfdd0] = u32[0x4bfdd0] + 1     # defenders alive      ; 0x42c003
end
result = battle_unit                                             ; 0x42c009
done: return result     # in eax ; 0x42c00b
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 4 ; 0x42c00b-0x42c010
```
