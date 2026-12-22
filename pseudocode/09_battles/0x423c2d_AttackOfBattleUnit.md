# 0x423c2d AttackOfBattleUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x423c2d |
| Name | AttackOfBattleUnit |
| Range | 0x423c2d-0x423d6c 319 sha256:f6fd6b02f6b49519f631f873ba8beb5cd4669e93ad6f0af3534b30d1aa2e1069 |
| System | 9 |
| File | 09_battles/0x423c2d_AttackOfBattleUnit.md |
| Status | written |
| Build order | 1 |
| Tracker | 798 |
| Rules | F6.1; F11.1 + Formulas 8 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record, or the temporary record of 0x423aa7) |
| Returns | i32@eax the unit's battle attack, at least 1 (the damage a normal hit does) |
| Reads | unit + 0x4 (u32 unit type), + 0x16 (u8 unpaid flag), + 0x18 (u8 side: player number); 0x498553:i8 unit table byte 19 attack (24-byte records from 0x498540); 0x49854b:i8 unit table byte 11 class; 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b8742:i16 race table row 23 attack of infantry, Command Corps, Scouts, Colonizers; 0x4b8796:i16 race table row 29 attack of artillery; 0x4b87b2:i16 race table row 31 attack of aircraft; 0x4b87ce:i16 race table row 33 attack of Sea Transports and warships; 0x4b87ea:i16 race table row 35 attack of warheads; 0x4b8806:i16 race table row 37 attack of fortifications (working race table 0x4b8600 + 14 x row, 16-bit value per race) |
| Writes | none |
| Random | none |
| Calls | 0x4240f3 BerserkRaceValueOfBattleUnit; 0x424132 JuggernautRaceValueOfBattleUnit |
| Called by | 0x423b25 AttackOfMapUnit; 0x42d619 JuggernautBuildingTargetChooseAndHit; 0x42d7ae BattleWarheadTargetChoiceAndDetonation; 0x42da92 BattleUnitTargetChooseOnMoveOrFire; 0x42eaec BattleUnitFireStep; 0x42ed4e BattleWaitingListTakeNextActingUnit |
| Data | units.csv; races.csv |
| Tests | T3-0x423c2d-01 |

## What it does

Gives a battle unit's attack (spec F11.1 .252885): unit table byte 19, doubled when Berserk (0x4240f3) or Juggernaut (0x424132) applies, plus the owner's race attack row for the unit's class (row 23 for classes 1, 6, 7, 8; 29 for 2; 31 for 3; 33 for 4 and 5; 35 for 9; 37 for 10; nothing for class 0), halved with a signed shift (rounds toward minus infinity) when the unpaid flag + 0x16 is set, and at least 1.

## How it is used

The battle fire and damage code uses it as the damage of a normal hit (F11.2); the map-unit version 0x423b25 passes it a temporary record, which feeds Suppress Population (F6.1) and unit strength 0x4239ff.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi ; 0x423c2d-0x423c34
ptr unit = argument 1     # battle unit record                   ; 0x423c35
i32 attack = sx8(i8[0x498553 + u32[unit + 0x4] * 24])     # unit table byte 19 attack (24-byte records from 0x498540) ; 0x423c38-0x423c46
i32 owner = zx8(u8[unit + 0x18])     # side: player number       ; 0x423c49-0x423c4b
i32 race = sx8(i8[0x4ed50e + owner * 0x25e])     # player records + 2 race (imul by 0x12f, then x 2) ; 0x423c4e-0x423c54
if BerserkRaceValueOfBattleUnit 0x4240f3(unit) != 0 or JuggernautRaceValueOfBattleUnit 0x424132(unit) != 0     # Juggernaut is asked only when Berserk gives 0 ; 0x423c5c-0x423c6e
    attack = attack + attack     # doubled under Berserk or Juggernaut ; 0x423c70-0x423c75
end
i32 class = sx8(i8[0x49854b + u32[unit + 0x4] * 24])     # unit table byte 11 class ; 0x423c78-0x423c7e
if class > 10 (unsigned), no race modifier     # also class 0 (no unit) and any negative class ; 0x423c86-0x423c89
switch class     # jump table 0x423c96 (44 bytes, 11 entries) ; 0x423c8f
# case 0 (no unit): no race modifier; its entry goes straight to the unpaid test at 0x423d42
case 7: attack = attack + sx16(i16[0x4b8742 + race * 2])     # Scout: race table row 23 attack of infantry, Command Corps, Scouts, Colonizers ; 0x423cc2-0x423ccd
case 8: attack = attack + sx16(i16[0x4b8742 + race * 2])     # Colonizer: race table row 23 ; 0x423ccf-0x423cda
case 1: attack = attack + sx16(i16[0x4b8742 + race * 2])     # infantry: race table row 23 ; 0x423cdc-0x423ce7
case 2: attack = attack + sx16(i16[0x4b8796 + race * 2])     # artillery: race table row 29 ; 0x423ce9-0x423cf4
case 3: attack = attack + sx16(i16[0x4b87b2 + race * 2])     # aircraft: race table row 31 ; 0x423cf6-0x423d01
case 4: attack = attack + sx16(i16[0x4b87ce + race * 2])     # Sea Transport: race table row 33 attack of Sea Transports and warships ; 0x423d03-0x423d0e
case 5: attack = attack + sx16(i16[0x4b87ce + race * 2])     # warship: race table row 33 ; 0x423d10-0x423d1b
case 6: attack = attack + sx16(i16[0x4b8742 + race * 2])     # Command Corps: race table row 23 ; 0x423d1d-0x423d28
case 9: attack = attack + sx16(i16[0x4b87ea + race * 2])     # warhead: race table row 35 ; 0x423d2a-0x423d35
case 10: attack = attack + sx16(i16[0x4b8806 + race * 2])     # fortification: race table row 37 ; 0x423d37-0x423d3f
end
if u8[unit + 0x16] != 0     # unpaid flag: the colony is unpaid ; 0x423d42-0x423d46
    attack = attack >> 1     # halved; signed shift, rounds toward minus infinity ; 0x423d48
end
i32 least = 1                                                    ; 0x423d4b
if least > attack (signed), attack = least     # at least 1 (picks the address of the larger, then reads it) ; 0x423d52-0x423d5f
return attack                                                    ; 0x423d62
frame pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4         ; 0x423d64-0x423d69
```
