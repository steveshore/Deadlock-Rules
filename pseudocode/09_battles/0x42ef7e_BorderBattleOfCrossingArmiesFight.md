# 0x42ef7e BorderBattleOfCrossingArmiesFight
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42ef7e |
| Name | BorderBattleOfCrossingArmiesFight |
| Range | 0x42ef7e-0x42f142 452 sha256:69cb2b4bc25861e2547b0e75851e0b87311d799123a26cba0f99dfd213c7e3f9 |
| System | 9 |
| File | 09_battles/0x42ef7e_BorderBattleOfCrossingArmiesFight.md |
| Status | written |
| Build order | 27 |
| Tracker | 1003 |
| Rules | F20.5; C1 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record where the battle is fought); neighbor:ptr@[ebp+0xc] (territory record of the neighbor the armies crossed with) |
| Returns | none |
| Reads | territory + 0x21 (u8 terrain: 0 ocean), + 0x7a (ptr first unit of the invaders list); neighbor + 0x7a (ptr first unit of the invaders list); unit + 0x0 (u16 unit number), + 0x6 (i8 unit type), + 0x8 (i8 owner), + 0x40 (ptr territory the unit came from) of each invader; 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540; 9 warhead); 0x498551:i8 unit table byte 17 movement type (24-byte records from 0x498540; 1 land) |
| Writes | none (the callees write the battle record, the battle units and the battle field) |
| Random | none |
| Calls | 0x42ef3b UnitListNextByUnitNumber; 0x42ee56 BattleRecordOpenAndPrepareField; 0x42bcbc BattleUnitAddFromMapUnit; 0x42c88a BattleTicksRunAndAfterEffectsApply |
| Called by | 0x42f5ee TerritoryBorderBattlesThenMainBattle |
| Data | units.csv |
| Tests | T3-0x42ef7e-01 |

## What it does

Fights one border battle in a territory (spec F20.5 .286617, .620249, C1): the defending player is the owner of the first unit, in unit-number order, of the neighbor's invaders that came from this territory (+0x40), and the attacking player the owner of the first of this territory's invaders that came from the neighbor; warheads, and on an ocean territory land units (movement type 1), are passed over, covert units are not (no 0x422ff1 test). When both are found it opens an open-field battle record (0x42ee56 with land flag 0), adds every such neighbor invader and then every such invader of this territory, of any owner (0x42bcbc, which refuses covert units and counts a unit of any colony but the attacking one as a defender), and runs the battle and its results (0x42c88a); otherwise it does nothing. So when the attacking player came from a covert unit and no other unit of its colony joins, the battle has no attacker and 0x42c88a skips it (0x42b7cd, 0x42c8a1), and the caller 0x42f5ee finds the same pair again without end.

## How it is used

Called by the per-territory battle step 0x42f5ee once it finds a crossing pair, which then starts its scan again. The order of the adds (neighbor's units first) fixes the battle unit list and the start cells. Draw order: this routine and 0x42ef3b, 0x42ee56 (which only loads the battle seed from the record) and 0x42bcbc draw nothing; every step of the battle seed 0x4d1864 happens inside call 0x42c88a (its battle ticks), in the order its own pseudocode gives.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x42ef7e-0x42ef86
ptr neighbor = argument 2     # territory record the crossing armies swapped with ; 0x42ef87
ptr territory = argument 1     # territory record of the battle  ; 0x42ef8a
u32 at_sea = (u8[territory + 0x21] == 0)     # terrain 0: ocean; 1 or 0 ; 0x42ef8d-0x42ef97
i32 defending_player = -1     # none found yet                   ; 0x42ef9a
# the side that defends: the owner of the first unit, in unit-number order, among the neighbor's invaders that came from this territory
ptr unit = UnitListNextByUnitNumber 0x42ef3b(u32[neighbor + 0x7a], -1)     # neighbor's invaders list ; 0x42efa1-0x42efab
while unit != 0                                                  ; 0x42efad-0x42efaf, 0x42eff9-0x42effb
    if u32[unit + 0x40] == territory     # the unit came from this territory ; 0x42efb1-0x42efb4
        if sx8(i8[0x49854b + sx8(i8[unit + 0x6]) * 24]) != 9     # unit table byte 11 class: not a warhead ; 0x42efb6-0x42efc8
            if at_sea == 0 or sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24]) != 1     # unit table byte 17 movement type: a land unit stays out at sea ; 0x42efca-0x42efe0
                defending_player = sx8(i8[unit + 0x8])     # the owner; no covert test: a covert unit can name the side ; 0x42efe2-0x42efe6
                break     # jumps out of the loop                ; 0x42efe9
            end
        end
    end
    unit = UnitListNextByUnitNumber 0x42ef3b(u32[neighbor + 0x7a], zx16(u16[unit + 0x0]))     # next by unit number ; 0x42efeb-0x42eff7
end
i32 attacking_player = -1     # none found yet                   ; 0x42effd
# the side that attacks: the owner of the first unit, in unit-number order, among this territory's invaders that came from the neighbor
unit = UnitListNextByUnitNumber 0x42ef3b(u32[territory + 0x7a], -1)     # this territory's invaders list ; 0x42f004-0x42f00e
while unit != 0                                                  ; 0x42f010-0x42f012, 0x42f05c-0x42f05e
    if u32[unit + 0x40] == neighbor     # the unit came from the neighbor ; 0x42f014-0x42f017
        if sx8(i8[0x49854b + sx8(i8[unit + 0x6]) * 24]) != 9     # not a warhead ; 0x42f019-0x42f02b
            if at_sea == 0 or sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24]) != 1     # not a land unit at sea ; 0x42f02d-0x42f043
                attacking_player = sx8(i8[unit + 0x8])     # the owner; no covert test: a covert unit can name the side, which then has no unit when no other of its colony joins (0x42bcbc refuses it) ; 0x42f045-0x42f049
                break     # jumps out of the loop                ; 0x42f04c
            end
        end
    end
    unit = UnitListNextByUnitNumber 0x42ef3b(u32[territory + 0x7a], zx16(u16[unit + 0x0])) ; 0x42f04e-0x42f05a
end
if attacking_player == -1, return     # jumps to the frame exit; no battle ; 0x42f060-0x42f064
if defending_player == -1, return     # jumps to the frame exit; no battle ; 0x42f06a-0x42f06e
BattleRecordOpenAndPrepareField 0x42ee56(territory, defending_player, attacking_player, 0)     # open field ; 0x42f074-0x42f07d
# first the neighbor's invaders that came from this territory, of any owner, then this territory's invaders that came from the neighbor
unit = UnitListNextByUnitNumber 0x42ef3b(u32[neighbor + 0x7a], -1) ; 0x42f082-0x42f08c
while unit != 0                                                  ; 0x42f08e-0x42f090, 0x42f0d7-0x42f0d9
    if u32[unit + 0x40] == territory                             ; 0x42f092-0x42f095
        if sx8(i8[0x49854b + sx8(i8[unit + 0x6]) * 24]) != 9     # not a warhead ; 0x42f097-0x42f0a9
            if at_sea == 0 or sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24]) != 1     # not a land unit at sea ; 0x42f0ab-0x42f0c1
                BattleUnitAddFromMapUnit 0x42bcbc(unit)     # refuses a covert unit; result not used ; 0x42f0c3-0x42f0c4
            end
        end
    end
    unit = UnitListNextByUnitNumber 0x42ef3b(u32[neighbor + 0x7a], zx16(u16[unit + 0x0])) ; 0x42f0c9-0x42f0d5
end
unit = UnitListNextByUnitNumber 0x42ef3b(u32[territory + 0x7a], -1) ; 0x42f0db-0x42f0e5
while unit != 0                                                  ; 0x42f0e7-0x42f0e9, 0x42f130-0x42f132
    if u32[unit + 0x40] == neighbor                             ; 0x42f0eb-0x42f0ee
        if sx8(i8[0x49854b + sx8(i8[unit + 0x6]) * 24]) != 9     # not a warhead ; 0x42f0f0-0x42f102
            if at_sea == 0 or sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24]) != 1     # not a land unit at sea ; 0x42f104-0x42f11a
                BattleUnitAddFromMapUnit 0x42bcbc(unit)     # result not used ; 0x42f11c-0x42f11d
            end
        end
    end
    unit = UnitListNextByUnitNumber 0x42ef3b(u32[territory + 0x7a], zx16(u16[unit + 0x0])) ; 0x42f122-0x42f12e
end
BattleTicksRunAndAfterEffectsApply 0x42c88a()     # runs the battle and its results            ; 0x42f134
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8    ; 0x42f139-0x42f13f
```
