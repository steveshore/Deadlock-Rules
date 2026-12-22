# 0x42f142 InvaderColoniesPairBattleFight
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42f142 |
| Name | InvaderColoniesPairBattleFight |
| Range | 0x42f142-0x42f24a 264 sha256:17c299e4ce7d134b1151cbf6a37d50b5d2976e2a4431f3937c093435c8fc1182 |
| System | 9 |
| File | 09_battles/0x42f142_InvaderColoniesPairBattleFight.md |
| Status | written |
| Build order | 27 |
| Tracker | 1004 |
| Rules | F20.5 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record of the battle); first_colony:i32@[ebp+0xc] (player number of the first colony, the attacker); second_colony:i32@[ebp+0x10] (player number of the second colony, the defender) |
| Returns | i32@eax the winner: first_colony when any attacker is left alive (0x4bfdcc not 0), else second_colony |
| Reads | territory + 0x21 (u8 terrain: 0 ocean), + 0x7a (ptr first unit of the invaders list); unit + 0x0 (u16 unit number), + 0x6 (i8 unit type), + 0x8 (i8 owner) of each invader; 0x4d10c4:ptr current battle record, + 0x6 (i16 defending player), + 0x8 (i16 attacking player); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540; 9 warhead); 0x498551:i8 unit table byte 17 movement type (24-byte records from 0x498540; 1 land); 0x4bfdcc:u32 attackers alive |
| Writes | none (the callees write the battle record, the battle units and the battle field) |
| Random | none |
| Calls | 0x42ee56 BattleRecordOpenAndPrepareField; 0x42ef3b UnitListNextByUnitNumber; 0x42bcbc BattleUnitAddFromMapUnit; 0x42c88a BattleTicksRunAndAfterEffectsApply |
| Called by | 0x42f24a InvadingColoniesKnockoutBattlesInRandomOrder |
| Data | units.csv |
| Tests | T3-0x42f142-01 |

## What it does

Fights the battle between two invading colonies in a territory (spec F20.5 .287643, C2): opens an open-field battle record (0x42ee56 with land flag 0) with the second colony defending and the first attacking, adds the territory's invaders of the defending colony and then those of the attacking colony, each in unit-number order, leaving out warheads and, on an ocean territory, land units (movement type 1) (0x42bcbc also refuses covert units), runs the battle and its results (0x42c88a) and gives the first colony as winner when attackers are still alive (0x4bfdcc), else the second.

## How it is used

Called by the invading-colonies step 0x42f24a with the next two colonies of its random order; the winner goes back into that list. Draw order: this routine and 0x42ef3b, 0x42ee56 (which only loads the battle seed from the record) and 0x42bcbc draw nothing; every step of the battle seed 0x4d1864 happens inside call 0x42c88a (its battle ticks), in the order its own pseudocode gives.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x42f142-0x42f147
ptr territory = argument 1     # territory record of the battle  ; 0x42f148
BattleRecordOpenAndPrepareField 0x42ee56(territory, argument 3, argument 2, 0)     # defender: the second colony, attacker: the first; open field ; 0x42f14b-0x42f154
u32 at_sea = (u8[territory + 0x21] == 0)     # terrain 0: ocean; 1 or 0 ; 0x42f159-0x42f163
# first the defending colony's invaders, then the attacking colony's, each in unit-number order
ptr unit = UnitListNextByUnitNumber 0x42ef3b(u32[territory + 0x7a], -1)     # this territory's invaders list ; 0x42f165-0x42f16f
while unit != 0                                                  ; 0x42f171-0x42f173, 0x42f1c5-0x42f1c7
    if sx8(i8[unit + 0x8]) == sx16(i16[u32[0x4d10c4] + 0x6])     # owner is the current battle record's defending player ; 0x42f175-0x42f185
        if sx8(i8[0x49854b + sx8(i8[unit + 0x6]) * 24]) != 9     # unit table byte 11 class: not a warhead ; 0x42f187-0x42f199
            if at_sea == 0 or sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24]) != 1     # unit table byte 17 movement type: a land unit stays out at sea ; 0x42f19b-0x42f1af
                BattleUnitAddFromMapUnit 0x42bcbc(unit)     # refuses a covert unit; result not used ; 0x42f1b1-0x42f1b2
            end
        end
    end
    unit = UnitListNextByUnitNumber 0x42ef3b(u32[territory + 0x7a], zx16(u16[unit + 0x0]))     # next by unit number ; 0x42f1b7-0x42f1c3
end
unit = UnitListNextByUnitNumber 0x42ef3b(u32[territory + 0x7a], -1) ; 0x42f1c9-0x42f1d3
while unit != 0                                                  ; 0x42f1d5-0x42f1d7, 0x42f229-0x42f22b
    if sx8(i8[unit + 0x8]) == sx16(i16[u32[0x4d10c4] + 0x8])     # owner is the attacking player ; 0x42f1d9-0x42f1e9
        if sx8(i8[0x49854b + sx8(i8[unit + 0x6]) * 24]) != 9     # not a warhead ; 0x42f1eb-0x42f1fd
            if at_sea == 0 or sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24]) != 1     # not a land unit at sea ; 0x42f1ff-0x42f213
                BattleUnitAddFromMapUnit 0x42bcbc(unit)     # result not used ; 0x42f215-0x42f216
            end
        end
    end
    unit = UnitListNextByUnitNumber 0x42ef3b(u32[territory + 0x7a], zx16(u16[unit + 0x0])) ; 0x42f21b-0x42f227
end
BattleTicksRunAndAfterEffectsApply 0x42c88a()     # runs the battle and its results            ; 0x42f22d
if u32[0x4bfdcc] != 0     # attackers alive                      ; 0x42f232-0x42f239
    return argument 2     # the first colony wins; jumps to the frame exit ; 0x42f23b-0x42f23e
end
return argument 3     # the second colony wins                    ; 0x42f240
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x42f243-0x42f247
```
