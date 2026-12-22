# 0x42f3cd TerritoryMainBattleSetUpAndRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42f3cd |
| Name | TerritoryMainBattleSetUpAndRun |
| Range | 0x42f3cd-0x42f5ee 545 sha256:3b9983ed0419dc7598c3f489e3976ec44dcd27b8b3bf0c57de30169dbb47e13a |
| System | 9 |
| File | 09_battles/0x42f3cd_TerritoryMainBattleSetUpAndRun.md |
| Status | written |
| Build order | 27 |
| Tracker | 1007 |
| Rules | F20.1; F20.5; F23.3 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record of the battle) |
| Returns | none |
| Reads | territory + 0x20 (i8 owner: player number, -1 unowned), + 0x21 (u8 terrain: 0 ocean), + 0x76 (ptr first unit of the defenders list), + 0x7a (ptr first unit of the invaders list), + 0x154 + 32 x square (ptr building of each of the 36 squares); unit + 0x0 (u16 unit number), + 0x6 (i8 unit type), + 0x8 (i8 owner: player number), + 0x54 (ptr next unit); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540; 9 warhead); 0x498551:i8 unit table byte 17 move type (24-byte records from 0x498540; 1 ground, 3 air); 0x4d10c4:ptr current battle record, + 0x8 (i16 attacking player), + 0x60 (ptr first battle building); battle building + 0x10 (ptr next battle building); 0x4bfdd0:u32 defenders alive; 0x4bfdcc:u32 attackers alive; 0x4bfdb8:u32 battle record count |
| Writes | 0x4bfdb8:u32 battle record count - 1 when the battle is dropped (no defender placed, attackers placed, no warhead); the callees write the battle record, field, units and buildings |
| Random | none |
| Calls | 0x422ff1 UnitIsOnCovertMission; 0x437021 EventMessagePost; 0x42f361 TerritorySquaresBuildingTypeAndRaceRefresh; 0x42ee56 BattleRecordOpenAndPrepareField; 0x42c024 BattleBuildingOrFortificationAddFromBuilding; 0x42ef3b UnitListNextByUnitNumber; 0x42bcbc BattleUnitAddFromMapUnit; 0x42c62a BattleMilitiaPlaceAroundBuilding; 0x42b876 BattleFortificationCoverLayerFill; 0x42c88a BattleTicksRunAndAfterEffectsApply |
| Called by | 0x42f5ee TerritoryBorderBattlesThenMainBattle |
| Data | units.csv |
| Tests | T3-0x42f3cd-01 |

## What it does

Sets up and runs a territory's normal battle (spec F20.5 .287643): the attacker is the owner of the last non-covert, non-warhead invader in list order, else of the last non-covert warhead, and with neither nothing happens; an unowned territory with no warhead gets no battle, only event message 42 to the attacker unless every non-covert, non-warhead invader moves by air. Otherwise it opens the battle (0x42ee56; a land battle on land, after the square refresh 0x42f361), on land adds the 36 squares' buildings in square order, then the defenders and then the attacker's invaders and every warhead, each in unit-number order (at sea without ground units), on land the Militia of each battle building; when no defender but some attacker is placed and there is no warhead, message 42 goes to the attacker and the record is dropped, else (on land after the fortification cover layer) the battle runs (0x42c88a).

## How it is used

Called by the battle per territory 0x42f5ee, after the knockout battles of several invading colonies 0x42f24a. Draw order: this routine draws nothing itself and its written callees record no draws; 0x42ee56 loads the new record's seed into the battle seed, and the battle run 0x42c88a makes the battle's draws (through 0x42fa99 and 0x42f9eb), given in those routines.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x42f3cd-0x42f3d5
ptr territory = argument 1                                                                ; 0x42f3d6
u32 all_aircraft = 1     # stays 1 while every non-covert, non-warhead invader moves by air ; 0x42f3d9
i32 warhead_owner = -1     # local_0x4: owner of the last non-covert warhead invader      ; 0x42f3de
i32 attacker = -1     # local_0x8: owner of the last non-covert, non-warhead invader      ; 0x42f3e5
ptr unit = u32[territory + 0x7a]     # invaders list, in list order                       ; 0x42f3ec
while unit != 0                                                                           ; 0x42f3ef-0x42f3f1, 0x42f442-0x42f444
    if call 0x422ff1(unit) == 0     # not a covert unit (mission 1 to 6)                  ; 0x42f3f3-0x42f3fb
        # unit + 0x6: i8 unit type; 0x49854b: unit table byte 11 class (24-byte records from 0x498540)
        u32 is_warhead = (sx8(i8[0x49854b + sx8(i8[unit + 0x6]) * 24]) == 9)     # class 9: warhead ; 0x42f3fd-0x42f412
        if is_warhead != 0                                                                ; 0x42f415-0x42f417
            warhead_owner = sx8(i8[unit + 0x8])     # unit + 0x8: owner (player number)    ; 0x42f419-0x42f420
        else
            # 0x498551: unit table byte 17 move type (1 ground, 2 sea, 3 air)
            if sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24]) != 3                          ; 0x42f422-0x42f434
                all_aircraft = 0                                                          ; 0x42f436
            end
            attacker = sx8(i8[unit + 0x8])                                                ; 0x42f438-0x42f43c
        end
    end
    unit = u32[unit + 0x54]     # next unit in the list                                   ; 0x42f43f
end
if attacker == -1                                                                         ; 0x42f446-0x42f44a
    if warhead_owner == -1     # no invader that can fight                                ; 0x42f44c-0x42f450
        return                                                                            ; 0x42f450
    end
    attacker = warhead_owner                                                              ; 0x42f456-0x42f459
end
# territory + 0x20: i8 owner (player number, -1 unowned)
if sx8(i8[territory + 0x20]) + 1 == 0 and warhead_owner == -1     # unowned territory, no warheads ; 0x42f45c-0x42f467
    if all_aircraft != 0     # aircraft alone do nothing                                  ; 0x42f469-0x42f46b
        return                                                                            ; 0x42f46b
    end
    EventMessagePost 0x437021(attacker, 42, territory, 0, 0, 0)     # event message 42 to the attacker ("Our forces are in control of %s") ; 0x42f471-0x42f47d
    return     # no battle                                                                ; 0x42f482
end
u32 at_sea = (u8[territory + 0x21] == 0)     # territory + 0x21: terrain, 0 ocean         ; 0x42f487-0x42f491
if at_sea == 0                                                                            ; 0x42f493-0x42f495
    TerritorySquaresBuildingTypeAndRaceRefresh 0x42f361(territory)     # land: copies into the squares' + 0x18 and + 0x19 bytes the type and race of their buildings (spec Appendix .529141) ; 0x42f497-0x42f498
end
u32 land_battle = (at_sea == 0)     # 1 on land, 0 at sea (cmp 1, sbb, neg)               ; 0x42f49d-0x42f4a4
BattleRecordOpenAndPrepareField 0x42ee56(territory, sx8(i8[territory + 0x20]), attacker, land_battle)     # defender: the territory's owner ; 0x42f4a6-0x42f4b0
if at_sea == 0                                                                            ; 0x42f4b5-0x42f4b7
    i32 square = 0                                                                        ; 0x42f4b9
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42f4dc-0x42f4df
        # territory + 0x154 + 32 x square: ptr building of the square (shift by 5)
        if u32[territory + 0x154 + square * 32] != 0                                      ; 0x42f4bb-0x42f4c8
            BattleBuildingOrFortificationAddFromBuilding 0x42c024(u32[territory + 0x154 + square * 32]) ; 0x42f4ca-0x42f4d6
        end
        square = square + 1                                                               ; 0x42f4db
    end
end
# defenders: territory + 0x76, in unit-number order
unit = UnitListNextByUnitNumber 0x42ef3b(u32[territory + 0x76], -1)                        ; 0x42f4e1-0x42f4eb
while unit != 0                                                                           ; 0x42f4ed-0x42f4ef, 0x42f51b-0x42f51d
    if at_sea == 0 or sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24]) - 1 != 0     # at sea a ground unit (move type 1) stays out ; 0x42f4f1-0x42f505
        BattleUnitAddFromMapUnit 0x42bcbc(unit)                                           ; 0x42f507-0x42f508
    end
    unit = UnitListNextByUnitNumber 0x42ef3b(u32[territory + 0x76], zx16(u16[unit]))     # unit + 0x0: u16 unit number ; 0x42f50d-0x42f519
end
# invaders: territory + 0x7a, in unit-number order; the attacker's units and every warhead
unit = UnitListNextByUnitNumber 0x42ef3b(u32[territory + 0x7a], -1)                        ; 0x42f51f-0x42f529
while unit != 0                                                                           ; 0x42f52b-0x42f52d, 0x42f57e-0x42f580
    if sx8(i8[unit + 0x8]) == attacker or sx8(i8[0x49854b + sx8(i8[unit + 0x6]) * 24]) == 9     # the attacker's unit, or a warhead of any colony ; 0x42f52f-0x42f552
        if at_sea == 0 or sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24]) - 1 != 0     # at sea a ground unit stays out ; 0x42f554-0x42f568
            BattleUnitAddFromMapUnit 0x42bcbc(unit)                                       ; 0x42f56a-0x42f56b
        end
    end
    unit = UnitListNextByUnitNumber 0x42ef3b(u32[territory + 0x7a], zx16(u16[unit]))     ; 0x42f570-0x42f57c
end
if at_sea == 0                                                                            ; 0x42f582-0x42f584
    # u32[0x4d10c4] current_battle_record + 0x60: ptr first battle building; entry + 0x10: next
    ptr entry = u32[u32[0x4d10c4] + 0x60]                                                 ; 0x42f586-0x42f58b
    while entry != 0                                                                      ; 0x42f58e-0x42f590, 0x42f59b-0x42f59d
        BattleMilitiaPlaceAroundBuilding 0x42c62a(entry)                                  ; 0x42f592-0x42f593
        entry = u32[entry + 0x10]                                                         ; 0x42f598
    end
end
if u32[0x4bfdd0] defenders_alive == 0 and u32[0x4bfdcc] attackers_alive > 0 (unsigned) and warhead_owner == -1 ; 0x42f59f-0x42f5b5
    # current battle record + 0x8: i16 attacking player
    EventMessagePost 0x437021(sx16(i16[u32[0x4d10c4] + 0x8]), 42, territory, 0, 0, 0)     # event message 42 to the attacker ; 0x42f5b7-0x42f5ca
    u32[0x4bfdb8] battle_record_count = u32[0x4bfdb8] - 1     # the record is dropped: no battle ; 0x42f5cf
    return                                                                                ; 0x42f5d5
end
if at_sea == 0                                                                            ; 0x42f5d7-0x42f5d9
    BattleFortificationCoverLayerFill 0x42b876()                                          ; 0x42f5db
end
BattleTicksRunAndAfterEffectsApply 0x42c88a()     # runs the battle                                                    ; 0x42f5e0
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4                         ; 0x42f5e5-0x42f5eb
```
