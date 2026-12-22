# 0x423d6c DefenseOfBattleUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x423d6c |
| Name | DefenseOfBattleUnit |
| Range | 0x423d6c-0x423eab 319 sha256:9f2a4e1075b5fb4e926614faf448a5f0491e5b7f50d0fba19a77094b1ef47b45 |
| System | 9 |
| File | 09_battles/0x423d6c_DefenseOfBattleUnit.md |
| Status | written |
| Build order | 1 |
| Tracker | 799 |
| Rules | Formulas 9; F11.1 + Formulas 8 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record, or the temporary record of 0x423aa7) |
| Returns | i32@eax the unit's battle defense, at least 1 (the damage that destroys it) |
| Reads | unit + 0x4 (u32 unit type), + 0x16 (u8 unpaid flag), + 0x18 (u8 side: player number); 0x498554:i8 unit table byte 20 defense (24-byte records from 0x498540); 0x49854b:i8 unit table byte 11 class; 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b8750:i16 race table row 24 defense of infantry, Command Corps, Scouts, Colonizers; 0x4b87a4:i16 race table row 30 defense of artillery; 0x4b87c0:i16 race table row 32 defense of aircraft; 0x4b87dc:i16 race table row 34 defense of Sea Transports and warships; 0x4b87f8:i16 race table row 36 defense of warheads; 0x4b8814:i16 race table row 38 defense of fortifications (working race table 0x4b8600 + 14 x row, 16-bit value per race) |
| Writes | none |
| Random | none |
| Calls | 0x4240f3 BerserkRaceValueOfBattleUnit; 0x424132 JuggernautRaceValueOfBattleUnit |
| Called by | 0x423b46 DefenseOfMapUnit; 0x42bcbc BattleUnitAddFromMapUnit; 0x42c88a BattleTicksRunAndAfterEffectsApply; 0x42cf85 BattleUnitDamageAddAndDestroy; 0x42d319 BattleUnitTargetNearestEnemyFortification; 0x42d7ae BattleWarheadTargetChoiceAndDetonation; 0x42da92 BattleUnitTargetChooseOnMoveOrFire |
| Data | units.csv; races.csv |
| Tests | T3-0x423d6c-01 |

## What it does

Gives a battle unit's defense (spec F11.1 .253271): unit table byte 20, doubled when Berserk (0x4240f3) or Juggernaut (0x424132) applies, plus the owner's race defense row for the unit's class (row 24 for classes 1, 6, 7, 8; 30 for 2; 32 for 3; 34 for 4 and 5; 36 for 9; 38 for 10; nothing for class 0), halved with a signed shift (rounds toward minus infinity) when the unpaid flag + 0x16 is set, and at least 1.

## How it is used

A unit is destroyed when its damage reaches this value (0x42cf85); a joining unit's retreat damage is its retreat percentage of it (0x42be39, C7 .171776); the map-unit version 0x423b46 passes it a temporary record.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi ; 0x423d6c-0x423d73
ptr unit = argument 1     # battle unit record                   ; 0x423d74
i32 defense = sx8(i8[0x498554 + u32[unit + 0x4] * 24])     # unit table byte 20 defense (24-byte records from 0x498540) ; 0x423d77-0x423d85
i32 owner = zx8(u8[unit + 0x18])     # side: player number       ; 0x423d88-0x423d8a
i32 race = sx8(i8[0x4ed50e + owner * 0x25e])     # player records + 2 race (imul by 0x12f, then x 2) ; 0x423d8d-0x423d93
if BerserkRaceValueOfBattleUnit 0x4240f3(unit) != 0 or JuggernautRaceValueOfBattleUnit 0x424132(unit) != 0     # Juggernaut is asked only when Berserk gives 0 ; 0x423d9b-0x423dad
    defense = defense + defense     # doubled under Berserk or Juggernaut ; 0x423daf-0x423db4
end
i32 class = sx8(i8[0x49854b + u32[unit + 0x4] * 24])     # unit table byte 11 class ; 0x423db7-0x423dbd
if class > 10 (unsigned), no race modifier     # also class 0 (no unit) and any negative class ; 0x423dc5-0x423dc8
switch class     # jump table 0x423dd5 (44 bytes, 11 entries) ; 0x423dce
# case 0 (no unit): no race modifier; its entry goes straight to the unpaid test at 0x423e81
case 7: defense = defense + sx16(i16[0x4b8750 + race * 2])     # Scout: race table row 24 defense of infantry, Command Corps, Scouts, Colonizers ; 0x423e01-0x423e0c
case 8: defense = defense + sx16(i16[0x4b8750 + race * 2])     # Colonizer: race table row 24 ; 0x423e0e-0x423e19
case 1: defense = defense + sx16(i16[0x4b8750 + race * 2])     # infantry: race table row 24 ; 0x423e1b-0x423e26
case 2: defense = defense + sx16(i16[0x4b87a4 + race * 2])     # artillery: race table row 30 ; 0x423e28-0x423e33
case 3: defense = defense + sx16(i16[0x4b87c0 + race * 2])     # aircraft: race table row 32 ; 0x423e35-0x423e40
case 5: defense = defense + sx16(i16[0x4b87dc + race * 2])     # warship: race table row 34 defense of Sea Transports and warships ; 0x423e42-0x423e4d
case 4: defense = defense + sx16(i16[0x4b87dc + race * 2])     # Sea Transport: race table row 34 ; 0x423e4f-0x423e5a
case 6: defense = defense + sx16(i16[0x4b8750 + race * 2])     # Command Corps: race table row 24 ; 0x423e5c-0x423e67
case 9: defense = defense + sx16(i16[0x4b87f8 + race * 2])     # warhead: race table row 36 ; 0x423e69-0x423e74
case 10: defense = defense + sx16(i16[0x4b8814 + race * 2])     # fortification: race table row 38 ; 0x423e76-0x423e7e
end
if u8[unit + 0x16] != 0     # unpaid flag: the colony is unpaid ; 0x423e81-0x423e85
    defense = defense >> 1     # halved; signed shift, rounds toward minus infinity ; 0x423e87
end
i32 least = 1                                                    ; 0x423e8a
if least > defense (signed), defense = least     # at least 1 (picks the address of the larger, then reads it) ; 0x423e91-0x423e9e
return defense                                                   ; 0x423ea1
frame pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4         ; 0x423ea3-0x423ea8
```
